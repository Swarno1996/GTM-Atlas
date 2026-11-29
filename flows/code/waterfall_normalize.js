// mode: each
// Shared by every provider step of the enrichment waterfall.
// Reads the provider response in $json, keeps the contact state that entered this provider step,
// and says whether this provider produced a usable email or phone.
const PROVIDER = __PROVIDER__;
const start = $(__STATE_NODE__).item.json;
const r = $json || {};
const prev = start.attempts || [];

// Response shapes checked against the vendor docs in Nov 2026 (Hunter v2, Prospeo enrich-person, Lusha person v2).
// Masked values (with *) and numbers flagged do-not-call are never used.
function pick(provider, r) {
  const clean = (v) => (typeof v === 'string' && !v.includes('*') ? v : null);
  if (provider === 'hunter') return { email: clean(r.data?.email), phone: null };
  if (provider === 'prospeo') {
    const p = r.person || {};
    return { email: p.email?.status === 'VERIFIED' && p.email?.revealed !== false ? clean(p.email.email) : null,
      phone: p.mobile?.revealed === true ? clean(p.mobile.mobile) : null };
  }
  if (provider === 'lusha') {
    const c = r.contact?.data || {};
    const mail = (c.emailAddresses || []).find((e) => (e.emailType || e.type) !== 'private') || {};
    const tel = (c.phoneNumbers || []).find((t) => t.doNotCall !== true) || {};
    return { email: clean(mail.address || mail.email), phone: clean(tel.number) };
  }
  return { email: clean(r.email), phone: clean(r.phone) };
}

const got = pick(PROVIDER, r);
const emailOk = typeof got.email === 'string' && /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(got.email);
const phone = got.phone ? String(got.phone).replace(/[^\d+]/g, '') : null;
const phoneOk = !!phone && /^\+?\d{8,15}$/.test(phone);
const attempt = { provider: PROVIDER, email: emailOk, phone: phoneOk, error: r.error ? String(r.error.message || r.error).slice(0, 120) : null };
return { json: { ...start, attempts: [...prev, attempt],
  email: start.email || (emailOk ? got.email.toLowerCase() : null),
  phone: start.phone || (phoneOk ? phone : null),
  email_source: start.email_source || (emailOk ? PROVIDER : null),
  phone_source: start.phone_source || (phoneOk ? PROVIDER : null),
  found: !!(start.email || emailOk) && (!start.need_phone || !!(start.phone || phoneOk)) } };
