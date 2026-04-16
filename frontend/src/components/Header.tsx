import React from 'react';

export const Header: React.FC = () => {
  return (
    <header style={{
      padding: 'var(--spacing-md)',
      backgroundColor: 'var(--color-surface)',
      borderBottom: '1px solid rgba(255,255,255,0.1)',
      display: 'flex',
      alignItems: 'center',
      gap: 'var(--spacing-sm)'
    }}>
      <div style={{
        width: '32px',
        height: '32px',
        backgroundColor: 'var(--color-primary)',
        borderRadius: '50%',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontWeight: 'bold',
        fontSize: '18px'
      }}>F</div>
      <h1 style={{ margin: 0, fontSize: '1.2rem', color: 'var(--color-text)' }}>FerreBot</h1>
    </header>
  );
};
