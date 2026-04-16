import React from 'react';
import type { Quote } from '../types';

interface Props {
  quote: Quote;
}

export const QuoteCard: React.FC<Props> = ({ quote }) => {
  return (
    <div className="card" style={{ marginBottom: 'var(--spacing-md)', border: '1px solid var(--color-primary)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 'var(--spacing-md)' }}>
        <h3 style={{ margin: 0, color: 'var(--color-primary)' }}>Proforma: {quote.tipo_proyecto}</h3>
        <span className="badge">Estimado</span>
      </div>
      
      {quote.descripcion && <p style={{ fontSize: '0.9rem', color: 'var(--color-text-muted)' }}>{quote.descripcion}</p>}

      <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: 'var(--spacing-md)' }}>
        <thead>
          <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', textAlign: 'left' }}>
            <th style={{ padding: 'var(--spacing-sm) 0' }}>Producto</th>
            <th style={{ padding: 'var(--spacing-sm) 0' }}>Cant.</th>
            <th style={{ padding: 'var(--spacing-sm) 0', textAlign: 'right' }}>Subtotal</th>
          </tr>
        </thead>
        <tbody>
          {quote.items.map((item, i) => (
            <tr key={i} style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
              <td style={{ padding: 'var(--spacing-sm) 0', fontSize: '0.9rem' }}>
                <div>{item.nombre}</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)' }}>{item.codigo}</div>
              </td>
              <td style={{ padding: 'var(--spacing-sm) 0', fontSize: '0.9rem' }}>{item.cantidad} {item.unidad}</td>
              <td style={{ padding: 'var(--spacing-sm) 0', textAlign: 'right', fontSize: '0.9rem' }}>S/ {item.subtotal.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '4px', borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: 'var(--spacing-sm)' }}>
        <div style={{ fontSize: '0.9rem' }}>Subtotal: S/ {quote.subtotal.toFixed(2)}</div>
        <div style={{ fontSize: '0.9rem' }}>IGV (18%): S/ {quote.igv.toFixed(2)}</div>
        <div style={{ fontWeight: 'bold', fontSize: '1.2rem', color: 'var(--color-accent)' }}>Total: S/ {quote.total.toFixed(2)}</div>
      </div>

      <div style={{ marginTop: 'var(--spacing-md)', padding: 'var(--spacing-sm)', backgroundColor: 'rgba(255,255,255,0.05)', borderRadius: 'var(--radius-sm)', fontSize: '0.85rem' }}>
        {quote.mensaje_comercial}
      </div>

      {quote.pdfUrl && (
        <a href={quote.pdfUrl} target="_blank" rel="noopener noreferrer" style={{ display: 'block', marginTop: 'var(--spacing-md)', textDecoration: 'none' }}>
            <button className="btn btn-secondary" style={{ width: '100%' }}>Descargar PDF</button>
        </a>
      )}
    </div>
  );
};
