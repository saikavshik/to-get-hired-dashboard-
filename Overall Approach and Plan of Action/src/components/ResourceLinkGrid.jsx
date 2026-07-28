import React from 'react';

export function ResourceLinkGrid({ items = [], emptyLabel = 'No links loaded.' }) {
  if (!items.length) return <p className="sub">{emptyLabel}</p>;
  return (
    <div className="grid-2">
      {items.map((item) => (
        <a
          key={item.url}
          className="link-card"
          href={item.url}
          target="_blank"
          rel="noopener noreferrer"
        >
          <div>
            <strong>{item.name}</strong>
            {item.note && <span>{item.note}</span>}
            {item.category && !item.note && <span>{item.category}</span>}
          </div>
          <span>→</span>
        </a>
      ))}
    </div>
  );
}
