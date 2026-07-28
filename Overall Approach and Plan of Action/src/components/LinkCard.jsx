export function LinkCard({ href, title, desc, external }) {
  return (
    <a
      className="link-card"
      href={href}
      target={external ? '_blank' : undefined}
      rel={external ? 'noopener noreferrer' : undefined}
    >
      <div>
        <strong>{title}</strong>
        {desc && <div><span>{desc}</span></div>}
      </div>
      <span>→</span>
    </a>
  );
}
