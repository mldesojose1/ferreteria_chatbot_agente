"""
PASO 1 - Validar que el agente responde directamente en http://localhost:8001
Ejecutar desde la carpeta ferreteria_chatbot:
    python validate_step1_agente.py
"""
import sys
import json
import socket

try:
    import httpx
except ImportError:
    print("[ERROR] httpx no instalado. Ejecuta: pip install httpx")
    sys.exit(1)

AGENT_URL = "http://localhost:8001"


def check_port(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=2):
            return True
    except (OSError, ConnectionRefusedError):
        return False


def test_health():
    print("\n=== TEST 1: Puerto del agente ===")
    alive = check_port("localhost", 8001)
    if alive:
        print("  [OK] Puerto 8001 responde")
    else:
        print("  [FAIL] Puerto 8001 NO responde")
        print("  >> Inicia el agente con:")
        print("     cd agente && uvicorn main:app --port 8001 --reload")
        return False
    return True


def test_docs():
    print("\n=== TEST 2: Documentación FastAPI (/docs) ===")
    try:
        r = httpx.get(f"{AGENT_URL}/docs", timeout=5)
        if r.status_code == 200:
            print(f"  [OK] /docs disponible (HTTP {r.status_code})")
        else:
            print(f"  [WARN] /docs retornó HTTP {r.status_code}")
    except Exception as e:
        print(f"  [FAIL] /docs falló: {e}")


def test_simple_greeting():
    print("\n=== TEST 3: Mensaje simple de saludo ===")
    payload = {
        "session_id": "validate-step1-001",
        "message": "Hola",
        "history": []
    }
    try:
        r = httpx.post(f"{AGENT_URL}/agent/chat", json=payload, timeout=30)
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            reply = data.get("reply", "")
            proforma = data.get("proforma")
            print(f"  [OK] reply: {reply[:120]}{'...' if len(reply) > 120 else ''}")
            print(f"  proforma: {proforma}")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_price_query():
    print("\n=== TEST 4: Consulta de precio ===")
    payload = {
        "session_id": "validate-step1-002",
        "message": "¿Cuánto cuesta el cemento?",
        "history": []
    }
    try:
        r = httpx.post(f"{AGENT_URL}/agent/chat", json=payload, timeout=30)
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            reply = data.get("reply", "")
            print(f"  [OK] reply: {reply[:200]}{'...' if len(reply) > 200 else ''}")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_quote():
    print("\n=== TEST 5: Solicitud de proforma (PROJECT_QUOTE) ===")
    payload = {
        "session_id": "validate-step1-003",
        "message": "Necesito una proforma para un baño de 4x3 metros con acabado estándar",
        "history": []
    }
    try:
        r = httpx.post(f"{AGENT_URL}/agent/chat", json=payload, timeout=45)
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            reply = data.get("reply", "")
            proforma = data.get("proforma")
            print(f"  [OK] reply: {reply[:150]}{'...' if len(reply) > 150 else ''}")
            if proforma:
                print(f"  [OK] proforma generada con {len(proforma.get('items', []))} items")
                print(f"       total: {proforma.get('total')} {proforma.get('moneda', '')}")
            else:
                print("  [WARN] proforma es None (puede ser intención no detectada como PROJECT_QUOTE)")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_with_history():
    print("\n=== TEST 6: Mensaje con historial ===")
    payload = {
        "session_id": "validate-step1-004",
        "message": "¿Y las cerámicas?",
        "history": [
            {"role": "user", "content": "Necesito materiales para baño"},
            {"role": "assistant", "content": "Con gusto te ayudo. ¿Qué dimensiones tiene el baño?"}
        ]
    }
    try:
        r = httpx.post(f"{AGENT_URL}/agent/chat", json=payload, timeout=30)
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            reply = data.get("reply", "")
            print(f"  [OK] reply con historial: {reply[:150]}{'...' if len(reply) > 150 else ''}")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("VALIDACION PASO 1: Agente Python (FastAPI) en :8001")
    print("=" * 60)

    if not test_health():
        sys.exit(1)

    test_docs()
    test_simple_greeting()
    test_price_query()
    test_quote()
    test_with_history()

    print("\n=== FIN PASO 1 ===")
    print("Si todos los tests pasaron, continua con: python validate_step2_backend.py")
