// Active workflows that have not run inside their expected window. No failure, no error workflow alert:
// this is the only place such a stop shows up.
const cfg = $('Config').first().json;
const expect = JSON.parse(cfg.expected_hours_json || '{}');
const wfs = ($('Get active workflows').first().json.data || []).filter((w) => w.active);
const runs = $('Get recent executions').first().json.data || [];
const last = {};
for (const r of runs) { const t = r.startedAt || r.stoppedAt; if (t && (!last[r.workflowId] || t > last[r.workflowId])) last[r.workflowId] = t; }
const now = Date.now();
const stale = [];
for (const w of wfs) {
  const hours = expect[w.name];
  if (!hours) continue;
  const t = last[w.id] ? new Date(last[w.id]).getTime() : 0;
  if (now - t > hours * 3600000) stale.push(`${w.name}: last run ${t ? new Date(t).toISOString() : 'never'} (expected every ${hours}h)`);
}
return [{ json: { stale_count: stale.length, text: stale.length ? `:warning: Silent workflows\n${stale.join('\n')}` : '' } }];
