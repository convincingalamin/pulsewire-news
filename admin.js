const $ = id => document.getElementById(id);
const cats = ['World','Bangladesh','Business','Technology','Sports','Science','Culture'];
let config, token = '', current = null, currentSha = '', records = [];
const msg = s => { $('message').textContent = s; };
const validUrl = s => { try { const u = new URL(s); return ['https:','http:'].includes(u.protocol) && !u.username && !u.password; } catch { return false; } };
const encode = s => {
  const bytes = new TextEncoder().encode(s);
  let str = ''; for (let i=0;i<bytes.length;i+=8192) str += String.fromCharCode(...bytes.subarray(i,i+8192));
  return btoa(str);
};
const decode = s => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g,'')), c=>c.charCodeAt(0)));
async function api(path, options={}) {
  if (!token) throw Error('আগে সংযোগ করুন।');
  const res = await fetch('https://api.github.com' + path, {
    ...options, cache:'no-store', credentials:'omit', redirect:'error',
    headers:{Accept:'application/vnd.github+json', Authorization:'Bearer '+token,
      'X-GitHub-Api-Version':'2022-11-28', ...(options.body ? {'Content-Type':'application/json'} : {})}
  });
  if (!res.ok) throw Error('GitHub HTTP '+res.status+(res.status===409?' — অন্য পরিবর্তন হয়েছে, আবার খুলুন।':''));
  return res.json();
}
const repo = () => '/repos/'+encodeURIComponent(config.owner)+'/'+encodeURIComponent(config.repository);
async function listPosts() {
  const tree = await api(repo()+'/git/trees/'+encodeURIComponent(config.branch)+'?recursive=1');
  if (tree.truncated) throw Error('Repository tree খুব বড়। GitHub editor ব্যবহার করুন।');
  records = tree.tree.filter(x=>/^content\/posts\/[a-z0-9-]+\.json$/.test(x.path)).sort((a,b)=>b.path.localeCompare(a.path));
  const sel=$('posts'); sel.replaceChildren(new Option('নতুন পোস্ট',''));
  for (const p of records) sel.add(new Option(p.path.split('/').pop().replace('.json',''),p.path));
}
function clearForm() {
  current=null; currentSha=''; $('editor').reset(); $('posts').value='';
}
async function openPost(path) {
  if (!path) { clearForm(); return; }
  if (!/^content\/posts\/[a-z0-9-]+\.json$/.test(path)) throw Error('Invalid path');
  const f = await api(repo()+'/contents/'+path+'?ref='+encodeURIComponent(config.branch));
  const p=JSON.parse(decode(f.content)); current=p; currentSha=f.sha;
  for (const lang of ['en','bn']) for (const key of ['title','summary','body'])
    $(lang+'-'+key).value=p.translations?.[lang]?.[key]||'';
  $('category').value=p.category||'World'; $('status').value=p.status||'draft';
  $('sources').value=(p.sources||[]).map(s=>[s.name,s.url,s.title].join(' | ')).join('\n');
  for (const key of ['url','credit','license','source']) $('image-'+key).value=p.image?.[key]||'';
  msg('পোস্ট খোলা হয়েছে।');
}
function disconnect() {
  token=''; current=null; currentSha=''; records=[]; $('token').value='';
  $('workspace').hidden=true; $('login').hidden=false; clearForm(); msg('সংযোগ বিচ্ছিন্ন হয়েছে।');
}
$('connect').onclick=async()=>{
  try {
    const t=$('token').value.trim(); $('token').value='';
    if (!t.startsWith('github_pat_')) throw Error('শুধু fine-grained token ব্যবহার করুন।');
    token=t; const user=await api('/user'); const r=await api(repo());
    if (!r.permissions?.push) throw Error('এই repository-তে লেখার অনুমতি নেই।');
    await listPosts(); $('login').hidden=true; $('workspace').hidden=false;
    clearForm(); msg('সংযুক্ত হয়েছেন: '+user.login);
  } catch(e) { token=''; msg(e.message); }
};
$('logout').onclick=disconnect;
$('new-post').onclick=()=>{clearForm();msg('নতুন পোস্ট।');};
$('reload').onclick=async()=>{try{await listPosts();msg('তালিকা আপডেট হয়েছে।');}catch(e){msg(e.message);}};
$('posts').onchange=async e=>{try{await openPost(e.target.value);}catch(err){msg(err.message);}};
$('editor').onsubmit=async e=>{
  e.preventDefault(); const submit=e.submitter; submit.disabled=true;
  try {
    if (!token) throw Error('আগে সংযোগ করুন।');
    const translations={};
    for (const lang of ['en','bn']) {
      const t={}; for (const key of ['title','summary','body']) t[key]=$(lang+'-'+key).value.trim();
      if (t.title && t.body) translations[lang]=t;
      else if (t.title || t.body || t.summary) throw Error('প্রতি ব্যবহৃত ভাষায় শিরোনাম ও বিস্তারিত দিন।');
    }
    if (!Object.keys(translations).length) throw Error('অন্তত একটি ভাষায় শিরোনাম ও বিস্তারিত দিন।');
    const sources=$('sources').value.split('\n').filter(s=>s.trim()).map(line=>{
      const [name,url,title]=line.split('|').map(x=>x.trim());
      if (!name || !validUrl(url)) throw Error('সূত্রের নাম ও বৈধ URL দিন।');
      return {name,url,title:title||name};
    });
    const image=Object.fromEntries(['url','credit','license','source'].map(k=>[k,$('image-'+k).value.trim()]));
    if (Object.values(image).some(Boolean) && (!image.url.startsWith('https://') || !validUrl(image.url) ||
        !validUrl(image.source) || !image.credit || !image.license)) throw Error('ছবির URL, ক্রেডিট ও লাইসেন্স সম্পূর্ণ দিন।');
    const id=current?.id || crypto.randomUUID();
    const stamp=new Date().toISOString();
    const p={...(current||{}),id,status:$('status').value,category:$('category').value,
      published:current?.published||stamp,updated:stamp,translations,sources};
    if (image.url) p.image=image; else delete p.image;
    const path='content/posts/'+id+'.json';
    const body={message:'Update newsroom story '+id,branch:config.branch,content:encode(JSON.stringify(p,null,2)+'\n')};
    if (currentSha) body.sha=currentSha;
    const saved=await api(repo()+'/contents/'+path,{method:'PUT',body:JSON.stringify(body)});
    current=p; currentSha=saved.content.sha;
    await listPosts(); $('posts').value=path;
    msg('সংরক্ষিত হয়েছে। GitHub Actions সফল হলে সাইটে পরিবর্তন দেখা যাবে।');
  } catch(err){msg(err.message);} finally{submit.disabled=false;}
};
for (const c of cats) $('category').add(new Option(c,c));
fetch('../site.json',{cache:'no-store'}).then(r=>r.json()).then(c=>{config=c;}).catch(()=>msg('সাইট কনফিগারেশন পাওয়া যায়নি।'));
