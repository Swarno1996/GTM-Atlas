// mode: each
// Final answer of the CRM guard, the same shape for every caller.
const plan = $('Plan writes').item.json;
const r = $('Upsert contact').item.json || {};
const contact = (r.results && r.results[0]) || {};
return { json: { action: plan.action, reason: plan.reason, domain: plan.domain, email: plan.email,
  company_id: plan.company_id || $('Company id').item.json.company_id || null,
  contact_id: contact.id || plan.contact_id || null,
  contact_created: contact.new === true || (!plan.contact_exists && !!contact.id),
  owner_id: plan.owner_id } };
