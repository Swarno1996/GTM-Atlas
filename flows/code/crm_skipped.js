// mode: each
// Same answer shape as Result, for the path that writes nothing.
const plan = $json;
return { json: { action: plan.action, reason: plan.reason, domain: plan.domain, email: plan.email,
  company_id: plan.company_id, contact_id: plan.contact_id, contact_created: false, owner_id: plan.owner_id } };
