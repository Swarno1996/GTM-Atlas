// mode: each
// Decide the CRM writes before making any. Inputs: the Start item plus two HubSpot searches.
// mode = outbound: customers and accounts with open deals are skipped.
// mode = inbound: nothing is skipped, the existing owner is kept.
const start = $('Start').item.json;
const companies = $('Search company by domain').item.json.results || [];
const contacts = $('Search contact by email').item.json.results || [];
const supp = $('Check suppression').all().map((i) => i.json).filter((r) => r && r.key);
const norm = (d) => String(d || '').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
const domain = norm(start.company?.domain);
const email = String(start.contact?.email || '').toLowerCase();

const company = companies[0] || null;
const contact = contacts[0] || null;
const keys = [domain, email, contact ? `hubspot:${contact.id}` : null].filter(Boolean);
const suppressed = supp.find((r) => keys.includes(String(r.key).toLowerCase()));
const stage = company?.properties?.lifecyclestage || null;
const openDeals = Number(company?.properties?.hs_num_open_deals || 0);
let action = 'write';
let reason = null;
if (suppressed) { action = 'skip'; reason = `suppressed_${suppressed.kind || 'manual'}`; }
else if (start.mode !== 'inbound' && (['customer', 'evangelist'].includes(stage) || openDeals > 0)) { action = 'skip'; reason = 'customer_or_open_deal'; }
else if (!email) { action = 'skip'; reason = 'no_email'; }

return { json: { ...start, domain, email, action, reason,
  company_id: company?.id || null, create_company: action === 'write' && !company,
  contact_id: contact?.id || null, contact_exists: !!contact,
  owner_id: contact?.properties?.hubspot_owner_id || company?.properties?.hubspot_owner_id || start.owner_id || null } };
