// One email for all competitors: what changed first, then the current picture, with sources.
const rows = $input.all().map((i) => i.json);
const our = $('Config').first().json.our_company;
const esc = (s) => String(s ?? '').replace(/[<>&]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;' }[c]));
const changed = rows.filter((i) => i.changed_fields.length);
let html = `<h2>Competitor brief for ${esc(our)}</h2>`;
html += changed.length ? `<h3>Changed since last run</h3><ul>${changed.map((i) => `<li><b>${esc(i.name)}</b>: ${i.changed_fields.join(', ')}</li>`).join('')}</ul>` : '<p>No changes since the last run.</p>';
for (const i of rows) {
  const s = i.snapshot || {};
  html += `<h3>${esc(i.name)}</h3><p><b>Positioning:</b> ${esc(s.positioning)}<br><b>Pricing:</b> ${esc(s.pricing)}<br><b>Recent:</b> ${esc([].concat(s.recent_launches || []).join('; '))}<br><b>Where we win:</b> ${esc(s.where_we_win)}</p>`;
  if (i.citations.length) html += `<p style="font-size:12px">Sources: ${i.citations.slice(0, 5).map((u) => `<a href="${esc(u)}">${esc(String(u).replace(/^https?:\/\//, '').slice(0, 40))}</a>`).join(' · ')}</p>`;
}
return [{ json: { subject: `Competitor brief: ${changed.length} changed of ${rows.length}`, html } }];
