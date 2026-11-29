// Fit plus decayed signal score, deterministic. Config holds the ICP as JSON.
// Input items: { domain, name, industry, employees, country, signals: [{ type, date, note }] }
const cfg = JSON.parse($('Config').first().json.icp_json);
const now = new Date($('Config').first().json.now || Date.now());
const day = 86400000;
const norm = (s) => String(s || '').trim().toLowerCase();

function fit(a) {
  let pts = 0, why = [];
  const ind = cfg.industries[norm(a.industry)];
  if (ind) { pts += ind; why.push(`industry ${a.industry}`); }
  const emp = Number(a.employees) || 0;
  const band = cfg.size_bands.find((b) => emp >= b.min && emp <= (b.max ?? Infinity));
  if (band) { pts += band.points; why.push(`size ${emp}`); }
  const c = cfg.countries[String(a.country || '').toUpperCase()];
  if (c) { pts += c; why.push(`country ${a.country}`); }
  return { pts: Math.min(100, pts), why };
}

function signal(a) {
  let pts = 0, top = null;
  for (const s of a.signals || []) {
    const w = cfg.signal_weights[norm(s.type)];
    if (!w) continue;
    const age = (now - new Date(s.date)) / day;
    if (!(age >= 0) || age > cfg.signal_max_age_days) continue;
    const v = w * Math.pow(0.5, age / cfg.signal_half_life_days);
    pts += v;
    if (!top || v > top.value) top = { type: s.type, date: s.date, note: s.note || '', value: Math.round(v * 10) / 10 };
  }
  return { pts: Math.min(100, pts), top };
}

const out = [];
// Config replaces the items it passes on, so the accounts are read from Start by name.
for (const item of $('Start').all()) {
  const a = item.json;
  const hard = cfg.hard_filters || {};
  let excluded = null;
  if (hard.min_employees && (Number(a.employees) || 0) < hard.min_employees) excluded = 'below_min_employees';
  if (hard.countries && !hard.countries.includes(String(a.country || '').toUpperCase())) excluded = 'country_out_of_scope';
  const f = fit(a), s = signal(a);
  const total = Math.round((cfg.fit_weight * f.pts + (1 - cfg.fit_weight) * s.pts) * 10) / 10;
  const tier = excluded ? 'X' : total >= cfg.tiers.A ? 'A' : total >= cfg.tiers.B ? 'B' : 'C';
  out.push({ json: { ...a, fit_score: Math.round(f.pts), signal_score: Math.round(s.pts * 10) / 10,
    total_score: total, tier, excluded, fit_reasons: f.why, top_signal: s.top } });
}
out.sort((x, y) => y.json.total_score - x.json.total_score);
return out;
