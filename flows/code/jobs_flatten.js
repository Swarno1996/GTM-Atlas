// Greenhouse, Lever and Ashby return different shapes. One row per matching job, same fields for all.
// Lever answers with a JSON array, which n8n splits into one item per job; pairing still points at the account.
const rx = new RegExp($('Config').first().json.persona_regex, 'i');
const out = [];
$input.all().forEach(({ json: r }, i) => {
  const acct = $('Get watched accounts').itemMatching(i).json;
  let jobs = [];
  if (acct.ats === 'greenhouse') jobs = (r.jobs || []).map((j) => ({ id: j.id, title: j.title, location: j.location?.name, url: j.absolute_url, updated: j.updated_at }));
  else if (acct.ats === 'lever') jobs = (Array.isArray(r) ? r : r.text ? [r] : []).map((j) => ({ id: j.id, title: j.text, location: j.categories?.location, url: j.hostedUrl, updated: j.createdAt ? new Date(j.createdAt).toISOString() : null }));
  else if (acct.ats === 'ashby') jobs = (r.jobs || []).map((j) => ({ id: j.id, title: j.title, location: j.location, url: j.jobUrl, updated: j.publishedAt }));
  for (const j of jobs) {
    if (!j.title || !rx.test(j.title)) continue;
    out.push({ json: { domain: acct.domain, company: acct.name, ats: acct.ats, board: acct.board_token, ...j,
      dedupe_key: `${acct.ats}:${acct.board_token}:${j.id}` } });
  }
});
return out;
