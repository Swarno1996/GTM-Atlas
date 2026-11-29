// Plan every CRM write for one call outcome. One generic HTTP node applies the plan,
// so the logic stays testable and a dry run is one flag.
const cfg = $('Config').first().json;
const base = 'https://api.hubapi.com';
const maxAttempts = Number(cfg.max_attempts || 3);
const out = [];
for (const { json: c } of $('Ignore repeated call ids').all()) {
function nextBusinessDay(d, hour = 9) {
  const x = new Date(d); x.setUTCDate(x.getUTCDate() + 1);
  while ([0, 6].includes(x.getUTCDay())) x.setUTCDate(x.getUTCDate() + 1);
  x.setUTCHours(hour - 1, 0, 0, 0); return x;
}
const note = { method: 'POST', url: `${base}/crm/v3/objects/notes`, body: {
  properties: { hs_timestamp: c.received_at, hs_note_body: `Call ${c.call_id}: ${c.outcome}${c.agent ? ' by ' + c.agent : ''}. ${c.notes}`.trim() },
  associations: [{ to: { id: c.contact_id }, types: [{ associationCategory: 'HUBSPOT_DEFINED', associationTypeId: 202 }] }] } };
const task = (subject, due, priority = 'MEDIUM') => ({ method: 'POST', url: `${base}/crm/v3/objects/tasks`, body: {
  properties: { hs_task_subject: subject, hs_timestamp: new Date(due).toISOString(), hs_task_priority: priority, hs_task_type: 'CALL', hs_task_status: 'NOT_STARTED' },
  associations: [{ to: { id: c.contact_id }, types: [{ associationCategory: 'HUBSPOT_DEFINED', associationTypeId: 204 }] }] } });
const patch = (props) => ({ method: 'PATCH', url: `${base}/crm/v3/objects/contacts/${c.contact_id}`, body: { properties: props } });
const ops = [note];
let side = null;
switch (c.outcome) {
  case 'meeting_booked': ops.push(patch({ hs_lead_status: 'OPEN_DEAL' }), task('Prepare meeting', Date.now() + 3600000, 'HIGH')); side = 'notify'; break;
  case 'not_interested': ops.push(patch({ hs_lead_status: 'UNQUALIFIED' })); break;
  case 'no_answer': if (c.attempt < maxAttempts) ops.push(task(`Call attempt ${c.attempt + 1}`, nextBusinessDay(Date.now()))); else ops.push(patch({ hs_lead_status: 'ATTEMPTED_TO_CONTACT' })); break;
  case 'callback': ops.push(task('Callback requested', c.callback_at || nextBusinessDay(Date.now()), 'HIGH')); break;
  case 'wrong_number': ops.push(patch({ phone: '' }), task('Find a working number', nextBusinessDay(Date.now()), 'LOW')); break;
  case 'do_not_call': ops.push(patch({ phone: '', hs_lead_status: 'UNQUALIFIED' })); side = 'suppress'; break;
}
ops.forEach((op, i) => out.push({ json: { ...op, op_index: i, call_id: c.call_id, contact_id: c.contact_id, outcome: c.outcome, side_effect: i === 0 ? side : null } }));
}
return out;
