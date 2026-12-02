// n8n-Code-Knoten "Recherche (OpenAlex)" – KEINE KI. Ruft zu den Suchanfragen des Analysten echte Fachliteratur ab
// und prüft die Fundstellen der Websuche (Agent 1a) durch eigenen Seitenabruf.
// OpenAlex: offene Literaturdatenbank, ohne Schlüssel. Gesendet werden NUR fachliche Suchbegriffe (keine Firmen- oder Personendaten).
// Ergebnis: Literatur-Kandidaten K1, K2 … (existieren nachweislich; Titel, Jahr, Link, Abstract). Sie dürfen wörtlich zitiert werden,
// der Antrag ist aber erst einreichungsreif, wenn der Berater die genutzten Kandidaten freigibt (Gate B → Quellenregister R1).
// Hinweis für den Build: keine doppelten Backslashes in dieser Datei verwenden.
const PA = $('Projektakte').first().json;
const NL = String.fromCharCode(10);
let analyse = {};
try { analyse = JSON.parse($('KI 1 · Analyst').first().json.choices[0].message.content); } catch (e) { analyse = {}; }
const firmenWoerter = String((PA.form || {}).firma || '').toLowerCase().split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 4);
const anfragen = (analyse.suchanfragen || []).slice(0, 6)
  .map(q => ({ ...q, anfrage: String(q.anfrage || '').split(/\s+/).filter(w => !firmenWoerter.includes(w.toLowerCase())).join(' ').slice(0, 150) }))
  .filter(q => q.anfrage.length >= 5);
const kandidaten = ((PA.akte || {}).kandidaten || []).map(k => ({ ...k }));
let nr = kandidaten.reduce((m, k) => Math.max(m, Number(String(k.id).slice(1)) || 0), 0);
const fehler = [], MAX_NEU = 16;
let neuGesamt = 0;
for (const q of anfragen) {
  if (neuGesamt >= MAX_NEU) break;
  try {
    const r = await this.helpers.httpRequest({ method: 'GET', url: 'https://api.openalex.org/works', json: true, timeout: 20000,
      qs: { search: q.anfrage, per_page: 4, select: 'id,doi,display_name,publication_year,cited_by_count,abstract_inverted_index,primary_location' } });
    for (const w of (r.results || [])) {
      const schluessel = w.doi || w.id;
      if (!w.display_name || kandidaten.some(k => k.schluessel === schluessel)) continue;
      const pos = []; const inv = w.abstract_inverted_index || {};
      Object.keys(inv).forEach(wort => inv[wort].forEach(p => { pos[p] = wort; }));
      // Relevanz: mindestens zwei Fachbegriffe der Anfrage (≥ 5 Zeichen) in Titel oder Abstract, sonst Beifang
      const begriffe = q.anfrage.toLowerCase().split(/\s+/).filter(x => x.length >= 5);
      const text = (w.display_name + ' ' + pos.join(' ')).toLowerCase();
      if (begriffe.length >= 2 && begriffe.filter(x => text.includes(x.slice(0, 6))).length < 2) continue;
      kandidaten.push({ id: 'K' + (++nr), schluessel, titel: w.display_name, jahr: w.publication_year || null, link: w.doi || w.id,
        zitiert: w.cited_by_count || 0, quelle: (w.primary_location && w.primary_location.source && w.primary_location.source.display_name) || '',
        abstract: pos.filter(Boolean).join(' ').slice(0, 1500), anfrage: q.anfrage, bereich: q.bereich || 'Technik', abschnitte: q.abschnitte || [],
        runde: PA.runde, status: 'abgerufen' });
      if (++neuGesamt >= MAX_NEU) break;
    }
  } catch (e) { fehler.push(q.anfrage + ': ' + e.message); }
}
// Websuche (vertrauenswürdige Domains): jede Fundstelle wird vom Code abgerufen; Kandidat nur, wenn das Zitat WÖRTLICH auf der Seite steht
const KB = $('ZIM Knowledge Base').first().json;
const DOMAINS = (((KB.code_basis || {}).vertrauenswuerdige_quellen || {}).domains || []).map(d => d.domain);
const erlaubt = url => { try { const h = new URL(url).hostname.toLowerCase(); return DOMAINS.some(d => h === d || h.endsWith('.' + d)); } catch (e) { return false; } };
const normW = t => String(t || '').toLowerCase().replace(/&nbsp;|&#160;/g, ' ').replace(/&amp;/g, '&').replace(/&#8222;|&#8220;|&#8221;|&bdquo;|&ldquo;|&rdquo;|[„“”"«»]/g, '"')
  .replace(/&#8211;|&#8212;|&ndash;|&mdash;|[–—]/g, '-').replace(/&#8217;|&rsquo;|[‘’]/g, "'").replace(/\s+/g, ' ').trim();
const seitenText = html => normW(String(html || '').replace(/<script[\s\S]*?<\/script>/gi, ' ').replace(/<style[\s\S]*?<\/style>/gi, ' ').replace(/<[^>]+>/g, ' '));
let web = [];
try {
  const w = $('KI 1a · Websuche').first().json || {};
  const msg = (w.output || []).filter(o => o.type === 'message').flatMap(o => o.content || []).map(c => c.text || '').join('');
  web = (JSON.parse(msg || '{}').fundstellen || []).slice(0, 8);
} catch (e) { web = []; }
const webUngeprueft = [];
for (const fs of web) {
  const grund = !erlaubt(fs.url) ? 'Domain nicht auf der Liste vertrauenswürdiger Quellen' : (String(fs.zitat || '').length < 25 ? 'Zitat zu kurz' : '');
  if (grund) { webUngeprueft.push({ ...fs, grund }); continue; }
  if (kandidaten.some(k => k.schluessel === fs.url + '#' + normW(fs.zitat).slice(0, 60))) continue;
  try {
    const body = await this.helpers.httpRequest({ method: 'GET', url: fs.url, json: false, timeout: 20000, headers: { 'User-Agent': 'Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)' } });
    const roh = typeof body === 'string' ? body : String(body || '');
    if (/^%PDF/.test(roh) || /[.]pdf([?#]|$)/i.test(fs.url)) { webUngeprueft.push({ ...fs, grund: 'PDF – automatisch nicht prüfbar, bitte selbst prüfen' }); continue; }
    if (!seitenText(roh).includes(normW(fs.zitat))) { webUngeprueft.push({ ...fs, grund: 'Zitat nicht wörtlich auf der Seite gefunden' }); continue; }
    kandidaten.push({ id: 'K' + (++nr), typ: 'Web', schluessel: fs.url + '#' + normW(fs.zitat).slice(0, 60), titel: fs.titel || fs.url, jahr: null, link: fs.url,
      quelle: fs.institution || new URL(fs.url).hostname, abstract: '', zitat_geprueft: fs.zitat, anfrage: 'Websuche', bereich: fs.bereich || 'Markt', abschnitte: fs.abschnitte || [],
      runde: PA.runde, status: 'abgerufen' });
  } catch (e) { webUngeprueft.push({ ...fs, grund: 'Seite nicht abrufbar (' + e.message + ') – bitte selbst prüfen' }); }
}

// Dokument K: noch nicht freigegebene Kandidaten (freigegebene stehen bereits im Quellenregister R1)
// An die Experten nur die 12 neuesten, noch nicht freigegebenen Kandidaten mit gekürztem Abstract (Laufzeit); alle stehen auf dem Beraterblatt
const offen = kandidaten.filter(k => k.status !== 'freigegeben').slice(-12);
const kText = offen.map(k => k.typ === 'Web'
  ? '[' + k.id + '] ' + k.titel + ' – ' + k.quelle + '. ' + k.link + NL + 'Geprüftes Zitat (steht wörtlich auf der Seite): ' + k.zitat_geprueft
  : '[' + k.id + '] ' + k.titel + ' (' + (k.jahr || 'o. J.') + ')' + (k.quelle ? '. ' + k.quelle : '') + '. ' + k.link
    + (k.abstract ? NL + 'Abstract (Auszug): ' + k.abstract.slice(0, 700) : NL + '(kein Abstract verfügbar – nur Titel zitierbar)')).join(NL + NL);
const dokumente = (PA.dokumente || []).concat(offen.length ? [{ id: 'K', art: 'Recherche-Kandidaten', titel: 'Automatisch abgerufene Quellen (Fachliteratur aus OpenAlex und geprüfte Zitate aus vertrauenswürdigen Webquellen) – existieren nachweislich, Freigabe durch den Berater ausstehend', runde: PA.runde, text: kText }] : []);
return [{ json: { dokumente, kandidaten, anfragen, fehler, web_ungeprueft: webUngeprueft } }];
