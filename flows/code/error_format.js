// mode: each
// Error workflow: one readable alert with the failing node, the message and a link.
const ev = $('On workflow error').first().json;
const e = ev.execution || {};
const w = ev.workflow || {};
const t = ev.trigger || {};
const node = e.lastNodeExecuted || t.error?.node?.name || 'unknown node';
const msg = e.error?.message || t.error?.message || 'no message';
return { json: { text: `:x: *${w.name || 'Workflow'}* failed at *${node}*\n${msg}\n${e.url || ''}`.trim(),
  workflow: w.name || null, node, message: msg, url: e.url || null, mode: e.mode || null } };
