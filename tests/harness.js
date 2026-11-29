// Runs one n8n Code node body outside n8n. Reads a JSON job on stdin:
// { code, mode: "all" | "each", input: [json...], nodes: { "Node name": [json...] } }
// $('Node').item and .itemMatching(i) pair by index (falling back to the first item).
const job = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const wrap = (arr) => (arr || []).map((json) => ({ json }));
let current = 0;
const $ = (name) => {
  const items = wrap(job.nodes[name]);
  if (!job.nodes[name]) throw new Error(`node '${name}' has not run`);
  return {
    all: () => items,
    first: () => items[0],
    get item() { return items[current] || items[0]; },
    itemMatching: (i) => items[i] || items[0],
  };
};
const input = wrap(job.input);
const $input = { all: () => input, first: () => input[0] };
const run = (body, ctx) => new Function('$input', '$', '$json', body)(ctx.$input, $, ctx.$json);
let out;
try {
  if (job.mode === 'each') {
    out = input.map((it, i) => { current = i; return run(job.code, { $input, $json: it.json }); });
  } else {
    out = run(job.code, { $input, $json: input[0] && input[0].json });
  }
  process.stdout.write(JSON.stringify(out));
} catch (e) {
  process.stderr.write(String(e && e.message || e));
  process.exit(1);
}
