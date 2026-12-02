// Rechnet eine Projektplanung ohne KI (für die Berater-App): stdin {planung, kontext} → stdout Ergebnis von Planung.berechne
const P = require('./planung.js');
const REGELN = require('../knowledge/program/zim_foerderregeln.json');
let s = '';
process.stdin.on('data', d => (s += d));
process.stdin.on('end', () => {
  const { planung, kontext } = JSON.parse(s);
  process.stdout.write(JSON.stringify(P.berechne(planung, REGELN, kontext || {})));
});
