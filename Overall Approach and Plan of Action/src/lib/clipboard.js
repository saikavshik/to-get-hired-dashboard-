export function normalizePhoneDigits(phone) {
  return String(phone ?? '').replace(/\D/g, '');
}

export function whatsAppUrl(phone) {
  const digits = normalizePhoneDigits(phone);
  if (!digits) return null;
  return `https://wa.me/${digits}`;
}

export async function copyToClipboard(text, showToast) {
  try {
    await navigator.clipboard.writeText(text);
    if (showToast) {
      showToast('Copied — paste on phone if Link to Windows is enabled');
    }
    return true;
  } catch {
    if (showToast) showToast('Copy failed — select and copy manually', 'error');
    return false;
  }
}

export function formatContactLine(contact) {
  const phone = contact.phones?.[0] ? `+${normalizePhoneDigits(contact.phones[0])}` : '';
  const parts = [contact.name, phone, contact.context || contact.notes].filter(Boolean);
  return parts.join(' · ');
}
