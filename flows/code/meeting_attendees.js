// External attendees of upcoming meetings, one item per person. Internal meetings are dropped.
const own = String($('Config').first().json.own_domains || '').toLowerCase().split(',').map((s) => s.trim()).filter(Boolean);
const out = [];
for (const { json: e } of $input.all()) {
  if (!e || e.status === 'cancelled') continue;
  const people = (e.attendees || []).filter((a) => a.email && !a.resource && !own.includes(a.email.split('@')[1].toLowerCase()));
  for (const a of people) out.push({ json: { event_id: e.id, start: e.start?.dateTime || e.start?.date, summary: e.summary || '',
    organizer: e.organizer?.email || '', email: a.email.toLowerCase(), name: a.displayName || '', domain: a.email.split('@')[1].toLowerCase() } });
}
return out;
