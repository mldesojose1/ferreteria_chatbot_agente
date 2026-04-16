# 🏗️ Documento de Diseño: Chatbot Ferretería — Generador de Proformas con IA

## 1. Construcción del Proyecto
El proyecto consiste en un chatbot inteligente diseñado para ferreterías, capaz de interactuar con clientes utilizando lenguaje natural. Ayuda a los clientes a obtener recomendaciones de materiales de construcción según el proyecto (ej. baño, piso, techos) y a partir de ese diálogo, genera automáticamente una proforma estimada utilizando precios e información del inventario real.

La arquitectura sigue una estrategia moderna con tres sub-proyectos (frontend, backend, y agente IA) donde el flujo se encuentra orquestado de manera API-First para asegurar mantenibilidad y escalabilidad.

---

## 2. División de Tareas entre Componentes/Agentes

El modelo sigue el principio de *Separation of Concerns* mediante los siguientes sub-proyectos:

### 📱 Frontend (Proyecto: `frontend`)
- **Responsabilidad:** UI del chatbot e interacción directa con el cliente.
- **Tareas del Frontend:** 
  - Renderizar de forma fluida la interfaz del chat.
  - Administrar el estado y memoria a corto plazo de la interfaz (loading states, tipado del bot).
  - Renderizar interfaces enriquecidas (ej. tarjetas resumen `QuoteCard`, chips de productos sugeridos).
  - Gestionar las descargas al solicitar proformas en formato PDF al backend.

### ⚙️ Backend (Proyecto: `backend`)
- **Responsabilidad:** Orquestador (API REST), persistencia principal y generación de archivos.
- **Tareas del Backend:**
  - Gestión transaccional y persistencia de las sesiones de chat y los productos del inventario usando PostgreSQL.
  - Recepción de las consultas del Frontend y posterior comunicación/orquestación con el servicio del Agente IA.
  - Generado físico de archivos PDF para exportar las proformas estructuradas.
  - Aseguramiento de la plataforma y endpoints (Spring Security / CORS).

### 🤖 Agente IA (Proyecto: `agente`)
- **Responsabilidad:** NLP, Ingesta RAG y lógica de razonamiento.
- **Tareas del Agente:**
  - Evaluación y detección de intención del input del usuario (`skill_intent_detection`).
  - Implementación de RAG (Retrieval Augmented Generation) buscando en los metadatos y embeddings de inventario mediante `pgvector`.
  - Envío de los fragmentos correctos al LLM (Gemini) para generar consejos y extraer proformas obligatoriamente en esquemas JSON.
  - Mantener el control logico de cuándo el bot deriva las reglas de saludo, RAG, o el handoff al humano.

---

## 3. Herramientas a Utilizar

El stack tecnológico ha sido cuidadosamente elegido para soportar esta carga de manera independiente:

**Frontend**
- **Core:** React 18, Vite 5, TypeScript.
- **Estilos:** Vanilla CSS con variables nativas en `:root` (Design system estricto y dark mode).
- **Estado:** React Context + `useReducer`.
- **Runtime:** Node.js 20+.

**Backend**
- **Core:** Java 21, Spring Boot 3.x, Gradle.
- **Base de Datos y Diseño Base:** PostgreSQL 17+, Hibernate/Spring Data JPA, migraciones Flyway.
- **Recursos Auxiliares:** iTextPDF / Apache PDFBox (PDFs), OpenAPI 3 / Swagger (documentación).

**Agente IA**
- **Core:** Python, FastAPI, Uvicorn (para exponer el servicio de IA al backend).
- **Modelos IA:** Google Gemini 1.5 Pro / Flash.
- **Embeddings:** API standard `text-embedding-004`.
- **Vector BD:** PostgreSQL empleando la extensión analítica `pgvector`.

---

## 4. Decisión Técnica Estratégica: Human-In-The-Loop (HITL)

Dentro de la planificación del flujo de trabajo, se requiere manejar solicitudes directas de contacto humano o la formalización final de ventas complejas.

**Decisión adoptada: Derivación Asincrónica Guiada (Handoff)**

En el diseño actual, **no se ha desarrollado un panel de administración en vivo** para que un humano intercepte el chat de origen. Semejante solución introduciría complejidades asociadas a sincronización de sockets bi-direccionales y asignación de agentes en tiempo real sobre la web.

En su lugar, el sistema toma la decisión estratégica de finalizar el contexto a través del skill estructurado `skill_human_handoff`:
1. El **LLM detecta** la intención `REQUEST_HUMAN` explícitamente solicitada por el usuario o al considerar el término exitoso de una cotización compleja.
2. El bot **responde pausando el flujo automatizado de venta**, para entregar un mensaje comercial final altamente estructurado que incluye links o números de contacto de ventas (ej. WhatsApp).
3. **Justificación:** El Human-in-the-Loop ocurre en los canales habituales de la ferretería (WhatsApp u oficinas físicas) donde el vendedor humano retoma la venta llevando en la mano la Proforma PDF exacta que el chatbot generó previamente, cerrando la venta sin acoplar tecnológicamente un centro de atención a nivel de la UI del chatbot web y simplificando sustancialmente el proyecto.
