# 📐 Reglas y Convenciones del Proyecto
> Chatbot Ferretería — Antigravity Edition

Este documento define las reglas obligatorias para todos los sub-proyectos (frontend, backend, agente).
Todo código debe cumplir estas convenciones. El agente Antigravity las usará como guía al generar código.

---

## 1. REGLAS GENERALES (Aplican a todos los proyectos)

### 1.1 Idioma y Nomenclatura
- El código (variables, funciones, clases, métodos) se escribe en **inglés**.
- Los comentarios de documentación se pueden escribir en **español**.
- Los nombres de variables deben ser descriptivos y autoexplicativos.

### 1.2 Gestión de Versiones (Git)
- Usar **Conventional Commits**: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`
- Rama principal: `main`
- Ramas de feature: `feature/<nombre-corto>`
- Ramas de bugfix: `fix/<nombre-corto>`
- NUNCA hacer commit de credenciales, API keys o secrets.
- Usar `.env` con `.gitignore` para todas las credenciales.

### 1.3 Variables de Entorno
- Todas las credenciales y endpoints configurables van en archivos `.env` o `.env.local`
- Nunca hardcodear API keys, passwords o URLs de producción en el código fuente
- Documentar cada variable en un archivo `.env.example`

### Ejemplo `.env.example` (raíz del proyecto)
```
# Gemini AI
GEMINI_API_KEY=your_gemini_api_key_here

# PostgreSQL
DATABASE_URL=postgresql://localhost:5432/ferreteria_chatbot
DATABASE_USER=postgres
DATABASE_PASSWORD=your_password_here

# Backend
BACKEND_URL=http://localhost:8080
BACKEND_PORT=8080

# Frontend
VITE_API_BASE_URL=http://localhost:8080/api
VITE_WS_URL=ws://localhost:8080/ws
```

---

## 2. REGLAS FRONTEND (React + Vite + TypeScript)

### 2.1 Estructura de Componentes
- Un componente = un archivo `.tsx`
- Componentes en `PascalCase`: `ChatWindow.tsx`, `QuoteCard.tsx`
- Hooks en `camelCase` con prefijo `use`: `useChat.ts`, `useQuote.ts`
- Servicios en `camelCase` con sufijo `Service`: `chatService.ts`

### 2.2 Tipado TypeScript
- **Prohibido usar `any`** salvo casos excepcionales documentados
- Definir interfaces para todas las respuestas de API en `src/types/`
- Exportar tipos desde un archivo barrel: `src/types/index.ts`

```typescript
// CORRECTO
interface ChatMessage {
  id: string;
  sessionId: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

// INCORRECTO
const handleResponse = (data: any) => { ... }
```

### 2.3 Estilos CSS
- **Vanilla CSS obligatorio** — No usar TailwindCSS ni styled-components
- Variables CSS en `:root` para todos los colores, espaciados y fuentes
- Clases en `kebab-case`: `.chat-window`, `.quote-card`
- Mobile-first con media queries
- Design tokens obligatorios:

```css
:root {
  /* Colores marca ferretería */
  --color-primary: hsl(25, 85%, 45%);      /* naranja ferretería */
  --color-primary-dark: hsl(25, 85%, 35%);
  --color-secondary: hsl(210, 15%, 20%);   /* gris oscuro */
  --color-accent: hsl(142, 70%, 45%);      /* verde éxito */
  --color-bg: hsl(210, 15%, 12%);          /* fondo dark */
  --color-surface: hsl(210, 15%, 18%);
  --color-text: hsl(0, 0%, 92%);
  --color-text-muted: hsl(0, 0%, 60%);

  /* Tipografía */
  --font-sans: 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;

  /* Espaciados */
  --spacing-xs: 4px;
  --spacing-sm: 8px;
  --spacing-md: 16px;
  --spacing-lg: 24px;
  --spacing-xl: 40px;

  /* Bordes */
  --radius-sm: 6px;
  --radius-md: 12px;
  --radius-lg: 20px;

  /* Sombras */
  --shadow-card: 0 4px 24px rgba(0,0,0,0.3);
}
```

### 2.4 Manejo de Estado
- **React Context + useReducer** para estado global del chat
- Estado local (`useState`) para componentes simples
- **Prohibido Redux, Zustand u otras librerías de estado externas**

### 2.5 Llamadas a API
- Centralizar en `src/services/`
- Siempre manejar errores con try/catch
- Mostrar feedback al usuario (loading, error, success)

```typescript
// src/services/chatService.ts
export const sendMessage = async (sessionId: string, message: string) => {
  const response = await fetch(`${import.meta.env.VITE_API_BASE_URL}/chat/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ sessionId, message }),
  });
  if (!response.ok) throw new Error('Error al enviar mensaje');
  return response.json();
};
```

---

## 3. REGLAS BACKEND (Java + Spring Boot)

### 3.1 Estructura de Paquetes
```
com.ferreteria.chatbot
├── controller/     <- @RestController, mapeo de rutas HTTP
├── service/        <- @Service, lógica de negocio
├── repository/     <- @Repository, JPA Repositories
├── model/          <- @Entity, modelos de BD
├── dto/            <- Record / clase DTO para request/response
├── config/         <- @Configuration, beans de Spring
└── exception/      <- Excepciones personalizadas y handlers
```

### 3.2 Convenciones Java
- **Java 21** con records para DTOs
- Nombres de clases en `PascalCase`
- Métodos y variables en `camelCase`
- Constantes en `UPPER_SNAKE_CASE`
- No usar tipos raw de colecciones (`List` siempre tipado: `List<Product>`)
- Anotar dependencias con `@RequiredArgsConstructor` (Lombok) en lugar de `@Autowired`

### 3.3 API REST
- Versión de API en la URL: `/api/v1/...`
- Usar los verbos HTTP correctamente:
  - `GET` → listar / obtener
  - `POST` → crear / enviar
  - `PUT` → actualizar completo
  - `PATCH` → actualizar parcial
  - `DELETE` → eliminar
- Respuestas con `ResponseEntity<T>`
- DTOs separados para Request y Response

### 3.4 Base de Datos (PostgreSQL)
- Migraciones con **Flyway** (archivos en `db/migration/`)
- Naming de tablas en `snake_case` plural: `chat_sessions`, `chat_messages`, `products`
- Columnas en `snake_case`: `session_id`, `created_at`, `unit_price`
- Siempre incluir: `id` (UUID), `created_at`, `updated_at`

### 3.5 Manejo de Errores
- Usar `@ControllerAdvice` para manejo global de excepciones
- Nunca exponer stack traces en respuestas de producción
- Códigos HTTP apropiados: 400 validación, 404 no encontrado, 500 error interno

### 3.6 Checkstyle
- Seguir Google Java Style Guide
- Sin líneas de más de 120 caracteres
- Sin imports con wildcard (`import java.util.*`)

---

## 4. REGLAS DEL AGENTE IA (Antigravity + Gemini)

### 4.1 Principios del Agente
- El agente es **sin estado** — toda persistencia va a PostgreSQL
- El agente no toma decisiones de negocio — solo procesa lenguaje y recupera información
- Siempre incluir el **historial de conversación** (últimos 10 mensajes) en el contexto
- Limitar el contexto RAG a los top **5 fragmentos más relevantes**

### 4.2 System Prompt Maestro
El agente debe siempre inicializarse con este prompt de sistema:

```
Eres FerreBot, un asistente virtual especializado de una ferretería.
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
```

### 4.3 Flujo RAG
1. Recibir mensaje del usuario
2. Generar embedding del mensaje con Gemini Embeddings
3. Buscar los top-5 fragmentos más similares en pgvector
4. Construir contexto: `[sistema] + [historial] + [fragmentos RAG] + [mensaje usuario]`
5. Enviar a Gemini para generar respuesta
6. Guardar respuesta en historial (PostgreSQL)
7. Retornar respuesta al backend

### 4.4 Formato de Proforma
La IA debe generar proformas en este formato estructurado (JSON interno):

```json
{
  "proforma": {
    "tipo_proyecto": "Baño completo",
    "items": [
      {
        "codigo": "CEM-001",
        "nombre": "Cemento Tipo I (42.5kg)",
        "cantidad": 5,
        "unidad": "bolsa",
        "precio_unitario": 32.00,
        "subtotal": 160.00
      }
    ],
    "subtotal": 650.00,
    "igv": 117.00,
    "total": 767.00,
    "moneda": "PEN",
    "nota": "Precios estimados. Pueden variar según disponibilidad.",
    "mensaje_comercial": "Para recibir un descuento especial, contáctenos al WhatsApp o visite nuestra ferretería."
  }
}
```

### 4.5 Tipos de Proyectos Soportados
| Proyecto | Materiales típicos |
|---|---|
| Baño completo | Cemento, mayólica, pegamento, fragua, tubería PVC, griferías |
| Cocina | Porcelanato, cemento, pegamento, fragua, tableros |
| Habitación | Drywall, perfiles, tornillos, masilla, cinta, pintura |
| Piso | Porcelanato/cerámica, pegamento, fragua, niveladores |
| Techo/Losa | Cemento, fierro, ladrillos King Kong, aditivos |

---

## 5. REGLAS DE COMUNICACIÓN ENTRE PROYECTOS

### 5.1 Contratos de API Frontend ↔ Backend

**POST** `/api/v1/chat/session`
```json
// Request
{ "clientName": "Juan Pérez", "channel": "web" }
// Response
{ "sessionId": "uuid", "createdAt": "ISO-8601" }
```

**POST** `/api/v1/chat/message`
```json
// Request
{ "sessionId": "uuid", "message": "Necesito materiales para un baño" }
// Response
{
  "messageId": "uuid",
  "response": "Entendido, para un baño necesitarías...",
  "proforma": null,
  "hasQuote": false
}
```

**GET** `/api/v1/chat/{sessionId}/quote`
```json
// Response
{
  "quoteId": "uuid",
  "items": [...],
  "total": 650.00,
  "pdfUrl": "/api/v1/quotes/uuid/pdf"
}
```

### 5.2 Contratos Backend ↔ Agente

**POST** `/agent/chat`
```json
// Request (backend -> agente)
{
  "sessionId": "uuid",
  "message": "Quiero hacer un baño de 3x3 metros",
  "history": [
    { "role": "user", "content": "..." },
    { "role": "assistant", "content": "..." }
  ]
}
// Response (agente -> backend)
{
  "reply": "Para su baño necesitaría los siguientes materiales...",
  "proforma": { ... } // o null si no aplica
}
```

---

## 6. REGLAS DE CALIDAD Y TESTING

- **Frontend**: Tests con Vitest + React Testing Library (cobertura mínima 60%)
- **Backend**: Tests unitarios con JUnit 5 + Mockito (cobertura mínima 70%)
- **Agente**: Tests de integración del flujo RAG completo
- Todo PR debe pasar los tests antes de merge
- Los logs no deben contener datos personales del cliente
