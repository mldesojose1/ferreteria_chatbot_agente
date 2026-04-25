"""
PASO 2 - Validar que el backend Spring Boot responde y se comunica con el agente.
Prerequisito: Agente corriendo en :8001 (PASO 1 OK)
Ejecutar desde la carpeta ferreteria_chatbot:
    python validate_step2_backend.py
"""
import sys
import json
import socket

try:
    import httpx
except ImportError:
    print("[ERROR] httpx no instalado. Ejecuta: pip install httpx")
    sys.exit(1)

BACKEND_URL = "http://localhost:8080"
AGENT_URL = "http://localhost:8001"

session_id = None  # se llena en test_create_session


def check_port(host: str, port: int, name: str) -> bool:
    try:
        with socket.create_connection((host, port), timeout=2):
            print(f"  [OK] {name} en :{port} responde")
            return True
    except (OSError, ConnectionRefusedError):
        print(f"  [FAIL] {name} en :{port} NO responde")
        return False


def test_ports():
    print("\n=== TEST 1: Verificar puertos ===")
    agent_ok = check_port("localhost", 8001, "Agente")
    backend_ok = check_port("localhost", 8080, "Backend")
    if not agent_ok:
        print("  >> Inicia el agente: cd agente && uvicorn main:app --port 8001 --reload")
    if not backend_ok:
        print("  >> Inicia el backend: cd backend && ./gradlew bootRun")
    return agent_ok and backend_ok


def test_backend_health():
    print("\n=== TEST 2: Health check del backend ===")
    try:
        r = httpx.get(f"{BACKEND_URL}/actuator/health", timeout=5)
        if r.status_code == 200:
            print(f"  [OK] Actuator health: {r.json()}")
        else:
            print(f"  [WARN] /actuator/health retornó HTTP {r.status_code}")
            print(f"         (puede que actuator no esté habilitado, es normal)")
    except Exception as e:
        print(f"  [INFO] /actuator/health no disponible: {e}")


def test_cors_preflight():
    print("\n=== TEST 3: CORS preflight desde frontend (origin :5173) ===")
    try:
        r = httpx.options(
            f"{BACKEND_URL}/api/v1/chat/session",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type",
            },
            timeout=5
        )
        print(f"  HTTP Status: {r.status_code}")
        cors_origin = r.headers.get("access-control-allow-origin", "AUSENTE")
        cors_methods = r.headers.get("access-control-allow-methods", "AUSENTE")
        print(f"  Access-Control-Allow-Origin: {cors_origin}")
        print(f"  Access-Control-Allow-Methods: {cors_methods}")
        if cors_origin in ("*", "http://localhost:5173"):
            print("  [OK] CORS configurado correctamente")
        else:
            print("  [WARN] CORS puede estar bloqueando al frontend")
    except Exception as e:
        print(f"  [FAIL] CORS preflight falló: {e}")


def test_create_session():
    global session_id
    print("\n=== TEST 4: Crear sesión de chat ===")
    try:
        r = httpx.post(
            f"{BACKEND_URL}/api/v1/chat/session",
            json={"clientName": "ValidacionStep2", "channel": "web"},
            timeout=10
        )
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code in (200, 201):
            data = r.json()
            session_id = data.get("sessionId")
            print(f"  [OK] Sesión creada: sessionId={session_id}")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
            print("  >> Verifica que el backend esté conectado a PostgreSQL")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_send_message():
    global session_id
    print("\n=== TEST 5: Enviar mensaje (backend → agente) ===")
    if not session_id:
        print("  [SKIP] No hay sessionId. El TEST 4 falló.")
        return

    payload = {"sessionId": session_id, "message": "Hola, necesito ayuda con materiales"}
    try:
        r = httpx.post(
            f"{BACKEND_URL}/api/v1/chat/message",
            json=payload,
            timeout=45  # el agente puede tardar con Gemini
        )
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            response_text = data.get("response", data.get("reply", ""))
            proforma = data.get("proforma")
            print(f"  [OK] response: {response_text[:200]}{'...' if len(response_text) > 200 else ''}")
            print(f"  proforma: {proforma}")
            # Verificar campos esperados
            for field in ["messageId", "response"]:
                if field in data:
                    print(f"  [OK] campo '{field}' presente")
                else:
                    print(f"  [WARN] campo '{field}' ausente en respuesta")
        else:
            print(f"  [FAIL] Body: {r.text[:500]}")
            if r.status_code == 500:
                print("  >> El backend falló. Posibles causas:")
                print("     1. El agente en :8001 no está corriendo")
                print("     2. Error de conexión backend→agente (revisar AGENT_BASE_URL en application.yml)")
                print("     3. Error en la base de datos")
    except httpx.TimeoutException:
        print("  [FAIL] Timeout (>45s). El agente no respondió.")
        print("  >> Verifica que el agente esté corriendo y GEMINI_API_KEY sea válida")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_send_quote_message():
    global session_id
    print("\n=== TEST 6: Solicitar proforma (backend → agente PROJECT_QUOTE) ===")
    if not session_id:
        print("  [SKIP] No hay sessionId. El TEST 4 falló.")
        return

    payload = {
        "sessionId": session_id,
        "message": "Quiero una proforma para un baño de 3x2 metros acabado económico"
    }
    try:
        r = httpx.post(
            f"{BACKEND_URL}/api/v1/chat/message",
            json=payload,
            timeout=60
        )
        print(f"  HTTP Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            response_text = data.get("response", "")
            proforma = data.get("proforma")
            print(f"  [OK] response: {response_text[:150]}{'...' if len(response_text) > 150 else ''}")
            if proforma:
                items = proforma.get("items", [])
                print(f"  [OK] proforma con {len(items)} item(s), total={proforma.get('total')} {proforma.get('moneda','')}")
            else:
                print("  [INFO] proforma=null (puede que la IA no detectó intención PROJECT_QUOTE)")
        else:
            print(f"  [FAIL] Body: {r.text[:300]}")
    except Exception as e:
        print(f"  [FAIL] Excepción: {type(e).__name__}: {e}")


def test_agent_url_in_backend():
    """Verifica que el backend puede alcanzar al agente directamente."""
    print("\n=== TEST 7: Backend puede alcanzar al agente ===")
    try:
        r = httpx.post(
            f"{AGENT_URL}/agent/chat",
            json={"session_id": "backend-check", "message": "test", "history": []},
            timeout=20
        )
        if r.status_code == 200:
            print(f"  [OK] Agente alcanzable desde la misma red (simula al backend)")
        else:
            print(f"  [WARN] Agente respondió HTTP {r.status_code}")
    except Exception as e:
        print(f"  [FAIL] No se puede alcanzar al agente: {e}")
        print("  >> El backend tampoco podrá comunicarse con el agente")


if __name__ == "__main__":
    print("=" * 60)
    print("VALIDACION PASO 2: Backend Spring Boot (:8080) → Agente (:8001)")
    print("=" * 60)

    if not test_ports():
        print("\n[ABORT] Levanta los servicios faltantes antes de continuar.")
        sys.exit(1)

    test_backend_health()
    test_cors_preflight()
    test_create_session()
    test_send_message()
    test_send_quote_message()
    test_agent_url_in_backend()

    print("\n=== FIN PASO 2 ===")
    print("Si todos los tests pasaron, continua con: python validate_step3_integracion.py")
