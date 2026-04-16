import React from 'react';

export const LoadingDots: React.FC = () => {
  return (
    <div style={{ display: 'flex', gap: '4px', padding: 'var(--spacing-sm) 0' }}>
      <div className="spinner" style={{ width: '8px', height: '8px', borderLeftColor: 'transparent', backgroundColor: 'var(--color-text-muted)', animationDelay: '0s' }}></div>
      <div className="spinner" style={{ width: '8px', height: '8px', borderLeftColor: 'transparent', backgroundColor: 'var(--color-text-muted)', animationDelay: '0.2s' }}></div>
      <div className="spinner" style={{ width: '8px', height: '8px', borderLeftColor: 'transparent', backgroundColor: 'var(--color-text-muted)', animationDelay: '0.4s' }}></div>
    </div>
  );
};
