import google.generativeai as genai
import json
from config.settings import LLM_MODEL, GEMINI_API_KEY, GEMINI_API_HOST

genai.configure(
    api_key=GEMINI_API_KEY,
    client_options={"api_endpoint": GEMINI_API_HOST}
)

def generate_quote(context: str, project_type: str, dimensions: str, finish_level: str) -> dict:
    prompt = f"""
    Eres un experto en construcción y ventas de ferretería. Basándote en la siguiente información:

    TIPO DE PROYECTO: {project_type}
    DIMENSIONES: {dimensions}
    NIVEL DE ACABADO: {finish_level}

    INVENTARIO DISPONIBLE (información recuperada del catálogo):
    {context}

    Genera una proforma detallada en formato JSON con esta estructura exacta:
    {{
      "proforma": {{
        "tipo_proyecto": "...",
        "descripcion": "...",
        "items": [
          {{
            "codigo": "...",
            "nombre": "...",
            "cantidad": 1,
            "unidad": "...",
            "precio_unitario": 0.0,
            "subtotal": 0.0
          }}
        ],
        "subtotal": 0.0,
        "igv": 0.0,
        "total": 0.0,
        "moneda": "PEN",
        "nota": "...",
        "mensaje_comercial": "Para recibir un descuento especial, contáctenos al WhatsApp o visite nuestra ferretería."
      }}
    }}

    IMPORTANTE:
    - Usa SOLO productos del inventario disponible
    - Si un material no está en el inventario, inclúyelo con precio_unitario: null
    - Redondea cantidades hacia arriba (es mejor tener de más)
    - El IGV es 18%
    """
    model = genai.GenerativeModel(LLM_MODEL)
    response = model.generate_content(prompt)
    content = response.text.strip()
    # Strip markdown code fences: ```json ... ``` or ``` ... ```
    if content.startswith("```"):
        content = content.split("\n", 1)[-1]
        if content.endswith("```"):
            content = content[:-3].rstrip()
    try:
        return json.loads(content)
    except Exception:
        return None
