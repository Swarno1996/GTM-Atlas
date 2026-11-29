// mode: each
// Turn the classification into actions. Low confidence goes to a person, never to an automatic stop.
const cfg = $('Config').first().json;
const msg = $('Clean reply').item.json;
const ai = $json.output || $json;
const auto = msg.auto_reply === true;
const category = auto ? 'out_of_office' : String(ai.category || 'other');
const confidence = auto ? 1 : Number(ai.confidence || 0);
const minConf = Number(cfg.min_confidence || 0.75);
const day = 86400000;
let action, status = null, next_due_at = new Date().toISOString();
if (confidence < minConf) { action = 'human_review'; status = 'paused_review'; }
else if (['interested', 'question', 'referral'].includes(category)) { action = 'handoff'; status = 'replied'; }
else if (category === 'unsubscribe') { action = 'suppress'; status = 'stopped_unsubscribed'; }
else if (category === 'not_interested') { action = 'stop'; status = 'stopped_not_interested'; }
else if (category === 'not_now') { action = 'snooze'; status = 'active'; next_due_at = new Date(Date.now() + Number(cfg.snooze_days || 60) * day).toISOString(); }
else if (category === 'out_of_office') {
  const back = ai.return_date ? new Date(ai.return_date) : null;
  action = 'snooze'; status = 'active';
  next_due_at = new Date((back && back > new Date() ? back.getTime() : Date.now() + 7 * day) + day).toISOString();
} else { action = 'human_review'; status = 'paused_review'; }
return { json: { ...msg, category, confidence, action, status, next_due_at, summary: ai.summary || '', contact_key: msg.from } };
