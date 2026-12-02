const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {transform, correctGraph, sameDocument} = require('../scripts/refresh-video-url-semantics.cjs');
const root = path.resolve(__dirname, '..');
const baseline = '38b690cbc24cfe05e6ee99026d95a40688e9e9d4';
const ld = () => /(<script\b[^>]*\btype\s*=\s*["']application\/ld\+json["'][^>]*>)([\s\S]*?)(<\/script\s*>)/gi;
const graphs = html => [...html.matchAll(ld())].map(m => JSON.parse(m[2]));
const outside = html => html.replace(ld(), '$1__JSON_LD_BODY__$3');
function nodes(graph) { const out=[]; (function visit(x) { if(!x || typeof x !== 'object') return; if(!Array.isArray(x) && [].concat(x['@type'] || []).includes('VideoObject')) out.push(x); Object.values(x).forEach(visit); })(graph); return out; }
const html = (graph, canonical='https://www.valiantdoor.com/videos/test') => `<html><head><link href="${canonical}" rel="canonical"><script type="application/ld+json">\n${JSON.stringify(graph)}\n</script></head><body><h1>Owner text</h1><video controls src="/file.mp4"></video></body></html>`;

test('all 88 diagnosed baseline pages lose only the bad optional VideoObject property', () => {
  const files = execFileSync('git',['ls-tree','-r','--name-only',baseline,'--','public/videos','public/garage-door-spring-replacement/index.html'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(f=>f.endsWith('.html'));
  let changed=0, removedContent=0, removedEmbed=0;
  for(const file of files) {
    const before=execFileSync('git',['show',`${baseline}:${file}`],{cwd:root,encoding:'utf8'});
    const after=transform(before);
    assert.equal(outside(after),outside(before),file+' visible HTML changed');
    assert.equal(transform(after),after,file+' not idempotent');
    const beforeGraphs=graphs(before), afterGraphs=graphs(after), expected=structuredClone(beforeGraphs);
    for(let i=0;i<expected.length;i++)for(const node of nodes(expected[i])) {
      if(file==='public/garage-door-spring-replacement/index.html' && node.contentUrl==='https://www.youtube.com/watch?v=t65x9q7ssRU') { delete node.contentUrl; removedContent++; }
      const canonical='https://www.valiantdoor.com/'+file.replace(/^public\//,'').replace(/\/index\.html$/,'');
      if(file.startsWith('public/videos/') && node.embedUrl===canonical && /\.mp4(?:\?|$)/.test(node.contentUrl || '')) { delete node.embedUrl; removedEmbed++; }
    }
    assert.deepEqual(afterGraphs,expected,file+' other graph fields changed');
    if(after!==before)changed++;
    const current=fs.readFileSync(path.join(root,file),'utf8');
    assert.equal(transform(current),current,file+' shipped source still has bad URL semantics');
    assert.deepEqual(nodes(graphs(current)),nodes(afterGraphs),file+' video metadata or transport changed');
  }
  assert.equal(changed,88); assert.equal(removedContent,1); assert.equal(removedEmbed,87);
});

test('valid player URLs, unrelated schema properties and a sole/mismatched transport remain unchanged', () => {
  const graph={'@context':'https://schema.org','@graph':[
    {'@type':'VideoObject', contentUrl:'https://cdn.example.com/media.mp4', embedUrl:'https://www.valiantdoor.com/embed/test', name:'Native video', thumbnailUrl:'/thumb.webp', uploadDate:'2026-06-23'},
    {'@type':'VideoObject', contentUrl:'https://www.youtube.com/watch?v=one', embedUrl:'https://www.youtube.com/embed/two'},
    {'@type':'VideoObject', contentUrl:'https://www.youtube.com/watch?v=one'},
    {'@type':'VideoObject', embedUrl:'https://www.valiantdoor.com/videos/test'},
    {'@type':'ImageObject',contentUrl:'https://www.youtube.com/watch?v=one',embedUrl:'https://www.valiantdoor.com/videos/test',creator:{'@type':'Organization',name:'Owner'}},
    {'@type':'WebPage',url:'https://www.valiantdoor.com/videos/test',embedUrl:'https://www.valiantdoor.com/videos/test'}
  ]};
  const before=html(graph); assert.equal(transform(before),before);
});

test('matching YouTube player permits removing only its watch-page contentUrl', () => {
  const graph={'@type':['CreativeWork','VideoObject'],name:'Keep name',contentUrl:'https://www.youtube.com/watch?v=same',embedUrl:'https://www.youtube-nocookie.com/embed/same',description:'Keep <text>',uploadDate:'2026-06-23'};
  const result=graphs(transform(html(graph)))[0]; const expected=structuredClone(graph);delete expected.contentUrl;
  assert.deepEqual(result,expected);
  assert.ok(result.embedUrl);assert.equal(result.uploadDate,'2026-06-23');
});

test('native transport remains intact when optional self-watch embed is removed', () => {
  const graph={'@type':'VideoObject',contentUrl:'https://cdn.example.com/video.MP4?token=public',embedUrl:'https://www.valiantdoor.com/videos/test/',thumbnailUrl:['https://cdn.example.com/thumb.webp'],creator:{'@type':'Organization',name:'Valiant'}};
  const expected=structuredClone(graph);delete expected.embedUrl;
  assert.deepEqual(graphs(transform(html(graph)))[0],expected);
  assert.equal(sameDocument('https://evil.example/videos/test','https://www.valiantdoor.com/videos/test'),false);
});

test('invalid JSON and unknown URL protocols are left alone; generated JSON remains script-safe', () => {
  const malformed='<script type="application/ld+json">{broken</script>';assert.equal(transform(malformed),malformed);
  const graph={'@type':'VideoObject',contentUrl:'data:video/mp4;base64,AA',embedUrl:'https://www.valiantdoor.com/videos/test'};
  const before=html(graph);assert.equal(transform(before),before);
  const safe={'@type':'VideoObject',contentUrl:'https://cdn.example.com/x.mp4',embedUrl:'https://www.valiantdoor.com/videos/test',description:'</script><img onerror="bad">'};
  const safeBody=JSON.stringify(safe).replace(/</g,'\\u003c');
  const transformed=transform(html(safe).replace(JSON.stringify(safe),safeBody));
  assert.ok(transformed.includes('\\u003c/script>'));
  assert.equal(graphs(transformed)[0].description,safe.description);
});

test('the video sitemap retains the original entries and media metadata', () => {
  const file='public/sitemap-video.xml';
  const entries = xml => [...xml.matchAll(/<url>[^]*?<\/url>/g)].map(entry => entry[0].replace(/\n[ \t]*<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/g, ''));
  const before = entries(execFileSync('git',['show',`${baseline}:${file}`],{cwd:root,encoding:'utf8'}));
  const current = entries(fs.readFileSync(path.join(root,file),'utf8'));
  assert.deepEqual(current.filter(entry => !entry.includes('<loc>https://www.valiantdoor.com/videos/watch/')), before);
});

test('updated watch pages have one primary player and a consistent self-canonical sitemap entry', () => {
  const read = file => fs.readFileSync(path.join(root,'public',file),'utf8');
  const xml = read('sitemap-video.xml');
  const entries = [...xml.matchAll(/<url>([^]*?)<\/url>/g)].map(m => m[1]);
  const locs = entries.map(entry => entry.match(/<loc>([^<]+)<\/loc>/)[1]);
  assert.equal(new Set(locs).size, locs.length);
  const sources = {
    'garage-door-spring-replacement': 'duramaster-spring-hardware-overview',
    'moenave-garage-doors': 'moenave-architectural-film',
    'proof-before-proposal': 'valiant-housecall-pro-experience-2026',
    'mastertech': 'meet-valiant-master-technician'
  };
  for (const [source,slug] of Object.entries(sources)) {
    assert.ok(read(source+'/index.html').includes('href="/videos/watch/'+slug+'"'),source);
  }
  const inserted = entries.filter(entry => entry.includes('/videos/watch/'));
  assert.equal(inserted.length, 4);
  const library = read('short-repair-videos/index.html');
  const siteMap = read('site-map/index.html');
  for (const entry of entries.filter(e => /<lastmod>2026-12-02<\/lastmod>|<loc>https:\/\/www\.valiantdoor\.com\/videos\/watch\//.test(e))) {
    const url = entry.match(/<loc>([^<]+)<\/loc>/)[1];
    const route = new URL(url).pathname;
    const headAndBody = read(route.slice(1)+'/index.html');
    assert.ok(headAndBody.includes('<link rel="canonical" href="'+url+'">'),url);
    assert.ok(!/<meta[^>]+name="robots"[^>]+noindex/i.test(headAndBody),url);
    const main = headAndBody.match(/<main\b[^>]*>([^]*?)<\/main>/)[1];
    assert.equal([...main.matchAll(/<h1\b/g)].length,1,url);
    const players = [...main.matchAll(/<(video|iframe)\b[^>]*>/g)];
    assert.equal(players.length,1,url);
    if (route.startsWith('/videos/watch/')) assert.ok(main.indexOf('<h1') < players[0].index,url);
    const [video] = graphs(headAndBody).flatMap(nodes);
    const embed = players[0][1] === 'iframe';
    const asset = new URL(players[0][0].match(/\bsrc="([^"]+)"/)[1],url).href;
    const xmlTag = embed ? 'player_loc' : 'content_loc';
    assert.ok(entry.includes('<video:'+xmlTag+'>'+asset+'</video:'+xmlTag+'>'),url);
    assert.equal(video[embed ? 'embedUrl' : 'contentUrl'],asset,url);
    if (!embed) {
      assert.match(players[0][0],/\bcontrols\b.*\bwidth="\d+".*\bheight="\d+"/,url);
      const poster = new URL(players[0][0].match(/\bposter="([^"]+)"/)[1],url).href;
      assert.ok([].concat(video.thumbnailUrl).includes(poster),url);
      assert.ok(entry.includes('<video:thumbnail_loc>'+poster+'</video:thumbnail_loc>'),url);
    }
    if (route.startsWith('/videos/watch/')) {
      assert.ok(library.includes('href="'+route+'"'),url);
      assert.ok(siteMap.includes('href="'+route+'"'),url);
    }
  }
});
