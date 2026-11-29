// mode: each
// Compare where the champion works now with where they worked at the last check.
const row = $('Get champions').item.json;
const p = $json.data || $json;
const norm = (d) => String(d || '').toLowerCase().replace(/^https?:\/\//, '').replace(/^www\./, '').split('/')[0];
const nowDomain = norm(p.job_company_website || p.company_domain || p.current_company_domain);
const nowTitle = p.job_title || p.title || '';
const was = norm(row.last_company_domain);
let change = 'unknown';
if (nowDomain && was && nowDomain === was) change = row.last_title && nowTitle && row.last_title.toLowerCase() !== nowTitle.toLowerCase() ? 'new_title' : 'same';
else if (nowDomain && was) change = 'moved';
else if (!nowDomain && $json.status === 404) change = 'not_found';
return { json: { ...row, current_company_domain: nowDomain || null, current_company_name: p.job_company_name || null,
  current_title: nowTitle || null, change, checked_at: new Date().toISOString() } };
