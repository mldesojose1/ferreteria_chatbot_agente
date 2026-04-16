import type { SessionResponse, MessageResponse, Quote } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const chatService = {
  createSession: async (clientName: string = 'Invitado'): Promise<SessionResponse> => {
    // Para simplificar sin backend real si la petición falla
    try {
        const res = await fetch(`${API_BASE_URL}/chat/session`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ clientName, channel: 'web' }),
        });
        if (!res.ok) throw new Error('Error creating session');
        return res.json();
    } catch(e) {
        // mock return if backend not ready
        return { sessionId: 'mock-session-id', createdAt: new Date().toISOString() };
    }
  },
  sendMessage: async (sessionId: string, message: string): Promise<MessageResponse> => {
    try {
        const res = await fetch(`${API_BASE_URL}/chat/message`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sessionId, message }),
        });
        if (!res.ok) throw new Error('Error sending message');
        return res.json();
    } catch(e) {
        // mock return
        return {
            messageId: Math.random().toString(),
            response: "Respuesta mock del bot. Backend no está conectado aún.",
            proforma: null,
            hasQuote: false
        }
    }
  },
  getQuote: async (sessionId: string): Promise<Quote> => {
    const res = await fetch(`${API_BASE_URL}/chat/${sessionId}/quote`);
    if (!res.ok) throw new Error('Error fetching quote');
    return res.json();
  },
  downloadQuotePdf: async (quoteId: string): Promise<Blob> => {
    const res = await fetch(`${API_BASE_URL}/quotes/${quoteId}/pdf`);
    if (!res.ok) throw new Error('Error downloading pdf');
    return res.blob();
  }
};
