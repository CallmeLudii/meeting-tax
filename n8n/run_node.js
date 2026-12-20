// Test helper: runs one Code node of meeting-tax.json outside n8n.
// Usage: node run_node.js <workflow.json> <node name>   (input JSON on stdin: {"input": {...}, "stored": {"Node name": {...}}})
const fs = require('fs');
const wf = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const node = wf.nodes.find((n) => n.name === process.argv[3]);
const { input, stored = {} } = JSON.parse(fs.readFileSync(0, 'utf8'));
const fn = new Function('$input', '$', node.parameters.jsCode);
const out = fn({ first: () => ({ json: input }) }, (name) => ({ first: () => ({ json: stored[name] }) }));
process.stdout.write(JSON.stringify(out.map((i) => i.json)));
