import hashlib, html
from local import HOUSING, WATER, FENCE_RULES, CS, age
E = html.escape

def pick(seed, opts):
    return opts[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(opts)]

def era(c):
    y = HOUSING[c][0]
    return "older" if y < 1990 else "90s" if y < 2000 else "2000s" if y < 2010 else "new"

# What the age of the housing stock means for each service
ERA_TEXT = {
 "exterior-painting": {
  "older": "Homes built in the {d}s are {a}+ years old, so many have been repainted several times. Old coats can be thick, chalky or cracking. That means more scraping and spot-priming, and often replacing failed caulk around windows and trim before any new color goes on.",
  "90s": "With a median build year of {y}, a typical home here is about {a} years old and on its second or third exterior paint cycle. That's the point where the original builder caulk has usually failed, and fascia and trim boards near gutters start to soften.",
  "2000s": "Half the homes here were built around {y} or later, so many still have their first or second paint job. Builder-grade exterior paint rarely lasts much past 8–10 years in Texas sun, which is why so many of these neighborhoods are due now.",
  "new": "Most homes here are newer (median build year {y}), and many still have the builder's original paint. Builder paint is usually a basic grade applied fast, so the first repaint is the chance to upgrade to a premium coating and fix the touch-up spots builders leave behind."},
 "interior-painting": {
  "older": "In homes from the {d}s, interiors often have older oil-based trim paint, heavy texture repairs and colors from several owners ago. Proper prep, including deglossing, priming over oil and patching, is what makes a new color look clean.",
  "90s": "Homes from the {d}s often still have original beige walls, builder-grade flat paint that won't wipe clean, and trim that's yellowed. A full interior refresh is one of the most common projects we see in homes this age.",
  "2000s": "Homes built around {y} usually have builder flat paint on the walls. It scuffs easily and can't be scrubbed, so moving to a washable eggshell or satin is a big everyday upgrade.",
  "new": "Newer homes (median build year {y}) often have one flat builder color throughout. Owners usually repaint to add real color, durable washable finishes in high-traffic rooms, and crisp trim and doors."},
 "fence-staining": {
  "older": "In areas where homes date to the {d}s, many fences have been replaced at least once, so you'll see a mix of old and new boards on the same street. Older fences often need loose boards and posts fixed before staining so the color evens out.",
  "90s": "With most homes built in the {d}s, a lot of fences here are already replacements, often 10–15 years old. That's exactly when unprotected cedar goes gray and starts splitting. A wash and stain can add years before full replacement.",
  "2000s": "Homes built around {y} often still have original or first-replacement fences, now old enough that UV and sprinklers have turned them gray. Staining now protects the boards before they crack and warp.",
  "new": "Newer neighborhoods (median build year {y}) have lots of young fences. Many have never been stained, so the first stain after the wood dries out is the cheapest time to protect them."},
 "garage-door-staining": {
  "older": "Homes from the {d}s often have plain painted steel doors, and many owners are upgrading the look. Painting a door a darker modern color is a quick, affordable curb-appeal change.",
  "90s": "Many homes built in the {d}s have had their garage doors replaced with wood or wood-look carriage doors. Those take direct sun every day and usually need refinishing every few years.",
  "2000s": "Homes built around {y} often came with cedar or wood-look carriage doors. By now most of those finishes are sun-bleached, especially on south- and west-facing garages.",
  "new": "Newer homes (median build year {y}) often have real wood or wood-composite doors from the builder. The factory finish fades fast in full sun, so the first restain usually comes sooner than owners expect."},
 "shutter-staining": {
  "older": "On homes from the {d}s, shutters are often original or long-faded. Refinishing them, or changing the color with a new front door, freshens the whole facade without a full repaint.",
  "90s": "Homes built in the {d}s often have decorative wood or composite shutters that have faded unevenly from sun exposure. Matching them to the front door and garage is a popular update.",
  "2000s": "Many homes built around {y} have stained cedar board-and-batten shutters that have gone dull or gray. Restaining brings back the wood tone.",
  "new": "Newer homes (median build year {y}) often have black or stained shutters that fade within a few years of full sun. Refinishing keeps them sharp against the brick or stone."},
 "pressure-washing": {
  "older": "Older homes (median build year {y}) tend to have years of buildup on brick, siding and concrete, plus mildew on shaded sides. A careful wash, with lower pressure on older mortar and wood, makes a big visual difference.",
  "90s": "Homes from the {d}s usually have mature trees by now. That means shade, pollen and mildew on siding, fences and driveways, and makes regular washing worth it.",
  "2000s": "With homes built around {y}, driveways and sidewalks are old enough to show heavy staining, and fences have built up gray fibers and sprinkler marks that a wash removes.",
  "new": "Newer homes (median build year {y}) pick up construction dust, clay soil stains and sprinkler minerals fast. Washing before the first paint or stain project gives finishes a clean surface."},
 "wood-rot-repair": {
  "older": "Homes from the {d}s have had decades of sprinklers, gutters and failed caulk, so soft fascia, trim and door frames are common. Fixing rot before paint is essential at this age.",
  "90s": "At around {a} years old, homes built in the {d}s are prime age for rot in fascia boards, window trim and the bottom of door frames, especially where sprinklers hit.",
  "2000s": "Homes built around {y} are now old enough that original builder caulk has failed in spots, letting water into trim and siding. Catching soft wood early keeps repairs small.",
  "new": "Even newer homes (median build year {y}) can develop rot early where sprinklers spray trim or gutters overflow. Small repairs now prevent bigger ones."},
 "brick-painting": {
  "older": "Homes from the {d}s often have darker red or brown brick with mismatched repairs over the years. Painting it unifies the look and makes the home feel newer.",
  "90s": "A lot of brick from the {d}s is orange-red or multi-tone, which can look dated next to modern roofs and windows. That's why painted brick is such a common update on homes this age.",
  "2000s": "Homes built around {y} often have tan or mixed-tone brick. Painting it, or limewashing it for softer variation, is a popular way to modernize without new materials.",
  "new": "Newer homes (median build year {y}) usually have current brick colors, so painting is about a specific look, such as a white or greige farmhouse style. Brick this new still needs a breathable masonry coating."},
}

SPRINKLER_TIP = {
 "fence-staining": "Sprinklers are the #1 enemy of stained fences here. Spray hitting the bottom boards leaves white mineral marks and keeps the wood wet. Before staining, we ask you to keep sprinklers off for a couple of days so the wood dries, and afterward to aim heads away from the fence.",
 "pressure-washing": "Hard-water sprinkler spray leaves white and orange stains on fences, brick and concrete. Washing removes most of it, and re-aiming the sprinkler heads keeps it from coming back.",
 "wood-rot-repair": "Most of the rot we repair starts where sprinklers hit trim, door frames or fence boards day after day. After a repair, adjusting those heads is the cheapest way to make it last.",
 "exterior-painting": "Fresh exterior paint needs dry surfaces before and after application. We plan around your watering days so sprinklers don't hit wet paint, and point out any heads soaking your siding or trim.",
 "garage-door-staining": "If sprinklers reach your driveway or the bottom of the garage door, it's worth adjusting them. Water on the lower panels is what makes stain fail there first.",
 "shutter-staining": "Shutters on ground-floor windows often get sprinkler overspray, which fades and spots the finish. We'll point out any heads that need adjusting.",
 "brick-painting": "Sprinkler water on brick leaves mineral deposits that can show through paint, so we wash it off before priming and recommend re-aiming heads that hit the walls.",
}

CHECKLIST = {
 "exterior-painting": ["Pick 2–3 color ideas (we can help narrow them)", "Check whether your HOA needs color approval", "Trim plants and shrubs back from the walls", "Plan to keep sprinklers off the house during the job", "Clear patio furniture and decor from the work area"],
 "interior-painting": ["Choose colors and sheens room by room", "Remove small valuables, frames and wall decor", "Decide on ceilings, trim and doors", "Plan around kids' and pets' schedules for each room", "Note any drywall dings you want patched"],
 "fence-staining": ["Check your HOA's approved stain colors", "Decide: street side only or both sides", "Turn off sprinklers near the fence 48 hours before", "Move plants, pots and furniture off the fence line", "Mark any loose boards or posts you know about"],
 "garage-door-staining": ["Decide: stain (wood look) or paint (solid color)", "Match it to shutters and front door if you want", "Plan to leave the door in place for drying", "Clear the driveway in front of the door", "Note any damaged panels or trim"],
 "shutter-staining": ["Decide on stain or paint", "Pick colors to match the front door and garage", "Note any loose or damaged shutters", "Clear beds below the windows if possible", "Check HOA color rules"],
 "pressure-washing": ["List every surface: fence, driveway, patio, siding, brick", "Make sure an outdoor spigot works", "Close windows and doors", "Move cars and outdoor furniture", "Tell us about delicate plants nearby"],
 "wood-rot-repair": ["Walk around and note soft or stained trim", "Check door frames at the bottom", "Look at fascia under gutters", "Note where sprinklers hit wood", "Decide whether to repaint the full side or spot-paint"],
 "brick-painting": ["Decide: paint or limewash-style stain", "Pick a color with matching trim, doors and shutters", "Check HOA approval for color changes", "Note any cracked mortar or loose bricks", "Plan for sprinklers to be off the walls"],
}

COSTS = {
 "exterior-painting": [("Home size and height", "Two-story walls and tall gables take more time and ladders."), ("Prep and repairs", "Rot, failed caulk and peeling paint add hours, but they're what make paint last."), ("Surfaces", "Brick, siding, trim, shutters and doors each need different products."), ("Paint grade", "Premium exterior paint costs more up front and lasts years longer.")],
 "interior-painting": [("Number of rooms and ceiling height", "Vaulted ceilings and two-story entries need more setup."), ("Color changes", "Dark-to-light changes usually need an extra coat."), ("Trim and doors", "Enamel on trim and doors is detail work and adds time."), ("Wall condition", "Patching and texture repairs add prep.")],
 "fence-staining": [("Linear feet and height", "Most backyard fences are 6 ft or 8 ft tall."), ("One side or both", "Doing both sides roughly doubles the surface."), ("Wood condition", "Gray, weathered wood absorbs more stain and may need more washing."), ("Stain type", "Semi-transparent vs. solid color and product quality.")],
 "garage-door-staining": [("Number and size of doors", "Single vs. double, and how many doors you have."), ("Door condition", "Peeling or bare wood needs more sanding."), ("Stain vs. paint", "Changing to a solid color needs primer."), ("Matching extras", "Adding shutters or a front door in the same visit is efficient.")],
 "shutter-staining": [("Number of shutters", "Most homes have 4–12 pairs."), ("Height", "Second-story shutters need ladders."), ("Condition", "Peeling finishes need more prep."), ("Color change", "Going lighter usually needs primer.")],
 "pressure-washing": [("Square footage", "Driveways, patios and fence lines add up."), ("Surface type", "Soft washing siding takes different setup than concrete."), ("Staining level", "Heavy rust or mineral stains take extra treatment."), ("Bundling", "Washing before paint or stain is often part of the job.")],
 "wood-rot-repair": [("How far the rot goes", "Surface rot vs. full board replacement."), ("Location", "Second-story fascia needs ladders."), ("Material", "Matching trim profiles or siding can take custom cuts."), ("Paint after repair", "Spot-painting vs. painting the full side to match.")],
 "brick-painting": [("Wall area", "Full house vs. front elevation or a fireplace."), ("Brick condition", "Washing, mortar repair and efflorescence treatment."), ("Coating", "Breathable masonry paint or limewash-style stain."), ("Trim and doors", "Most painted-brick projects include new trim and garage colors.")],
}

def housing_block(s, c, R):
    y, own, sf, units = HOUSING[c["slug"]]
    a = age(c["slug"])
    txt = ERA_TEXT[s["slug"]][era(c["slug"])].format(y=y, d=str(y)[:3] + "0", a=a)
    own_txt = (f"With about {own:.0f}% of homes owner-occupied, most {c['name']} homeowners stay for the long run, so protecting the home pays off for them."
               if own >= 75 else
               f"About {own:.0f}% of homes in {c['name']} are owner-occupied, with a big share of rentals and multifamily too. We also work with landlords and property managers who need {s['kw']} done between tenants.")
    return f"""<section class="sec alt"><div class="wrap">
<h2>{c['name']} homes and {s['kw']}</h2>
<div class="stats"><div><b>{y}</b><span>median year homes were built</span></div><div><b>{own:.0f}%</b><span>owner-occupied</span></div><div><b>{sf:.0f}%</b><span>single-family homes</span></div><div><b>{units:,}</b><span>housing units</span></div></div>
<p>{E(txt)}</p><p>{E(own_txt)}</p>
<p class="src">Source: U.S. Census Bureau American Community Survey 2019–2023, via <a href="{CS.format(c['slug'])}" rel="nofollow noopener" target="_blank">city-stats.com</a>.</p>
</div></section>"""

def water_block(s, c):
    if s["slug"] == "interior-painting":
        return ""
    w = WATER.get(c["slug"])
    tip = SPRINKLER_TIP.get(s["slug"], "")
    if w:
        rule = f"<p>{E(w[0])}</p><p class=\"src\">Source: <a href=\"{w[1]}\" rel=\"nofollow noopener\" target=\"_blank\">{E(w[2])}</a>. Rules can change, so check your water provider for current days.</p>"
    else:
        rule = f"<p>Most cities around {c['name']} limit sprinkler watering to assigned days and prohibit watering in the middle of the day. Check with your water provider for your exact days, and we'll schedule the work around them.</p>"
    title = pick(s["slug"] + c["slug"] + "w", [f"Sprinklers, watering days and your {s['kw']}", f"Planning {s['kw']} around {c['name']} watering days", f"Watering rules in {c['name']} and what they mean for your project"])
    return f"""<section class="sec"><div class="wrap narrow"><h2>{E(title)}</h2><p>{E(tip)}</p>{rule}</div></section>"""

def rules_block(s, c):
    if s["slug"] not in ("fence-staining", "wood-rot-repair"):
        return ""
    r = FENCE_RULES.get(c["slug"])
    if r:
        body = f"<p>{E(r[0])}</p><p class=\"src\">Source: <a href=\"{r[1]}\" rel=\"nofollow noopener\" target=\"_blank\">{E(r[2])}</a>.</p>"
    else:
        body = f"<p>Staining or sealing an existing fence is routine maintenance. Replacing boards, posts or whole sections is where city permit rules can come in, and they vary by city. If we find damage worth replacing, we'll tell you before doing anything, and you can check with the City of {E(c['name'])} on permit requirements.</p>"
    return f"""<section class="sec"><div class="wrap narrow"><h2>Do you need a permit in {c['name']}?</h2>{body}
<p>HOAs are separate from the city. If your neighborhood has one, it may set approved stain colors or require approval before work on street-facing fences. Send us the guidelines and we'll match them.</p></div></section>"""

def checklist_block(s, c):
    h = int(hashlib.md5((s["slug"] + c["slug"]).encode()).hexdigest(), 16)
    ck = CHECKLIST[s["slug"]]; ck = [ck[(i + h) % len(ck)] for i in range(4)]
    co = COSTS[s["slug"]]; co = co[h % len(co):] + co[:h % len(co)]
    items = "".join(f"<li>{E(x)}</li>" for x in ck)
    costs = "".join(f"<li><b>{E(t)}:</b> {E(d)}</li>" for t, d in co)
    return f"""<section class="sec alt"><div class="wrap two-even">
<div><h2>Before your {s['kw']} project</h2><ul class="checks">{items}</ul></div>
<div><h2>What affects the price</h2><ul class="plain">{costs}</ul><p>Every {c['name']} home is different, so there's no one-size price list. Chris looks at your project and prices it for you, and the estimate is always free.</p></div>
</div></section>"""

def calculator_block(s):
    if s["slug"] != "fence-staining":
        return ""
    return """<section class="sec"><div class="wrap narrow"><h2>Fence stain calculator</h2>
<p>A rough estimate of the stain area and gallons for your fence. Rough-sawn cedar soaks up more stain than smooth boards, so real numbers vary.</p>
<div class="calc"><label>Fence length (feet)<input id="fl" type="number" value="150" min="1"></label>
<label>Height<select id="fh"><option value="6">6 ft</option><option value="8">8 ft</option></select></label>
<label>Sides<select id="fs"><option value="1">One side</option><option value="2">Both sides</option></select></label>
<div class="calc-out" id="fo"></div></div>
<script>{const f=()=>{const l=+document.getElementById('fl').value||0,h=+document.getElementById('fh').value,s=+document.getElementById('fs').value,a=l*h*s;document.getElementById('fo').innerHTML='<b>'+a.toLocaleString()+' sq ft</b> to stain · about <b>'+Math.ceil(a/175)+'–'+Math.ceil(a/120)+' gallons</b>';};['fl','fh','fs'].forEach(i=>document.getElementById(i).addEventListener('input',f));f();}</script>
</div></section>"""

def local_faq(s, c):
    y = HOUSING[c["slug"]][0]
    q = [(f"How much does {s['kw']} cost in {c['name']}?", f"It depends on the job: size, condition, prep and materials. That's why there's no flat price list. Chris looks at your project and gives you a price for it, and the estimate is free."),
         (f"How old are most homes in {c['name']}?", f"The median home in {c['name']} was built in {y}, according to Census data. That's about {age(c['slug'])} years old, which affects how much prep {s['kw']} usually needs.")]
    if s["slug"] != "interior-painting":
        w = WATER.get(c["slug"])
        q.append((f"Do I need to change my sprinkler schedule for {s['kw']}?",
                  "Yes, for a few days. Surfaces need to be dry before and after we work. " + (w[0] if w else f"We'll plan around your {c['name']} watering days.")))
    return q

def city_local(c):
    y, own, sf, units = HOUSING[c["slug"]]
    d = str(y)[:3] + "0"
    ext = ERA_TEXT["exterior-painting"][era(c["slug"])].format(y=y, d=d, a=age(c["slug"]))
    fen = ERA_TEXT["fence-staining"][era(c["slug"])].format(y=y, d=d, a=age(c["slug"]))
    w = WATER.get(c["slug"]); r = FENCE_RULES.get(c["slug"])
    water = (f"<p>{E(w[0])} <span class=\"src\">(<a href=\"{w[1]}\" rel=\"nofollow noopener\" target=\"_blank\">{E(w[2])}</a>)</span></p>" if w else
             f"<p>Like most cities in the area, {c['name']} limits sprinkler watering to assigned days and hours. We schedule painting and staining around your days so sprinklers never hit fresh work.</p>")
    rule = (f"<h3>Fence rules</h3><p>{E(r[0])} <span class=\"src\">(<a href=\"{r[1]}\" rel=\"nofollow noopener\" target=\"_blank\">{E(r[2])}</a>)</span></p>" if r else "")
    return f"""<section class="sec alt"><div class="wrap">
<h2>{c['name']} by the numbers</h2>
<div class="stats"><div><b>{y}</b><span>median year homes were built</span></div><div><b>{own:.0f}%</b><span>owner-occupied</span></div><div><b>{sf:.0f}%</b><span>single-family homes</span></div><div><b>{units:,}</b><span>housing units</span></div></div>
<h3>What that means for exteriors</h3><p>{E(ext)}</p>
<h3>What that means for fences</h3><p>{E(fen)}</p>
<h3>Watering rules</h3>{water}{rule}
<p class="src">Housing data: U.S. Census Bureau ACS 2019–2023, via <a href="{CS.format(c['slug'])}" rel="nofollow noopener" target="_blank">city-stats.com</a>.</p>
</div></section>"""

def area_block(s, c, near, link):
    y = HOUSING[c["slug"]][0]
    cards = "".join(
        f'<a class="near" href="{link(n)}"><b>{E(s["name"])} in {E(n["name"])}</b><span>ZIP {E(n["zips"])} · homes built around {HOUSING[n["slug"]][0]}</span></a>'
        for n in near)
    spots = ", ".join(c["spots"][:-1]) + " and " + c["spots"][-1]
    return f"""<section class="sec"><div class="wrap">
<h2>Where we work in {c['name']}</h2>
<p>We cover all of {c['name']} ({'ZIP codes' if ',' in c['zips'] else 'ZIP'} {c['zips']}), including the areas around {E(spots)}. Because we're based in Trophy Club, {c['name']} jobs {'are right in our backyard' if c.get('home') else 'are a short drive away'}, which makes estimates and follow-up visits easy.</p>
<div class="nears">{cards}</div></div></section>"""
