import google.generativeai as genai
from config.settings import LLM_MODEL, GEMINI_API_KEY, GEMINI_API_HOST

genai.configure(
    api_key=GEMINI_API_KEY,
    client_options={"api_endpoint": GEMINI_API_HOST}
)

def detect_intent(user_message: str) -> str:
    prompt = f"""
    Analiza el siguiente mensaje del cliente de una ferretería y clasifica su intención
    en UNA de las siguientes categorías:
    [QUERY_PRICE, QUERY_AVAILABILITY, PROJECT_QUOTE, PRODUCT_RECOMMENDATION,
     GENERAL_GREETING, REQUEST_HUMAN, CLARIFICATION_NEEDED]

    Mensaje: "{user_message}"

    Responde SOLO con el código de la categoría, sin explicación.
    """
    model = genai.GenerativeModel(LLM_MODEL)
    response = model.generate_content(prompt)
    return response.text.strip()
