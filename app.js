const sections = ['All', 'World', 'Business', 'Technology', 'Science', 'Culture'];
let stories = [], selected = 'All', query = '', info = {};
const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safeLink = s => { try { const u = new URL(s); return ['http:','https:'].includes(u.protocol) ? u.href : '#'; } catch { return '#'; } };
const palettes = {
  World:['#284b62','#477e90','#a5c8bd'], Business:['#705448','#b78058','#f1cf91'],
  Technology:['#293d69','#556ca4','#a1b7ef'], Science:['#285951','#448b78','#b0d6b4'],
  Culture:['#65455c','#a26985','#e9b6a4']
};
function art(section) {
  const [a,b,c] = palettes[section] || palettes.World;
  const motifs = {
    World:'<circle cx="120" cy="65" r="43"/><ellipse cx="120" cy="65" rx="19" ry="43"/><path d="M77 65h86M83 44h74M83 86h74"/>',
    Business:'<path d="M70 103h100M83 98V72h16v26m10 0V58h16v40m10 0V41h16v57M74 61l31-16 22 3 33-25"/>',
    Technology:'<rect x="88" y="33" width="64" height="64" rx="8"/><rect x="102" y="47" width="36" height="36" rx="3"/><path d="M98 23v10m15-10v10m15-10v10m15-10v10M98 97v10m15-10v10m15-10v10m15-10v10M78 43h10m-10 15h10m-10 15h10m-10 15h10m64-45h10m-10 15h10m-10 15h10m-10 15h10"/>',
    Science:'<ellipse cx="120" cy="65" rx="48" ry="17"/><ellipse cx="120" cy="65" rx="48" ry="17" transform="rotate(60 120 65)"/><ellipse cx="120" cy="65" rx="48" ry="17" transform="rotate(120 120 65)"/><circle cx="120" cy="65" r="5" fill="currentColor"/>',
    Culture:'<path d="M75 99h90M82 94V57l38-25 38 25v37M75 57h90M94 64v27m17-27v27m18-27v27m17-27v27"/>'
  };
  return '<div class="art"><svg viewBox="0 0 240 130" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="240" height="130" fill="'+a+'"/><path d="M0 130L140 0h100L100 130Z" fill="'+b+'" opacity=".6"/><g stroke="'+c+'" opacity=".2" fill="none">'+Array.from({length:12},(_,i)=>'<path d="M'+(i*23-100)+' 130l140 -130"/>').join('')+'</g><g fill="none" stroke="'+c+'" color="'+c+'" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">'+(motifs[section]||motifs.World)+'</g></svg></div>';
}
function age(date) {
  const n = Date.parse(date); if (!Number.isFinite(n)) return 'Recently';
  const h = Math.max(0, Math.floor((Date.now()-n)/3600000));
  return h < 1 ? 'Within an hour' : h < 24 ? h+'h ago' : new Date(n).toLocaleDateString('en-GB',{day:'numeric',month:'short'});
}
function link(s, cls, content) { return '<a class="'+cls+'" href="'+esc(safeLink(s.url))+'" target="_blank" rel="noopener noreferrer">'+content+'</a>'; }
function meta(s) { return '<div class="meta">'+esc(s.source)+' <span>·</span> '+esc(age(s.published))+'</div>'; }
function render() {
  const filtered = stories.filter(s => (selected==='All'||s.category===selected) && (!query || [s.title,s.source,s.category].join(' ').toLowerCase().includes(query)));
  $('sectionTitle').textContent = selected==='All' ? 'Today’s briefing' : selected+' briefing';
  $('tabs').innerHTML = sections.map(s=>'<button class="tab '+(s===selected?'active':'')+'" aria-pressed="'+(s===selected)+'" data-section="'+s+'">'+s+'</button>').join('');
  $('tabs').querySelectorAll('button').forEach(b=>b.onclick=()=>{selected=b.dataset.section;render();});
  $('leadArea').innerHTML = '';
  $('leadArea').hidden = !filtered.length;
  $('leadArea').style.display = filtered.length ? '' : 'none';
  if(filtered.length) {
    const s=filtered[0];
    $('leadArea').innerHTML = link(s,'hero','<img class="globe" src="globe.svg" alt=""><span class="label">Featured · '+esc(s.category)+'</span><h2>'+esc(s.title)+'</h2>'+meta(s))+
      '<div class="side">'+filtered.slice(1,4).map(t=>link(t,'sideitem',art(t.category)+'<div><div class="label">'+esc(t.category)+'</div><h3>'+esc(t.title)+'</h3>'+meta(t)+'</div>')).join('')+'</div>';
  }
  const rest=filtered.slice(4);
  $('grid').innerHTML = rest.map(s=>link(s,'card',art(s.category)+'<div class="cardbody"><div class="label">'+esc(s.category)+'</div><h3>'+esc(s.title)+'</h3>'+meta(s)+'</div>')).join('') ||
    (filtered.length ? '' : '<div class="empty">No matching headlines found.</div>');
  $('count').textContent = rest.length+' stories';
  $('status').innerHTML = info.demo ? '<span class="dot"></span><span class="demo">Demo edition</span>' : '<span class="dot"></span> Updated '+esc(age(info.updated));
}
$('date').textContent = new Date().toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
$('searchToggle').onclick=()=>{ const box=$('searchBox'); box.hidden=!box.hidden; $('searchToggle').setAttribute('aria-expanded',String(!box.hidden)); if(!box.hidden) $('search').focus(); else { $('search').value='';query='';render(); } };
$('search').oninput=e=>{query=e.target.value.trim().toLowerCase();render();};
async function load() {
  try { const r=await fetch('news.json',{cache:'no-store'}); if(!r.ok) throw Error(); info=await r.json(); stories=Array.isArray(info.stories)?info.stories:[]; }
  catch {
    info={demo:true};
    stories=[
      ['World','Explore the world’s leading headlines in one briefing','world'],
      ['Business','Markets and the global economy','business'],
      ['Technology','The latest developments in technology','technology'],
      ['Science','New discoveries in science and environment','science_and_environment'],
      ['Culture','Stories shaping arts and culture','entertainment_and_arts'],
      ['World','Follow international affairs and diplomacy','world'],
      ['Business','Track business and financial headlines','business']
    ].map(([category,title,path])=>({category,title,url:'https://www.bbc.com/news/'+path,source:'Demo preview',published:''}));
  }
  render();
}
load(); setInterval(load,300000);
