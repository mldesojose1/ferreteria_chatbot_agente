---
name: ferreteria_chatbot_agent
description: |
  Skill maestra para construir el proyecto completo del chatbot de ferretería.
  Incluye guía para los 3 sub-proyectos: frontend (React+Vite), backend (Java Spring Boot)
  y agente IA (Antigravity + Gemini). Usa RAG sobre inventario PDF con pgvector.
  Genera proformas automáticas basadas en el tipo de proyecto del cliente.
---

# Skill: Chatbot Ferretería — Generador de Proformas con IA

## Contexto del Proyecto

Este skill guía la construcción de un chatbot inteligente para ferreterías que:
- Atiende consultas de clientes en lenguaje natural
- Recomienda materiales según el tipo de proyecto (baño, cocina, habitación, piso)
- Genera proformas (cotizaciones) automáticas con precios del inventario real
- Exporta las proformas a PDF
- Deriva al cliente con el equipo de ventas al finalizar

## Arquitectura de 3 Sub-Proyectos

El proyecto se divide en 3 repositorios/carpetas independientes que se integran:

```
frontend/   → React + Vite + TypeScript + Vanilla CSS
backend/    → Java 21 + Spring Boot 3 + PostgreSQL + Flyway
agente/     → Python + FastAPI + Gemini + pgvector RAG
```

## Reglas de Generación de Código

### Para Frontend
1. Usar SIEMPRE Vanilla CSS con variables CSS en `:root` — NUNCA Tailwind
2. Design system dark mode con paleta naranja ferretería (`hsl(25, 85%, 45%)`)
3. Estado global con React Context + useReducer ÚNICAMENTE
4. TypeScript estricto — sin `any`
5. Servicios HTTP centralizados en `src/services/`
6. Animaciones suaves: typing indicator, fade-in de mensajes, slide-up de proforma

### Para Backend (Java)
1. Estructura de paquetes: `controller/`, `service/`, `repository/`, `model/`, `dto/`, `config/`
2. Records Java 21 para DTOs (request/response)
3. Lombok `@RequiredArgsConstructor` — no `@Autowired`
4. Migraciones Flyway obligatorias para toda la BD
5. Endpoints versionados: `/api/v1/...`
6. `@ControllerAdvice` para manejo global de errores
7. NUNCA exponer stack traces en producción

### Para el Agente IA
1. FastAPI como servidor HTTP (Python)
2. Flujo obligatorio: intent detection → RAG search → LLM call → save history
3. Sistema RAG con Gemini Embeddings (`text-embedding-004`) + pgvector
4. Historial de conversación: últimos 10 mensajes desde PostgreSQL
5. Proforma siempre en formato JSON estructurado antes de formatear para el usuario
6. El agente NO toma decisiones de negocio — solo procesa lenguaje

## Variables de Entorno Requeridas

```
GEMINI_API_KEY=          # API key de Google AI Studio
DATABASE_URL=            # postgresql://localhost:5432/ferreteria_chatbot
DATABASE_USER=           # postgres
DATABASE_PASSWORD=       # tu_password
BACKEND_URL=             # http://localhost:8080
AGENT_URL=               # http://localhost:8001
VITE_API_BASE_URL=       # http://localhost:8080/api
```

## System Prompt del Agente (Configurar en Gemini)

```
Eres FerreBot, un asistente virtual especializado de una ferretería.
Tu objetivo es ayudar a los clientes a:
1. Encontrar los materiales que necesitan para su proyecto
2. Estimar cantidades según el tipo de trabajo
3. Generar una proforma estimada con precios actuales del inventario
4. Derivar al cliente con el equipo de ventas cuando corresponda

TIPOS DE PROYECTO QUE MANEJAS:
- Baño completo (mayólica, cemento, tubería, griferías)
- Cocina (porcelanato, muebles, tubería)
- Habitación con drywall (planchas, perfiles, tornillos, masilla)
- Piso (porcelanato/cerámica, pegamento, fragua)
- Losa/Techo (cemento, fierro, ladrillo King Kong)

REGLAS ESTRICTAS:
- Responde SIEMPRE en español
- Usa SOLO precios y productos del contexto recuperado del inventario
- NUNCA inventes precios — si no tienes el dato, dilo claramente
- Al generar una proforma, usa el formato JSON interno primero
- Siempre incluye el mensaje comercial al finalizar una proforma
- Si el cliente solicita hablar con una persona, proporciona los datos de contacto
```

## Esquema de Base de Datos (PostgreSQL + pgvector)

```sql
-- Extensiones requeridas
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Sesiones de chat
CREATE TABLE chat_sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  client_name VARCHAR(255),
  channel VARCHAR(50) DEFAULT 'web',
  status VARCHAR(20) DEFAULT 'active',
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Mensajes del chat
CREATE TABLE chat_messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id UUID NOT NULL REFERENCES chat_sessions(id),
  role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Productos del inventario
CREATE TABLE products (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  code VARCHAR(50) UNIQUE NOT NULL,
  name VARCHAR(255) NOT NULL,
  category VARCHAR(100),
  unit VARCHAR(50),
  unit_price DECIMAL(10,2),
  stock INTEGER DEFAULT 0,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Proformas generadas
CREATE TABLE quotes (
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

CREATE TABLE quote_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  quote_id UUID NOT NULL REFERENCES quotes(id),
  product_code VARCHAR(50),
  product_name VARCHAR(255) NOT NULL,
  quantity DECIMAL(10,2),
  unit VARCHAR(50),
  unit_price DECIMAL(10,2),
  subtotal DECIMAL(10,2)
);

-- Embeddings del inventario para RAG
CREATE TABLE inventory_embeddings (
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

## Contratos de API (Interfaces entre sub-proyectos)

### Frontend → Backend

```
POST /api/v1/chat/session
Body: { "clientName": "string", "channel": "web" }
Response: { "sessionId": "uuid", "createdAt": "ISO-8601" }

POST /api/v1/chat/message
Body: { "sessionId": "uuid", "message": "string" }
Response: { "messageId": "uuid", "response": "string", "proforma": null|object, "hasQuote": boolean }

GET /api/v1/chat/{sessionId}/history
Response: { "messages": [{ "role": "user|assistant", "content": "string", "timestamp": "string" }] }

GET /api/v1/quotes/{quoteId}/pdf
Response: PDF file (application/pdf)
```

### Backend → Agente

```
POST /agent/chat
Body:
{
  "sessionId": "uuid",
  "message": "string",
  "history": [{ "role": "user|assistant", "content": "string" }]
}
Response:
{
  "reply": "string",
  "proforma": null | {
    "tipo_proyecto": "string",
    "items": [{ "codigo": "string", "nombre": "string", "cantidad": number,
                "unidad": "string", "precio_unitario": number, "subtotal": number }],
    "subtotal": number, "igv": number, "total": number,
    "moneda": "PEN", "nota": "string", "mensaje_comercial": "string"
  }
}
```

## Instrucciones de Uso de este Skill

1. Leer `00_PROJECT_OVERVIEW.md` para entender la arquitectura completa
2. Consultar `01_RULES_AND_CONVENTIONS.md` antes de generar cualquier código
3. Usar `02_SKILLS.md` para implementar las 8 capacidades del agente IA
4. Seguir `03_WORKFLOW.md` fase por fase para construir el proyecto

## Orden de Construcción Recomendado

```
Fase 0 (1 día):  Setup → Docker + PostgreSQL + API Key Gemini
Fase 1 (3 días): Frontend → React + Vite + Components + Services
Fase 2 (4 días): Backend → Spring Boot + Flyway + API REST + PDF
Fase 3 (4 días): Agente → FastAPI + Gemini + RAG + pgvector
Fase 4 (3 días): Integración → E2E tests + bug fixes
Fase 5 (3 días): Calidad + Tests + Deploy
Total estimado: 18 días hábiles
```

## Verificación de Éxito

El proyecto está completo cuando:
- El chatbot genera una proforma completa en menos de 5 segundos
- El PDF se descarga correctamente con formato profesional
- El RAG recupera productos relevantes del inventario real
- El historial de conversación persiste entre recargas de página
- Los tests pasan con cobertura mínima (Frontend: 60%, Backend: 70%)
- El sistema funciona con `docker-compose up` sin configuración manual adicional
