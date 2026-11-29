// mode: each
// Join point after the optional company create: carry the plan on with the company id.
const plan = $('Plan writes').item.json;
return { json: { ...plan, company_id: $json.id || plan.company_id || null } };
