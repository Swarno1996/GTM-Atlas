// mode: each
// Strip quoted history and signatures, and catch auto replies from headers before any model runs.
const m = $('Watch replies').item.json;
const headers = Object.fromEntries((m.payload?.headers || []).map((h) => [h.name.toLowerCase(), h.value]));
const auto = /auto-(replied|generated)/i.test(headers['auto-submitted'] || '') || !!headers['x-autoreply'] || !!headers['x-autorespond']
  || /^(automatic reply|auto(matische)? ?(antwort|reply)|out of (the )?office|abwesenheit)/i.test(m.subject || headers.subject || '');
let text = String(m.text || m.snippet || '');
text = text.split(/\n(?:On .{5,200} wrote:|Am .{5,200} schrieb .{0,100}:|-{2,} ?Original Message|From: .+\nSent: )/)[0];
text = text.split(/\n-- ?\n/)[0].replace(/\n>.*$/gm, '').replace(/\s+\n/g, '\n').trim().slice(0, 3000);
const from = String(m.from?.value?.[0]?.address || headers.from || '').replace(/.*</, '').replace(/>.*/, '').toLowerCase();
return { json: { message_id: m.id, thread_id: m.threadId, from, subject: m.subject || headers.subject || '', text, auto_reply: auto } };
