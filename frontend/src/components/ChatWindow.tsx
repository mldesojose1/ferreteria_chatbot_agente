import React, { useContext, useState, useRef, useEffect } from 'react';
import { ChatContext } from '../context/ChatContext';
import { chatService } from '../services/chatService';
import { MessageBubble } from './MessageBubble';
import { QuoteCard } from './QuoteCard';
import { LoadingDots } from './LoadingDots';
import { Header } from './Header';

export const ChatWindow: React.FC = () => {
  const { messages, isLoading, currentQuote, sessionId, dispatch } = useContext(ChatContext);
  const [inputVal, setInputVal] = useState('');
  const endOfMessagesRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    endOfMessagesRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading, currentQuote]);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputVal.trim()) return;

    const userMessage = {
      id: Math.random().toString(),
      sessionId: sessionId || 'mock',
      role: 'user' as const,
      content: inputVal,
      timestamp: new Date().toISOString()
    };

    dispatch({ type: 'ADD_MESSAGE', payload: userMessage });
    setInputVal('');
    dispatch({ type: 'SET_LOADING', payload: true });

    try {
      let activeSessionId = sessionId;
      if (!activeSessionId) {
        const session = await chatService.createSession();
        activeSessionId = session.sessionId;
        dispatch({ type: 'SET_SESSION', payload: activeSessionId });
      }
      const response = await chatService.sendMessage(activeSessionId, userMessage.content);

      const assistantMessage = {
        id: response.messageId,
        sessionId: activeSessionId,
        role: 'assistant' as const,
        content: response.response,
        timestamp: new Date().toISOString()
      };

      dispatch({ type: 'ADD_MESSAGE', payload: assistantMessage });

      if (response.proforma) {
        dispatch({ type: 'SET_QUOTE', payload: response.proforma });
      }

    } catch (error) {
      const msg = error instanceof Error ? error.message : 'Error de comunicación con el servidor';
      dispatch({ type: 'SET_ERROR', payload: msg });
      dispatch({
        type: 'ADD_MESSAGE',
        payload: {
          id: Math.random().toString(),
          sessionId: sessionId || '',
          role: 'assistant' as const,
          content: `Error: ${msg}`,
          timestamp: new Date().toISOString(),
        },
      });
    } finally {
      dispatch({ type: 'SET_LOADING', payload: false });
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', maxWidth: '800px', margin: '0 auto', borderLeft: '1px solid #e0e0e0', borderRight: '1px solid #e0e0e0', backgroundColor: 'var(--color-bg)', boxShadow: '0 0 20px rgba(0,0,0,0.05)' }}>
      <Header />

      <div style={{ flex: 1, overflowY: 'auto', padding: 'var(--spacing-md)', display: 'flex', flexDirection: 'column' }}>
        {messages.map((msg, idx) => (
          <React.Fragment key={msg.id}>
            <MessageBubble message={msg} />
            {currentQuote && idx === messages.length - 1 && msg.role === 'assistant' && (
              <QuoteCard quote={currentQuote} />
            )}
          </React.Fragment>
        ))}
        {isLoading && <LoadingDots />}
        <div ref={endOfMessagesRef} />
      </div>

      <div style={{ padding: 'var(--spacing-md)', borderTop: '1px solid #e0e0e0', backgroundColor: 'var(--color-surface)', zIndex: 10 }}>
        <form onSubmit={handleSend} style={{ display: 'flex', gap: 'var(--spacing-sm)' }}>
          <input
            type="text"
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
            placeholder="Escribe tu mensaje..."
            style={{
              flex: 1,
              padding: 'var(--spacing-md)',
              borderRadius: 'var(--radius-lg)',
              border: '1px solid #d1d1d1',
              backgroundColor: 'var(--color-surface)',
              color: 'var(--color-text)',
              fontSize: '15px',
              outline: 'none',
              boxShadow: 'inset 0 1px 3px rgba(0,0,0,0.05)'
            }}
          />
          <button type="submit" className="btn btn-primary" disabled={isLoading} style={{ borderRadius: 'var(--radius-lg)' }}>
            Enviar
          </button>
        </form>
      </div>
    </div>
  );
};
