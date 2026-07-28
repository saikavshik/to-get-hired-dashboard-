import { useToast } from '../context/ToastContext';
import { copyToClipboard, formatContactLine, normalizePhoneDigits, whatsAppUrl } from '../lib/clipboard';

function EditableField({ value, onChange, onBlur, placeholder, multiline = false }) {
  if (multiline) {
    return (
      <textarea
        className="ref-inline-input"
        value={value ?? ''}
        onChange={(e) => onChange(e.target.value)}
        onBlur={onBlur}
        placeholder={placeholder}
        rows={2}
      />
    );
  }
  return (
    <input
      className="ref-inline-input"
      value={value ?? ''}
      onChange={(e) => onChange(e.target.value)}
      onBlur={onBlur}
      placeholder={placeholder}
    />
  );
}

function PhoneActions({ contact, phone, onPhoneChange }) {
  const { showToast } = useToast();
  const digits = normalizePhoneDigits(phone);
  const wa = whatsAppUrl(digits);

  return (
    <div className="ref-phone-row">
      <EditableField
        value={phone ? (phone.startsWith('+') ? phone : `+${digits}`) : ''}
        onChange={(v) => onPhoneChange(normalizePhoneDigits(v))}
        placeholder="+91 phone"
      />
      <div className="ref-action-btns">
        {digits && (
          <>
            <button type="button" className="btn btn-ghost btn-icon" onClick={() => copyToClipboard(digits, showToast)} title="Copy number">
              Copy
            </button>
            <button
              type="button"
              className="btn btn-ghost btn-icon"
              onClick={() => copyToClipboard(formatContactLine(contact), showToast)}
              title="Copy full line"
            >
              Copy line
            </button>
            {wa && (
              <a className="btn btn-primary btn-icon" href={wa} target="_blank" rel="noopener noreferrer">
                WhatsApp
              </a>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default function EditableReferenceTable({ contacts, tier, onMove, onFieldPatch }) {
  const { showToast } = useToast();

  if (!contacts.length) {
    return <div className="empty-state">No contacts match this search.</div>;
  }

  const saveField = (id, patch, localOnly = false) => {
    onFieldPatch?.(id, patch);
    if (!localOnly) {
      showToast('Saved');
    }
  };

  return (
    <div className="table-wrap reference-table-wrap">
      <table className="reference-table editable-ref-table">
        <thead>
          <tr>
            <th>Contact</th>
            <th>Context / Value</th>
            <th>Last talk</th>
            <th>Phone & actions</th>
            <th>Source links</th>
            <th>Tier</th>
          </tr>
        </thead>
        <tbody>
          {contacts.map((contact) => {
            const phone = contact.phones?.[0] ?? '';
            const url = contact.urls?.[0] ?? '';
            return (
              <tr key={contact.id} className="ref-row zebra">
                <td>
                  <EditableField
                    value={contact.name}
                    onChange={(v) => saveField(contact.id, { name: v }, true)}
                    placeholder="Name"
                  />
                  <EditableField
                    value={contact.organization}
                    onChange={(v) => saveField(contact.id, { organization: v }, true)}
                    placeholder="Organization"
                  />
                  <EditableField
                    value={contact.title}
                    onChange={(v) => saveField(contact.id, { title: v }, true)}
                    placeholder="Title / role"
                  />
                </td>
                <td>
                  <EditableField
                    value={contact.context ?? contact.notes}
                    onChange={(v) => saveField(contact.id, { context: v, notes: v }, true)}
                    placeholder="Context — how we know them"
                    multiline
                  />
                  <EditableField
                    value={contact.valueToUs}
                    onChange={(v) => saveField(contact.id, { valueToUs: v }, true)}
                    placeholder="What they can do for us"
                    multiline
                  />
                </td>
                <td>
                  <EditableField
                    value={contact.lastTalk ?? contact.lastTouch}
                    onChange={(v) => saveField(contact.id, { lastTalk: v, lastTouch: v }, true)}
                    placeholder="Last conversation"
                    multiline
                  />
                </td>
                <td>
                  <PhoneActions
                    contact={contact}
                    phone={phone}
                    onPhoneChange={(digits) => saveField(contact.id, { phones: digits ? [digits] : [] }, true)}
                  />
                  <EditableField
                    value={contact.emails?.[0]}
                    onChange={(v) => saveField(contact.id, { emails: v ? [v] : [] }, true)}
                    placeholder="Email"
                  />
                </td>
                <td>
                  <EditableField
                    value={url}
                    onChange={(v) => saveField(contact.id, { urls: v ? [v] : [] }, true)}
                    placeholder="LinkedIn or URL"
                  />
                  {url && (
                    <a className="reference-link" href={url} target="_blank" rel="noopener noreferrer">
                      Open link
                    </a>
                  )}
                  <span className="source-pill">{contact.source ?? 'manual'}</span>
                </td>
                <td className="ref-tier-cell">
                  <span className={`badge reference-tier-badge ${tier}`}>{tier.toUpperCase()}</span>
                  <button
                    type="button"
                    className="btn btn-primary reference-move-btn"
                    onClick={() => onMove(contact.id, tier === 'primary' ? 'secondary' : 'primary')}
                  >
                    {tier === 'primary' ? '↓ Secondary' : '↑ Primary'}
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
