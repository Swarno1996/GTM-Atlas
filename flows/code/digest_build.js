// Daily funnel digest. Zero is an alert, not a quiet day: silent failures show up here.
const cfg = $('Config').first().json;
const n = (node) => Number($(node).first().json.total ?? 0);
const m = { new_contacts: n('Contacts created'), new_deals: n('Deals created'), meetings: n('Meetings booked') };
const mins = JSON.parse(cfg.minimums_json || '{}');
const low = Object.entries(mins).filter(([k, v]) => (m[k] ?? 0) < v).map(([k, v]) => `${k} ${m[k]} below ${v}`);
const alert = m.new_contacts === 0 || low.length > 0;
const text = `${alert ? ':rotating_light: ALERT' : ':white_check_mark: Funnel'} for the last 24 hours\n`
  + `New contacts: ${m.new_contacts}\nNew deals: ${m.new_deals}\nMeetings booked: ${m.meetings}`
  + (low.length ? `\nBelow minimum: ${low.join('; ')}` : '');
return [{ json: { ...m, alert, text } }];
