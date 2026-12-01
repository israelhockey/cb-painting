# CB Painting website

A static site with 157 pages, ready for GitHub Pages.

## Launch steps
1. Push this folder to a new GitHub repo and turn on Pages (Settings → Pages → deploy from branch `main`, root).
2. Domain: put Chris's domain in `CNAME`, and in `data.py` set `BIZ["url"]`. Rebuild with `python3 build.py` so canonicals and sitemap use it. Then point DNS at GitHub Pages.
3. Supabase: create the table below and paste the URL and anon key into `config.js`. Until then, the forms open an email to Chris.
4. Google: verify the domain in Search Console and submit `/sitemap.xml`. Also create or claim his Google Business Profile, with Trophy Club as a service-area business.

## Supabase table
```sql
create table leads (
  id bigint generated always as identity primary key,
  created_at timestamptz default now(),
  name text, phone text, email text, city text, service text, message text,
  source text, page text
);
alter table leads enable row level security;
create policy "anon can insert leads" on leads for insert to anon with check (true);
```
