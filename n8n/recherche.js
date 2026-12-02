// n8n-Code-Knoten "Recherche (Quellenprüfung)" – KEINE KI. Prüft die Fundstellen der Websuche (Agent 1a) durch eigenen Seitenabruf.
// Seriöse Quellen (Behörden, Statistikämter, Institute, Verbände, Beratungshäuser, Fachpresse, Unternehmensstudien); gesperrte Seiten werden nie verwendet.
// Ergebnis: Quellen-Kandidaten K1, K2 … – Zitat steht nachweislich WÖRTLICH auf der Seite. Sie dürfen im Antrag zitiert werden,
// der Antrag ist aber erst einreichungsreif, wenn der Berater die genutzten Kandidaten freigibt (→ Quellenregister R1).
// Hinweis für den Build: keine doppelten Backslashes in dieser Datei verwenden.
// Derselbe Code läuft zweimal: nach der Websuche (vor dem Schreiben) und als Nachrecherche zu den Lücken, die die Schreiber melden.
const WEB_KNOTEN = 'KI 1a · Websuche';
const BASIS_KNOTEN = '';
const NACH = !!BASIS_KNOTEN;
const BASIS = NACH ? $(BASIS_KNOTEN).first().json : null;
const PA = $('Projektakte').first().json;
const NL = String.fromCharCode(10);
const KB = $('ZIM Knowledge Base').first().json;
const LISTE = (KB.code_basis || {}).vertrauenswuerdige_quellen || {};
const passt = (h, d) => h === d || h.endsWith('.' + d);
const hostVon = url => { try { return new URL(url).hostname.toLowerCase().replace(/^www[.]/, ''); } catch (e) { return ''; } };
const gesperrt = url => { const h = hostVon(url); return !h || (LISTE.gesperrt || []).some(d => passt(h, d)); };
const kategorieVon = url => { const h = hostVon(url); const b = (LISTE.bekannt || []).find(x => passt(h, x.domain)); return b ? b.kategorie : 'unbekannte Quelle – Seriosität bitte prüfen'; };
const normW = t => String(t || '').toLowerCase().replace(/&nbsp;|&#160;/g, ' ').replace(/&amp;/g, '&').replace(/&#8222;|&#8220;|&#8221;|&bdquo;|&ldquo;|&rdquo;|[„“”"«»]/g, '"')
  .replace(/&#8211;|&#8212;|&ndash;|&mdash;|[–—]/g, '-').replace(/&#8217;|&rsquo;|[‘’]/g, "'").replace(/\s+/g, ' ').trim();
const seitenText = html => normW(String(html || '').replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]+>/g, ' '));

const kandidaten = (NACH ? BASIS.kandidaten : ((PA.akte || {}).kandidaten || [])).map(k => ({ ...k }));
let nr = kandidaten.reduce((m, k) => Math.max(m, Number(String(k.id).slice(1)) || 0), 0);
let web = [];
try {
  const w = $(WEB_KNOTEN).first().json || {};
  const msg = (w.output || []).filter(o => o.type === 'message').flatMap(o => o.content || []).map(c => c.text || '').join('');
  web = (JSON.parse(msg || '{}').fundstellen || []).slice(0, NACH ? 8 : 10);
} catch (e) { web = []; }
const webUngeprueft = [], fehler = [];
for (const fs of web) {
  const grund = gesperrt(fs.url) ? 'keine seriöse Quelle (gesperrte Seite)' : (String(fs.zitat || '').length < 25 ? 'Zitat zu kurz' : '');
  if (grund) { webUngeprueft.push({ ...fs, grund }); continue; }
  if (kandidaten.some(k => k.schluessel === fs.url + '#' + normW(fs.zitat).slice(0, 60))) continue;
  try {
    const body = await this.helpers.httpRequest({ method: 'GET', url: fs.url, json: false, timeout: 20000, headers: { 'User-Agent': 'Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)' } });
    const roh = typeof body === 'string' ? body : String(body || '');
    if (/^%PDF/.test(roh) || /[.]pdf([?#]|$)/i.test(fs.url)) { webUngeprueft.push({ ...fs, grund: 'PDF – automatisch nicht prüfbar, bitte selbst prüfen' }); continue; }
    if (!seitenText(roh).includes(normW(fs.zitat))) { webUngeprueft.push({ ...fs, grund: 'Zitat nicht wörtlich auf der Seite gefunden' }); continue; }
    kandidaten.push({ id: 'K' + (++nr), typ: 'Web', schluessel: fs.url + '#' + normW(fs.zitat).slice(0, 60), titel: fs.titel || fs.url, jahr: fs.jahr || null, link: fs.url,
      quelle: fs.institution || hostVon(fs.url), kategorie: kategorieVon(fs.url), abstract: '', zitat_geprueft: fs.zitat, anfrage: NACH ? 'Nachrecherche' : 'Websuche', zu_frage: fs.zu_frage || '',
      bereich: fs.bereich || 'Markt', abschnitte: fs.abschnitte || [], runde: PA.runde, status: 'abgerufen' });
  } catch (e) { webUngeprueft.push({ ...fs, grund: 'Seite nicht abrufbar (' + e.message + ') – bitte selbst prüfen' }); }
}

// Dokument K: noch nicht freigegebene Kandidaten (freigegebene stehen bereits im Quellenregister R1)
const offen = kandidaten.filter(k => k.status !== 'freigegeben').slice(NACH ? -20 : -12);
const kText = offen.map(k => '[' + k.id + '] ' + k.titel + ' – ' + (k.quelle || '') + (k.kategorie ? ' (' + k.kategorie + ')' : '') + '. ' + k.link
  + NL + (k.zitat_geprueft ? 'Geprüftes Zitat (steht wörtlich auf der Seite): ' + k.zitat_geprueft : (k.abstract ? 'Auszug: ' + k.abstract.slice(0, 700) : ''))).join(NL + NL);
const dokumente = (NACH ? BASIS.dokumente.filter(d => d.id !== 'K') : (PA.dokumente || [])).concat(offen.length ? [{ id: 'K', art: 'Recherche-Kandidaten', titel: 'Vom Code geprüfte Quellen aus der Websuche (Zitate stehen nachweislich wörtlich auf der Seite) – Freigabe durch den Berater ausstehend', runde: PA.runde, text: kText }] : []);
const neu = NACH ? kandidaten.filter(k => k.anfrage === 'Nachrecherche' && k.runde === PA.runde && !(BASIS.kandidaten || []).some(b => b.id === k.id)) : [];
return [{ json: { dokumente, kandidaten, anfragen: [], fehler, web_ungeprueft: (NACH ? (BASIS.web_ungeprueft || []) : []).concat(webUngeprueft.map(w => ({ ...w, nachrecherche: NACH }))), nachrecherche_neu: neu, nachrecherche_gesucht: NACH ? web.length : 0 } }];
