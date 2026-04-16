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
