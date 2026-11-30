// Brücke für Python (run_copilot.py) und Tests: führt einen Schritt des Kerns aus.
// stdin: {"cmd": "schritt1|schritt2|schritt3|schritt4|ueberarbeiten1|ueberarbeiten2", "args": [...]}
const fs = require('fs');
const path = require('path');
const { makeCopilot } = require('./copilot_core.js');

function ladeKB() {
  const k = p => JSON.parse(fs.readFileSync(path.join(__dirname, 'knowledge', 'foerderwissen', p), 'utf8'));
  const pr = p => fs.readFileSync(path.join(__dirname, 'prompts', p), 'utf8');
  const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, 'model_config.json'), 'utf8'));
  return {
    gliederung: k('gliederung_zim_ep.json'), regeln: k('richtlinie_regeln.json'), quellen: k('quellen.json'),
    prompts: { redakteur: pr('1_redakteur.md'), pruefer: pr('2_pruefer.md'), rueckfragen: pr('3_rueckfragen.md'), ueberarbeiter: pr('4_ueberarbeiter.md') },
    model: cfg.model, reasoning: cfg.reasoning_effort,
  };
}

if (require.main === module) {
  let s = '';
  process.stdin.on('data', d => (s += d));
  process.stdin.on('end', () => {
    const { cmd, args } = JSON.parse(s);
    const cp = makeCopilot(ladeKB());
    process.stdout.write(JSON.stringify(cp[cmd](...args)));
  });
}
module.exports = { ladeKB };
