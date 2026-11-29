// mode: each
// New state for the row after this run's action. One update node writes it.
const p = $('Pick sends').item.json;
const nowIso = new Date().toISOString();
if (p.action === 'suppress') return { json: { contact_key: p.contact_key, status: 'stopped_suppressed', updated_at: nowIso } };
if (p.action === 'complete') return { json: { contact_key: p.contact_key, status: 'completed', updated_at: nowIso } };
const msgId = $json.id || $json.messageId || null;
return { json: { contact_key: p.contact_key, step: p.next_step,
  status: p.next_due_at ? 'active' : 'completed', next_due_at: p.next_due_at || nowIso,
  last_sent_at: nowIso, thread_id: $json.threadId || p.thread_id || null, last_message_id: msgId, updated_at: nowIso } };
