import React from 'react';
import type { ChatMessage } from '../types';

interface Props {
  message: ChatMessage;
}

export const MessageBubble: React.FC<Props> = ({ message }) => {
  const isUser = message.role === 'user';
  
  return (
    <div style={{
      display: 'flex',
      justifyContent: isUser ? 'flex-end' : 'flex-start',
      marginBottom: 'var(--spacing-md)',
      animation: 'slideUp 0.3s ease-out'
    }}>
      <div style={{
        maxWidth: '80%',
        padding: 'var(--spacing-md)',
        borderRadius: 'var(--radius-md)',
        backgroundColor: isUser ? 'var(--color-primary)' : 'var(--color-surface)',
        color: isUser ? 'white' : 'var(--color-text)',
        borderBottomRightRadius: isUser ? '0' : 'var(--radius-md)',
        borderBottomLeftRadius: isUser ? 'var(--radius-md)' : '0',
        whiteSpace: 'pre-wrap'
      }}>
        {message.content}
        <div style={{
          fontSize: '0.7rem',
          opacity: 0.7,
          marginTop: 'var(--spacing-sm)',
          textAlign: isUser ? 'right' : 'left'
        }}>
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  );
};
