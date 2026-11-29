// mode: each
// After verification. Only verified or accept_all emails leave the waterfall.
// Never invent an email: a contact without a verified address returns email = null.
const c = $('Collect result').item.json;
const v = $json || {};
const status = v.result || (c.email ? 'unverified' : 'none');
const cfg = $('Config').first().json;
const keep = ['valid'].concat(cfg.accept_catch_all === 'true' ? ['catchall'] : [], cfg.require_verification === 'false' ? ['unverified'] : []);
const email = c.email && keep.includes(status) ? c.email : null;
return { json: { ...c, email, email_status: status, callable: !!c.phone,
  outcome: email || c.phone ? 'enriched' : 'not_found' } };
