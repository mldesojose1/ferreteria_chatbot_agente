# 🧠 Skills del Agente IA — Chatbot Ferretería
> Antigravity Agent Skills — Capacidades especializadas del agente

Este documento define las **habilidades (skills)** que el agente Antigravity debe dominar para
operar correctamente el chatbot de ferretería. Cada skill describe qué hace, cuándo activarla,
y qué herramientas/prompts utiliza.

---

## SKILL 01 — Interpretación de Intención del Cliente
**ID**: `skill_intent_detection`
**Archivo**: `agente/skills/intent_detection.md`

### Descripción
Analiza el mensaje del cliente y clasifica su intención para decidir qué flujo activar.

### Intenciones reconocidas
| Código | Descripción | Ejemplo de mensaje |
|---|---|---|
| `QUERY_PRICE` | Consulta de precio de un producto | "¿Cuánto cuesta el cemento?" |
| `QUERY_AVAILABILITY` | Consulta de disponibilidad | "¿Tienen tuberías de 2 pulgadas?" |
| `PROJECT_QUOTE` | Solicitud de proforma por proyecto | "Necesito materiales para un baño" |
| `PRODUCT_RECOMMENDATION` | Pide recomendación de materiales | "¿Qué necesito para hacer drywall?" |
| `GENERAL_GREETING` | Saludo o mensaje genérico | "Hola, buenos días" |
| `REQUEST_HUMAN` | Pide hablar con una persona | "Quiero hablar con un vendedor" |
| `CLARIFICATION_NEEDED` | Mensaje ambiguo, pedir más detalles | "Necesito cosas para mi casa" |

### Prompt de clasificación
```
Analiza el siguiente mensaje del cliente de una ferretería y clasifica su intención
en UNA de las siguientes categorías:
[QUERY_PRICE, QUERY_AVAILABILITY, PROJECT_QUOTE, PRODUCT_RECOMMENDATION,
 GENERAL_GREETING, REQUEST_HUMAN, CLARIFICATION_NEEDED]

Mensaje: "{user_message}"

Responde SOLO con el código de la categoría, sin explicación.
```

### Lógica de activación
- Esta skill se activa **siempre** como primer paso de cada turno de conversación
- El resultado determina qué skill se ejecuta a continuación

---

## SKILL 02 — Consulta RAG de Inventario
**ID**: `skill_rag_search`
**Archivo**: `agente/skills/rag_search.md`

### Descripción
Realiza búsqueda semántica en la base de datos vectorial (pgvector) del inventario
de la ferretería para recuperar información relevante sobre productos.

### Cuándo activar
- Cuando la intención es: `QUERY_PRICE`, `QUERY_AVAILABILITY`, `PRODUCT_RECOMMENDATION`, `PROJECT_QUOTE`

### Proceso
1. Tomar el mensaje del usuario
2. Generar embedding con **Gemini Embeddings API** (`models/text-embedding-004`)
3. Ejecutar similarity search en pgvector:
   ```sql
   SELECT id, contenido, metadata, 1 - (embedding <=> $1::vector) AS similitud
   FROM inventario_embeddings
   WHERE 1 - (embedding <=> $1::vector) > 0.75
   ORDER BY similitud DESC
   LIMIT 5;
   ```
4. Formatear los fragmentos recuperados como contexto para el LLM

### Script de ingestión de documentos
```python
# agente/scripts/ingest_inventory.py
# Convierte PDFs de inventario en chunks y genera embeddings

import google.generativeai as genai
import psycopg2
import pypdf

def chunk_pdf(filepath: str, chunk_size: int = 512) -> list[str]:
    """Divide el PDF en fragmentos de texto."""
    ...

def embed_and_store(chunks: list[str], db_conn):
    """Genera embeddings y los guarda en pgvector."""
    model = genai.embed_content(
        model="models/text-embedding-004",
        content=chunk,
        task_type="RETRIEVAL_DOCUMENT"
    )
    ...
```

### Formato de respuesta RAG
```json
{
  "fragments": [
    {
      "content": "Cemento Tipo I - Bolsa 42.5kg - Precio: S/ 32.00 - Stock: 150 unidades",
      "similarity": 0.92,
      "source": "inventario_2024_q1.pdf"
    }
  ],
  "query_embedding": [...],
  "total_found": 5
}
```

---

## SKILL 03 — Generación de Proforma por Tipo de Proyecto
**ID**: `skill_quote_generator`
**Archivo**: `agente/skills/quote_generator.md`

### Descripción
Genera una proforma detallada basándose en el tipo de proyecto del cliente,
las dimensiones declaradas y los productos disponibles en el inventario.

### Cuándo activar
- Intención: `PROJECT_QUOTE`
- Cuando el cliente menciona palabras clave: "baño", "cocina", "habitación", "cuarto", "piso", "losa", "drywall"

### Preguntas de recolección de datos
Antes de generar la proforma, el agente debe recopilar:
1. **Tipo de proyecto**: ¿Qué tipo de trabajo realizará?
2. **Dimensiones**: ¿Cuáles son las medidas aproximadas?
3. **Materiales preferidos**: ¿Tiene preferencia de marca o tipo?
4. **Nivel de acabado**: ¿Básico, estándar o premium?

### Prompt de generación de proforma
```
Eres un experto en construcción y ventas de ferretería. Basándote en la siguiente información:

TIPO DE PROYECTO: {project_type}
DIMENSIONES: {dimensions}
NIVEL DE ACABADO: {finish_level}

INVENTARIO DISPONIBLE (información recuperada del catálogo):
{rag_context}

Genera una proforma detallada en formato JSON con esta estructura exacta:
{
  "proforma": {
    "tipo_proyecto": "...",
    "descripcion": "...",
    "items": [
      {
        "codigo": "...",
        "nombre": "...",
        "cantidad": N,
        "unidad": "...",
        "precio_unitario": N.NN,
        "subtotal": N.NN
      }
    ],
    "subtotal": N.NN,
    "igv": N.NN,
    "total": N.NN,
    "moneda": "PEN",
    "nota": "...",
    "mensaje_comercial": "Para recibir un descuento especial, contáctenos al WhatsApp o visite nuestra ferretería."
  }
}

IMPORTANTE:
- Usa SOLO productos del inventario disponible
- Si un material no está en el inventario, inclúyelo con precio_unitario: null
- Redondea cantidades hacia arriba (es mejor tener de más)
- El IGV es 18%
```

### Tablas de referencia de cantidades estimadas

#### Baño (por m²)
| Material | Qty por m² | Unidad |
|---|---|---|
| Cemento | 0.5 | bolsa |
| Mayólica/porcelanato | 1.1 | m² |
| Pegamento cerámico | 5 | kg |
| Fragua | 0.5 | kg |
| Tubería PVC 4" | 0.5 | metro |

#### Habitación con drywall (por m² de pared)
| Material | Qty por m² | Unidad |
|---|---|---|
| Planchas Drywall | 0.6 | plancha |
| Perfil U 89mm | 0.4 | metro |
| Perfil C 89mm | 0.8 | metro |
| Tornillos 6x1" | 15 | unidad |
| Masilla Drywall | 0.3 | kg |
| Cinta Malla | 0.5 | metro |

#### Piso (por m²)
| Material | Qty por m² | Unidad |
|---|---|---|
| Porcelanato/cerámica | 1.1 | m² |
| Pegamento | 6 | kg |
| Fragua | 0.5 | kg |
| Nivelador click | 10 | unidad |

---

## SKILL 04 — Gestión de Historial de Conversación
**ID**: `skill_conversation_memory`
**Archivo**: `agente/skills/conversation_memory.md`

### Descripción
Recupera y mantiene el historial de conversación de la sesión actual desde
PostgreSQL para proporcionar contexto coherente al LLM.

### Cuándo activar
- En cada turno de conversación, antes de llamar al LLM

### Consulta SQL de recuperación
```sql
-- Obtener últimos 10 mensajes de la sesión
SELECT role, content, created_at
FROM chat_messages
WHERE session_id = $1
ORDER BY created_at DESC
LIMIT 10;
```

### Formato del historial para el LLM
```json
[
  { "role": "user", "parts": [{"text": "Hola, necesito materiales para un baño"}] },
  { "role": "model", "parts": [{"text": "Con gusto le ayudo. ¿Cuántos m² tiene el baño?"}] },
  { "role": "user", "parts": [{"text": "Es de 2x3 metros, o sea 6m²"}] }
]
```

### Guardar mensaje en BD
```sql
INSERT INTO chat_messages (id, session_id, role, content, created_at)
VALUES (gen_random_uuid(), $1, $2, $3, NOW());
```

---

## SKILL 05 — Respuesta de Saludo y Presentación
**ID**: `skill_greeting`
**Archivo**: `agente/skills/greeting.md`

### Descripción
Maneja los saludos iniciales del cliente de forma cálida y profesional,
presentando las capacidades del chatbot.

### Plantilla de saludo inicial
```
¡Hola! 👋 Soy FerreBot, el asistente virtual de [Nombre de la Ferretería].

Puedo ayudarte con:
✅ Consultar precios y disponibilidad de productos
✅ Recomendar materiales para tu proyecto
✅ Generar una proforma estimada al instante

¿En qué te puedo ayudar hoy? Cuéntame sobre tu proyecto.
```

---

## SKILL 06 — Derivación a Agente Humano
**ID**: `skill_human_handoff`
**Archivo**: `agente/skills/human_handoff.md`

### Descripción
Cuando el cliente solicita hablar con una persona o cuando el chatbot no puede
resolver la consulta, deriva al cliente con el equipo de ventas.

### Cuándo activar
- Intención: `REQUEST_HUMAN`
- Cuando el LLM no tiene suficiente información después de 3 turnos
- Cuando el cliente expresa frustración

### Mensaje de derivación
```
Entiendo que necesitas atención personalizada. 😊

Nuestro equipo de ventas estará feliz de ayudarte:

📱 WhatsApp: +51 XXX XXX XXX
📞 Teléfono: +51 XXX XXX XXX
🏪 Tienda: [Dirección de la ferretería]
🕐 Horario: Lunes a Sábado 8:00am - 6:00pm

¡Te atenderemos con mucho gusto!
```

---

## SKILL 07 — Exportación de Proforma a PDF
**ID**: `skill_pdf_export`
**Archivo**: `agente/skills/pdf_export.md`

### Descripción
Coordina con el backend Java para generar el PDF de la proforma y retornar
el enlace de descarga al frontend.

### Proceso
1. Agente genera el JSON de la proforma (Skill 03)
2. Agente envía JSON al backend: `POST /api/v1/quotes/generate`
3. Backend genera el PDF con iTextPDF y lo guarda en filesystem/S3
4. Backend retorna URL de descarga
5. Agente incluye la URL en la respuesta al usuario

### Mensaje con link de descarga
```
¡Su proforma está lista! 🎉

📄 [Descargar Proforma PDF](URL_DEL_PDF)

Resumen:
- Proyecto: {tipo_proyecto}
- Total estimado: S/ {total}
- Válido por: 7 días

Para confirmar el pedido o solicitar un descuento, contáctenos:
📱 WhatsApp: +51 XXX XXX XXX
```

---

## SKILL 08 — Manejo de Errores y Casos Límite
**ID**: `skill_error_handling`
**Archivo**: `agente/skills/error_handling.md`

### Descripción
Maneja situaciones inesperadas de forma elegante sin romper la experiencia del usuario.

### Casos y respuestas

| Situación | Respuesta |
|---|---|
| Producto no encontrado en inventario | "Ese producto no está en nuestro catálogo actual. Puedo consultar por productos similares o derivarle con nuestro equipo." |
| Error de BD/API | "Disculpe, estoy experimentando dificultades técnicas. Por favor contáctenos directamente." |
| Mensaje en idioma extranjero | "Lo siento, solo puedo atender consultas en español." |
| Pregunta fuera de contexto | "Solo puedo ayudarle con consultas relacionadas a materiales de construcción y productos de ferretería." |
| Precio no disponible | "El precio de ese producto debe consultarse directamente con nuestro equipo ya que puede variar." |

---

## Tabla Resumen de Skills

| ID | Nombre | Activación | Herramientas |
|---|---|---|---|
| `skill_intent_detection` | Detección de intención | Siempre (primer paso) | Gemini LLM |
| `skill_rag_search` | Búsqueda RAG | Intenciones de producto | Gemini Embeddings + pgvector |
| `skill_quote_generator` | Generador de proforma | `PROJECT_QUOTE` | Gemini LLM + RAG |
| `skill_conversation_memory` | Memoria de conversación | Siempre | PostgreSQL |
| `skill_greeting` | Saludo y presentación | `GENERAL_GREETING` | Plantilla |
| `skill_human_handoff` | Derivación humana | `REQUEST_HUMAN` + fallback | Plantilla |
| `skill_pdf_export` | Export a PDF | Post-generación proforma | Backend API |
| `skill_error_handling` | Manejo de errores | Errores y casos límite | Plantilla |
