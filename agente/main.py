from fastapi import FastAPI
from pydantic import BaseModel
import json
from skills.intent_detection import detect_intent
from skills.rag_search import rag_search
from skills.quote_generator import generate_quote
from skills.conversation_memory import get_history, save_message
import google.generativeai as genai
from config.settings import LLM_MODEL, GEMINI_API_KEY

app = FastAPI()
genai.configure(api_key=GEMINI_API_KEY)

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

def format_context(fragments: list[dict]) -> str:
    return "\\n".join([f["content"] for f in fragments])

def extract_proforma(response_text: str) -> dict:
    pass

@app.post("/agent/chat")
async def chat(request: ChatRequest):
    intent = detect_intent(request.message)
    history = get_history(request.session_id)
    
    context = ""
    if intent in ["QUERY_PRICE", "QUERY_AVAILABILITY", "PROJECT_QUOTE", "PRODUCT_RECOMMENDATION"]:
        fragments = rag_search(request.message)
        if fragments:
            context = format_context(fragments)

    model = genai.GenerativeModel(
        model_name=LLM_MODEL,
        system_instruction=SYSTEM_PROMPT
    )
    prompt = f"Contexto de inventario:\n{context}\n\nMensaje del usuario:\n{request.message}"
    
    if history:
        chat_ses = model.start_chat(history=history)
        response = chat_ses.send_message(prompt)
    else:
        response = model.generate_content(prompt)
        
    reply = response.text
    proforma = None
    
    if intent == "PROJECT_QUOTE":
        quote_result = generate_quote(context, "Desconocido", "No especificado", "Estandar")
        if quote_result and "proforma" in quote_result:
            proforma = quote_result["proforma"]
        else:
            proforma = quote_result
    
    save_message(request.session_id, "user", request.message)
    save_message(request.session_id, "assistant", reply)

    return {"reply": reply, "proforma": proforma}
