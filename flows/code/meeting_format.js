// mode: each
const a = $('Build context').item.json;
const b = $json.output || {};
const lines = [`*Prep: ${a.facts.name || a.email}* (${a.facts.company}) at ${a.start}`, `_${a.summary}_`,
  `*Why now:* ${b.why_now || 'n/a'}`, `*Who:* ${b.who || 'n/a'}`,
  ...(b.questions || []).map((q) => `- ${q}`), b.risks ? `*Watch:* ${b.risks}` : null,
  a.in_crm ? null : '_Not in the CRM yet._'].filter(Boolean);
return { json: { text: lines.join('\n'), event_id: a.event_id, email: a.email } };
