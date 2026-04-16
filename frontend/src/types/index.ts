export interface ChatMessage {
  id: string;
  sessionId: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface SessionResponse {
  sessionId: string;
  createdAt: string;
}

export interface QuoteItem {
  codigo: string;
  nombre: string;
  cantidad: number;
  unidad: string;
  precio_unitario: number | null;
  subtotal: number;
}

export interface Quote {
  quoteId?: string;
  tipo_proyecto: string;
  descripcion?: string;
  items: QuoteItem[];
  subtotal: number;
  igv: number;
  total: number;
  moneda: string;
  nota?: string;
  mensaje_comercial?: string;
  pdfUrl?: string;
}

export interface MessageResponse {
  messageId: string;
  response: string;
  proforma: Quote | null;
  hasQuote: boolean;
}
