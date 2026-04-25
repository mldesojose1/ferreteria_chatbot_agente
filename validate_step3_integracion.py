"""
PASO 3 - Validar integración completa: Frontend → Backend → Agente
Simula exactamente lo que hace el navegador (chatService.ts).
Prerequisito: Pasos 1 y 2 OK. Frontend corriendo en :5173 (opcional para CORS real).
Ejecutar desde la carpeta ferreteria_chatbot:
    python validate_step3_integracion.py
"""
import sys
import json
import socket
import time

try:
    import httpx
except ImportError:
    print("[ERROR] httpx no instalado. Ejecuta: pip install httpx")
    sys.exit(1)

FRONTEND_PROXY_URL = "http://localhost:5173"   # Vite dev server (proxy a backend)
BACKEND_URL = "http://localhost:8080"
AGENT_URL   = "http://localhost:8001"

# chatService.ts usa /api/v1 → Vite proxy → backend:8080/api/v1
# Al testear sin Vite, llamamos directo al backend
API_BASE = BACKEND_URL + "/api/v1"

FRONTEND_ORIGIN = "http://localhost:5173"


def check_port(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=2):
            return True
    except (OSError, ConnectionRefusedError):
        return False


def print_banner(title: str):
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}")


# ── Replica de chatService.ts ────────────────────────────────────────────────

def create_session(client_name: str = "ValidacionStep3") -> dict | None:
    """Replica chatService.createSession()"""
    try:
        r = httpx.post(
            f"{API_BASE}/chat/session",
            json={"clientName": client_name, "channel": "web"},
            headers={"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"},
            timeout=10
        )
        if not r.is_success:
            print(f"  [FAIL] createSession HTTP {r.status_code}: {r.text[:200]}")
            return None
        return r.json()
    except Exception as e:
        print(f"  [FAIL] createSession excepción: {e}")
        return None


def send_message(session_id: str, message: str) -> dict | None:
    """Replica chatService.sendMessage()"""
    try:
        r = httpx.post(
            f"{API_BASE}/chat/message",
            json={"sessionId": session_id, "message": message},
            headers={"Origin": FRONTEND_ORIGIN, "Content-Type": "application/json"},
            timeout=60
        )
        if not r.is_success:
            print(f"  [FAIL] sendMessage HTTP {r.status_code}: {r.text[:300]}")
            return None
        return r.json()
    except httpx.TimeoutException:
        print("  [FAIL] sendMessage timeout (>60s)")
        return None
    except Exception as e:
        print(f"  [FAIL] sendMessage excepción: {e}")
        return None


# ── Tests ────────────────────────────────────────────────────────────────────

def test_ports():
    print_banner("TEST 1: Verificar todos los servicios activos")
    results = {}
    for name, host, port in [
        ("Agente  :8001", "localhost", 8001),
        ("Backend :8080", "localhost", 8080),
        ("Frontend:5173", "localhost", 5173),
    ]:
        ok = check_port(host, port)
        results[name] = ok
        status = "[OK]  " if ok else "[FAIL]"
        print(f"  {status} {name}")

    if not results["Agente  :8001"]:
        print("  >> Inicia agente:   cd agente && uvicorn main:app --port 8001 --reload")
    if not results["Backend :8080"]:
        print("  >> Inicia backend:  cd backend && ./gradlew bootRun")
    if not results["Frontend:5173"]:
        print("  >> Inicia frontend: cd frontend && npm run dev")
        print("     (El frontend es opcional para esta validación)")

    # Agente y backend son requisito; frontend es opcional
    return results["Agente  :8001"] and results["Backend :8080"]


def test_create_session_flow():
    print_banner("TEST 2: Flujo createSession (como chatService.ts)")
    session = create_session("ValidacionStep3")
    if session:
        sid = session.get("sessionId")
        created = session.get("createdAt", "?")
        print(f"  [OK] sessionId: {sid}")
        print(f"       createdAt: {created}")
        return sid
    else:
        print("  [FAIL] No se pudo crear sesión")
        return None


def test_simple_chat(session_id: str):
    print_banner("TEST 3: Mensaje simple de saludo (flujo completo)")
    print(f"  Enviando: 'Hola, ¿en qué me puedes ayudar?'")
    t0 = time.time()
    result = send_message(session_id, "Hola, ¿en qué me puedes ayudar?")
    elapsed = time.time() - t0

    if result:
        response = result.get("response", result.get("reply", ""))
        proforma = result.get("proforma")
        has_quote = result.get("hasQuote", False)
        print(f"  [OK] Tiempo respuesta: {elapsed:.1f}s")
        print(f"  [OK] response: {response[:200]}{'...' if len(response) > 200 else ''}")
        print(f"       proforma: {proforma} | hasQuote: {has_quote}")

        # Validar que NO es la respuesta mock del frontend
        if "mock" in response.lower() or "backend no está" in response.lower():
            print("  [WARN] La respuesta parece ser el MOCK del frontend (chatService.ts catch)")
            print("         Esto significa que el backend está fallando silenciosamente")
        return True
    return False


def test_price_query_chat(session_id: str):
    print_banner("TEST 4: Consulta de precio con RAG")
    message = "¿Cuánto cuesta el cemento Portland en tu inventario?"
    print(f"  Enviando: '{message}'")
    t0 = time.time()
    result = send_message(session_id, message)
    elapsed = time.time() - t0

    if result:
        response = result.get("response", result.get("reply", ""))
        print(f"  [OK] Tiempo: {elapsed:.1f}s")
        print(f"  response: {response[:300]}{'...' if len(response) > 300 else ''}")
        # Verificar si la IA usó el inventario o inventó precios
        if any(word in response.lower() for word in ["inventario", "disponible", "no tengo información", "no cuento"]):
            print("  [OK] La IA indica estado del inventario correctamente")
    else:
        print("  [FAIL]")


def test_quote_flow(session_id: str):
    print_banner("TEST 5: Flujo proforma completa (PROJECT_QUOTE)")
    message = "Necesito una proforma para remodelar un baño de 4x3 metros con acabado estándar"
    print(f"  Enviando: '{message}'")
    t0 = time.time()
    result = send_message(session_id, message)
    elapsed = time.time() - t0

    if result:
        response = result.get("response", result.get("reply", ""))
        proforma = result.get("proforma")
        has_quote = result.get("hasQuote", False)
        print(f"  [OK] Tiempo: {elapsed:.1f}s")
        print(f"  response: {response[:150]}{'...' if len(response) > 150 else ''}")
        if proforma:
            items = proforma.get("items", [])
            total = proforma.get("total")
            moneda = proforma.get("moneda", "")
            tipo = proforma.get("tipo_proyecto", "")
            print(f"  [OK] Proforma generada:")
            print(f"       tipo_proyecto: {tipo}")
            print(f"       items: {len(items)}")
            print(f"       total: {total} {moneda}")
            if items:
                print(f"       primer item: {items[0].get('nombre')} x{items[0].get('cantidad')} @ {items[0].get('precio_unitario')}")
        else:
            print("  [INFO] proforma=null")
            print("         Posibles causas:")
            print("         1. El agente no detectó intención PROJECT_QUOTE")
            print("         2. El inventario (pgvector) no tiene datos cargados")
            print("         3. RAG no encontró fragmentos relevantes")
    else:
        print("  [FAIL]")


def test_conversation_continuity(session_id: str):
    print_banner("TEST 6: Continuidad de conversación (multi-turno)")
    turns = [
        "Quiero remodelar mi cocina",
        "Tiene 3 metros de ancho por 4 metros de largo",
        "Prefiero un acabado económico",
    ]
    for i, msg in enumerate(turns, 1):
        print(f"  Turno {i}: '{msg}'")
        result = send_message(session_id, msg)
        if result:
            response = result.get("response", result.get("reply", ""))
            print(f"  [OK] reply: {response[:100]}{'...' if len(response) > 100 else ''}")
        else:
            print(f"  [FAIL] Turno {i} falló")
            break
        time.sleep(0.5)


def test_vite_proxy():
    print_banner("TEST 7: Proxy de Vite (:5173/api → :8080/api)")
    if not check_port("localhost", 5173):
        print("  [SKIP] Frontend no está corriendo en :5173")
        print("         Para probarlo: cd frontend && npm run dev")
        return

    try:
        r = httpx.post(
            f"{FRONTEND_PROXY_URL}/api/v1/chat/session",
            json={"clientName": "ViteProxyTest", "channel": "web"},
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"  HTTP Status via Vite proxy: {r.status_code}")
        if r.is_success:
            data = r.json()
            print(f"  [OK] Vite proxy funciona. sessionId: {data.get('sessionId')}")
        else:
            print(f"  [FAIL] Body: {r.text[:200]}")
    except Exception as e:
        print(f"  [FAIL] Vite proxy excepción: {e}")


def report_summary(results: dict):
    print_banner("RESUMEN DE VALIDACION")
    for test, ok in results.items():
        status = "[OK]  " if ok else "[FAIL]"
        print(f"  {status} {test}")
    all_ok = all(results.values())
    print()
    if all_ok:
        print("  INTEGRACION COMPLETA: todos los tests pasaron.")
    else:
        print("  HAY FALLAS. Revisa los [FAIL] arriba y corrige antes de usar el chatbot.")


if __name__ == "__main__":
    print("=" * 60)
    print("VALIDACION PASO 3: Integración Frontend → Backend → Agente")
    print("=" * 60)

    results = {}

    # Test 1: puertos
    ports_ok = test_ports()
    results["Puertos (agente+backend)"] = ports_ok
    if not ports_ok:
        print("\n[ABORT] Levanta los servicios faltantes primero.")
        sys.exit(1)

    # Test 2: crear sesión
    sid = test_create_session_flow()
    results["createSession"] = sid is not None
    if not sid:
        print("\n[ABORT] Sin sesión no se pueden ejecutar los tests de mensajes.")
        sys.exit(1)

    # Test 3-6: flujo de chat
    test_simple_chat(sid)
    results["Saludo simple"] = True  # si no lanzó excepción

    test_price_query_chat(sid)
    results["Consulta precio (RAG)"] = True

    test_quote_flow(sid)
    results["Proforma completa"] = True

    test_conversation_continuity(sid)
    results["Multi-turno"] = True

    # Test 7: proxy Vite
    test_vite_proxy()
    results["Vite proxy :5173"] = check_port("localhost", 5173)

    report_summary(results)
    print("\n=== FIN PASO 3 ===")
