// mode: each
// Contract guard for dialer webhooks. An unknown status throws, so the error workflow alerts
// instead of a silent wrong write. Adapt STATUS to your dialer campaign.
const STATUS = {
  meeting_booked: 'meeting_booked', termin: 'meeting_booked', appointment: 'meeting_booked',
  not_interested: 'not_interested', kein_interesse: 'not_interested',
  no_answer: 'no_answer', nicht_erreicht: 'no_answer', busy: 'no_answer', voicemail: 'no_answer',
  callback: 'callback', wiedervorlage: 'callback',
  wrong_number: 'wrong_number', falsche_nummer: 'wrong_number',
  do_not_call: 'do_not_call', sperre: 'do_not_call',
};
const b = $json.body || $json;
const raw = String(b.status ?? b.$status ?? b.outcome ?? '').toLowerCase().trim();
const outcome = STATUS[raw];
const contactId = String(b.crm_contact_id ?? b.contact_id ?? '').trim();
const callId = String(b.call_id ?? b.$call_id ?? '').trim();
if (!outcome || !contactId || !callId) {
  throw new Error(`Call outcome contract broken: status=${raw || '(empty)'} contact=${contactId || '(empty)'} call=${callId || '(empty)'}`);
}
return { json: { call_id: callId, contact_id: contactId, outcome, raw_status: raw,
  attempt: Number(b.attempt || b.$attempt || 1), callback_at: b.callback_at || null,
  agent: b.agent || b.$agent || null, notes: String(b.notes || '').slice(0, 2000), received_at: new Date().toISOString() } };
