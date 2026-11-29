// mode: each
// Everything the brief may use, in one object. The model gets facts, not instructions to search.
const a = $('Only new attendees').item.json;
const c = ($('Find contact in CRM').item.json.results || [])[0] || null;
const props = c?.properties || {};
return { json: { ...a, in_crm: !!c, contact_id: c?.id || null,
  facts: { name: a.name || [props.firstname, props.lastname].filter(Boolean).join(' '), title: props.jobtitle || null,
    company: props.company || a.domain, lifecycle: props.lifecyclestage || null, lead_status: props.hs_lead_status || null,
    last_activity: props.notes_last_updated || null, meeting: a.summary, start: a.start } } };
