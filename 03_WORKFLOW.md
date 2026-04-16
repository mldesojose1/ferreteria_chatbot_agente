# 🗺️ Workflow Maestro — Chatbot Ferretería con Antigravity
> Plan de trabajo detallado por fases, tareas y pasos para construir el proyecto completo

---

## Visión del Flujo Completo

```
FASE 0 → FASE 1 → FASE 2 → FASE 3 → FASE 4 → FASE 5
Setup    Frontend  Backend   Agente    Integr.  Deploy
```

---

## 📋 FASE 0 — Setup Inicial del Proyecto (Día 1)

### Objetivo
Preparar el entorno de desarrollo, repositorios y base de datos.

---

### TAREA 0.1 — Inicializar repositorio y estructura de carpetas

**Pasos:**
1. Crear repositorio en GitHub: `ferreteria-chatbot`
2. Clonar el repositorio localmente
3. Crear la estructura de carpetas raíz:
   ```
   ferreteria-chatbot/
   ├── frontend/
   ├── backend/
   ├── agente/
   ├── .github/workflows/
   └── docker-compose.yml
   ```
4. Crear `.gitignore` global (Node, Java, Python, IDE files)
5. Crear `.env.example` con todas las variables requeridas
6. Hacer commit inicial: `chore: initialize project structure`

**Artefactos:**
- `ferreteria-chatbot/.gitignore`
- `ferreteria-chatbot/.env.example`
- `ferreteria-chatbot/docker-compose.yml`

---

### TAREA 0.2 — Configurar Docker Compose (PostgreSQL + pgvector)

**Pasos:**
1. Crear `docker-compose.yml` con los servicios:
   ```yaml
   version: '3.8'
   services:
     postgres:
       image: pgvector/pgvector:pg17
       environment:
         POSTGRES_DB: ferreteria_chatbot
         POSTGRES_USER: postgres
         POSTGRES_PASSWORD: ${DATABASE_PASSWORD}
       ports:
         - "5432:5432"
       volumes:
         - pgdata:/var/lib/postgresql/data
         - ./backend/src/main/resources/db/init:/docker-entrypoint-initdb.d

   volumes:
     pgdata:
   ```
2. Crear script de inicialización de BD:
   ```sql
   -- db/init/00_extensions.sql
   CREATE EXTENSION IF NOT EXISTS vector;
   CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
   ```
3. Ejecutar: `docker-compose up -d`
4. Verificar conexión con DBeaver o psql

**Verificación:** `docker ps` muestra el contenedor postgres corriendo.

---

### TAREA 0.3 — Configurar API Key de Gemini

**Pasos:**
1. Acceder a [Google AI Studio](https://aistudio.google.com)
2. Crear API Key con acceso a:
   - `gemini-1.5-pro` o `gemini-1.5-flash`
   - `text-embedding-004`
3. Guardar en `.env` local (nunca en Git):
   ```
   GEMINI_API_KEY=AIza...
   ```
4. Verificar acceso con prueba rápida en Python:
   ```python
   import google.generativeai as genai
   genai.configure(api_key="TU_KEY")
   model = genai.GenerativeModel("gemini-1.5-flash")
   response = model.generate_content("Hola, ¿funcionas?")
   print(response.text)
   ```

---

## 🎨 FASE 1 — Construcción del Frontend (Días 2-4)

### Objetivo
Construir la interfaz de usuario del chatbot con React + Vite + TypeScript.

---

### TAREA 1.1 — Inicializar proyecto React

**Comandos:**
```bash
cd frontend/
npx create-vite@latest . --template react-ts
npm install
```

**Dependencias adicionales:**
```bash
npm install react-router-dom
npm install --save-dev @types/node
```

**Pasos:**
1. Ejecutar los comandos anteriores
2. Limpiar archivos boilerplate (App.css, logo.svg, etc.)
3. Configurar `vite.config.ts` con alias de rutas:
   ```typescript
   import { defineConfig } from 'vite'
   import react from '@vitejs/plugin-react'
   import path from 'path'

   export default defineConfig({
     plugins: [react()],
     resolve: {
       alias: { '@': path.resolve(__dirname, 'src') }
     },
     server: {
       proxy: {
         '/api': 'http://localhost:8080'
       }
     }
   })
   ```
4. Crear `src/types/index.ts` con interfaces base

---

### TAREA 1.2 — Implementar Design System CSS

**Archivo:** `src/index.css`

**Pasos:**
1. Definir variables CSS (ver reglas en `01_RULES_AND_CONVENTIONS.md` sección 2.3)
2. Importar fuente Inter desde Google Fonts en `index.html`
3. Crear clases utilitarias base:
   - `.container`, `.btn`, `.btn-primary`, `.btn-secondary`
   - `.card`, `.glass-card`
   - `.badge`, `.tag`
   - `.spinner`, `.skeleton`
4. Crear animaciones CSS:
   - `@keyframes fadeIn`, `slideUp`, `pulse`
   - Animación de typing del chatbot

---

### TAREA 1.3 — Crear Contexto Global del Chat

**Archivo:** `src/context/ChatContext.tsx`

**Estado a manejar:**
```typescript
interface ChatState {
  sessionId: string | null;
  messages: ChatMessage[];
  isLoading: boolean;
  currentQuote: Quote | null;
  error: string | null;
}
```

**Actions del reducer:**
- `SET_SESSION` — Establecer sessionId
- `ADD_MESSAGE` — Agregar mensaje al historial
- `SET_LOADING` — Toggle de loading
- `SET_QUOTE` — Establecer proforma actual
- `SET_ERROR` — Manejar error
- `CLEAR_CHAT` — Reiniciar conversación

---

### TAREA 1.4 — Construir Componentes Principales

**Orden de construcción:**

1. **`ChatWindow.tsx`** — Contenedor principal del chat
   - Área de mensajes con scroll automático
   - Input de texto con botón de envío
   - Indicador de "escribiendo..."

2. **`MessageBubble.tsx`** — Burbuja de mensaje individual
   - Variantes: `user` (derecha, color primario) | `assistant` (izquierda, color surface)
   - Soporte para markdown básico en respuestas del bot
   - Timestamp

3. **`QuoteCard.tsx`** — Tarjeta de proforma generada
   - Tabla de items con cantidades y precios
   - Subtotal / IGV / Total
   - Botón "Descargar PDF"
   - Mensaje comercial resaltado

4. **`ProductChip.tsx`** — Chip de producto sugerido (clickeable)

5. **`LoadingDots.tsx`** — Animación de escritura del bot

6. **`Header.tsx`** — Header con logo y nombre de la ferretería

---

### TAREA 1.5 — Implementar Servicios HTTP

**Archivo:** `src/services/chatService.ts`

```typescript
export const chatService = {
  createSession: (clientName: string) => Promise<SessionResponse>,
  sendMessage: (sessionId: string, message: string) => Promise<MessageResponse>,
  getQuote: (sessionId: string) => Promise<Quote>,
  downloadQuotePdf: (quoteId: string) => Promise<Blob>,
}
```

---

### TAREA 1.6 — Página Principal y Routing

**Páginas:**
- `/` — Landing page con botón "Iniciar chat"
- `/chat` — Interfaz principal del chatbot
- `/quote/:id` — Vista detalle de proforma

**Verificación de Fase 1:**
- [ ] Chat se ve bien en mobile y desktop
- [ ] Se puede escribir y recibir mensajes (con mock data)
- [ ] La proforma se visualiza correctamente
- [ ] PDF download funciona (con mock)
- [ ] Dark mode activo por defecto

---

## ⚙️ FASE 2 — Construcción del Backend (Días 3-6)

### Objetivo
Construir la API REST con Spring Boot que gestiona sesiones, mensajes y proformas.

---

### TAREA 2.1 — Inicializar proyecto Spring Boot

**Opción A — Spring Initializr (recomendado):**
Ir a [start.spring.io](https://start.spring.io) con:
- **Project**: Gradle - Groovy
- **Language**: Java 21
- **Spring Boot**: 3.x
- **Dependencies**: Spring Web, Spring Data JPA, PostgreSQL Driver, Spring Security, Lombok, Validation

**Opción B — gradle init:**
```bash
gradle init --type java-application \
  --project-name ferreteria-backend \
  --package com.ferreteria.chatbot \
  --dsl groovy
```

**Dependencias adicionales en `build.gradle`:**
```groovy
// Flyway para migraciones
implementation 'org.flywaydb:flyway-core'

// iTextPDF para generar PDFs
implementation 'com.itextpdf:itext7-core:8.0.0'

// OpenAPI/Swagger
implementation 'org.springdoc:springdoc-openapi-starter-webmvc-ui:2.3.0'
```

---

### TAREA 2.2 — Crear Migraciones de Base de Datos (Flyway)

**Archivos en `src/main/resources/db/migration/`:**

**V1__create_chat_sessions.sql**
```sql
CREATE TABLE IF NOT EXISTS chat_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  client_name VARCHAR(255),
  channel VARCHAR(50) DEFAULT 'web',
  status VARCHAR(20) DEFAULT 'active',
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

**V2__create_chat_messages.sql**
```sql
CREATE TABLE IF NOT EXISTS chat_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID NOT NULL REFERENCES chat_sessions(id),
  role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX idx_chat_messages_session ON chat_messages(session_id);
```

**V3__create_products.sql**
```sql
CREATE TABLE IF NOT EXISTS products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  code VARCHAR(50) UNIQUE NOT NULL,
  name VARCHAR(255) NOT NULL,
  description TEXT,
  category VARCHAR(100),
  unit VARCHAR(50),
  unit_price DECIMAL(10,2),
  stock INTEGER DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```

**V4__create_quotes.sql**
```sql
CREATE TABLE IF NOT EXISTS quotes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID NOT NULL REFERENCES chat_sessions(id),
  project_type VARCHAR(100),
  subtotal DECIMAL(10,2),
  igv DECIMAL(10,2),
  total DECIMAL(10,2),
  currency VARCHAR(3) DEFAULT 'PEN',
  pdf_path VARCHAR(500),
  status VARCHAR(20) DEFAULT 'draft',
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS quote_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  quote_id UUID NOT NULL REFERENCES quotes(id),
  product_code VARCHAR(50),
  product_name VARCHAR(255) NOT NULL,
  quantity DECIMAL(10,2),
  unit VARCHAR(50),
  unit_price DECIMAL(10,2),
  subtotal DECIMAL(10,2)
);
```

**V5__create_inventory_embeddings.sql**
```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS inventory_embeddings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  content TEXT NOT NULL,
  embedding vector(768),
  metadata JSONB,
  source_file VARCHAR(255),
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_inventory_embeddings
  ON inventory_embeddings USING ivfflat (embedding vector_cosine_ops);
```

---

### TAREA 2.3 — Implementar Modelos y Repositorios JPA

**Orden de creación:**
1. `model/ChatSession.java` — Entity
2. `model/ChatMessage.java` — Entity
3. `model/Product.java` — Entity
4. `model/Quote.java` + `model/QuoteItem.java` — Entities
5. `repository/ChatSessionRepository.java` — JPA Repository
6. `repository/ChatMessageRepository.java` — Con query `findTop10BySessionIdOrderByCreatedAtDesc`
7. `repository/ProductRepository.java`
8. `repository/QuoteRepository.java`

---

### TAREA 2.4 — Implementar DTOs y Controllers

**Controllers a crear:**

**`ChatController.java`** — `/api/v1/chat`
- `POST /session` — Crear sesión
- `POST /message` — Enviar mensaje (delega al agente)
- `GET /{sessionId}/history` — Historial de mensajes

**`QuoteController.java`** — `/api/v1/quotes`
- `POST /generate` — Recibir proforma del agente y guardar
- `GET /{quoteId}` — Obtener proforma
- `GET /{quoteId}/pdf` — Descargar PDF

**`ProductController.java`** — `/api/v1/products`
- `GET /` — Listar productos (con paginación)
- `GET /search?q=...` — Buscar productos
- `POST /` — Agregar producto (admin)

---

### TAREA 2.5 — Implementar Servicio de Comunicación con el Agente

**Archivo:** `service/AgentService.java`

```java
@Service
@RequiredArgsConstructor
public class AgentService {

    private final RestTemplate restTemplate;

    @Value("${agent.base-url}")
    private String agentBaseUrl;

    public AgentResponse sendToAgent(AgentRequest request) {
        return restTemplate.postForObject(
            agentBaseUrl + "/agent/chat",
            request,
            AgentResponse.class
        );
    }
}
```

---

### TAREA 2.6 — Implementar Generador de PDFs

**Archivo:** `service/PdfService.java`

**Pasos:**
1. Configurar iTextPDF
2. Crear plantilla de proforma con:
   - Logo de la ferretería
   - Datos del cliente y fecha
   - Tabla de productos
   - Totales con IGV
   - Mensaje comercial y datos de contacto
3. Guardar en `./pdfs/{quoteId}.pdf`
4. Retornar URL de descarga

---

### TAREA 2.7 — Configurar CORS y Seguridad

**Archivo:** `config/SecurityConfig.java`
- Permitir CORS desde `http://localhost:5173` (frontend dev)
- Endpoints públicos: `/api/v1/chat/**`, `/api/v1/products/**`, `/api/docs/**`
- Endpoint protegido: `POST /api/v1/products` (admin)

**Verificación de Fase 2:**
- [ ] Swagger UI accesible en `http://localhost:8080/api/docs`
- [ ] Todos los endpoints responden correctamente (probar con Postman)
- [ ] Migraciones de Flyway aplicadas
- [ ] PDF generado correctamente

---

## 🤖 FASE 3 — Construcción del Agente IA (Días 4-7)

### Objetivo
Construir el agente Antigravity que procesa el lenguaje natural, ejecuta RAG
y genera las proformas usando Gemini.

---

### TAREA 3.1 — Inicializar proyecto del Agente

**Estructura:**
```bash
cd agente/
python -m venv venv
venv\Scripts\activate  # Windows
pip install google-generativeai psycopg2-binary pypdf python-dotenv fastapi uvicorn
pip freeze > requirements.txt
```

**Archivo `agente/config/settings.py`:**
```python
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
EMBEDDING_MODEL = "models/text-embedding-004"
LLM_MODEL = "gemini-1.5-flash"
RAG_TOP_K = 5
RAG_SIMILARITY_THRESHOLD = 0.75
MAX_HISTORY_LENGTH = 10
```

---

### TAREA 3.2 — Implementar Script de Ingestión de Inventario

**Archivo:** `agente/scripts/ingest_inventory.py`

**Pasos:**
1. Colocar PDFs del inventario en `agente/data/`
2. El script:
   a. Lee cada PDF con PyPDF
   b. Divide en chunks de ~512 tokens
   c. Genera embeddings con `text-embedding-004`
   d. Guarda en tabla `inventory_embeddings` (pgvector)
3. Ejecutar: `python scripts/ingest_inventory.py`
4. Verificar: `SELECT COUNT(*) FROM inventory_embeddings;`

---

### TAREA 3.3 — Implementar Módulos de Skills

**Archivos a crear:**

1. **`skills/intent_detection.py`** — Detecta intención del usuario
2. **`skills/rag_search.py`** — Búsqueda semántica en pgvector
3. **`skills/quote_generator.py`** — Genera la proforma en formato JSON
4. **`skills/conversation_memory.py`** — Lee/escribe historial en PostgreSQL
5. **`skills/pdf_export.py`** — Llama al backend para generar el PDF

---

### TAREA 3.4 — Implementar el Agente Principal

**Archivo:** `agente/main.py`

```python
from fastapi import FastAPI
from skills.intent_detection import detect_intent
from skills.rag_search import rag_search
from skills.quote_generator import generate_quote
from skills.conversation_memory import get_history, save_message

app = FastAPI()

@app.post("/agent/chat")
async def chat(request: ChatRequest):
    # 1. Detectar intención
    intent = detect_intent(request.message)

    # 2. Recuperar historial
    history = get_history(request.session_id)

    # 3. Ejecutar RAG si es necesario
    context = ""
    if intent in ["QUERY_PRICE", "QUERY_AVAILABILITY",
                   "PROJECT_QUOTE", "PRODUCT_RECOMMENDATION"]:
        fragments = rag_search(request.message)
        context = format_context(fragments)

    # 4. Llamar a Gemini con contexto completo
    response = call_gemini(
        system_prompt=SYSTEM_PROMPT,
        history=history,
        context=context,
        user_message=request.message
    )

    # 5. Detectar si hay proforma en la respuesta
    proforma = extract_proforma(response)

    # 6. Guardar mensajes en BD
    save_message(request.session_id, "user", request.message)
    save_message(request.session_id, "assistant", response)

    return {"reply": response, "proforma": proforma}
```

---

### TAREA 3.5 — Registrar Skills en Antigravity

**Archivo:** `agente/.agents/workflows/chat_flow.md`

```markdown
---
description: Flujo principal del chatbot ferretería
---

1. Detectar intención del mensaje del usuario con skill_intent_detection
2. Recuperar historial de conversación con skill_conversation_memory
3. Si la intención requiere búsqueda de productos:
   - Ejecutar skill_rag_search con el mensaje del usuario
4. Si la intención es PROJECT_QUOTE:
   - Ejecutar skill_quote_generator con el contexto RAG
   - Ejecutar skill_pdf_export con la proforma generada
5. Si la intención es REQUEST_HUMAN:
   - Ejecutar skill_human_handoff
6. Si la intención es GENERAL_GREETING:
   - Ejecutar skill_greeting
7. Guardar respuesta en historial con skill_conversation_memory
8. Retornar respuesta al backend
```

**Verificación de Fase 3:**
- [ ] Script de ingestión ejecutado, embeddings en pgvector
- [ ] Agente responde en localhost:8001
- [ ] RAG recupera fragmentos relevantes correctamente
- [ ] Proforma generada en formato JSON válido
- [ ] Historial de conversación funciona correctamente

---

## 🔗 FASE 4 — Integración de los 3 Proyectos (Días 7-9)

### Objetivo
Conectar frontend ↔ backend ↔ agente en un sistema funcionando end-to-end.

---

### TAREA 4.1 — Test de Integración Backend ↔ Agente

**Pasos:**
1. Iniciar agente: `uvicorn main:app --port 8001`
2. Iniciar backend: `./gradlew bootRun`
3. Usar Postman para enviar: `POST http://localhost:8080/api/v1/chat/message`
4. Verificar que el backend llama al agente y retorna respuesta

---

### TAREA 4.2 — Test de Integración Frontend ↔ Backend

**Pasos:**
1. Iniciar frontend: `npm run dev`
2. Acceder a `http://localhost:5173`
3. Crear sesión de chat
4. Enviar mensaje y verificar que llega al agente
5. Verificar que la respuesta se muestra correctamente en el chat

---

### TAREA 4.3 — Test End-to-End: Generación de Proforma

**Escenario de prueba:**
```
Cliente: "Quiero hacer un baño de 3x3 metros con mayólica estándar"
Esperado:
  1. Bot pide confirmación de detalles
  2. Bot genera proforma con productos
  3. Se muestra QuoteCard en el frontend
  4. PDF disponible para descarga
```

---

### TAREA 4.4 — Manejo de Errores y Casos Límite

**Escenarios a probar:**
- [ ] Agente no disponible → Backend retorna error 503 al frontend
- [ ] Producto no encontrado en RAG → Bot indica que no está en catálogo
- [ ] Sesión expirada → Frontend redirige a inicio
- [ ] PDF falla → Frontend muestra error con alternativa

---

## 🚀 FASE 5 — Calidad, Tests y Deploy (Días 10-12)

### Objetivo
Asegurar calidad del código, agregar tests y preparar para producción.

---

### TAREA 5.1 — Tests Frontend (Vitest)

**Tests a escribir:**
- `ChatWindow.test.tsx` — Renderizado y envío de mensajes
- `QuoteCard.test.tsx` — Visualización correcta de proforma
- `chatService.test.ts` — Llamadas HTTP mockeadas
- `ChatContext.test.tsx` — Reducer actions

```bash
npm run test
npm run test:coverage
```

---

### TAREA 5.2 — Tests Backend (JUnit 5)

**Tests a escribir:**
- `ChatControllerTest.java` — Tests de endpoints con MockMvc
- `AgentServiceTest.java` — Con WireMock simulando el agente
- `PdfServiceTest.java` — Verificar que el PDF se genera
- `QuoteRepositoryTest.java` — Tests de BD con @DataJpaTest

```bash
./gradlew test
./gradlew jacocoTestReport  # Reporte de cobertura
```

---

### TAREA 5.3 — Tests del Agente

**Tests a escribir:**
- `test_intent_detection.py` — Todas las intenciones
- `test_rag_search.py` — Con embeddings de prueba
- `test_quote_generator.py` — Validar formato JSON de proforma
- `test_full_flow.py` — Test de integración completo

---

### TAREA 5.4 — Preparar para Producción

**Checklist:**
- [ ] Variables de entorno de producción configuradas
- [ ] CORS restringido al dominio de producción
- [ ] HTTPS habilitado (Nginx + Let's Encrypt)
- [ ] Logs configurados (sin datos personales)
- [ ] Health check endpoints (`/actuator/health`)
- [ ] Dockerfile para cada sub-proyecto
- [ ] docker-compose.prod.yml para producción

---

## 📊 Resumen de Fases y Estimación

| Fase | Nombre | Duración | Entregable |
|------|--------|----------|------------|
| Fase 0 | Setup inicial | 1 día | Repositorio + BD + API Key |
| Fase 1 | Frontend | 3 días | UI del chatbot funcional |
| Fase 2 | Backend | 4 días | API REST documentada |
| Fase 3 | Agente IA | 4 días | Agente RAG con Gemini |
| Fase 4 | Integración | 3 días | Sistema end-to-end |
| Fase 5 | Calidad + Deploy | 3 días | Producto listo para producción |
| **Total** | | **~18 días** | **Sistema completo** |

---

## 🎯 Conversación de Ejemplo (Flujo Completo)

```
USUARIO:  Hola
FERREBOT: ¡Hola! 👋 Soy FerreBot. Puedo ayudarte con precios,
          disponibilidad y proformas. ¿En qué te puedo ayudar?

USUARIO:  Quiero hacer un baño
FERREBOT: ¡Perfecto! Para ayudarte con la proforma del baño, necesito
          algunos datos:
          1. ¿Cuántos metros cuadrados tiene el baño?
          2. ¿Qué tipo de acabado buscas? (básico, estándar, premium)

USUARIO:  Es de 2x3 metros, acabado estándar
FERREBOT: Entendido, 6m² con acabado estándar. Preparando su proforma...

          📋 PROFORMA ESTIMADA - Baño 6m²

          | Producto            | Cant | Precio | Total  |
          |---------------------|------|--------|--------|
          | Cemento Tipo I 42kg | 5    | S/32   | S/160  |
          | Mayólica 30x30      | 7 m² | S/45   | S/315  |
          | Pegamento cerámico  | 35kg | S/2.5  | S/87.5 |
          | Fragua blanca       | 3kg  | S/8    | S/24   |
          | Tubería PVC 4"      | 3m   | S/18   | S/54   |

          Subtotal: S/ 640.50
          IGV 18%:  S/ 115.29
          TOTAL:    S/ 755.79

          📄 [Descargar Proforma PDF]

          Para un descuento especial, contáctenos:
          📱 WhatsApp: +51 XXX XXX XXX
```

---

## ✅ Checklist Final del Proyecto

### Funcional
- [ ] El chatbot responde en menos de 3 segundos
- [ ] La proforma se genera correctamente para los 5 tipos de proyecto
- [ ] El PDF se descarga sin errores
- [ ] El historial de conversación persiste entre recargas
- [ ] Los mensajes de error son amigables con el usuario

### Técnico
- [ ] Tests con cobertura mínima: Frontend 60%, Backend 70%, Agente 60%
- [ ] Swagger UI documentado y accesible
- [ ] Logs estructurados (JSON) sin datos personales
- [ ] Variables de entorno correctamente gestionadas
- [ ] Docker Compose funciona con `docker-compose up`

### UX / Diseño
- [ ] Diseño responsive (mobile + desktop)
- [ ] Dark mode activo por defecto
- [ ] Animaciones suaves (no intrusivas)
- [ ] Indicador de carga mientras el agente procesa
- [ ] Botones y acciones accesibles (aria-labels)
