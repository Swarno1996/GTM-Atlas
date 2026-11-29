// mode: each
// One shape for every form, ad and chat source, plus the intake guard.
// A payload without an email and a company domain is rejected with 400 instead of travelling on.
const b = $json.body || $json;
const pick = (...keys) => { for (const k of keys) { const v = b[k] ?? b.fields?.[k]; if (v !== undefined && v !== null && String(v).trim() !== '') return String(v).trim(); } return ''; };
const email = pick('email', 'work_email', 'Email').toLowerCase();
let domain = pick('company_domain', 'website', 'domain').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
const FREE = ['gmail.com', 'googlemail.com', 'outlook.com', 'hotmail.com', 'yahoo.com', 'icloud.com', 'gmx.de', 'web.de', 't-online.de', 'proton.me'];
const emailDomain = email.split('@')[1] || '';
if (!domain && emailDomain && !FREE.includes(emailDomain)) domain = emailDomain;
const missing = [];
if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(email)) missing.push('email');
if (!domain) missing.push('company_domain');
const intent = pick('form', 'form_type', 'intent').toLowerCase() || 'contact';
return { json: {
  valid: missing.length === 0, missing,
  lead: { email, first_name: pick('first_name', 'firstname', 'name').split(' ')[0], last_name: pick('last_name', 'lastname'),
    title: pick('job_title', 'title'), phone: pick('phone'), company: pick('company', 'company_name'), domain,
    employees: Number(pick('employees', 'company_size').replace(/\D/g, '')) || null, country: pick('country').toUpperCase(),
    intent, message: pick('message', 'comments').slice(0, 2000), source: pick('utm_source', 'source') || 'website',
    free_email: FREE.includes(emailDomain) },
  received_at: new Date().toISOString() } };
