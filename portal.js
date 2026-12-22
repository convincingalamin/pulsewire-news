const root = document.body.dataset.root || './';
const today = document.getElementById('today');
if (today) {
  const date = new Date();
  today.dateTime = date.toISOString();
  today.textContent = ' · ' + new Intl.DateTimeFormat(document.documentElement.lang === 'bn' ? 'bn-BD' : 'en-GB', {
    weekday:'short', day:'numeric', month:'short', year:'numeric',
    timeZone:document.documentElement.lang === 'bn' ? 'Asia/Dhaka' : 'UTC'
  }).format(date);
}
const button = document.getElementById('open-search');
const panel = document.getElementById('search-panel');
const input = document.getElementById('search-input');
const results = document.getElementById('search-results');
let index = null;
button?.addEventListener('click', async () => {
  panel.hidden = !panel.hidden;
  if (panel.hidden) return;
  input.focus();
  if (!index) {
    try { const r = await fetch(root + 'search.json'); if (!r.ok) throw Error(); index = await r.json(); }
    catch { results.textContent = 'Search unavailable.'; }
  }
});
input?.addEventListener('input', () => {
  results.replaceChildren();
  const q = input.value.trim().toLocaleLowerCase();
  if (!q || !index) return;
  const lang = document.documentElement.lang;
  const matches = index.filter(p => p.lang === lang && p.title.toLocaleLowerCase().includes(q)).slice(0, 20);
  for (const p of matches) {
    if (!/^(bn\/)?articles\/[a-z0-9-]+\/index\.html$/.test(p.path)) continue;
    const a = document.createElement('a');
    a.href = root + p.path; a.textContent = p.title; results.append(a);
  }
  if (!matches.length) results.textContent = lang === 'bn' ? 'কোনো সংবাদ পাওয়া যায়নি।' : 'No matching stories.';
});
