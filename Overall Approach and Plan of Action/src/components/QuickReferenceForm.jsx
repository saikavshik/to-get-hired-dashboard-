import { useState } from 'react';
import { useToast } from '../context/ToastContext';
import { postReference } from '../lib/api';

const EMPTY = {
  name: '',
  phone: '',
  source: 'manual',
  tier: 'primary',
  context: '',
  lastTalk: '',
  valueToUs: '',
  sourceLink: '',
};

function slugId(name, phone) {
  const base = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 40);
  const digits = phone.replace(/\D/g, '').slice(-6);
  return `${base || 'contact'}-${digits || crypto.randomUUID().slice(0, 8)}`;
}

export default function QuickReferenceForm({ onSaved }) {
  const { showToast } = useToast();
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);

  const set = (field, value) => setForm((f) => ({ ...f, [field]: value }));

  const clear = () => setForm(EMPTY);

  const save = async () => {
    if (!form.name.trim()) {
      showToast('Contact name is required', 'error');
      return;
    }
    setSaving(true);
    const phoneDigits = form.phone.replace(/\D/g, '');
    const contact = {
      id: slugId(form.name, phoneDigits),
      name: form.name.trim(),
      relationship: form.context.trim() || 'Manual entry',
      tier: form.tier,
      status: form.tier === 'primary' ? 'active' : 'pending',
      phones: phoneDigits ? [phoneDigits] : [],
      emails: [],
      urls: form.sourceLink.trim() ? [form.sourceLink.trim()] : [],
      organization: '',
      title: '',
      lastTouch: form.lastTalk.trim(),
      lastTalk: form.lastTalk.trim(),
      context: form.context.trim(),
      valueToUs: form.valueToUs.trim(),
      notes: form.valueToUs.trim(),
      source: form.source,
      sourceFiles: [],
      companiesReached: [],
      nextAction: 'Follow up from quick-add',
    };
    await postReference(contact);
    showToast(`Saved ${contact.name}`);
    clear();
    onSaved?.(contact);
    setSaving(false);
  };

  return (
    <div className="quick-ref-form panel sticky-quick-ref">
      <h2>Quick Add Reference</h2>
      <p className="sub">Add at the top — phone, source, tier, context, last talk, value to us, links</p>
      <div className="quick-ref-grid">
        <label>
          Contact name *
          <input value={form.name} onChange={(e) => set('name', e.target.value)} placeholder="Full name" />
        </label>
        <label>
          Phone number
          <input value={form.phone} onChange={(e) => set('phone', e.target.value)} placeholder="+91 …" />
        </label>
        <label>
          Source
          <select value={form.source} onChange={(e) => set('source', e.target.value)}>
            <option value="manual">Manual</option>
            <option value="whatsapp-vcard">WhatsApp</option>
            <option value="linkedin">LinkedIn</option>
            <option value="referral">Referral</option>
            <option value="whatsapp-chat">Chat export</option>
          </select>
        </label>
        <label>
          Tier
          <select value={form.tier} onChange={(e) => set('tier', e.target.value)}>
            <option value="primary">Primary</option>
            <option value="secondary">Secondary</option>
          </select>
        </label>
        <label className="span-2">
          Context
          <input value={form.context} onChange={(e) => set('context', e.target.value)} placeholder="How we know them" />
        </label>
        <label>
          Last talk
          <input value={form.lastTalk} onChange={(e) => set('lastTalk', e.target.value)} placeholder="Date + summary" />
        </label>
        <label className="span-2">
          What they can do for us
          <input value={form.valueToUs} onChange={(e) => set('valueToUs', e.target.value)} placeholder="Intro, referral, HR connect…" />
        </label>
        <label className="span-2">
          Source link (LinkedIn / URL)
          <input value={form.sourceLink} onChange={(e) => set('sourceLink', e.target.value)} placeholder="https://linkedin.com/in/…" />
        </label>
      </div>
      <div className="btn-row">
        <button type="button" className="btn btn-primary" onClick={save} disabled={saving}>
          {saving ? 'Saving…' : 'Save contact'}
        </button>
        <button type="button" className="btn btn-ghost" onClick={clear}>Clear</button>
      </div>
    </div>
  );
}
