export function ContactCard({ contact }) {
  const statusClass = contact.status === 'active' ? 'badge-active' : 'badge-pending';
  return (
    <div className="contact-card">
      <div className="name">{contact.name}</div>
      <div className="rel">{contact.relationship}</div>
      <span className={`badge ${statusClass}`}>
        {contact.status === 'active' ? 'CONSULTING' : 'YET TO TALK'}
      </span>
      {contact.nextAction && (
        <p style={{ marginTop: '0.5rem', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          Next: {contact.nextAction}
        </p>
      )}
      {contact.notes && (
        <p style={{ marginTop: '0.25rem', fontSize: '0.75rem', color: 'var(--text-tertiary)' }}>
          {contact.notes}
        </p>
      )}
    </div>
  );
}
