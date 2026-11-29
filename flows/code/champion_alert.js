// mode: each
// Build the alert for a moved champion: the new company is a door, the old account is a risk.
const c = $('Detect change').item.json;
const hit = ($json.results || [])[0] || null;
const stage = hit?.properties?.lifecyclestage || 'not in CRM';
const where = hit ? `${hit.properties?.name || c.current_company_domain} (${stage})` : `${c.current_company_domain} (not in CRM)`;
return { json: { ...c, new_company_id: hit?.id || null, new_company_stage: stage,
  owner_id: hit?.properties?.hubspot_owner_id || c.account_owner_id || null,
  text: `Champion moved: ${c.name} left ${c.last_company_domain} and is now ${c.current_title || 'at'} ${where}.\n`
    + `Open door: reach out at the new company. Risk: re-thread ${c.last_company_domain}, the champion is gone.` } };
