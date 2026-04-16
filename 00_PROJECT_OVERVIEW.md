# 🏗️ Proyecto: Chatbot Ferretería — Generador de Proformas con IA
> Versión Antigravity — Migración desde n8n + Gemini a arquitectura full-stack moderna

---

## 📋 Visión General

Un chatbot inteligente orientado a ferreterías que permite a los clientes describir su proyecto de construcción o remodelación (baño, cocina, habitación, piso, etc.) y recibe automáticamente una **proforma estimada** de los materiales necesarios, con precios y recomendaciones personalizadas.

### Problema que resuelve
| Problema actual | Solución con IA |
|---|---|
| Personal pierde tiempo con consultas repetitivas | Chatbot responde 24/7 automáticamente |
| Cotizaciones generadas manualmente | Proformas generadas al instante por IA |
| Clientes sin respuesta rápida en WhatsApp/web | Respuesta inmediata multicanal |
| Inventario difícil de consultar | RAG sobre documentos de inventario |

---

## 🏛️ Arquitectura General del Sistema

```
+-------------------------------------------------------------+
|                    CLIENTE / BROWSER                         |
|             (React + Vite + TypeScript)                      |
|                   --> PROYECTO: frontend                     |
+----------------------+--------------------------------------+
                       | HTTP/REST
+----------------------v--------------------------------------+
|                  BACKEND / API REST                          |
|              (Java Spring Boot + Gradle)                      |
|  - Gestion de sesiones de chat (PostgreSQL)                  |
|  - API de productos / inventario                             |
|  - Generacion y exportacion de proformas (PDF)               |
|                   --> PROYECTO: backend                      |
+----------+---------------------------+-----------------------+
           | HTTP/REST                 | JDBC / JPA
+----------v-----------+   +----------v--------------------+
|   AGENTE IA           |   |       BASE DE DATOS           |
|  (Antigravity Agent)  |   |  PostgreSQL + pgvector        |
|                       |   |  - chat_session               |
|  - Gemini LLM         |   |  - chat_message               |
|  - RAG con pgvector   |   |  - productos                  |
|  - Generating quotes  |   |  - embeddings inventario      |
|  --> PROYECTO: agente |   +-------------------------------+
+-----------------------+
```

---

## 📦 Sub-Proyectos

| # | Nombre | Tecnología | Responsabilidad |
|---|--------|-----------|----------------|
| 1 | `frontend` | React + Vite + TS + Vanilla CSS | UI del chatbot, visualización de proformas |
| 2 | `backend` | Java 21 + Spring Boot 3 + Gradle | API REST, sesiones, DB, exportar PDF |
| 3 | `agente` | Antigravity Agent + Gemini + Python | Lógica IA, RAG, generación de proformas |

---

## 🛠️ Stack Tecnológico

### Frontend
- **Runtime**: Node.js 20+
- **Framework**: React 18 + Vite 5 + TypeScript
- **Estilos**: Vanilla CSS (design system propio, dark mode)
- **HTTP Client**: Fetch API nativo
- **Estado**: React Context + useReducer
- **Exports**: PDF (via backend), impresión CSS

### Backend
- **Lenguaje**: Java 21
- **Framework**: Spring Boot 3.x + Spring Web
- **ORM**: Spring Data JPA + Hibernate
- **Base de datos**: PostgreSQL 17+ con extensión pgvector
- **Build**: Gradle
- **Seguridad**: Spring Security (JWT ligero)
- **Exports PDF**: iTextPDF / Apache PDFBox
- **Docs API**: OpenAPI 3 / Swagger UI

### Agente IA (Antigravity)
- **Plataforma**: Antigravity Agent
- **LLM**: Google Gemini 1.5 Pro / Flash
- **Embeddings**: Gemini Embeddings API
- **Vector DB**: pgvector (PostgreSQL)
- **Patrón**: RAG (Retrieval Augmented Generation)
- **Memoria**: Ventana de conversación con historial (PostgreSQL)

---

## 📁 Estructura de Carpetas del Proyecto Raíz

```
ferreteria-chatbot/
├── 00_PROJECT_OVERVIEW.md       <- Este archivo
├── 01_RULES_AND_CONVENTIONS.md  <- Reglas del proyecto
├── 02_SKILLS.md                 <- Skills del agente IA
├── 03_WORKFLOW.md               <- Flujo de trabajo y tareas
│
├── frontend/                    <- Sub-proyecto React
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── context/
│   │   ├── services/
│   │   └── assets/
│   ├── public/
│   ├── index.html
│   ├── vite.config.ts
│   └── package.json
│
├── backend/                     <- Sub-proyecto Spring Boot
│   ├── src/
│   │   ├── main/java/
│   │   │   └── com/ferreteria/chatbot/
│   │   │       ├── controller/
│   │   │       ├── service/
│   │   │       ├── repository/
│   │   │       ├── model/
│   │   │       ├── dto/
│   │   │       └── config/
│   │   └── resources/
│   │       ├── application.yml
│   │       └── db/migration/   <- Flyway migrations
│   ├── build.gradle
│   └── settings.gradle
│
└── agente/                      <- Sub-proyecto Antigravity
    ├── .agents/
    │   └── workflows/
    ├── skills/
    ├── data/                    <- PDFs de inventario
    ├── scripts/                 <- Ingestion de embeddings
    └── config/
```

---

## 🎯 Casos de Uso Principales

1. **Cliente consulta precio de producto** → Chatbot responde con precio actual
2. **Cliente describe proyecto** (ej: "quiero hacer un baño") → IA recomienda materiales + genera proforma
3. **Cliente pregunta disponibilidad** → Sistema verifica inventario en tiempo real
4. **Cliente recibe proforma** → Puede descargarla como PDF o enviarla por WhatsApp
5. **Cliente es dirigido a vendedor** → Mensaje comercial final con contacto de la ferretería

---

## 🔐 Principios de Diseño

- **Separation of concerns**: Cada sub-proyecto tiene responsabilidad única
- **API-first**: Backend expone API REST documentada antes de que el frontend la consuma
- **RAG over fine-tuning**: Usamos documentos del inventario para enriquecer el LLM
- **Stateless Agent**: El agente no guarda estado propio; la memoria vive en PostgreSQL
- **Progressive disclosure**: El chatbot guía al cliente paso a paso
