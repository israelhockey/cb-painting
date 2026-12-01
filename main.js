async function cbSubmit(e, root) {
  e.preventDefault();
  const f = e.target, d = Object.fromEntries(new FormData(f));
  if (d.company) return false; // honeypot
  delete d.company;
  d.source = f.dataset.source; d.page = location.pathname;
  const c = window.CB_CONFIG || {}, btn = f.querySelector('button');
  btn.disabled = true; btn.textContent = 'Sending...';
  if (c.SUPABASE_URL && c.SUPABASE_ANON_KEY) {
    try {
      const r = await fetch(c.SUPABASE_URL + '/rest/v1/leads', {
        method: 'POST',
        headers: { apikey: c.SUPABASE_ANON_KEY, Authorization: 'Bearer ' + c.SUPABASE_ANON_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
        body: JSON.stringify(d)
      });
      if (!r.ok) throw new Error(r.status);
      location.href = root + 'thank-you/';
      return false;
    } catch (err) { /* fall through to email */ }
  }
  const body = Object.entries(d).filter(([, v]) => v).map(([k, v]) => k + ': ' + v).join('\n');
  location.href = 'mailto:' + (c.LEAD_EMAIL || '') + '?subject=' + encodeURIComponent('Estimate request - ' + (d.service || 'CB Painting')) + '&body=' + encodeURIComponent(body);
  f.innerHTML = '<div class="ok">Thanks! Your email app should open to send this to Chris. Or call/text <a href="tel:+18176682727">817-668-2727</a>.</div>';
  return false;
}
