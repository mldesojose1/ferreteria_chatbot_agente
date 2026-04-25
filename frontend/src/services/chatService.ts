import type { SessionResponse, MessageResponse, Quote } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

export const chatService = {
  createSession: async (clientName: string = 'Invitado'): Promise<SessionResponse> => {
    const res = await fetch(`${API_BASE_URL}/chat/session`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ clientName, channel: 'web' }),
    });
    if (!res.ok) throw new Error(`Error creating session: ${res.status} ${res.statusText}`);
    return res.json();
  },
  sendMessage: async (sessionId: string, message: string): Promise<MessageResponse> => {
    const res = await fetch(`${API_BASE_URL}/chat/message`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sessionId, message }),
    });
    if (!res.ok) {
      const body = await res.json().catch(() => null);
      const detail = body?.message || body?.error || `${res.status} ${res.statusText}`;
      throw new Error(detail);
    }
    return res.json();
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
