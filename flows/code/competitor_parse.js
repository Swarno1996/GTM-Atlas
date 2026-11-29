// mode: each
// Parse the research answer, keep its citations, and compare with the last snapshot.
const comp = $('Get competitors').item.json;
const r = $json;
let data = {};
try { data = JSON.parse(r.choices?.[0]?.message?.content || '{}'); } catch (e) { data = { parse_error: String(e.message) }; }
const prevRaw = comp.last_snapshot_json || '{}';
let prev = {}; try { prev = JSON.parse(prevRaw); } catch (e) { prev = {}; }
const fields = ['positioning', 'pricing', 'target_segments', 'recent_launches', 'hiring_focus', 'weaknesses'];
const changed = fields.filter((f) => JSON.stringify(data[f] ?? null) !== JSON.stringify(prev[f] ?? null) && prev[f] !== undefined);
return { json: { name: comp.name, domain: comp.domain, snapshot: data, citations: r.citations || r.search_results?.map((s) => s.url) || [],
  changed_fields: changed, first_run: Object.keys(prev).length === 0, snapshot_json: JSON.stringify(data), checked_at: new Date().toISOString() } };
