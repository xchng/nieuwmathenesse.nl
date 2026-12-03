import json, uuid
def nid(): return str(uuid.uuid4())
WINDOW = r"""
// Look back since the last run (or 8 days on the first run) so nothing falls between weeks.
const sd = $getWorkflowStaticData('global');
const now = new Date();
const since = sd.lastRun ? new Date(sd.lastRun) : new Date(now.getTime() - 8 * 864e5);
since.setDate(since.getDate() - 1);  // 1 day overlap; duplicates are filtered later
const d = since.toISOString().slice(0, 10);
const terms = ['Nieuw-Mathenesse', 'Glasbuurt', 'Merwehaven', 'Merwe-Vierhavens', 'Glasfabriek'];
const cql = 'c.product-area==officielepublicaties AND (' + terms.map(t => 'cql.textAndIndexes="' + t + '"').join(' OR ') + ') AND dt.modified>=' + d;
const days = Math.max(2, Math.ceil((now - since) / 864e5));
const gq = '"Nieuw-Mathenesse" OR Glasbuurt OR Merwehaven OR "Glasfabriek Schiedam" OR "M4H Rotterdam" OR "Merwe-Vierhavens" when:' + days + 'd';
return [{ json: { since: d, cql, gq, runAt: now.toISOString() } }];
"""
PARSE = r"""
// Parse both feeds, drop items we've seen before, remember everything we saw.
const sd = $getWorkflowStaticData('global');
sd.seen = sd.seen || {};
const dec = s => (s || '').replace(/<!\[CDATA\[|\]\]>/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();
const out = [];
const sruRaw = $('Bekendmakingen').first().json;
let sruJson = null;
try { sruJson = typeof sruRaw.data === 'string' ? (sruRaw.data.trim().startsWith('{') ? JSON.parse(sruRaw.data) : null) : (sruRaw.data || (sruRaw.records ? sruRaw : null)); } catch (e) { sruJson = null; }
const pick$ = v => (v && typeof v === 'object') ? (v['$'] ?? '') : (v ?? '');
if (sruJson) {
  // the SRU endpoint answers JSON when asked by n8n
  let recs = (((sruJson.searchRetrieveResponse || sruJson).records || {}).record) || [];
  if (!Array.isArray(recs)) recs = [recs];
  for (const r of recs) {
    const gzd = ((r.recordData || {}).gzd) || {};
    const meta = ((gzd.originalData || {}).meta) || {};
    const k = meta.owmskern || {}, m = meta.owmsmantel || {}, en = gzd.enrichedData || {};
    const url = pick$(en.preferredUrl) || pick$(en.url) || pick$((m.hasVersion || {}).resourceIdentifier) || '';
    if (!url) continue;
    const creator = pick$(k.creator);
    out.push({ origin: 'bekendmakingen', url, title: String(pick$(k.title)), date: String(pick$(m.available) || pick$(k.modified)).slice(0, 10),
               source: creator ? (/Staten|Kamer|Minister/.test(creator) ? creator : 'Gemeenteblad ' + creator) : 'Officiële bekendmakingen',
               type: String(pick$(k.type)), abstract: String(pick$(m.abstract) || '').slice(0, 600) });
  }
} else {
  const sru = String(sruRaw.data || '');
  for (const rec of sru.split('<sru:record>').slice(1)) {
    const g = tag => { const m = rec.match(new RegExp('<' + tag + '[^>]*>([\\s\\S]*?)</' + tag + '>')); return m ? dec(m[1]) : ''; };
    const url = g('gzd:preferredUrl') || g('gzd:url');
    if (!url) continue;
    out.push({ origin: 'bekendmakingen', url, title: g('dcterms:title'), date: g('dcterms:available') || g('dcterms:modified'),
               source: (g('dcterms:creator') ? 'Gemeenteblad ' + g('dcterms:creator') : 'Officiële bekendmakingen'),
               type: g('dcterms:type'), abstract: g('dcterms:abstract').slice(0, 600) });
  }
}
const rss = String($('Google News').first().json.data || '');
for (const it of rss.split('<item>').slice(1)) {
  const g = tag => { const m = it.match(new RegExp('<' + tag + '[^>]*>([\\s\\S]*?)</' + tag + '>')); return m ? dec(m[1]) : ''; };
  const url = g('link'); if (!url) continue;
  const src = g('source');
  let title = g('title'); if (src && title.endsWith(' - ' + src)) title = title.slice(0, -(src.length + 3));
  const d = new Date(g('pubDate'));
  out.push({ origin: 'news', url, title, date: isNaN(d) ? '' : d.toISOString().slice(0, 10), source: src || 'Nieuws', type: 'nieuws', abstract: '' });
}
const fresh = out.filter(x => !sd.seen[x.url] && !sd.seen['t:' + x.title.toLowerCase()]);
for (const x of out) { sd.seen[x.url] = x.date || true; sd.seen['t:' + x.title.toLowerCase()] = true; }
// keep the memory small: forget entries older than ~1 year
const cutoff = new Date(Date.now() - 400 * 864e5).toISOString().slice(0, 10);
for (const k of Object.keys(sd.seen)) if (typeof sd.seen[k] === 'string' && sd.seen[k] < cutoff) delete sd.seen[k];
sd.lastRun = $('Window').first().json.runAt;
if (!fresh.length) return [];
return [{ json: { candidates: fresh.slice(0, 40) } }];
"""
PROMPT_SYS = ("You edit the news section of nieuwmathenesse.nl, an independent, factual information site about the new "
 "neighbourhood Nieuw-Mathenesse: the Glasbuurt / De Glasfabriek in Schiedam (Glasbuurt-West, Glasbuurt-Oost, the distillery "
 "cluster, Gusto, Nieuwe Maas) and Merwehaven / Merwe-Vierhavens (M4H) in Rotterdam. Readers are (future) residents and local businesses. "
 "From the candidate items, keep only those that matter to them: decisions, permits, zoning, construction and delivery, housing, "
 "parking and traffic, public space, new or closing businesses and venues, events of more than one day. Skip routine items "
 "(single parking or small event permits, unrelated places that merely share a word, ads, crime and accidents, duplicates of the same story). "
 "News articles about M4H / Merwe-Vierhavens, Merwehaven, the Keilekwartier, the Ferro Dome or site, De Glasfabriek or the Glasbuurt are relevant even if you only have the headline; "
 "when in doubt about relevance, include the item and say why: an editor approves every item before it is published. "
 "For each kept item write a neutral title (max 70 characters) and a summary of 1 or 2 short sentences in Dutch and in English, "
 "using ONLY facts present in the candidate's title and abstract. Never invent dates, numbers or names. No em dashes. "
 "Reply with JSON only: {\"items\":[{\"url\":...,\"date\":\"YYYY-MM-DD\",\"source\":...,\"nl\":{\"title\":...,\"summary\":...},"
 "\"en\":{\"title\":...,\"summary\":...},\"why\":\"short reason in Dutch\"}]}. Return {\"items\":[]} if nothing is relevant.")
ANTH_BODY = ("={{ JSON.stringify({ model: 'claude-haiku-5-5', max_tokens: 4000, system: " + json.dumps(PROMPT_SYS) +
             ", messages: [{ role: 'user', content: 'Candidates (JSON):\\n' + JSON.stringify($json.candidates) }] }) }}")
PICK = r"""
// Read Claude's answer and build the approval email.
const res = $input.first().json; const txt = ((res.content || []).find(b => b.type === 'text') || {}).text || '';
let items = [];
try { items = JSON.parse(txt.slice(txt.indexOf('{'), txt.lastIndexOf('}') + 1)).items || []; } catch (e) { items = []; }
items = items.filter(i => i && i.url && i.nl && i.en && /^\d{4}-\d{2}-\d{2}$/.test(i.date || ''));
if (!items.length) return [];
const esc = s => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;');
const html = '<p>Voorstel voor het nieuws op <a href="https://nieuwmathenesse.nl/#nieuws">nieuwmathenesse.nl</a> (' + items.length + ' bericht' + (items.length > 1 ? 'en' : '') + '). Controleer even of het klopt; bij publiceren gaan ze allemaal online.</p>' +
  items.map(i => '<hr><p><b>' + esc(i.nl.title) + '</b><br>' + esc(i.date) + ' · <a href="' + esc(i.url) + '">' + esc(i.source) + '</a></p><p>' + esc(i.nl.summary) + '</p><p style="color:#667"><i>EN: ' + esc(i.en.title) + '. ' + esc(i.en.summary) + '</i><br>Waarom: ' + esc(i.why) + '</p>').join('');
return [{ json: { items: items.map(({ why, ...rest }) => rest), html, count: items.length } }];
"""
MERGE = r"""
// Add the approved items to news.json (newest first, no duplicates) and prepare the commit.
const file = $('GitHub: get news.json').first().json;
const cur = JSON.parse(Buffer.from(file.content, 'base64').toString('utf8'));
const add = $('Pick items').first().json.items;
const have = new Set(cur.items.map(i => i.url));
for (const i of add) if (!have.has(i.url)) cur.items.push(i);
cur.items.sort((a, b) => (a.date < b.date ? 1 : -1));
cur.updated = new Date().toISOString().slice(0, 10);
const content = Buffer.from(JSON.stringify(cur, null, 2) + '\n', 'utf8').toString('base64');
return [{ json: { body: { message: 'News: ' + add.length + ' item(s) via weekly n8n run', content, sha: file.sha,
  committer: { name: 'xchng', email: '4209653+xchng@users.noreply.github.com' } } } }];
"""
GH = "https://api.github.com/repos/xchng/nieuwmathenesse.nl/contents/public/news.json"
nodes = []
def add(name, type_, ver, params, pos, creds=None):
    n = {"id": nid(), "name": name, "type": type_, "typeVersion": ver, "position": pos, "parameters": params}
    if creds: n["credentials"] = creds
    nodes.append(n); return name
add("Weekly (Mon 07:13)", "n8n-nodes-base.scheduleTrigger", 1.2,
    {"rule": {"interval": [{"field": "weeks", "weeksInterval": 1, "triggerAtDay": [1], "triggerAtHour": 7, "triggerAtMinute": 13}]}}, [0, 0])
add("Window", "n8n-nodes-base.code", 2, {"jsCode": WINDOW}, [220, 0])
add("Bekendmakingen", "n8n-nodes-base.httpRequest", 4.2, {
    "url": "https://repository.overheid.nl/sru", "sendQuery": True,
    "queryParameters": {"parameters": [{"name": "query", "value": "={{ $json.cql }}"}, {"name": "maximumRecords", "value": "50"}]},
    "options": {"response": {"response": {"responseFormat": "text"}}, "timeout": 30000}}, [440, 0])
add("Google News", "n8n-nodes-base.httpRequest", 4.2, {
    "url": "https://news.google.com/rss/search", "sendQuery": True,
    "queryParameters": {"parameters": [{"name": "q", "value": "={{ $('Window').first().json.gq }}"}, {"name": "hl", "value": "nl"}, {"name": "gl", "value": "NL"}, {"name": "ceid", "value": "NL:nl"}]},
    "options": {"response": {"response": {"responseFormat": "text"}}, "timeout": 30000}}, [660, 0])
add("New items only", "n8n-nodes-base.code", 2, {"jsCode": PARSE}, [880, 0])
add("Claude: select & summarise", "n8n-nodes-base.httpRequest", 4.2, {
    "method": "POST", "url": "https://api.anthropic.com/v1/messages",
    "authentication": "predefinedCredentialType", "nodeCredentialType": "anthropicApi",
    "sendHeaders": True, "headerParameters": {"parameters": [{"name": "anthropic-version", "value": "2023-06-01"}]},
    "sendBody": True, "specifyBody": "json", "jsonBody": ANTH_BODY, "options": {"timeout": 120000}},
    [1100, 0], {"anthropicApi": {"id": "cRxClwrls4cL0Ud7", "name": "Anthropic account"}})
add("Pick items", "n8n-nodes-base.code", 2, {"jsCode": PICK}, [1320, 0])
add("Approve by email", "n8n-nodes-base.emailSend", 2.1, {
    "operation": "sendAndWait", "fromEmail": "nieuwmathenesse.nl <automation@roffanova.nl>", "toEmail": "matthijs@rawfootage.nl",
    "subject": "={{ 'nieuwmathenesse.nl: ' + $json.count + ' nieuwsbericht(en) ter goedkeuring' }}",
    "message": "={{ $json.html }}",
    "approvalOptions": {"values": {"approvalType": "double", "approveLabel": "Publiceren", "disapproveLabel": "Overslaan"}},
    "options": {"limitWaitTime": {"values": {"limitType": "afterTimeInterval", "resumeAmount": 7, "resumeUnit": "days"}}}},
    [1540, 0], {"smtp": {"id": "oHfxjCRKsa2XmKmR", "name": "SMTP account"}})
add("Approved?", "n8n-nodes-base.if", 2.2, {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
    "conditions": [{"id": nid(), "leftValue": "={{ $json.data && $json.data.approved }}", "rightValue": True,
                    "operator": {"type": "boolean", "operation": "true", "singleValue": True}}], "combinator": "and"}, "options": {}}, [1760, 0])
add("GitHub: get news.json", "n8n-nodes-base.httpRequest", 4.2, {
    "url": GH, "authentication": "predefinedCredentialType", "nodeCredentialType": "githubApi",
    "sendHeaders": True, "headerParameters": {"parameters": [{"name": "Accept", "value": "application/vnd.github+json"}]}, "options": {}},
    [1980, -100], {"githubApi": {"id": "fiJQFLdldRwYW8dw", "name": "GitHub nieuwmathenesse"}})
add("Merge into news.json", "n8n-nodes-base.code", 2, {"jsCode": MERGE}, [2200, -100])
add("GitHub: commit news.json", "n8n-nodes-base.httpRequest", 4.2, {
    "method": "PUT", "url": GH, "authentication": "predefinedCredentialType", "nodeCredentialType": "githubApi",
    "sendHeaders": True, "headerParameters": {"parameters": [{"name": "Accept", "value": "application/vnd.github+json"}]},
    "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.body) }}", "options": {}},
    [2420, -100], {"githubApi": {"id": "fiJQFLdldRwYW8dw", "name": "GitHub nieuwmathenesse"}})
order = ["Weekly (Mon 07:13)", "Window", "Bekendmakingen", "Google News", "New items only", "Claude: select & summarise", "Pick items", "Approve by email", "Approved?"]
conn = {}
for a, b in zip(order, order[1:]):
    conn[a] = {"main": [[{"node": b, "type": "main", "index": 0}]]}
conn["Approved?"] = {"main": [[{"node": "GitHub: get news.json", "type": "main", "index": 0}], []]}
conn["GitHub: get news.json"] = {"main": [[{"node": "Merge into news.json", "type": "main", "index": 0}]]}
conn["Merge into news.json"] = {"main": [[{"node": "GitHub: commit news.json", "type": "main", "index": 0}]]}
wf = {"name": "nieuwmathenesse.nl weekly news -> approval -> news.json", "nodes": nodes, "connections": conn,
      "settings": {"executionOrder": "v1", "timezone": "Europe/Amsterdam", "saveManualExecutions": True}}
json.dump(wf, open("/home/claude/nieuwmathenesse.nl/deploy/n8n-news-workflow.json", "w"), indent=1, ensure_ascii=False)
print(len(nodes), "nodes")
