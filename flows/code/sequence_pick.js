// Decide what to send this run. State lives in the data table, never in a waiting execution,
// so a reply, an unsubscribe or a suppression added an hour ago is always seen before the next send.
const cfg = $('Config').first().json;
const steps = JSON.parse(cfg.steps_json);
const now = new Date(cfg.now || Date.now());
const cap = Number(cfg.max_sends_per_run || 50);
const suppressed = new Set($('Get suppression list').all().map((i) => String(i.json.key || '').toLowerCase()).filter(Boolean));
const rows = $('Get due contacts').all().map((i) => i.json).filter((r) => r && r.contact_key);
const fill = (t, r) => t.replace(/\{\{\s*(\w+)\s*\}\}/g, (_, k) => r[k] ?? '');
const out = [];
let sends = 0;
for (const r of rows) {
  if (r.status !== 'active' || new Date(r.next_due_at) > now) continue;
  const email = String(r.email || '').toLowerCase();
  const domain = email.split('@')[1] || '';
  if (suppressed.has(email) || suppressed.has(domain)) { out.push({ json: { ...r, action: 'suppress' } }); continue; }
  const idx = Number(r.step || 0);
  const step = steps[idx];
  if (!step) { out.push({ json: { ...r, action: 'complete' } }); continue; }
  if (sends >= cap) break;
  sends += 1;
  const next = steps[idx + 1];
  const threaded = idx > 0 && step.thread && r.last_message_id;
  out.push({ json: { ...r, action: threaded ? 'send_followup' : 'send_first', step_index: idx,
    subject: threaded ? '' : fill(step.subject || steps[0].subject, r),
    body: fill(step.body, r) + (cfg.footer ? `\n\n${cfg.footer}` : ''),
    next_step: idx + 1,
    next_due_at: next ? new Date(now.getTime() + next.delay_days * 86400000).toISOString() : null } });
}
return out;
