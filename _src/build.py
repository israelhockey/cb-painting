import os, json, shutil, hashlib, html
from datetime import date
from data import BIZ, SERVICES, CITIES, GUIDES
from sections import housing_block, water_block, rules_block, checklist_block, calculator_block, local_faq, city_local, area_block

OUT = "/home/claude/cbp/site"
SVC = {s["slug"]: s for s in SERVICES}
CTY = {c["slug"]: c for c in CITIES}
TODAY = date.today().isoformat()
PREVIEW = True  # set False at launch on the real domain: allows indexing + writes CNAME
if PREVIEW: BIZ["url"] = "https://israelhockey.github.io/cb-painting"
PAGES = []  # (path, priority)
E = html.escape

def pick(seed, options):
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    return options[h % len(options)]

def subset(items, n, seed):
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    idx = sorted(range(len(items)), key=lambda i: (h >> (i * 4)) & 15)[:n]
    return [items[i] for i in sorted(idx)]

def city_slug(c): return f"painters-{c['slug']}-tx"
def combo_slug(s, c): return f"{s['slug']}-{c['slug']}-tx"

# ---------- shared pieces ----------
def head(title, desc, path, R, extra_schema=None, img="cbpaint-01.jpg"):
    canon = BIZ["url"] + "/" + (path + "/" if path else "")
    schema = [local_business_schema()]
    if extra_schema: schema += extra_schema
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:site_name" content="CB Painting"><meta property="og:locale" content="en_US">
<meta property="og:image" content="{BIZ['url']}/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="CB Painting: painting and staining in Trophy Club and North DFW. Free estimates, 817-668-2727">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BIZ['url']}/img/og.jpg">
<link rel="apple-touch-icon" href="{R}img/apple-touch-icon.png">
<meta name="theme-color" content="#0f2a47">{'<meta name="robots" content="noindex">' if PREVIEW else ""}
<link rel="icon" href="{R}img/logo.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@600;800;900&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{R}styles.css">
<script type="application/ld+json">{json.dumps(schema if len(schema)>1 else schema[0])}</script>
</head><body>"""

def local_business_schema():
    return {
        "@context": "https://schema.org", "@type": "HousePainter", "@id": BIZ["url"] + "/#business",
        "name": BIZ["name"], "url": BIZ["url"] + "/", "telephone": BIZ["phone_e164"], "email": BIZ["email"],
        "image": BIZ["url"] + "/img/cbpaint-01.jpg", "logo": BIZ["url"] + "/img/logo.jpg",
        "founder": {"@type": "Person", "name": BIZ["owner"]},
        "address": {"@type": "PostalAddress", "addressLocality": BIZ["city"], "addressRegion": "TX", "postalCode": BIZ["zip"], "addressCountry": "US"},
        "areaServed": [{"@type": "City", "name": c["name"] + ", TX"} for c in CITIES],
        "openingHours": "Mo-Su 00:00-23:59",
        "sameAs": [BIZ["facebook"], BIZ["instagram"]],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Painting & Staining Services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"]}} for s in SERVICES]},
    }

def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BIZ["url"] + "/" + (p + "/" if p else "")} for i, (n, p) in enumerate(items)]}

def header(R):
    svc_links = "".join(f'<a href="{R}{s["slug"]}/">{s["name"]}</a>' for s in SERVICES)
    area_links = "".join(f'<a href="{R}{city_slug(c)}/">{c["name"]}</a>' for c in CITIES)
    return f"""
<div class="topbar"><div class="wrap"><span>Trophy Club, TX</span><a href="tel:{BIZ['phone_e164']}">Call or text <b>{BIZ['phone']}</b></a></div></div>
<header class="hdr"><div class="wrap hdr-in">
<a class="brand" href="{R or './'}"><img src="{R}img/logo.jpg" alt="CB Painting logo" width="44" height="44"><span>CB <em>Painting</em></span></a>
<button class="burger" aria-label="Menu" onclick="document.body.classList.toggle('nav-open')"><span></span><span></span><span></span></button>
<nav class="nav">
 <div class="dd"><a href="{R}services/">Services</a><div class="dd-menu">{svc_links}</div></div>
 <div class="dd"><a href="{R}service-areas/">Areas</a><div class="dd-menu cols">{area_links}</div></div>
 <a href="{R}gallery/">Our Work</a><a href="{R}guides/">Guides</a><a href="{R}about/">About</a>
 <a class="btn btn-sm" href="{R}contact/">Free Estimate</a>
</nav></div></header>"""

def lead_form(R, source, svc_default=None, city_default=None, title="Free estimate"):
    opts = "".join(f'<option{" selected" if svc_default==s["slug"] else ""}>{s["name"]}</option>' for s in SERVICES)
    city_val = E(city_default) if city_default else ""
    return f"""
<form class="lead" data-source="{E(source)}" onsubmit="return cbSubmit(event,'{R}')">
 <h3>{title}</h3>
 <div class="row2"><input name="name" placeholder="Your name" required autocomplete="name"><input name="phone" type="tel" placeholder="Phone" required autocomplete="tel"></div>
 <div class="row2"><input name="email" type="email" placeholder="Email (optional)" autocomplete="email"><input name="city" placeholder="City" value="{city_val}"></div>
 <select name="service"><option value="">What do you need?</option>{opts}<option>Something else</option></select>
 <textarea name="message" rows="3" placeholder="Tell us about the project (optional)"></textarea>
 <input type="text" name="company" class="hp" tabindex="-1" autocomplete="off">
 <button class="btn btn-full" type="submit">Send</button>
 <p class="tiny">Prefer to talk? Call or text <a href="tel:{BIZ['phone_e164']}">{BIZ['phone']}</a></p>
</form>"""

def cta_band(R, line="Get a free estimate"):
    return f"""<section class="cta-band"><div class="wrap"><div><h2>{line}</h2><p>Free estimates. Call or text Chris.</p></div>
<div class="cta-btns"><a class="btn btn-light" href="tel:{BIZ['phone_e164']}">Call {BIZ['phone']}</a><a class="btn" href="{R}contact/">Get a Free Estimate</a></div></div></section>"""

def footer(R):
    s = "".join(f'<li><a href="{R}{x["slug"]}/">{x["name"]}</a></li>' for x in SERVICES)
    a = "".join(f'<li><a href="{R}{city_slug(c)}/">{c["name"]}</a></li>' for c in CITIES)
    return f"""
<footer class="ftr"><div class="wrap ftr-grid">
<div><a class="brand light" href="{R or './'}"><img src="{R}img/logo.jpg" alt="" width="40" height="40"><span>CB <em>Painting</em></span></a>
<p>Interior and exterior painting, fence, garage door and shutter staining, pressure washing and wood repair for Trophy Club and North DFW.</p>
<p><a href="tel:{BIZ['phone_e164']}">{BIZ['phone']}</a><br><a href="mailto:{BIZ['email']}">{BIZ['email']}</a><br>Trophy Club, TX {BIZ['zip']}<br>Open 7 days</p>
<p class="social"><a href="{BIZ['facebook']}" rel="noopener" target="_blank">Facebook</a> · <a href="{BIZ['instagram']}" rel="noopener" target="_blank">Instagram</a></p></div>
<div><h4>Services</h4><ul>{s}</ul></div>
<div><h4>Service Areas</h4><ul class="two">{a}</ul></div>
<div><h4>Company</h4><ul><li><a href="{R}about/">About Chris</a></li><li><a href="{R}gallery/">Our Work</a></li><li><a href="{R}guides/">Painting Guides</a></li><li><a href="{R}faq/">FAQ</a></li><li><a href="{R}contact/">Free Estimate</a></li><li><a href="{R}sitemap.xml">Sitemap</a></li></ul></div>
</div><div class="wrap copy">© {date.today().year} CB Painting · Trophy Club, Texas</div></footer>
<div class="mbar"><a href="tel:{BIZ['phone_e164']}">Call</a><a href="sms:{BIZ['phone_e164']}">Text</a><a class="hot" href="{R}contact/">Free Estimate</a></div>
<script src="{R}config.js"></script><script src="{R}main.js"></script>
</body></html>"""

def faq_block(faqs):
    return '<div class="faq">' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faqs) + "</div>"

def breadcrumb(R, items):
    parts = []
    for n, p in items[:-1]:
        parts.append(f'<a href="{R}{p + "/" if p else ""}">{E(n)}</a>' if p is not None else E(n))
    parts.append(f"<span>{E(items[-1][0])}</span>")
    return '<nav class="crumbs wrap">' + " / ".join(parts) + "</nav>"

def write(path, content, priority="0.6"):
    d = os.path.join(OUT, path) if path else OUT
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f: f.write(content)
    PAGES.append((path, priority))

def svc_cards(R, exclude=None, city=None):
    out = []
    for s in SERVICES:
        if s["slug"] == exclude: continue
        href = f'{R}{combo_slug(s, city)}/' if city else f'{R}{s["slug"]}/'
        label = f'{s["name"]} in {city["name"]}' if city else s["name"]
        out.append(f'<a class="card" href="{href}"><div class="card-img" style="background-image:url({R}img/{s["img"]})">{'<em class="tag">Example image</em>' if s["img"]=="svc-interior.jpg" else ''}</div><div class="card-b"><h3>{E(label)}</h3><p>{E(s["short"])}</p><span class="more">Learn more →</span></div></a>')
    return '<div class="cards">' + "".join(out) + "</div>"

LINES = {"exterior-painting": "Siding, trim, soffits and doors.", "interior-painting": "Walls, ceilings, trim and doors.",
 "fence-staining": "Wash and stain for cedar and pine fences.", "garage-door-staining": "Restain faded doors, or paint them a new color.",
 "shutter-staining": "Stained or painted to match your doors.", "pressure-washing": "Fences, driveways, brick and patios.",
 "wood-rot-repair": "Rotted trim, fascia and boards replaced.", "brick-painting": "Painted brick in white, greige or a darker color."}

def svc_list(R):
    return '<div class="svc-list">' + "".join(f'<a href="{R}{s["slug"]}/"><img loading="lazy" src="{R}img/{s["img"]}" alt="">{'<em class="tag">Example image</em>' if s["img"]=="svc-interior.jpg" else ''}<span><b>{s["name"]}</b><small>{LINES[s["slug"]]}</small></span></a>' for s in SERVICES) + "</div>"

def area_chips(R, svc=None):
    return '<div class="chips">' + "".join(
        f'<a href="{R}{combo_slug(svc, c) if svc else city_slug(c)}/">{c["name"]}</a>' for c in CITIES) + "</div>"

PROCESS = [("Estimate", "Call, text or send the form. Chris comes out and prices your project. Estimates are always free."),
           ("Prep", "Washing, scraping, caulking, wood repair and masking."),
           ("Paint or stain", "Done on the schedule you agreed on."),
           ("Walkthrough", "You check the work together, and anything you spot gets touched up.")]

def process_block():
    return '<div class="steps">' + "".join(f'<div class="step"><b>{i+1}</b><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(PROCESS)) + "</div>"

WHY = [("Owner on every job", "Chris gives the estimate and walks the finished job with you."),
       ("Based in Trophy Club", "Close by, and familiar with local HOA rules."),
       ("Prep first", "Wash, repair and caulk before any paint or stain."),
       ("Easy to reach", "Call or text any day of the week.")]

def why_block():
    return '<ul class="plain">' + "".join(f'<li><b>{t}.</b> {d}</li>' for t, d in WHY) + "</ul>"

GALLERY = [("ba-fence.jpg", "Cedar fence before and after staining"),
           ("ba-garage-stain.jpg", "Wood garage doors before and after staining"),
           ("ba-garage-paint.jpg", "Garage door painted from tan to black"),
           ("hero.jpg", "Painted brick exterior with black garage doors and shutters")
           ]

def gallery_block(R, n=9):
    return '<div class="gal">' + "".join(f'<figure><img loading="lazy" src="{R}img/{f}" alt="{E(a)}"><figcaption>{E(a)}</figcaption></figure>' for f, a in GALLERY[:n]) + "</div>"

# ---------- pages ----------
def home():
    R = ""
    t = "CB Painting | Painters in Trophy Club, Southlake, Keller & Fort Worth TX"
    d = "Local house painting and staining in Trophy Club and North DFW. Interior and exterior painting, fence and garage door staining, pressure washing. Call 817-668-2727."
    faqs = [("What areas do you serve?", "We're based in Trophy Club and serve Roanoke, Westlake, Southlake, Keller, Colleyville, Grapevine, North Fort Worth, Northlake, Argyle, Flower Mound and nearby cities."),
            ("Do you offer free estimates?", "Yes. Call, text or fill out the form and we'll set up a free estimate."),
            ("What do you specialize in?", "Interior and exterior painting, plus fence, garage door and shutter staining. We also do pressure washing and wood rot repair."),
            ("How fast can you start?", "It depends on the season and the size of the job. Reach out and we'll give you the next available dates.")]
    body = head(t, d, "", R, [faq_schema(faqs)]) + header(R) + f"""
<section class="hero" style="background-image:linear-gradient(180deg,rgba(15,42,71,.55),rgba(15,42,71,.88)),url(img/hero.jpg)"><div class="wrap hero-in">
<div class="hero-copy">
<h1>Painting &amp; staining in Trophy Club and North DFW</h1>
<p class="lede">Fences, garage doors, exteriors and interiors. Owner-run by Chris Blake.</p>
<div class="hero-btns"><a class="btn" href="tel:{BIZ['phone_e164']}">Call Chris</a><a class="btn btn-ghost" href="#estimate">Free estimate</a></div></div>
<div id="estimate" class="hero-form">{lead_form(R, "home-hero")}</div>
</div></section>
<section class="sec"><div class="wrap"><h2 class="h-left">Before &amp; after</h2>
<div class="ba-list"><img src="img/ba-fence.jpg" alt="Cedar fence before and after staining by CB Painting"><img loading="lazy" src="img/ba-garage-stain.jpg" alt="Wood garage doors before and after staining"><img loading="lazy" src="img/ba-garage-paint.jpg" alt="Garage door before and after painting black"></div></div></section>
<section class="sec alt"><div class="wrap"><h2 class="h-left">What we do</h2>{svc_list(R)}</div></section>
<section class="sec"><div class="wrap"><h2 class="h-left">Recent jobs</h2>{gallery_block(R, 6)}<p><a class="link" href="gallery/">See all photos →</a></p></div></section>
<section class="sec alt"><div class="wrap about-row"><img loading="lazy" src="img/cbpaint-05.jpg" alt="Garage doors before and after staining">
<div><h2>About Chris</h2><p>CB Painting is Chris Blake's company, based in Trophy Club. He gives the estimate, does the work and walks the finished job with you. Most of his work is fences, garage doors and exteriors in the neighborhoods around Trophy Club, Southlake, Keller and Colleyville.</p>
<p>Call or text him any day: <a href="tel:{BIZ['phone_e164']}">{BIZ['phone']}</a></p></div></div></section>
<section class="sec"><div class="wrap"><h2 class="h-left">Areas we cover</h2>{area_chips(R)}</div></section>
<section class="sec alt"><div class="wrap narrow"><h2 class="h-left">Questions</h2>{faq_block(faqs)}</div></section>
{cta_band(R)}""" + footer(R)
    write("", body, "1.0")

def service_page(s):
    R = "../"
    t = f"{s['name']} in Trophy Club, Southlake, Keller & Fort Worth | CB Painting"
    d = f"Professional {s['kw']} across North DFW. {s['short']} Free estimates. Call {BIZ['phone']}."[:300]
    sch = [faq_schema(s["faq"]), crumbs_schema([("Home", ""), ("Services", "services"), (s["name"], s["slug"])]),
           {"@context": "https://schema.org", "@type": "Service", "serviceType": s["name"], "provider": {"@id": BIZ["url"] + "/#business"},
            "areaServed": [c["name"] + ", TX" for c in CITIES]}]
    body = head(t, d, s["slug"], R, sch, s["img"]) + header(R) + breadcrumb(R, [("Home", ""), ("Services", "services"), (s["name"], None)]) + f"""
<section class="phero" style="background-image:linear-gradient(100deg,rgba(15,42,71,.95),rgba(15,42,71,.72)),url({R}img/{s['img']})"><div class="wrap"><h1>{s['name']} in Trophy Club &amp; North DFW</h1><p class="lede">{E(s['short'])}</p>
<div class="hero-btns"><a class="btn" href="#estimate">Get a Free Estimate</a><a class="btn btn-ghost" href="tel:{BIZ['phone_e164']}">Call {BIZ['phone']}</a></div></div></section>
<section class="sec"><div class="wrap two-col"><div><h2>Professional {s['kw']} that lasts</h2><p>{E(s['intro'])}</p>
<h3>What's included</h3><ul class="ticks">{''.join(f'<li>{E(p)}</li>' for p in s['points'])}</ul>
<h3>Signs it's time</h3><ul class="dots">{''.join(f'<li>{E(p)}</li>' for p in s['signs'])}</ul></div>
<div id="estimate">{lead_form(R, s['slug'], s['slug'])}</div></div></section>
{calculator_block(s)}
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Our {s['name'].lower()} process</h2></div>{process_block()}</div></section>
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Recent projects</h2></div>{gallery_block(R, 3)}</div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>{s['name']} near you</h2><p>Pick your city for local details.</p></div>{area_chips(R, s)}</div></section>
<section class="sec"><div class="wrap narrow"><div class="sec-h"><h2>{s['name']} FAQ</h2></div>{faq_block(s['faq'])}</div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Other services</h2></div>{svc_cards(R, exclude=s['slug'])}</div></section>
{cta_band(R, f"Need {s['kw']}?")}""" + footer(R)
    write(s["slug"], body, "0.9")

def city_page(c):
    R = "../"
    slug = city_slug(c)
    t = f"Painters in {c['name']}, TX | House Painting & Staining | CB Painting"
    d = f"Local house painters in {c['name']}, TX. Interior and exterior painting, fence and garage door staining, pressure washing and wood repair. Free estimates: {BIZ['phone']}."
    near = [CTY[n] for n in c["near"]]
    faqs = [(f"Do you serve all of {c['name']}?", f"Yes. We work throughout {c['name']} (ZIP {c['zips']}), including areas near {c['spots'][0]} and {c['spots'][1]}."),
            (f"How quickly can you give an estimate in {c['name']}?", f"{c['name']} is " + ("our home base" if c.get("home") else "a short drive from our Trophy Club base") + ", so estimates are usually fast. Call or text to set a time."),
            ("What services do you offer?", "Interior and exterior painting, brick painting, fence staining, garage door and shutter staining, pressure washing and wood rot repair.")]
    sch = [faq_schema(faqs), crumbs_schema([("Home", ""), ("Service Areas", "service-areas"), (c["name"], slug)])]
    body = head(t, d, slug, R, sch) + header(R) + breadcrumb(R, [("Home", ""), ("Service Areas", "service-areas"), (c["name"] + ", TX", None)]) + f"""
<section class="phero" style="background-image:linear-gradient(100deg,rgba(15,42,71,.95),rgba(15,42,71,.72)),url({R}img/cbpaint-01.jpg)"><div class="wrap"><h1>Painters in {c['name']}, TX</h1>
<p class="lede">House painting and staining for {c['name']} homeowners, from a local painter based {"right here" if c.get("home") else "next door"} in Trophy Club.</p>
<div class="hero-btns"><a class="btn" href="#estimate">Get a Free Estimate</a><a class="btn btn-ghost" href="tel:{BIZ['phone_e164']}">Call {BIZ['phone']}</a></div></div></section>
<section class="sec"><div class="wrap two-col"><div><h2>Your local {c['name']} painting company</h2><p>{E(c['blurb'])}</p>
<p>CB Painting handles interior and exterior painting, painted brick, fence staining, garage door and shutter staining, pressure washing and wood rot repair, all with the same prep-first approach. We work all over {c['name']}, including near {c['spots'][0]}, {c['spots'][1]} and {c['spots'][2]}.</p>
{why_block()}</div><div id="estimate">{lead_form(R, slug, city_default=c['name'], title=f"Free estimate in {c['name']}")}</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Services in {c['name']}</h2></div>{svc_cards(R, city=c)}</div></section>
{city_local(c)}
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Recent work near {c['name']}</h2></div>{gallery_block(R, 3)}</div></section>
<section class="sec alt"><div class="wrap narrow"><div class="sec-h"><h2>{c['name']} painting FAQ</h2></div>{faq_block(faqs)}
<p class="center">Also serving nearby: {", ".join(f'<a href="{R}{city_slug(n)}/">{n["name"]}</a>' for n in near)}</p></div></section>
{cta_band(R, f"Painting or staining in {c['name']}?")}""" + footer(R)
    write(slug, body, "0.8")

def combo_page(s, c):
    R = "../"
    slug = combo_slug(s, c)
    key = slug
    near = [CTY[n] for n in c["near"]]
    t = f"{s['name']} {c['name']}, TX | CB Painting"
    d = pick(key + "d", [
        f"Need {s['kw']} in {c['name']}, TX? CB Painting is a local Trophy Club company. Free estimates, prep-first work. Call {BIZ['phone']}.",
        f"Local {s['kw']} in {c['name']}, Texas from CB Painting. {s['short']} Call or text {BIZ['phone']}.",
        f"{s['name']} for {c['name']} homes. Owner-operated, prepped to last through Texas summers. Free estimate: {BIZ['phone']}."])
    opener = pick(key + "o", [
        f"Looking for {s['kw']} in {c['name']}? CB Painting is based {'right here in' if c.get('home') else 'just down the road in'} Trophy Club, and we work all over {c['name']}, from {c['spots'][0]} to {c['spots'][1]}.",
        f"{c['name']} homeowners call CB Painting when they want {s['kw']} done right the first time. We're a local, owner-operated company serving neighborhoods near {c['spots'][0]}, {c['spots'][2]} and across {c['zips']}.",
        f"If your {c['name']} home needs {s['kw']}, you'll deal with Chris Blake directly, from the estimate to the final walkthrough. We regularly work near {c['spots'][1]} and throughout {c['name']}."])
    faqs = [(f"Do you offer {s['kw']} in {c['name']}, TX?", f"Yes. CB Painting provides {s['kw']} throughout {c['name']} (ZIP {c['zips']}) and nearby cities like {near[0]['name']} and {near[1]['name']}.")] + subset(s["faq"], 1, slug+'f') + \
           local_faq(s, c) + [(f"How do I get a {s['kw']} estimate in {c['name']}?", f"Call or text {BIZ['phone']} or fill out the form on this page. Estimates are free.")]
    sch = [faq_schema(faqs), crumbs_schema([("Home", ""), (c["name"], city_slug(c)), (s["name"], slug)]),
           {"@context": "https://schema.org", "@type": "Service", "serviceType": s["name"], "provider": {"@id": BIZ["url"] + "/#business"},
            "areaServed": {"@type": "City", "name": c["name"] + ", TX"}}]
    others = [x for x in SERVICES if x["slug"] != s["slug"]]
    body = head(t, d, slug, R, sch, s["img"]) + header(R) + breadcrumb(R, [("Home", ""), (c["name"], city_slug(c)), (s["name"], None)]) + f"""
<section class="phero" style="background-image:linear-gradient(100deg,rgba(15,42,71,.95),rgba(15,42,71,.72)),url({R}img/{s['img']})"><div class="wrap"><h1>{s['name']} in {c['name']}, TX</h1>
<p class="lede">{E(s['short'])}</p><div class="hero-btns"><a class="btn" href="#estimate">Free {c['name']} Estimate</a><a class="btn btn-ghost" href="tel:{BIZ['phone_e164']}">Call {BIZ['phone']}</a></div></div></section>
<section class="sec"><div class="wrap two-col"><div>
<h2>{c['name']} {s['kw']} from a local pro</h2><p>{E(opener)}</p>
<p>{E(c['blurb'])}</p>
<h3>Our {s['kw']} service includes</h3><ul class="ticks">{''.join(f'<li>{E(p)}</li>' for p in subset(s['points'], 4, slug))}</ul>
<h3>Signs your {c['name']} home needs it</h3><ul class="dots">{''.join(f'<li>{E(p)}</li>' for p in subset(s['signs'], 3, slug+'s'))}</ul>
</div><div id="estimate">{lead_form(R, slug, s['slug'], c['name'], f"{s['name']} estimate in {c['name']}")}</div></div></section>
{housing_block(s, c, R)}{water_block(s, c)}{rules_block(s, c)}{checklist_block(s, c)}{calculator_block(s)}{area_block(s, c, near, lambda n: R + combo_slug(s, n) + "/")}
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Recent projects</h2></div>{gallery_block(R, 3)}</div></section>
<section class="sec alt"><div class="wrap narrow"><div class="sec-h"><h2>{s['name']} in {c['name']}: FAQ</h2></div>{faq_block(faqs)}</div></section>
<section class="sec"><div class="wrap linkcols">
<div><h3>More services in {c['name']}</h3><ul>{''.join(f'<li><a href="{R}{combo_slug(x, c)}/">{x["name"]} in {c["name"]}</a></li>' for x in others)}</ul></div>
<div><h3>{s['name']} nearby</h3><ul>{''.join(f'<li><a href="{R}{combo_slug(s, n)}/">{s["name"]} in {n["name"]}</a></li>' for n in near)}</ul>
<p><a href="{R}{s['slug']}/">All about {s['kw']} →</a><br><a href="{R}{city_slug(c)}/">All {c['name']} painting services →</a></p></div></div></section>
{cta_band(R, f"Get {s['kw']} in {c['name']}")}""" + footer(R)
    write(slug, body, "0.7")

def simple(path, title, desc, inner, R="../", crumb=None, extra=None, prio="0.6"):
    body = head(title, desc, path, R, extra) + header(R) + (breadcrumb(R, [("Home", ""), (crumb, None)]) if crumb else "") + inner + footer(R)
    write(path, body, prio)

def hub_pages():
    R = "../"
    simple("services", "Painting & Staining Services | CB Painting, Trophy Club TX",
           "Interior and exterior painting, brick painting, fence staining, garage door and shutter staining, pressure washing and wood rot repair in North DFW.",
           f'<section class="phero small"><div class="wrap"><h1>Our Services</h1><p class="lede">Painting, staining and prep work for homes across Trophy Club and North DFW.</p></div></section><section class="sec"><div class="wrap">{svc_cards(R)}</div></section>{cta_band(R)}',
           crumb="Services", prio="0.8")
    rows = "".join(f'<div class="area"><h3><a href="{R}{city_slug(c)}/">{c["name"]}, TX</a></h3><p class="muted">ZIP {c["zips"]}</p><ul>' +
                   "".join(f'<li><a href="{R}{combo_slug(s, c)}/">{s["name"]}</a></li>' for s in SERVICES) + "</ul></div>" for c in CITIES)
    simple("service-areas", "Service Areas | Painters Near Trophy Club, Southlake, Keller TX | CB Painting",
           "CB Painting serves Trophy Club, Roanoke, Westlake, Southlake, Keller, Colleyville, Grapevine, North Fort Worth, Northlake, Argyle, Flower Mound and more.",
           f'<section class="phero small"><div class="wrap"><h1>Service Areas</h1><p class="lede">Based in Trophy Club, TX, and serving these North DFW communities.</p></div></section><section class="sec"><div class="wrap areas">{rows}</div></section>{cta_band(R)}',
           crumb="Service Areas", prio="0.8")
    simple("gallery", "Our Work | Painting & Staining Projects | CB Painting",
           "Before and after photos of fence staining, garage door staining, exterior painting and pressure washing projects in Trophy Club, Colleyville and North DFW.",
           f'<section class="phero small"><div class="wrap"><h1>Our Work</h1><p class="lede">Real projects from around North DFW. Follow along on <a href="{BIZ["facebook"]}" target="_blank" rel="noopener">Facebook</a> and <a href="{BIZ["instagram"]}" target="_blank" rel="noopener">Instagram</a>.</p></div></section><section class="sec"><div class="wrap">{gallery_block(R, 8)}</div></section>{cta_band(R)}',
           crumb="Our Work")
    simple("about", "About Chris Blake & CB Painting | Trophy Club, TX Painter",
           "CB Painting is a locally owned painting and staining company in Trophy Club, TX, run by Chris Blake.",
           f'''<section class="phero small"><div class="wrap"><h1>About CB Painting</h1><p class="lede">Local, owner-operated and focused on doing it right.</p></div></section>
<section class="sec"><div class="wrap two-col"><div><h2>Meet Chris Blake</h2>
<p>CB Painting is a Trophy Club painting company owned and run by Chris Blake. We paint interiors and exteriors and stain fences, garage doors and shutters. We also handle the pressure washing and wood repair that make a finish last.</p>
<p>When you call CB Painting, you talk to Chris. He gives the estimate, plans the job and makes sure it's finished the way you expect. That's what working with a local, owner-operated painter is supposed to be like.</p>
{why_block()}</div><div><img class="rounded" src="{R}img/cbpaint-01.jpg" alt="Exterior painting by CB Painting"></div></div></section>{cta_band(R)}''',
           crumb="About")
    faqs = [(q, a) for s in SERVICES for q, a in s["faq"]]
    simple("faq", "Painting & Staining FAQ | CB Painting", "Answers to common questions about house painting, fence staining, garage door staining, pressure washing and wood repair in North Texas.",
           f'<section class="phero small"><div class="wrap"><h1>Frequently Asked Questions</h1></div></section><section class="sec"><div class="wrap narrow">{faq_block(faqs)}</div></section>{cta_band(R)}',
           crumb="FAQ", extra=[faq_schema(faqs)])
    simple("contact", "Free Painting Estimate | Contact CB Painting | 817-668-2727",
           "Request a free estimate for painting, staining, pressure washing or wood repair in Trophy Club and North DFW. Call or text 817-668-2727.",
           f'''<section class="phero small"><div class="wrap"><h1>Get a Free Estimate</h1><p class="lede">Tell us about your project. Chris usually replies the same day.</p></div></section>
<section class="sec"><div class="wrap two-col"><div>{lead_form(R, "contact")}</div>
<div class="contact-card"><h2>Talk to Chris</h2><p class="big"><a href="tel:{BIZ['phone_e164']}">{BIZ['phone']}</a></p><p>Call or text, 7 days a week</p>
<p><a href="mailto:{BIZ['email']}">{BIZ['email']}</a></p><p>Based in Trophy Club, TX {BIZ['zip']}<br>Serving North DFW</p>
<p><a href="{BIZ['facebook']}" target="_blank" rel="noopener">Facebook</a> · <a href="{BIZ['instagram']}" target="_blank" rel="noopener">Instagram</a></p></div></div></section>''',
           crumb="Free Estimate", prio="0.9")
    simple("thank-you", "Thanks! | CB Painting", "Thanks for contacting CB Painting.",
           f'<section class="phero small"><div class="wrap"><h1>Thanks, we got it!</h1><p class="lede">Chris will reach out shortly. Need it faster? Call or text <a href="tel:{BIZ["phone_e164"]}">{BIZ["phone"]}</a>.</p><p><a class="btn" href="{R}">Back to home</a></p></div></section>',
           prio="0.1")
    PAGES.pop()  # keep thank-you out of sitemap
    # guides
    cards = "".join(f'<a class="card" href="{R}{g["slug"]}/"><div class="card-b"><h3>{E(g["title"])}</h3><p>{E(g["desc"])}</p><span class="more">Read →</span></div></a>' for g in GUIDES)
    simple("guides", "Painting & Staining Guides for North Texas Homeowners | CB Painting",
           "Practical guides on fence staining, painted brick, garage doors, exterior painting costs and more for DFW homeowners.",
           f'<section class="phero small"><div class="wrap"><h1>Homeowner Guides</h1><p class="lede">Straight answers on painting and staining in North Texas.</p></div></section><section class="sec"><div class="wrap"><div class="cards">{cards}</div></div></section>',
           crumb="Guides", prio="0.6")
    for g in GUIDES:
        s = SVC[g["svc"]]
        art = "".join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in g["body"])
        art_schema = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["desc"],
                      "author": {"@type": "Person", "name": BIZ["owner"]}, "publisher": {"@id": BIZ["url"] + "/#business"}, "datePublished": TODAY}
        simple(g["slug"], g["title"] + " | CB Painting", g["desc"],
               f'''<section class="phero small"><div class="wrap"><h1>{E(g["title"])}</h1><p class="lede">{E(g["desc"])}</p></div></section>
<section class="sec"><div class="wrap two-col"><article class="prose">{art}<p><a href="{R}{s["slug"]}/">Learn about our {s["kw"]} service →</a></p></article><div>{lead_form(R, g["slug"], s["slug"])}</div></div></section>{cta_band(R)}''',
               crumb=g["title"], extra=[art_schema], prio="0.5")

def notfound():
    body = head("Page not found | CB Painting", "Page not found.", "404", "/") + header("/") + \
        f'<section class="phero small"><div class="wrap"><h1>Page not found</h1><p class="lede">Let\'s get you back on track.</p><p><a class="btn" href="/">Home</a> <a class="btn btn-ghost" href="/contact/">Free Estimate</a></p></div></section>' + footer("/")
    with open(os.path.join(OUT, "404.html"), "w") as f: f.write(body)

def sitemap():
    urls = "".join(f"<url><loc>{BIZ['url']}/{p + '/' if p else ''}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>" for p, pr in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nDisallow: /thank-you/\nSitemap: {BIZ['url']}/sitemap.xml\n")
    if not PREVIEW:
        with open(os.path.join(OUT, "CNAME"), "w") as f:
            f.write(BIZ["url"].replace("https://", "") + "\n")

if __name__ == "__main__":
    for x in os.listdir(OUT) if os.path.exists(OUT) else []:
        p = os.path.join(OUT, x)
        if os.path.isdir(p) and x not in ("img", ".git", "_src"): shutil.rmtree(p)
    os.makedirs(OUT, exist_ok=True)
    for f in ["styles.css", "main.js", "config.js"]:
        shutil.copy(f"/home/claude/cbp/{f}", OUT)
    home()
    for s in SERVICES: service_page(s)
    for c in CITIES: city_page(c)
    for s in SERVICES:
        for c in CITIES: combo_page(s, c)
    hub_pages(); notfound(); sitemap()
    print(len(PAGES), "pages in sitemap")
