// mode: each
// Tier the inbound lead and choose the owner. Intent beats fit for inbound:
// a demo request from a fitting company is hot; a free email address never is.
// One webhook call carries one lead, so first() is the lead of this execution.
const cfg = $('Config').first().json;
const lead = $('Normalize and guard').first().json.lead;
const crm = $json;
const reps = String(cfg.owner_ids || '').split(',').map((s) => s.trim()).filter(Boolean);
const hotIntents = String(cfg.hot_intents || 'demo,pricing,trial').split(',');
let fit = 0;
if (lead.employees >= Number(cfg.min_employees || 0)) fit += 1;
if (!cfg.countries || String(cfg.countries).split(',').includes(lead.country)) fit += 1;
if (lead.title && /(head|vp|director|chief|c[eo]o|lead|leiter)/i.test(lead.title)) fit += 1;
const hotIntent = hotIntents.includes(lead.intent);
const tier = lead.free_email ? 'cold' : hotIntent && fit >= 2 ? 'hot' : hotIntent || fit >= 2 ? 'warm' : 'cold';
const hash = [...lead.email].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);
const owner = crm.owner_id || (reps.length ? reps[hash % reps.length] : null);
const slaMinutes = { hot: 15, warm: 240, cold: null }[tier];
return { json: { ...lead, tier, fit_points: fit, owner_id: owner, contact_id: crm.contact_id, company_id: crm.company_id,
  crm_action: crm.action, crm_reason: crm.reason,
  task_due: slaMinutes ? new Date(Date.now() + slaMinutes * 60000).toISOString() : null } };
