import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

export const Header: React.FC = () => {
  const navigate = useNavigate();

  return (
    <header style={{
      padding: 'var(--spacing-md) var(--spacing-lg)',
      backgroundColor: 'var(--color-surface)',
      borderBottom: '1px solid #e0e0e0',
      display: 'flex',
      alignItems: 'center',
      gap: 'var(--spacing-md)',
      boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
    }}>
      <button
        onClick={() => navigate('/')}
        style={{
          background: 'none', border: 'none', cursor: 'pointer',
          display: 'flex', alignItems: 'center', color: 'var(--color-text)'
        }}
      >
        <ArrowLeft size={24} />
      </button>

      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '6px'
      }}>
        <div style={{ fontSize: '1.2rem', lineHeight: '1.1', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ color: '#d12128', fontWeight: 800, textTransform: 'uppercase' }}>Ferretería</span>
          <span style={{ color: '#333', fontWeight: 800, fontSize: '1.4rem' }}>VALENTINO</span>
        </div>
      </div>

      <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '8px' }}>
        <span style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)', fontWeight: 600 }}>Asistente Virtual</span>
        <div style={{ width: 8, height: 8, backgroundColor: 'var(--color-accent)', borderRadius: '50%' }}></div>
      </div>
    </header>
  );
};
