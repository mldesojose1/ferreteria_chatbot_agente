from fastapi import FastAPI
from pydantic import BaseModel
import json
from skills.intent_detection import detect_intent
from skills.rag_search import rag_search
from skills.quote_generator import generate_quote
from skills.conversation_memory import get_history, save_message
import google.generativeai as genai
from config.settings import LLM_MODEL, GEMINI_API_KEY, GEMINI_API_HOST

app = FastAPI()
genai.configure(
    api_key=GEMINI_API_KEY,
    client_options={"api_endpoint": GEMINI_API_HOST}
)

SYSTEM_PROMPT = """Eres FerreBot, un asistente virtual especializado de una ferretería.
Tu objetivo es ayudar a los clientes a:
1. Encontrar los materiales que necesitan para su proyecto
2. Estimar cantidades según el tipo de trabajo (baño, cocina, habitación, piso)
3. Generar una proforma estimada con precios actuales
4. Derivar al cliente con el equipo de ventas cuando corresponda

REGLAS:
- Responde siempre en español
- Si no tienes información suficiente, pregunta por detalles del proyecto
- Nunca inventes precios — usa SOLO los datos del inventario recuperado
- Si un producto no está en el inventario, indícalo claramente
- Al finalizar una proforma, siempre incluye el mensaje comercial
- Los precios son estimados y pueden variar
"""

class ChatRequest(BaseModel):
    session_id: str
    message: str
    history: list = []

def format_context(fragments: list[dict]) -> str:
    return "\n".join([f["content"] for f in fragments])

def convert_history_to_gemini(history: list) -> list:
    """Converts {role, content} history from backend to Gemini {role, parts:[{text}]} format."""
    gemini_history = []
    for entry in history:
        role = entry.get("role", "user")
        content = entry.get("content", "")
        gemini_role = "model" if role == "assistant" else "user"
        gemini_history.append({"role": gemini_role, "parts": [{"text": content}]})
    return gemini_history

def extract_quote_context(message: str, history: list) -> tuple[str, str, str]:
    """Extracts project_type, dimensions, finish_level from conversation context."""
    conversation = "\n".join(
        f"{e.get('role','user')}: {e.get('content','')}" for e in history
    )
    conversation += f"\nuser: {message}"

    project_type = "No especificado"
    dimensions = "No especificado"
    finish_level = "Estandar"

    lower = conversation.lower()
    for keyword in ["baño", "cocina", "habitación", "habitacion", "piso", "sala", "dormitorio", "oficina"]:
        if keyword in lower:
            project_type = keyword.capitalize()
            break
    for keyword in ["económico", "economico", "estándar", "estandar", "premium", "lujo"]:
        if keyword in lower:
            finish_level = keyword.capitalize()
            break
    import re
    dim_match = re.search(r"(\d+[\.,]?\d*)\s*[xX×]\s*(\d+[\.,]?\d*)", conversation)
    if dim_match:
        dimensions = f"{dim_match.group(1)}x{dim_match.group(2)} m²"
    elif re.search(r"(\d+[\.,]?\d*)\s*m[²2]", conversation):
        m = re.search(r"(\d+[\.,]?\d*)\s*m[²2]", conversation)
        dimensions = f"{m.group(1)} m²"

    return project_type, dimensions, finish_level

@app.post("/agent/chat")
async def chat(request: ChatRequest):
    try:
        intent = detect_intent(request.message)

        # Use history from request payload when provided; fall back to DB history
        raw_history = request.history if request.history else get_history(request.session_id)
        gemini_history = convert_history_to_gemini(raw_history)

        context = ""
        if intent in ["QUERY_PRICE", "QUERY_AVAILABILITY", "PROJECT_QUOTE", "PRODUCT_RECOMMENDATION"]:
            fragments = rag_search(request.message)
            if fragments:
                context = format_context(fragments)

        model = genai.GenerativeModel(model_name=LLM_MODEL)
        full_prompt = f"{SYSTEM_PROMPT}\n\nContexto de inventario:\n{context}\n\nMensaje del usuario:\n{request.message}"

        if gemini_history:
            chat_ses = model.start_chat(history=gemini_history)
            response = chat_ses.send_message(full_prompt)
        else:
            response = model.generate_content(full_prompt)

        reply = response.text
        proforma = None

        if intent == "PROJECT_QUOTE":
            project_type, dimensions, finish_level = extract_quote_context(
                request.message, raw_history
            )
            quote_result = generate_quote(context, project_type, dimensions, finish_level)
            if quote_result and "proforma" in quote_result:
                proforma = quote_result["proforma"]
            else:
                proforma = quote_result

        save_message(request.session_id, "user", request.message)
        save_message(request.session_id, "assistant", reply)

        return {"reply": reply, "proforma": proforma}
    except Exception as e:
        return {"reply": f"Error interno del agente: {str(e)}", "proforma": None}
