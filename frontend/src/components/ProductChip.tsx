import React from 'react';

interface Props {
  productName: string;
  onClick: (product: string) => void;
}

export const ProductChip: React.FC<Props> = ({ productName, onClick }) => {
  return (
    <div 
      className="tag"
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        marginRight: 'var(--spacing-sm)',
        marginBottom: 'var(--spacing-sm)',
        cursor: 'pointer',
        border: '1px solid var(--color-surface)',
        transition: 'background-color 0.2s',
      }}
      onClick={() => onClick(productName)}
      onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--color-surface)'}
      onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'var(--color-secondary)'}
    >
      {productName}
    </div>
  );
};
