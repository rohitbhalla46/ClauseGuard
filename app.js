/* ClauseGuard front end. Plain JS. User text is only ever added as text nodes, never as HTML. */
const view = document.getElementById('view');
const SEV = {high: 'High risk', medium: 'Medium risk', low: 'Low risk'};
let currentLang = 'en';

function fmtCurrency(n, curr = 'INR') {
  if (n == null || isNaN(n)) return '';
  const sym = {INR: '₹', USD: '$', EUR: '€', GBP: '£', AUD: 'A$', CAD: 'C$', SGD: 'S$', AED: 'AED '}[curr] || (curr ? curr + ' ' : '₹');
  return sym + Math.round(Number(n)).toLocaleString('en-IN');
}

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'value') el.value = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  return el;
}

async function api(path, opts) {
  const r = await fetch('/api' + path, opts);
  if (!r.ok) {
    let m = 'Something went wrong. Try again.';
    try { m = (await r.json()).detail || m; } catch (e) {}
    throw new Error(m);
  }
  return r.json();
}

const post = (path, body) => api(path, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(body || {})});

function toast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('on');
  clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('on'), 2200);
}

async function copy(text) {
  try { await navigator.clipboard.writeText(text); } catch (e) {
    const ta = h('textarea', {value: text}); document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove();
  }
  toast('Copied to clipboard');
}

const tier = s => s >= 75 ? 't-ok' : s >= 50 ? 't-neg' : s >= 30 ? 't-risk' : 't-bad';
const fmtDate = iso => new Date(iso + 'T00:00:00').toLocaleDateString('en-IN', {day: 'numeric', month: 'short', year: 'numeric'});
const inr = n => fmtCurrency(n, 'INR');

function whenText(n) {
  if (n === 0) return 'today';
  if (n === 1) return 'tomorrow';
  if (n === -1) return 'yesterday';
  if (n > 0) return n < 60 ? `in ${n} days` : `in ${Math.round(n / 30)} months`;
  return Math.abs(n) < 60 ? `${Math.abs(n)} days ago` : `${Math.round(Math.abs(n) / 30)} months ago`;
}
const when = n => h('span', {class: 'when ' + (n < 0 ? 'past' : n <= 14 ? 'soon' : '')}, whenText(n));
function setView(...nodes) { view.replaceChildren(...nodes.flat().filter(Boolean)); view.focus({preventScroll: true}); window.scrollTo(0, 0); }

let currentVoiceBtn = null;

function gurmukhiToDevanagari(text) {
  const SPECIAL = {
    0x0A01: "\u0902", // Bindi -> Anusvara
    0x0A02: "\u0902", // Bindi
    0x0A70: "\u0902", // Tippi -> Anusvara
    0x0A71: "\u094D", // Addak -> Virama
    0x0A5C: "\u095C", // Rra
    0x0A59: "\u0959", // Khha
    0x0A5A: "\u095A", // Ghha
    0x0A5B: "\u095B", // Za
    0x0A5E: "\u095E", // Fa
    0x0A33: "\u0933", // Lla
    0x0A36: "\u0936", // Sha
    0x0A72: "\u0907", // Iri
    0x0A73: "\u0909", // Ura
  };
  let out = "";
  for (let i = 0; i < text.length; i++) {
    const code = text.charCodeAt(i);
    if (SPECIAL[code]) {
      out += SPECIAL[code];
    } else if (code >= 0x0A05 && code <= 0x0A4D) {
      out += String.fromCharCode(code - 0x0100);
    } else {
      out += text[i];
    }
  }
  return out;
}

function stopSpeaking() {
  if ('speechSynthesis' in window) {
    window.speechSynthesis.cancel();
  }
  if (currentVoiceBtn) {
    const l = currentVoiceBtn.dataset.lang || 'en';
    currentVoiceBtn.textContent = l === 'hi' ? '🔊 सुनें' : l === 'pa' ? '🔊 ਸੁਣੋ' : '🔊 Listen';
    currentVoiceBtn.classList.remove('speaking');
    currentVoiceBtn = null;
  }
}

function speakText(text, lang, btn) {
  if (!('speechSynthesis' in window)) {
    toast('Speech synthesis is not supported on this device');
    return;
  }
  if (currentVoiceBtn === btn && window.speechSynthesis.speaking) {
    stopSpeaking();
    toast(lang === 'hi' ? '⏹️ बोलना बंद किया' : lang === 'pa' ? '⏹️ ਆਵਾਜ਼ ਰੋਕੀ ਗਈ' : '⏹️ Stopped reading aloud');
    return;
  }
  stopSpeaking();

  const voices = window.speechSynthesis.getVoices() || [];
  let spokenText = text;
  let targetLang = 'en-IN';
  let targetVoice = null;

  if (lang === 'pa') {
    const paVoice = voices.find(v => v.lang.startsWith('pa') || v.lang.includes('pa-') || v.name.toLowerCase().includes('punjabi'));
    if (paVoice) {
      targetVoice = paVoice;
      targetLang = paVoice.lang;
      spokenText = text;
    } else {
      spokenText = gurmukhiToDevanagari(text);
      targetVoice = voices.find(v => v.lang.startsWith('hi') || v.name.toLowerCase().includes('lekha') || v.name.toLowerCase().includes('hindi')) ||
                    voices.find(v => v.lang.endsWith('IN') || v.name.toLowerCase().includes('india')) || null;
      targetLang = targetVoice ? targetVoice.lang : 'hi-IN';
    }
  } else if (lang === 'hi') {
    targetVoice = voices.find(v => v.lang.startsWith('hi') || v.name.toLowerCase().includes('lekha') || v.name.toLowerCase().includes('hindi')) || null;
    targetLang = targetVoice ? targetVoice.lang : 'hi-IN';
  } else {
    targetVoice = voices.find(v => v.lang === 'en-IN') || voices.find(v => v.lang.startsWith('en')) || null;
    targetLang = targetVoice ? targetVoice.lang : 'en-IN';
  }

  const u = new SpeechSynthesisUtterance(spokenText);
  u.lang = targetLang;
  if (targetVoice) u.voice = targetVoice;
  u.rate = 0.92;
  u.onend = () => stopSpeaking();
  u.onerror = (e) => { console.warn('Speech error:', e); stopSpeaking(); };

  currentVoiceBtn = btn;
  btn.dataset.lang = lang;
  btn.textContent = lang === 'hi' ? '⏹️ रोकें' : lang === 'pa' ? '⏹️ ਰੋਕੋ' : '⏹️ Stop';
  btn.classList.add('speaking');

  window.speechSynthesis.resume();
  window.speechSynthesis.speak(u);
  toast(lang === 'hi' ? '🔊 आवाज में सुनाया जा रहा है' : lang === 'pa' ? '🔊 ਆਵਾਜ਼ ਵਿੱਚ ਸੁਣਾਇਆ ਜਾ ਰਿਹਾ ਹੈ' : '🔊 Reading aloud (click Stop to cancel)');
}

/* ---------------------------------------------------------------- router */
function route() {
  stopSpeaking();
  const parts = location.hash.replace(/^#\/?/, '').split('/');
  document.querySelectorAll('[data-nav]').forEach(a => a.classList.toggle('on', a.dataset.nav === (parts[0] === 'c' || !parts[0] ? 'home' : parts[0])));
  if (parts[0] === 'c' && parts[1]) {
    if (parts[2] === 'compare' && parts[3]) {
      return viewComparison(parts[1], parts[3]);
    }
    return viewReport(parts[1], parts[2] || 'findings');
  }
  if (parts[0] === 'redlines') return viewRedlines();
  if (parts[0] === 'deadlines') return viewDeadlines();
  return viewHome();
}
window.addEventListener('hashchange', route);

/* ---------------------------------------------------------------- home */
async function viewHome() {
  let ctype = 'auto', file = null;
  const fileInput = h('input', {type: 'file', accept: '.pdf,.docx,.txt', hidden: true, id: 'file'});
  const fileName = h('span', {}, 'PDF, DOCX or text file');
  const paste = h('textarea', {class: 'paste', placeholder: 'Or paste the contract text here', 'aria-label': 'Contract text'});
  const msg = h('div', {class: 'err', role: 'alert'});
  const go = h('button', {class: 'btn', type: 'button'}, 'Review this contract');
  const drop = h('div', {class: 'drop'},
    h('button', {class: 'btn line small', type: 'button', onclick: () => fileInput.click()}, 'Choose a file'),
    h('div', {}, h('strong', {}, 'Drop your contract here'), fileName), fileInput);
  const setFile = f => { file = f; fileName.textContent = f ? f.name : 'PDF, DOCX or text file'; };
  fileInput.addEventListener('change', () => setFile(fileInput.files[0] || null));
  ['dragover', 'dragenter'].forEach(e => drop.addEventListener(e, ev => { ev.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(e => drop.addEventListener(e, ev => { ev.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', ev => setFile(ev.dataTransfer.files[0] || null));

  const busy = on => { go.disabled = on; go.textContent = on ? 'Reading clause by clause' : 'Review this contract'; };
  go.addEventListener('click', async () => {
    msg.textContent = '';
    if (!file && paste.value.trim().length < 40) { msg.textContent = 'Choose a file or paste the contract text first.'; return; }
    const fd = new FormData();
    if (file) fd.append('file', file); else fd.append('text', paste.value);
    fd.append('ctype', ctype);
    busy(true);
    try {
      const r = await fetch('/api/analyze', {method: 'POST', body: fd});
      const j = await r.json();
      if (!r.ok) throw new Error(j.detail || 'Could not read that contract.');
      location.hash = '#/c/' + j.id;
    } catch (e) { msg.textContent = e.message; busy(false); }
  });

  const intro = h('div', {class: 'clean-home'},
    h('h1', {}, 'Check a contract before you sign it.'),
    h('p', {class: 'lede'}, 'Upload an offer letter, a rental agreement or a freelance contract.'),
    h('div', {class: 'intake'}, drop, paste, h('div', {style: 'margin-top:10px;'}, go), msg));

  const hist = h('section', {class: 'history'}, h('h2', {}, 'Your reviews'));
  setView(h('div', {class: 'home', style: 'grid-template-columns:1fr;max-width:820px;margin:0 auto;'}, intro), hist);
  try {
    const list = await api('/contracts');
    hist.append(list.length ? h('div', {class: 'rows'}, list.map(c => h('a', {class: 'row', href: '#/c/' + c.id},
      h('div', {},
        h('div', {class: 'n'}, c.name + (c.version_num > 1 ? ` (v${c.version_num})` : '')),
        h('div', {class: 's'}, `${c.ctype_label}, ${c.high} high risk, reviewed ${fmtDate(c.created.slice(0, 10))}`)),
      h('span', {class: 's'}, c.verdict),
      h('span', {class: 'score-pill ' + tier(c.score)}, c.score))))
      : h('p', {class: 'empty'}, 'Nothing reviewed yet. Your first review will show up here.'));
  } catch (e) { hist.append(h('p', {class: 'err'}, e.message)); }
}

/* ---------------------------------------------------------------- report */
let R = null;
let cachedProfiles = null;

async function viewReport(id, tab) {
  if (!R || String(R.id) !== String(id) || tab === 'refresh') {
    try {
      if (currentLang && currentLang !== 'en') {
        R = await api(`/contracts/${id}/translate?lang=${currentLang}`);
      } else {
        R = await api('/contracts/' + id);
      }
    } catch (e) {
      return setView(h('p', {class: 'err'}, e.message), h('a', {href: '#/'}, 'Back to home'));
    }
  }
  const r = R, T = tier(r.score);
  const hi = r.findings.filter(f => f.severity === 'high').length, me = r.findings.filter(f => f.severity === 'medium').length;
  const broken = r.redlines.filter(x => x.status === 'breach').length;
  const bits = [];
  if (hi) bits.push(`${hi} high`); if (me) bits.push(`${me} medium`);
  const sub = r.findings.length
    ? `We found ${r.findings.length} issue${r.findings.length > 1 ? 's' : ''}${bits.length ? ' (' + bits.join(' and ') + ' risk)' : ''}.`
    : 'We did not find any risky clauses.';
  const aiNote = {rules_and_ai: 'Rules and AI check', rules_only: 'Rules check', ai_failed: 'Rules check (AI check failed)'}[r.ai_status] || 'Rules check';

  const head = h('div', {class: 'rhead'},
    h('div', {},
      h('h1', {}, r.name + (r.version_num > 1 ? ` (v${r.version_num})` : '')),
      h('div', {class: 'meta'},
        h('span', {class: 'chip'}, r.ctype_label),
        h('span', {class: 'chip'}, `${r.clauses.length} clauses`),
        h('span', {class: 'chip'}, `Confidence: ${r.uncertainty_overview ? r.uncertainty_overview.confidence_score : 92}%`))),
    h('div', {class: 'actions'},
      h('a', {class: 'btn', href: `/api/contracts/${r.id}/pack.pdf`, download: `negotiation-pack-${r.id}.pdf`}, 'Download Negotiation Pack (PDF)')));

  const ledgerItems = r.ledger.map(x => h('li', {}, h('span', {}, x.label), h('b', {}, '+' + x.points)));
  const verdict = h('section', {class: 'verdict'},
    h('div', {},
      h('h2', {class: 'vs ' + T}, r.verdict),
      h('p', {class: 'vsub'}, sub),
      h('div', {class: 'gauge', role: 'img', 'aria-label': `Safe to sign score ${r.score} out of 100`},
        h('div', {class: 'pin', style: `left:${Math.min(98, Math.max(2, r.score))}%`}),
        h('div', {class: 'segs'}, h('i'), h('i'), h('i'), h('i')),
        h('div', {class: 'lbls'}, h('span', {}, 'Do not sign'), h('span', {}, 'Risky'), h('span', {}, 'Negotiate'), h('span', {}, 'Safe'))),
      h('p', {class: 'scoreline'}, 'Safe-to-sign score ', h('b', {}, r.score), ' out of 100')),
    h('div', {class: 'ledger'}, h('h2', {}, 'Where the risk points come from'),
      ledgerItems.length ? h('ul', {}, ledgerItems) : h('p', {class: 'empty'}, 'No risk points. Nothing was flagged.'),
      h('div', {class: 'tot'}, h('ul', {}, h('li', {}, h('span', {}, 'Total risk points'), h('b', {}, r.deducted)))),
      h('small', {}, 'Score is weighted by risk: critical issues deduct more points.')));

  const tabs = [
    ['findings', 'Marked contract', r.findings.length],
    ['negotiate', 'Negotiation suggestions', r.pack.items.length || null],
    ['money', 'Money'],
    ['deadlines', 'Deadlines', r.deadlines.dated.length || null]
  ];

  const tabBar = h('div', {class: 'tabs', role: 'tablist'}, tabs.map(([k, l, n]) =>
    h('button', {role: 'tab', class: k === tab ? 'on' : '', 'aria-selected': k === tab, onclick: () => { location.hash = `#/c/${r.id}/${k}`; }}, l, n ? h('span', {class: 'cnt'}, n) : null)));
  const panel = h('div', {role: 'tabpanel'});
  setView(head, verdict, tabBar, panel);

  const tabHandlers = {
    findings: tabFindings,
    negotiate: tabNegotiate,
    money: tabMoney,
    deadlines: tabDeadlines
  };
  (tabHandlers[tab] || tabFindings)(panel, r);
}

function marks(clause, findings) {
  const fs = findings.filter(f => f.clause_id === clause.id && f.end > f.start);
  const t = clause.text;
  const pts = [...new Set([0, t.length, ...fs.flatMap(f => [f.start, f.end])])].sort((a, b) => a - b);
  const out = [], rank = {high: 0, medium: 1, low: 2};
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], cov = fs.filter(f => f.start <= a && f.end >= b);
    const seg = t.slice(a, b);
    if (!cov.length) { out.push(seg); continue; }
    cov.sort((x, y) => rank[x.severity] - rank[y.severity]);
    out.push(h('mark', {class: 'hl ' + cov[0].severity, 'data-f': cov.map(f => f.id).join(' '), 'data-sev': cov[0].severity, tabindex: 0, onclick: () => focusNote(cov[0].id), onkeydown: e => { if (e.key === 'Enter') focusNote(cov[0].id); }}, seg));
  }
  return out;
}

function focusNote(fid) {
  document.querySelectorAll('.note.on,mark.on').forEach(n => n.classList.remove('on'));
  const note = document.querySelector(`.note[data-f="${fid}"]`);
  if (note) { note.classList.remove('hidden'); note.classList.add('on'); note.scrollIntoView({block: 'nearest', behavior: 'smooth'}); }
  document.querySelectorAll('mark.hl').forEach(m => { if (m.dataset.f.split(' ').includes(fid)) m.classList.add('on'); });
  const first = document.querySelector(`mark.hl[data-f~="${fid}"]`);
  if (first) first.scrollIntoView({block: 'center', behavior: 'smooth'});
}

/* ---------------------------------------------------------------- tab: marked contract */
function tabFindings(panel, r) {
  const UI_I18N = {
    en: {
      sev: { high: 'High risk', medium: 'Medium risk', low: 'Low risk' },
      filter: [['all', 'All'], ['high', 'High'], ['medium', 'Medium'], ['low', 'Low']],
      ask: 'Ask for: ',
      negTitle: 'Negotiation Question:',
      copyQues: 'Copy Question',
      copyCounter: 'Copy Counter-Clause',
      evidence: '⚖️ Evidence & Legal Basis',
      exactEvidence: 'Exact Evidence in Contract:',
      benchmark: 'Legal / Market Benchmark:',
      missing: '⚠️ Missing from the contract',
      aiCheck: 'Found by AI check',
      priority: '🎯 Priority for You: ',
      closerLook: 'Needs closer look: ',
      empty: 'No risky clauses found. Read once yourself before signing.',
      listen: '🔊 Listen',
      regionalExplain: '🌐 Regional Explain'
    },
    hi: {
      sev: { high: 'गंभीर जोखिम', medium: 'मध्यम जोखिम', low: 'कम जोखिम' },
      filter: [['all', 'सभी'], ['high', 'गंभीर'], ['medium', 'मध्यम'], ['low', 'कम']],
      ask: 'मांगें: ',
      negTitle: 'बातचीत का सवाल (Negotiation Question):',
      copyQues: 'सवाल कॉपी करें',
      copyCounter: 'संशोधित धारा कॉपी करें',
      evidence: '⚖️ कानूनी साक्ष्य एवं आधार',
      exactEvidence: 'अनुबंध में सटीक साक्ष्य:',
      benchmark: 'कानूनी एवं बाज़ार मानक:',
      missing: '⚠️ अनुबंध में गायब / अनुपस्थित',
      aiCheck: 'AI जांच द्वारा पाया गया',
      priority: '🎯 आपके लिए प्राथमिकता: ',
      closerLook: 'गहन जांच आवश्यक: ',
      empty: 'कोई जोखिम भरी धारा नहीं मिली। हस्ताक्षर करने से पहले एक बार स्वयं पढ़ें।',
      listen: '🔊 सुनें',
      regionalExplain: '🌐 क्षेत्रीय भाषा में समझें'
    },
    pa: {
      sev: { high: 'ਗੰਭੀਰ ਖ਼ਤਰਾ', medium: 'ਮੱਧਮ ਖ਼ਤਰਾ', low: 'ਘੱਟ ਖ਼ਤਰਾ' },
      filter: [['all', 'ਸਾਰੇ'], ['high', 'ਗੰਭੀਰ'], ['medium', 'ਮੱਧਮ'], ['low', 'ਘੱਟ']],
      ask: 'ਮੰਗੋ: ',
      negTitle: 'ਗੱਲਬਾਤ ਲਈ ਸਵਾਲ (Negotiation Question):',
      copyQues: 'ਸਵਾਲ ਕਾਪੀ ਕਰੋ',
      copyCounter: 'ਸੋਧੀ ਧਾਰਾ ਕਾਪੀ ਕਰੋ',
      evidence: '⚖️ ਕਾਨੂੰਨੀ ਸਬੂਤ ਅਤੇ ਆਧਾਰ',
      exactEvidence: 'ਸਮਝੌਤੇ ਵਿੱਚ ਅਸਲ ਸਬੂਤ:',
      benchmark: 'ਕਾਨੂੰਨੀ ਅਤੇ ਮਾਰਕੀਟ ਮਿਆਰ:',
      missing: '⚠️ ਸਮਝੌਤੇ ਵਿੱਚ ਗ਼ੈਰ-ਹਾਜ਼ਰ',
      aiCheck: 'AI ਜਾਂਚ ਦੁਆਰਾ ਪਛਾਣਿਆ ਗਿਆ',
      priority: '🎯 ਤੁਹਾਡੇ ਲਈ ਪਹਿਲ: ',
      closerLook: 'ਧਿਆਨ ਨਾਲ ਦੇਖਣ ਦੀ ਲੋੜ: ',
      empty: 'ਕੋਈ ਜੋਖਮ ਭਰੀ ਧਾਰਾ ਨਹੀਂ ਮਿਲੀ। ਦਸਤਖ਼ਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਇੱਕ ਵਾਰ ਖ਼ੁਦ ਪੜ੍ਹੋ।',
      listen: '🔊 ਸੁਣੋ',
      regionalExplain: '🌐 ਖੇਤਰੀ ਭਾਸ਼ਾ ਵਿੱਚ ਸਮਝੋ'
    }
  };
  const i18n = UI_I18N[currentLang] || UI_I18N.en;

  const sheet = h('article', {class: 'sheet', 'aria-label': 'Contract text'}, r.clauses.map(c => {
    const clauseDependencies = (r.dependencies || []).filter(d => d.clause_a_id === c.id || d.clause_b_id === c.id);
    const unc = c.uncertainty || {};

    const transContainer = h('div', {class: 'clause-lang-box', style: 'display:none;'});
    const transToggle = h('button', {class: 'linkbtn', type: 'button', style: 'font-size:12px;margin-left:auto;', onclick: async () => {
      if (transContainer.style.display !== 'none') { transContainer.style.display = 'none'; return; }
      try {
        const tr = await post('/translate-clause', {title: c.title, text: c.text, lang: currentLang === 'en' ? 'en_simple' : currentLang});
        transContainer.replaceChildren(
          h('strong', {style: 'display:block;margin-bottom:4px;'}, tr.topic || 'Simplified Explanation:'),
          h('p', {style: 'margin:0;font-size:14px;'}, tr.summary || tr.simplified_text || tr.plain_takeaway)
        );
        transContainer.style.display = 'block';
      } catch (err) { toast(err.message); }
    }}, i18n.regionalExplain);

    const depBadges = clauseDependencies.map(d => {
      const otherId = d.clause_a_id === c.id ? d.clause_b_id : d.clause_a_id;
      const otherTitle = d.clause_a_id === c.id ? d.clause_b_title : d.clause_a_title;
      return h('a', {class: 'dep-pill', href: 'javascript:void(0)', title: d.explanation, onclick: () => {
        const el = document.getElementById('c' + otherId);
        if (el) { el.scrollIntoView({block: 'center', behavior: 'smooth'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1800); }
      }}, `🔗 Linked with: ${otherTitle}`);
    });

    const headerKids = [
      c.title ? h('span', {}, c.title) : null,
      unc.is_ambiguous ? h('span', {class: `conf-badge conf-${unc.confidence}`}, `⚠️ ${unc.badge}`) : null,
      transToggle
    ];

    return h('section', {class: 'clause', id: 'c' + c.id},
      h('div', {class: 'cnum'}, c.number ? c.number : (c.id === 0 ? '—' : String(c.id + 1))),
      h('div', {},
        h('h3', {}, headerKids),
        h('p', {}, marks(c, r.findings)),
        transContainer));
  }));

  let sev = 'all';
  const list = h('div', {class: 'notes-list'});

  const draw = () => {
    list.replaceChildren(...r.findings.filter(f => sev === 'all' || f.severity === sev).map(f => {
      const neg = f.negotiation || {};
      const ev = f.evidence || {};
      const unc = f.uncertainty || {};

      const evidenceContainer = h('div', {class: 'evidence-box', style: 'display:none;'});
      const evToggle = h('button', {class: 'linkbtn', type: 'button', style: 'font-size:12.5px;margin-top:6px;display:inline-block;', onclick: (e) => {
        e.stopPropagation();
        evidenceContainer.style.display = evidenceContainer.style.display === 'none' ? 'block' : 'none';
      }}, i18n.evidence);

      if (ev.benchmark) {
        evidenceContainer.replaceChildren(
          h('strong', {}, i18n.exactEvidence),
          h('p', {style: 'font-style:italic;margin:4px 0 6px;'}, `"${ev.exact_quote || f.quote}"`),
          h('strong', {}, i18n.benchmark),
          h('small', {}, ev.benchmark)
        );
      }

      let voiceBtn;
      voiceBtn = h('button', {class: 'voice-btn', type: 'button', onclick: (ev) => {
        ev.stopPropagation();
        speakText(`${f.title}. ${f.why}. ${i18n.ask}${f.ask}`, currentLang, voiceBtn);
      }}, i18n.listen);

      return h('div', {
        class: 'note ' + f.severity + (f.is_priority ? ' is-priority' : ''),
        'data-f': f.id,
        role: 'button',
        tabindex: 0,
        onclick: () => f.clause_id != null && focusNote(f.id),
        onkeydown: e => { if (e.key === 'Enter' && f.clause_id != null) focusNote(f.id); }
      },
      h('div', {style: 'display:flex;justify-content:space-between;align-items:center;'},
        h('div', {style: 'display:flex;align-items:center;gap:8px;'},
          h('span', {class: 'sev ' + f.severity}, i18n.sev[f.severity] || SEV[f.severity]),
          voiceBtn
        ),
        unc.confidence === 'uncertain' || unc.is_ambiguous
          ? h('span', {class: `conf-badge conf-${unc.confidence || 'med'}`}, unc.uncertainty_badge || 'Check wording')
          : null),
      f.is_priority ? h('div', {class: 'priority-tag'}, `${i18n.priority}${f.dimension_short}`) : null,
      h('h4', {}, f.title),
      h('p', {}, f.why),
      h('p', {class: 'ask'}, h('b', {}, i18n.ask), f.ask),

      unc.is_ambiguous && unc.closer_look ? h('div', {class: 'closer-look-box'}, h('b', {}, i18n.closerLook), unc.closer_look) : null,

      neg.question_to_ask ? h('div', {class: 'neg-section'},
        h('span', {style: 'font-size:12px;font-weight:700;text-transform:uppercase;color:var(--ink2);'}, i18n.negTitle),
        h('div', {class: 'neg-question-text'}, `"${neg.question_to_ask}"`),
        h('div', {class: 'neg-btn-row'},
          h('button', {class: 'btn line small', type: 'button', onclick: (e) => { e.stopPropagation(); copy(neg.question_to_ask); }}, i18n.copyQues),
          neg.primary_counter_wording ? h('button', {class: 'btn line small', type: 'button', onclick: (e) => { e.stopPropagation(); copy(neg.primary_counter_wording); }}, i18n.copyCounter) : null)) : null,

      evToggle,
      evidenceContainer,

      f.missing ? h('div', {class: 'tag', style: 'margin-top:6px;'}, i18n.missing) : f.ai ? h('div', {class: 'tag', style: 'margin-top:6px;'}, i18n.aiCheck) : null);
    }));

    if (!r.findings.length) list.replaceChildren(h('p', {class: 'empty'}, i18n.empty));
    document.querySelectorAll('mark.hl').forEach(m => m.classList.toggle('dim', sev !== 'all' && m.dataset.sev !== sev));
  };

  const langBar = h('div', {class: 'lang-bar', role: 'group', 'aria-label': 'Language', style: 'display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;'},
    [['en', 'English'], ['hi', 'हिन्दी (Hindi)'], ['pa', 'ਪੰਜਾਬੀ (Punjabi)']].map(([k, l]) =>
      h('button', {
        type: 'button',
        class: 'btn small' + (currentLang === k ? '' : ' line'),
        style: currentLang === k
          ? 'background:var(--petrol);color:#fff;border:none;padding:5px 12px;border-radius:999px;font-size:13px;font-weight:600;cursor:pointer;'
          : 'background:#fff;color:var(--ink2);border:1px solid var(--line);padding:5px 12px;border-radius:999px;font-size:13px;font-weight:500;cursor:pointer;',
        onclick: async () => {
          currentLang = k;
          stopSpeaking();
          try {
            if (currentLang === 'en') {
              R = await api('/contracts/' + r.id);
            } else {
              R = await api(`/contracts/${r.id}/translate?lang=${currentLang}`);
            }
            viewReport(r.id, 'findings');
          } catch (err) { toast(err.message); }
        }
      }, l)
    )
  );

  const filter = h('div', {class: 'filter', role: 'group', 'aria-label': 'Filter by risk'},
    i18n.filter.map(([k, l]) =>
      h('button', {type: 'button', class: k === 'all' ? 'on' : '', 'aria-pressed': k === 'all', onclick: e => {
        sev = k;
        filter.querySelectorAll('button').forEach(b => { b.classList.remove('on'); b.setAttribute('aria-pressed', 'false'); });
        e.target.classList.add('on'); e.target.setAttribute('aria-pressed', 'true');
        draw();
      }}, l)));

  panel.append(h('div', {class: 'markup'}, sheet, h('aside', {class: 'notes'}, langBar, filter, list)));
  draw();
}

/* ---------------------------------------------------------------- tab: negotiation suggestions */
function tabNegotiate(panel, r) {
  const p = r.pack;
  if (!p.items.length) return panel.append(h('p', {class: 'empty'}, 'Nothing serious to negotiate. You can still ask for anything that matters to you.'));

  panel.append(h('div', {},
    h('p', {class: 'lede', style: 'margin-top:0;margin-bottom:20px;'}, 'A tailored negotiation strategy with questions to raise, persuasive talking points, and alternative wording for every risk warning.'),
    p.items.map(it => {
      const neg = it.negotiation || {};
      const ev = it.evidence || {};
      return h('section', {class: 'neg'},
        h('div', {class: 'sev ' + it.severity}, SEV[it.severity]),
        h('h3', {}, it.title),
        it.quote ? h('blockquote', {}, it.quote) : null,
        h('p', {}, it.why),

        neg.question_to_ask ? h('div', {style: 'margin-top:10px;'},
          h('strong', {style: 'display:block;margin-bottom:4px;'}, '💬 Diplomatic Question to Ask:'),
          h('div', {class: 'neg-question-text'}, `"${neg.question_to_ask}"`),
          h('div', {style: 'margin-top:6px;'}, h('button', {class: 'btn line small', type: 'button', onclick: () => copy(neg.question_to_ask)}, 'Copy Question'))) : null,

        neg.rationale_points && neg.rationale_points.length ? h('div', {style: 'margin-top:10px;'},
          h('strong', {}, '💡 Why to ask it (Talking Points):'),
          h('ul', {style: 'margin:6px 0 0 18px;padding:0;font-size:14.5px;color:var(--ink2);'},
            neg.rationale_points.map(pt => h('li', {style: 'margin-bottom:4px;'}, pt)))) : null,

        h('div', {style: 'margin-top:12px;'},
          h('strong', {}, 'Suggested Replacement Wording:'),
          h('div', {class: 'wording', style: 'margin-top:6px;'},
            h('span', {}, neg.primary_counter_wording || it.fix),
            h('button', {class: 'btn line small', type: 'button', onclick: () => copy(neg.primary_counter_wording || it.fix)}, 'Copy Ideal Wording'))),

        neg.fallback_counter_wording && neg.fallback_counter_wording !== (neg.primary_counter_wording || it.fix) ? h('div', {style: 'margin-top:10px;'},
          h('strong', {}, 'Fallback Compromise Wording (if they push back):'),
          h('div', {class: 'wording', style: 'margin-top:6px;background:#FAF8F5;'},
            h('span', {}, neg.fallback_counter_wording),
            h('button', {class: 'btn line small', type: 'button', onclick: () => copy(neg.fallback_counter_wording)}, 'Copy Compromise Wording'))) : null,

        ev.benchmark ? h('div', {class: 'evidence-box'},
          h('strong', {}, 'Legal & Market Benchmark:'),
          h('small', {}, ev.benchmark)) : null
      );
    }),

    h('section', {class: 'neg'},
      h('h3', {}, 'Complete Negotiation Email Draft'),
      h('textarea', {class: 'mail', readonly: true, 'aria-label': 'Email draft'}, p.email),
      h('div', {class: 'actions'},
        h('button', {class: 'btn small', type: 'button', onclick: () => copy(p.email)}, 'Copy email'),
        h('a', {class: 'btn line small', href: `/api/contracts/${r.id}/pack.docx`}, 'Download as Word file')))));
}

/* ---------------------------------------------------------------- tab: timeline & versions */
async function tabTimeline(panel, r) {
  let timelineData;
  try {
    timelineData = await api(`/contracts/${r.id}/timeline`);
  } catch (e) {
    return panel.append(h('p', {class: 'err'}, e.message));
  }

  const versions = timelineData.versions || [];
  const keyTerms = timelineData.key_terms || [];

  // Form to upload a new revised version
  const fileInput = h('input', {type: 'file', accept: '.pdf,.docx,.txt', hidden: true});
  const fileName = h('span', {style: 'font-size:13px;color:var(--ink2)'}, 'Upload revised contract file');
  const paste = h('textarea', {class: 'paste', placeholder: 'Or paste the revised version text here...', style: 'min-height:90px;'});
  const notes = h('input', {type: 'text', placeholder: 'Revision notes (e.g. Counter-draft from employer with updated notice)'});
  const upBtn = h('button', {class: 'btn small', type: 'button'}, 'Save as Next Version');
  let selectedFile = null;

  fileInput.addEventListener('change', () => {
    selectedFile = fileInput.files[0] || null;
    fileName.textContent = selectedFile ? selectedFile.name : 'Upload revised contract file';
  });

  upBtn.addEventListener('click', async () => {
    if (!selectedFile && paste.value.trim().length < 40) {
      toast('Upload a revised file or paste the text.');
      return;
    }
    const fd = new FormData();
    if (selectedFile) fd.append('file', selectedFile); else fd.append('text', paste.value);
    fd.append('notes', notes.value);
    upBtn.disabled = true; upBtn.textContent = 'Analyzing new version...';
    try {
      const res = await fetch(`/api/contracts/${r.id}/version`, {method: 'POST', body: fd});
      const j = await res.json();
      if (!res.ok) throw new Error(j.detail || 'Failed to upload version.');
      toast('New version saved!');
      R = null;
      location.hash = `#/c/${res.id}/timeline`;
    } catch (err) {
      toast(err.message);
      upBtn.disabled = false; upBtn.textContent = 'Save as Next Version';
    }
  });

  const uploadBox = h('div', {style: 'background:var(--sheet);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:28px;'},
    h('h3', {style: 'margin-bottom:8px;'}, '➕ Upload a Revised Version (Draft v' + (versions.length + 1) + ')'),
    h('p', {style: 'font-size:14.5px;color:var(--ink2);margin-bottom:12px;'}, 'Track changes across negotiation rounds. Upload the counter-offer or revised draft to see what improved or worsened.'),
    h('div', {style: 'display:grid;gap:10px;'},
      h('div', {style: 'display:flex;gap:10px;align-items:center;'},
        h('button', {class: 'btn line small', type: 'button', onclick: () => fileInput.click()}, 'Choose File'),
        fileName, fileInput),
      paste,
      notes,
      h('div', {}, upBtn)));

  // Version Timeline nodes
  const nodes = versions.map((v, idx) => {
    const isCur = v.id === r.id;
    const prev = idx > 0 ? versions[idx - 1] : null;
    const scoreDiff = prev ? v.score - prev.score : 0;
    const diffBadge = prev
      ? h('span', {class: 'chip', style: scoreDiff >= 0 ? 'color:var(--ok);font-weight:700;' : 'color:var(--high);font-weight:700;'}, `${scoreDiff >= 0 ? '+' : ''}${scoreDiff} pts`)
      : null;

    const compareBtn = prev
      ? h('a', {class: 'btn line small', href: `#/c/${prev.id}/compare/${v.id}`}, `Compare v${prev.version_num} vs v${v.version_num}`)
      : null;

    return h('div', {class: 'timeline-card' + (isCur ? ' current' : '')},
      h('div', {},
        h('div', {class: 'timeline-vnum'}, `v${v.version_num}`),
        h('div', {class: 'timeline-vdate'}, fmtDate(v.created.slice(0, 10)))),
      h('div', {},
        h('strong', {style: 'font-size:17px;'}, v.name),
        v.notes ? h('p', {style: 'font-size:14px;color:var(--ink2);margin:4px 0;'}, `Note: ${v.notes}`) : null,
        h('div', {style: 'margin-top:6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;'},
          h('span', {class: 'score-pill ' + tier(v.score)}, v.score),
          diffBadge,
          h('span', {class: 's'}, v.verdict),
          h('span', {class: 'chip'}, `${v.high_risks} high risk / ${v.total_risks} total`))),
      h('div', {style: 'display:flex;gap:8px;flex-direction:column;align-items:flex-end;'},
        !isCur ? h('a', {class: 'btn small', href: `#/c/${v.id}`}, 'Open Review') : h('span', {class: 'chip', style: 'background:var(--petrol);color:#fff;'}, 'Viewing Now'),
        compareBtn));
  });

  // Terms evolution table
  const tableRows = keyTerms.map(k => h('tr', {},
    h('td', {}, h('b', {}, `v${k.version_num}`)),
    h('td', {}, h('span', {class: 'score-pill ' + tier(k.score), style: 'font-size:14px;padding:2px 6px;'}, k.score)),
    h('td', {}, k.notice_period),
    h('td', {}, k.lock_in),
    h('td', {}, k.service_bond),
    h('td', {}, k.non_compete),
    h('td', {}, k.revisions),
    h('td', {}, k.deposit)));

  const termsEvolution = h('div', {style: 'margin-top:30px;'},
    h('h3', {}, 'Key Terms Evolution Across Versions'),
    h('table', {class: 'terms-table'},
      h('thead', {},
        h('tr', {},
          h('th', {}, 'Ver'),
          h('th', {}, 'Score'),
          h('th', {}, 'Notice'),
          h('th', {}, 'Lock-In'),
          h('th', {}, 'Bond'),
          h('th', {}, 'Non-Compete'),
          h('th', {}, 'Revisions'),
          h('th', {}, 'Deposit'))),
      h('tbody', {}, tableRows)));

  panel.append(uploadBox, h('div', {class: 'timeline-track'}, nodes), termsEvolution);
}

/* ---------------------------------------------------------------- tab: dependencies */
function tabDependencies(panel, r) {
  const deps = r.dependencies || [];
  if (!deps.length) {
    return panel.append(h('p', {class: 'empty'}, 'No conflicting or interacting clauses were detected in this contract.'));
  }

  panel.append(h('div', {},
    h('p', {class: 'lede', style: 'margin-top:0;margin-bottom:20px;'}, 'Clauses do not exist in isolation. These alerts highlight how terms in one section interact with or undermine rules in another section.'),
    deps.map(d => h('section', {class: 'neg'},
      h('div', {style: 'display:flex;gap:8px;align-items:center;flex-wrap:wrap;'},
        h('span', {class: 'dep-pill'}, `Clause ${d.clause_a_id + 1}: ${d.clause_a_title}`),
        h('span', {style: 'color:var(--ink2);font-weight:700;'}, '⟷'),
        h('span', {class: 'dep-pill'}, `Clause ${d.clause_b_id + 1}: ${d.clause_b_title}`)),
      h('h3', {style: 'margin-top:8px;'}, d.title),
      h('p', {}, d.explanation),
      h('div', {class: 'closer-look-box', style: 'margin-top:6px;'},
        h('b', {}, 'How to Protect Yourself: '), d.risk_tip),
      h('div', {style: 'margin-top:10px;display:flex;gap:10px;'},
        h('button', {class: 'btn line small', type: 'button', onclick: () => {
          location.hash = `#/c/${r.id}/findings`;
          setTimeout(() => {
            const el = document.getElementById('c' + d.clause_a_id);
            if (el) { el.scrollIntoView({block: 'center', behavior: 'smooth'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1800); }
          }, 150);
        }}, `Go to Clause ${d.clause_a_id + 1}`),
        h('button', {class: 'btn line small', type: 'button', onclick: () => {
          location.hash = `#/c/${r.id}/findings`;
          setTimeout(() => {
            const el = document.getElementById('c' + d.clause_b_id);
            if (el) { el.scrollIntoView({block: 'center', behavior: 'smooth'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1800); }
          }, 150);
        }}, `Go to Clause ${d.clause_b_id + 1}`))))));
}

/* ---------------------------------------------------------------- view: comparison & 'What changed for me?' */
async function viewComparison(oldId, newId) {
  let cmp;
  try {
    cmp = await api(`/contracts/${oldId}/compare/${newId}`);
  } catch (e) {
    return setView(h('p', {class: 'err'}, e.message), h('a', {href: `#/c/${oldId}`}, 'Back to Contract'));
  }

  const roleBar = h('div', {class: 'role-bar'});
  const roleSummaryContainer = h('div', {});

  const renderRoleSummary = (roleKey) => {
    const sum = cmp.all_role_summaries[roleKey] || cmp.role_summary;
    roleBar.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.role === roleKey));

    const favorableItems = sum.favorable.map(f => h('li', {style: 'margin-bottom:8px;'},
      h('b', {style: 'color:#0F6932;'}, `[+] ${f.clause_title}: `), f.summary));

    const unfavorableItems = sum.unfavorable.map(f => h('li', {style: 'margin-bottom:8px;'},
      h('b', {style: 'color:#A51D24;'}, `[-] ${f.clause_title}: `), f.summary));

    const neutralItems = sum.neutral.map(f => h('li', {style: 'margin-bottom:8px;'},
      h('b', {style: 'color:var(--ink2);'}, `[•] ${f.clause_title}: `), f.summary));

    roleSummaryContainer.replaceChildren(
      h('div', {class: 'takeaway-card'}, sum.executive_takeaway),
      h('div', {style: 'display:grid;grid-template-columns:repeat(auto-fit, minmax(280px, 1fr));gap:20px;margin-bottom:28px;'},
        h('div', {style: 'background:#F0FFF4;border:1px solid #C6F6D5;border-radius:10px;padding:16px;'},
          h('h4', {style: 'color:#0F6932;margin-bottom:8px;'}, `🟢 Favorable for You (${sum.counts.favorable})`),
          favorableItems.length ? h('ul', {style: 'margin:0;padding-left:18px;font-size:14.5px;'}, favorableItems) : h('p', {class: 'empty', style: 'padding:4px 0;'}, 'No notable favorable changes.')),
        h('div', {style: 'background:#FFF5F5;border:1px solid #FED7D7;border-radius:10px;padding:16px;'},
          h('h4', {style: 'color:#A51D24;margin-bottom:8px;'}, `🔴 Unfavorable / New Risks (${sum.counts.unfavorable})`),
          unfavorableItems.length ? h('ul', {style: 'margin:0;padding-left:18px;font-size:14.5px;'}, unfavorableItems) : h('p', {class: 'empty', style: 'padding:4px 0;'}, 'No new unfavorable restrictions.')),
        h('div', {style: 'background:var(--sheet);border:1px solid var(--line);border-radius:10px;padding:16px;'},
          h('h4', {style: 'color:var(--ink2);margin-bottom:8px;'}, `⚪ Neutral / Administrative (${sum.counts.neutral})`),
          neutralItems.length ? h('ul', {style: 'margin:0;padding-left:18px;font-size:14.5px;'}, neutralItems) : h('p', {class: 'empty', style: 'padding:4px 0;'}, 'No other adjustments.'))));
  };

  const roles = [['tenant', 'Tenant'], ['freelancer', 'Freelancer / Consultant'], ['employee', 'Employee'], ['vendor', 'Vendor / Supplier']];
  roles.forEach(([rKey, rLabel]) => {
    roleBar.append(h('button', {
      type: 'button',
      class: 'role-btn' + (rKey === cmp.active_role ? ' on' : ''),
      'data-role': rKey,
      onclick: () => renderRoleSummary(rKey)
    }, rLabel));
  });

  const head = h('div', {class: 'compare-head'},
    h('div', {style: 'display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:14px;'},
      h('div', {},
        h('a', {href: `#/c/${cmp.new_id}`, style: 'font-size:13px;font-weight:600;text-decoration:none;display:inline-block;margin-bottom:6px;'}, '← Back to Contract Review'),
        h('h1', {style: 'font-size:28px;font-weight:800;'}, `Version Comparison: ${cmp.old_name} ➔ ${cmp.new_name}`)),
      h('div', {style: 'display:flex;gap:12px;align-items:center;'},
        h('span', {class: 'score-pill ' + tier(cmp.old_score)}, cmp.old_score),
        h('span', {style: 'font-size:20px;font-weight:800;color:var(--ink2);'}, '➔'),
        h('span', {class: 'score-pill ' + tier(cmp.new_score)}, cmp.new_score),
        h('span', {class: 'chip', style: cmp.score_delta >= 0 ? 'color:var(--ok);font-weight:800;' : 'color:var(--high);font-weight:800;'},
          `${cmp.score_delta >= 0 ? '+' : ''}${cmp.score_delta} Safe Points`))),
    h('div', {style: 'margin-top:16px;border-top:1px solid var(--wash);padding-top:14px;'},
      h('label', {style: 'font-weight:700;font-size:15px;display:block;'}, '🎯 “What changed for me?” — Select your perspective:'),
      roleBar,
      roleSummaryContainer));

  // Side-by-side evidence diff cards
  const diffCards = cmp.diff_items.filter(d => d.status !== 'unchanged').map(d => {
    const cls = d.classification;
    const impactClass = cls.impact === 'favorable' ? 'change-favorable' : cls.impact === 'unfavorable' ? 'change-unfavorable' : 'change-neutral';
    const impactLabel = cls.impact === 'favorable' ? 'Favorable (+)' : cls.impact === 'unfavorable' ? 'Unfavorable (-)' : 'Neutral (•)';

    return h('div', {class: 'diff-card'},
      h('div', {style: 'display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;'},
        h('h4', {}, (d.new_clause || d.old_clause || {}).get?.('title') || `Clause ${d.display_num}`),
        h('span', {class: 'change-pill ' + impactClass}, impactLabel)),
      h('p', {style: 'margin:4px 0 8px;font-size:14.5px;color:var(--ink2);'}, cls.summary),
      h('div', {class: 'diff-cols'},
        h('div', {class: 'diff-col old'},
          h('b', {}, 'Old Version:'),
          d.old_clause ? d.old_clause.text : h('i', {style: 'color:var(--ink2);'}, '[Clause not present in old version]')),
        h('div', {class: 'diff-col new'},
          h('b', {}, 'New Version:'),
          d.new_clause ? d.new_clause.text : h('i', {style: 'color:var(--ink2);'}, '[Clause deleted in new version]'))));
  });

  const diffSection = h('div', {style: 'margin-top:20px;'},
    h('h3', {style: 'margin-bottom:14px;'}, `Evidence-Backed Clause Diffs (${cmp.stats.modified} modified, ${cmp.stats.added} added, ${cmp.stats.removed} removed)`),
    diffCards.length ? diffCards : h('p', {class: 'empty'}, 'All clauses are identical between these two versions.'));

  setView(head, diffSection);
  renderRoleSummary(cmp.active_role);
}

/* ---------------------------------------------------------------- existing redlines, money, deadlines tabs */
function tabRedlines(panel, r) {
  if (!r.redlines.length) return panel.append(h('p', {class: 'empty'}, 'You have not set any red lines. Set them once and every contract is checked against them. ', h('a', {href: '#/redlines'}, 'Set your red lines')));
  const lab = {pass: 'Kept', breach: 'Broken', unknown: 'Not stated'};
  panel.append(h('div', {}, r.redlines.map(x => h('div', {class: 'rl'}, h('span', {class: 'status s-' + x.status}, lab[x.status]),
    h('div', {}, h('strong', {}, x.label), x.detail ? h('small', {style: 'display:block;color:var(--ink2)'}, x.detail) : null),
    x.clause_id != null ? h('button', {class: 'linkbtn', type: 'button', onclick: () => {
      location.hash = `#/c/${r.id}/findings`;
      setTimeout(() => { const el = document.getElementById('c' + x.clause_id); if (el) { el.scrollIntoView({block: 'center'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1800); } }, 150);
    }}, 'Show the clause') : h('span'))),
    h('p', {style: 'margin-top:18px'}, h('a', {href: '#/redlines'}, 'Edit my red lines'))));
}

function tabMoney(panel, r) {
  const out = h('div', {});
  const draw = m => {
    const curr = (m.financials && m.financials.currency) || 'INR';
    const fmt = val => val != null ? fmtCurrency(val, curr) : '';
    const finCard = m.financials ? h('div', {class: 'financials-summary-box', style: 'background:#F5F9FA;border:1px solid #C4DDE2;border-radius:8px;padding:14px;margin-bottom:16px;'},
      h('div', {style: 'font-weight:700;font-size:14px;text-transform:uppercase;letter-spacing:0.5px;color:var(--petrol);margin-bottom:10px;'}, 'Financial Risk Snapshot'),
      h('div', {style: 'display:grid;grid-template-columns:repeat(auto-fit, minmax(130px, 1fr));gap:10px;text-align:center;'},
        h('div', {style: 'background:#fff;padding:10px 8px;border-radius:6px;border:1px solid var(--line);'}, h('small', {style: 'display:block;color:var(--ink2);font-size:12px;margin-bottom:2px;'}, 'Total Value'), h('b', {style: 'font-size:16px;color:var(--ink);'}, fmt(m.financials.total_value))),
        h('div', {style: 'background:#fff;padding:10px 8px;border-radius:6px;border:1px solid var(--line);'}, h('small', {style: 'display:block;color:var(--ink2);font-size:12px;margin-bottom:2px;'}, 'Fee At Risk'), h('b', {style: 'font-size:16px;color:#B91C1C;'}, `${m.financials.at_risk_percentage}%`)),
        h('div', {style: 'background:#fff;padding:10px 8px;border-radius:6px;border:1px solid var(--line);'}, h('small', {style: 'display:block;color:var(--ink2);font-size:12px;margin-bottom:2px;'}, 'Client Liability Cap'), h('b', {style: 'font-size:16px;color:var(--ink);'}, m.financials.liability_cap_client ? fmt(m.financials.liability_cap_client) : 'Not Capped')),
        h('div', {style: 'background:#fff;padding:10px 8px;border-radius:6px;border:1px solid var(--line);'}, h('small', {style: 'display:block;color:var(--ink2);font-size:12px;margin-bottom:2px;'}, 'Your Liability Cap'), h('b', {style: 'font-size:16px;color:#B91C1C;'}, m.financials.liability_cap_provider ? fmt(m.financials.liability_cap_provider) : 'Unlimited (Uncapped)'))
      )
    ) : null;

    out.replaceChildren(
      finCard,
      h('p', {class: 'big'}, m.summary),
      m.lines.length ? h('div', {class: 'tbl'}, m.lines.map(l => h('div', {class: 'r'}, h('div', {}, l.label, l.note ? h('small', {}, l.note) : null), h('b', {}, l.display)))) : null,
      h('p', {class: 'empty', style: 'padding-left:0'}, 'These are estimates from the amounts and periods written in the contract. Change the boxes to try your own situation.'));
  };
  const form = h('form', {onsubmit: e => e.preventDefault()}, r.money.inputs.map(i => h('div', {class: 'field' + (i.type === 'bool' ? ' check' : '')},
    i.type === 'bool'
      ? [h('input', {type: 'checkbox', id: 'in-' + i.key, checked: i.value, 'data-k': i.key}), h('label', {for: 'in-' + i.key}, i.label)]
      : [h('label', {for: 'in-' + i.key}, i.label), h('input', {type: 'number', id: 'in-' + i.key, value: i.value, min: 0, step: 'any', 'data-k': i.key})])));
  let t;
  form.addEventListener('input', () => { clearTimeout(t); t = setTimeout(async () => {
    const p = {}; form.querySelectorAll('[data-k]').forEach(el => p[el.dataset.k] = el.type === 'checkbox' ? el.checked : el.value);
    try { draw(await post(`/contracts/${r.id}/money`, p)); } catch (e) { toast(e.message); }
  }, 250); });
  panel.append(h('div', {class: 'two'}, r.money.inputs.length ? form : h('div'), out)); draw(r.money);
}

function tabDeadlines(panel, r) {
  const d = r.deadlines;
  const date = h('input', {type: 'date', id: 'sd', value: d.start_date || ''});
  const save = h('button', {class: 'btn small', type: 'button', onclick: async () => {
    try { await post(`/contracts/${r.id}/start-date`, {date: date.value || null}); R = null; await viewReport(r.id, 'deadlines'); toast('Dates updated'); } catch (e) { toast(e.message); }
  }}, 'Calculate dates');
  const list = h('div', {}, d.dated.map(x => h('div', {class: 'dl'},
    h('div', {class: 'd'}, fmtDate(x.date).split(' ').slice(0, 2).join(' '), h('span', {}, fmtDate(x.date).split(' ')[2])),
    h('div', {}, h('strong', {}, x.label), h('small', {}, x.source.length > 120 ? x.source.slice(0, 117) + '...' : x.source)), when(x.days_left))),
    d.relative.map(x => h('div', {class: 'dl'}, h('div', {class: 'd'}, '?'), h('div', {}, h('strong', {}, x.label), h('small', {}, x.source.length > 120 ? x.source.slice(0, 117) + '...' : x.source)), h('span', {class: 'when'}, x.when))));
  panel.append(h('div', {class: 'two'}, h('div', {},
    h('div', {class: 'field'}, h('label', {for: 'sd'}, 'When does this contract start?'), date),
    save, h('p', {class: 'empty', style: 'padding-left:0'}, 'Probation, lock-in, bond and renewal dates are counted from this day.'),
    d.dated.length ? h('a', {class: 'btn line small', href: `/api/contracts/${r.id}/deadlines.ics`}, 'Add to my calendar') : null),
    (d.dated.length || d.relative.length) ? list : h('p', {class: 'empty'}, 'No dates or time periods were found in this contract.')));
}

/* ---------------------------------------------------------------- red lines page */
async function viewRedlines() {
  const data = await api('/redlines');
  const kind = h('select', {id: 'kind'}, data.kinds.map(k => h('option', {value: k.kind}, k.label.replace('___', '...'))));
  const val = h('input', {type: 'text', id: 'val'});
  const valField = h('div', {class: 'field'}, h('label', {for: 'val'}, 'Value'), val);
  const sync = () => { const k = data.kinds.find(x => x.kind === kind.value); valField.style.display = k.input ? '' : 'none'; val.type = k.input === 'number' ? 'number' : 'text'; val.value = k.default ?? ''; valField.firstChild.textContent = k.unit ? `Value (${k.unit})` : 'Phrase'; };
  kind.addEventListener('change', sync);
  const add = h('button', {class: 'btn', type: 'button', onclick: async () => {
    try { await post('/redlines', {kind: kind.value, value: val.value}); R = null; viewRedlines(); toast('Red line added'); } catch (e) { toast(e.message); }
  }}, 'Add red line');
  const form = h('div', {}, h('div', {class: 'field'}, h('label', {for: 'kind'}, 'Rule'), kind), valField, add);
  const list = data.rules.length ? h('div', {class: 'rows', style: 'margin-top:0'}, data.rules.map(x => h('div', {class: 'rl', style: 'grid-template-columns:1fr auto'}, h('strong', {}, x.label),
    h('button', {class: 'linkbtn', type: 'button', onclick: async () => { await api('/redlines/' + x.id, {method: 'DELETE'}); R = null; viewRedlines(); }}, 'Remove'))))
    : h('p', {class: 'empty'}, 'No red lines yet. Add the first rule you never want a contract to break.');
  setView(h('div', {class: 'pagehead'}, h('h1', {}, 'My red lines'), h('p', {}, 'Rules you never want a contract to break. Every contract you review is checked against them, and each broken rule adds risk points.')),
    h('div', {class: 'two'}, form, list));
  sync();
}

/* ---------------------------------------------------------------- deadlines page */
async function viewDeadlines() {
  const {items, waiting} = await api('/alerts');
  const groups = [['Overdue and this week', i => i.days_left <= 7], ['Next 30 days', i => i.days_left > 7 && i.days_left <= 30], ['Later', i => i.days_left > 30]];
  const body = items.length ? groups.map(([t, fn]) => {
    const g = items.filter(fn).sort((a, b) => a.days_left - b.days_left);
    return g.length ? h('section', {style: 'margin-bottom:30px'}, h('h2', {style: 'font-size:20px;font-weight:600'}, t),
      g.map(x => h('div', {class: 'dl'}, h('div', {class: 'd'}, fmtDate(x.date).split(' ').slice(0, 2).join(' '), h('span', {}, fmtDate(x.date).split(' ')[2])),
        h('div', {}, h('strong', {}, x.label), h('small', {}, h('a', {href: '#/c/' + x.contract_id + '/deadlines'}, x.contract))), when(x.days_left)))) : null;
  }) : h('p', {class: 'empty'}, 'No dates yet. Review a contract and its notice periods, renewals and end dates will appear here.');
  setView(h('div', {class: 'pagehead'}, h('h1', {}, 'Deadlines'), h('p', {}, 'Every date from your contracts in one place, soonest first. Open a contract to add its dates to your calendar with a 7-day reminder.')),
    body, waiting.length ? h('section', {}, h('h2', {style: 'font-size:20px;font-weight:600'}, 'Waiting for a start date'),
      waiting.map(w => h('div', {class: 'dl', style: 'grid-template-columns:1fr auto'}, h('div', {}, h('strong', {}, w.contract), h('small', {}, `${w.count} period${w.count > 1 ? 's' : ''} counted from the start date`)),
        h('a', {href: `#/c/${w.contract_id}/deadlines`}, 'Set the start date')))) : null);
}

route();
