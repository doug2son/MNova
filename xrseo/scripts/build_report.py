#!/usr/bin/env python3
"""XRSEO report builder: turns findings.json into an AEOXR-branded HTML report.

Usage:
    python3 build_report.py CRAWL_DIR --business "Business Name" [--mode quick|full]
                            [--shots SCREENSHOT_DIR] [--notes notes.json] [--out report.html]

Reads CRAWL_DIR/findings.json (made by analyze_crawl.py) and the brand settings in
../assets/brand.json, and writes one self-contained HTML file (logos and screenshots
are embedded), ready for to_pdf.js.

Modes:
    quick  Crawl-only scan for prospects. Ends with what the full audit adds.
    full   Same findings, plus the 30-move progress table for clients.

--notes is optional. It's a JSON file of extra text written by the person or model
doing the audit, keyed by check id, e.g. {"overlap": "Keep the money page, merge ..."}.
It's shown under that check, so judgment calls can go into the report without
touching the numbers. A "summary" key adds a short note at the top.

The report only shows numbers counted from the crawl. It never invents traffic,
rankings or benchmarks.
"""
import argparse, base64, datetime, html, json, mimetypes, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

# The order a page's problems are checked in (from the 30-move playbook):
# can Google index it, do my pages compete, is the format right, is it thin,
# does it lack internal links. Fixes are listed in this order.
STAGES = [
    ("index", "Can Google find and index the pages?"),
    ("compete", "Are pages competing with each other?"),
    ("format", "Do titles and headings tell Google what each page is about?"),
    ("content", "Is there enough on each page?"),
    ("links", "Do the site's own links help the right pages?"),
]

# What each check means, in plain words. move = the playbook move it belongs to.
CHECKS = {
    "pages_load": dict(stage="index", move=5, time="15 min to 1 hour",
        why="Pages in the sitemap that don't load waste Google's visits and make the site look neglected.",
        fix="Fix each page, or take it out of the sitemap and redirect it to the closest live page."),
    "robots": dict(stage="index", move=5, time="15 min",
        why="robots.txt is the first file Google reads. If it blocks the site or hides the sitemap, nothing else matters.",
        fix="Allow Google in and add a Sitemap: line pointing to the sitemap."),
    "broken_links": dict(stage="index", move=5, time="15 min per page",
        why="Links to missing pages are dead ends for visitors and for Google, and the credit those links carry is lost.",
        fix="Point each link to the live page it was meant for, or remove it."),
    "overlap": dict(stage="compete", move=7, time="1 hour per group to decide, half a day to merge",
        why="When two pages chase the same search, they split the credit and often neither reaches page one.",
        fix="Pick one page to win each topic. Merge the others into it with a redirect, or give them a different job. Confirm with Search Console first."),
    "duplicates": dict(stage="compete", move=15, time="1 hour per pair",
        why="Pages that copy each other's text make Google choose one and ignore the other.",
        fix="Rewrite one page so it says something different, or merge the two and redirect."),
    "title_length": dict(stage="format", move=23, time="5 min per page",
        why="Google cuts titles off at about 60 characters, so the end of a long title, often the town or the offer, never shows.",
        fix="Put the main search words first and trim the rest. A long site name added to every title is a one-time fix in the SEO plugin."),
    "title_unique": dict(stage="format", move=23, time="5 min per page",
        why="Two pages with the same title look like the same page to Google and to searchers.",
        fix="Give each page its own title that says what that page is for."),
    "descriptions": dict(stage="format", move=23, time="5 min per page",
        why="Without a description, Google picks a random sentence for the search result, which rarely makes people click.",
        fix="Write one or two sentences per page: what it offers and why to click."),
    "h1": dict(stage="format", move=6, time="5 min per page, or one theme setting",
        why="The main heading (H1) tells Google and visitors what the page is about. Missing or repeated headings blur that.",
        fix="One H1 per page. Repeated H1s usually come from the theme title plus a page builder heading, which one setting fixes."),
    "business_name": dict(stage="format", move=6, time="15 min",
        why="The business name in the site's structured data should match the Google Business Profile exactly, so Google connects the two.",
        fix="Use one business name everywhere in the schema, the same as on the Google Business Profile."),
    "dated": dict(stage="format", move=21, time="10 min per page",
        why="A year in a title looks out of date the day the year changes, and the click rate drops with it.",
        fix="Take the year out of the title and URL, or set a reminder to update the page every January."),
    "thin": dict(stage="content", move=11, time="1 to 2 hours per page",
        why="Service and guide pages with very little text rarely beat pages that fully answer the question.",
        fix="Add what a customer needs before they call: the process, prices or timelines, local details and common questions."),
    "archives": dict(stage="content", move=6, time="15 min, one plugin setting",
        why="Category and tag pages with no text of their own fill Google's index with near-empty pages.",
        fix="Set category and tag pages to noindex in the SEO plugin, or give the important ones a real introduction."),
    "redirect_links": dict(stage="links", move=5, time="5 min per link",
        why="Every link that goes through a redirect is a slower path for visitors and Google, and some credit is lost on the way.",
        fix="Change each link to point straight at the final page."),
    "orphans": dict(stage="links", move=16, time="15 min per page",
        why="A page with no links pointing to it is close to invisible, even when the page itself is good.",
        fix="Link to it from two or three related pages, using words that describe it."),
}

# The 30 moves, for the full audit progress table. needs: what data the move uses.
MOVES = [
    (1, "Rank pages by money, not traffic", "Search Console, analytics, business notes"),
    (2, "Give every page one main keyword", "Search Console, crawl, business notes"),
    (3, "Find the real competitors", "Business notes, Google top 10"),
    (4, "Find pages Google quietly dropped", "Search Console"),
    (5, "Fix indexing problems on pages that matter", "Search Console, crawl"),
    (6, "Fix template problems", "Crawl"),
    (7, "Find pages competing for one search", "Search Console, crawl"),
    (8, "Merge, redirect or retarget the losers", "Search Console, analytics"),
    (9, "Check format against the top 10", "Google top 10"),
    (10, "Check price intent", "Search Console, business notes"),
    (11, "Find thin pages", "Crawl, top 3 competitors"),
    (12, "Find missing subtopics", "Google top 10"),
    (13, "Answer buyer questions on the page", "Business notes, Search Console"),
    (14, "Rewrite the top of every money page", "Business notes"),
    (15, "Fix near-duplicate pages", "Crawl"),
    (16, "Find under-linked pages", "Search Console links, crawl"),
    (17, "Write the internal links", "Search Console, crawl"),
    (18, "Connect guides and money pages", "Crawl, business notes"),
    (19, "Find what fell, and why", "Search Console"),
    (20, "Push positions 11 to 20 onto page one", "Search Console"),
    (21, "Set refresh dates", "Crawl"),
    (22, "Rewrite titles only where the numbers say so", "Search Console"),
    (23, "Fix titles and H1s across the site", "Crawl, move 2"),
    (24, "Decide which pages need links", "Search Console links, link tool"),
    (25, "Size the link plan", "Move 24"),
    (26, "Find sites linking to competitors, not us", "Backlink exports"),
    (27, "Find link-worthy data we already have", "Business notes, analytics"),
    (28, "Fill gaps competitors already proved", "Keyword gap export, Search Console"),
    (29, "Prune safely", "Search Console, analytics, crawl"),
    (30, "Measure what worked", "Fresh exports, change log"),
]
CRAWL_MOVES = {5, 6, 7, 11, 15, 16, 21, 23}   # moves this report covers from the crawl
LINK_MOVES = {24, 25, 26, 27, 28}             # month 2, only after the earlier moves


def move_status(n, needs):
    """(label, css class) for one move in the full audit table."""
    if n in CRAWL_MOVES:
        return "Started in this report", "done"
    if n == 30:
        return "Every month", "wait"
    if n in LINK_MOVES:
        return "Month 2", "wait"
    if "Search Console" in needs or "analytics" in needs:
        return "Needs your Google data", "wait"
    if "notes" in needs:
        return "Needs business notes", "wait"
    return "Needs a Google search check", "wait"

E = lambda s: html.escape(str(s if s is not None else ""))
STATUS_WORD = {"pass": "Good", "warn": "Needs work", "fail": "Fix first"}
MAX_ROWS = 12


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def code(u):
    # Let long addresses wrap after slashes and hyphens instead of mid-word.
    return "<code>" + re.sub(r"([/-])", r"\g<1><wbr>", E(u)) + "</code>"


SUFFIX = {"text": ""}


def short_title(t):
    """A title without the site name tacked onto the end, for tables about something else."""
    sfx = SUFFIX["text"]
    return E(t[: -len(sfx)] if sfx and t.endswith(sfx) else t)


def num(n):
    return f"{int(n):,}"


def table(headers, rows, total=None):
    if not rows:
        return ""
    head = "".join(f"<th>{E(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[:MAX_ROWS])
    total = len(rows) if total is None else total
    more = f'<p class="more">And {total - MAX_ROWS} more in findings.json.</p>' if total > MAX_ROWS else ""
    return f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>{more}'


def pages_list(pages, n=3):
    shown = ", ".join(code(p) for p in pages[:n])
    return shown + (f" and {len(pages) - n} more" if len(pages) > n else "")


def detail(cid, f):
    """The evidence table for one check."""
    if cid == "pages_load":
        return table(["Page in the sitemap", "Status"], [[code(x["url"]), E(x["status"])] for x in f["sitemap"]["not_loading"]])
    if cid == "robots":
        r = f["robots"]
        items = []
        if not r["found"]:
            items.append("No robots.txt file was found.")
        if r["blocks_everything"]:
            items.append("robots.txt blocks every crawler from the whole site.")
        if not r["sitemap_listed"]:
            items.append("robots.txt doesn't list the sitemap.")
        if r["ai_crawlers_blocked"]:
            items.append("AI search crawlers blocked: " + ", ".join(E(b) for b in r["ai_crawlers_blocked"]) + ".")
        return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>" if items else ""
    if cid == "broken_links":
        return table(["Missing page", "Status", "Links to it", "Linked from"],
                     [[code(x["url"]), E(x["status"]), E(x["links"]), pages_list(x["pages"])] for x in f["broken_links"]])
    if cid == "redirect_links":
        return table(["Old address in the link", "Ends up at", "Links"],
                     [[code(x["url"]), code(x["goes_to"]), E(x["links"])] for x in f["redirect_links"]])
    if cid == "orphans":
        rows = [[code(x["url"]), short_title(x["title"]), num(x["words"])] for x in f["orphans"]]
        rows += [[code(x["url"]) + " <span class='tag'>only reached through redirects</span>", short_title(x["title"]), num(x["words"])]
                 for x in f.get("redirect_only", [])]
        return table(["Page", "Title", "Words"], rows)
    if cid == "title_length":
        rows = sorted(f["long_titles"], key=lambda x: -x["length"])
        note = ""
        sfx = f.get("title_suffix") or {}
        if sfx.get("suffix") and sfx.get("pages", 0) >= 3:
            note = (f"<p>{E(sfx['pages'])} titles end with <code>{E(sfx['suffix'].strip())}</code>. "
                    "Shortening that once in the SEO plugin fixes most of them at the same time.</p>")
        return note + table(["Page", "Title", "Characters"], [[code(x["url"]), E(x["title"]), E(x["length"])] for x in rows])
    if cid == "title_unique":
        rows = [[E(d["title"]), pages_list(d["pages"], 4)] for d in f["duplicate_titles"]]
        rows += [["<em>No title</em>", code(u)] for u in f["missing_titles"]]
        return table(["Title", "Used on"], rows)
    if cid == "descriptions":
        return table(["Page with no search description"], [[code(u)] for u in f["missing_descriptions"]])
    if cid == "h1":
        rows = [[code(u), "No main heading"] for u in f["h1_missing"]]
        rows += [[code(x["url"]), f"{x['count']} main headings" + (" (the same one repeated)" if x["repeated"] else "")]
                 for x in f["h1_multiple"]]
        return table(["Page", "Problem"], rows)
    if cid == "business_name":
        names = f["business_names"]
        if not names:
            return "<p>No business name was found in the site's structured data (schema).</p>"
        return table(["Business name in the schema", "Pages"], [[E(n), E(c)] for n, c in names.items()])
    if cid == "dated":
        rows = [[code(x["url"]), ", ".join(x["years_in_title_or_url"]), "Yes" if x["year_in_url"] else "No"]
                for x in f["dated"] if x["years_in_title_or_url"]]
        return table(["Page", "Year in title or URL", "Year in the URL itself"], rows)
    if cid == "thin":
        rows = [[code(x["url"]), short_title(x["title"]), num(x["words"])]
                for x in sorted(f["thin_pages"], key=lambda x: x["words"]) if not x["utility_page"]]
        return table(["Page", "Title", "Words"], rows)
    if cid == "archives":
        rows = [[code(x["url"]), E(x["words"]), "Yes" if x["has_h1"] else "No"]
                for x in f["archives_indexable"] if x["words"] < 300]
        return table(["Category or tag page", "Words", "Has a heading"], rows)
    if cid == "duplicates":
        return table(["Page", "Copies text from", "Shared text"],
                     [[code(x["a"]), code(x["b"]), f"{round(x['shared_text'] * 100)}%"] for x in f["near_duplicates"]])
    if cid == "overlap":
        rows = []
        for g in f["topic_overlap"]:
            words = ", ".join(g["shared_words"]) or "similar wording"
            pages = "<br>".join(f"{code(p['url'])} <span class='muted'>({p['words']:,} words)</span>" for p in g["pages"])
            rows.append([E(words), pages])
        return ("<p>These groups are based on page addresses, titles and headings. "
                "Search Console shows which ones really compete, so check it before merging anything.</p>"
                + table(["Topic", "Pages"], rows))
    return ""


def build(f, business, mode, brand, shots, notes):
    SUFFIX["text"] = ((f.get("title_suffix") or {}).get("suffix") or "")
    checks = f["checks"]
    n_pass = sum(c["status"] == "pass" for c in checks)
    n_warn = sum(c["status"] == "warn" for c in checks)
    n_fail = sum(c["status"] == "fail" for c in checks)
    score = round(100 * (n_pass + 0.5 * n_warn) / len(checks)) if checks else 0
    stage_rank = {s: i for i, (s, _) in enumerate(STAGES)}
    order = sorted([c for c in checks if c["status"] != "pass"],
                   key=lambda c: (c["status"] != "fail", stage_rank[CHECKS.get(c["id"], {}).get("stage", "links")]))
    cnt = f["counts"]
    site = f["site"]
    host = re.sub(r"^https?://(www\.)?", "", site).rstrip("/")
    d = datetime.date.fromisoformat(f["date"])
    date = f"{d:%B} {d.day}, {d.year}"
    title = "XRSEO Quick Scan" if mode == "quick" else "XRSEO Site Audit"
    logo = data_uri(os.path.join(ASSETS, brand["logo_light_bg"]))
    logo_dark = data_uri(os.path.join(ASSETS, brand["logo_dark_bg"]))
    icon = data_uri(os.path.join(ASSETS, brand["icon"]))
    # Clickable in the HTML and the PDF: website, email, tap-to-call phone.
    contact_links = []
    if brand.get("website"):
        w = brand["website"]
        contact_links.append(f'<a href="{E(w if w.startswith("http") else "https://" + w)}">{E(w)}</a>')
    if brand.get("email"):
        contact_links.append(f'<a href="mailto:{E(brand["email"])}">{E(brand["email"])}</a>')
    if brand.get("phone"):
        digits = re.sub(r"\D", "", brand["phone"])
        tel = "+1" + digits if len(digits) == 10 else "+" + digits
        contact_links.append(f'<a href="tel:{tel}">{E(brand["phone"])}</a>')

    # --- Cover ---
    out = [f"""
<section class="cover">
  <img class="cover-logo" src="{logo}" alt="{E(brand['name'])}">
  <div class="cover-body">
    <p class="eyebrow">{E(title)}</p>
    <h1>{E(business)}</h1>
    <p class="site">{E(host)}</p>
    <p class="date">Checked {E(date)}</p>
  </div>
  <div class="cover-score">
    <div class="ring" style="--p:{score}"><span>{score}</span></div>
    <div>
      <p class="score-label">Site health score</p>
      <p class="score-sub">{n_pass} of {len(checks)} checks passed, {n_warn} need work, {n_fail} to fix first.</p>
    </div>
  </div>
  <p class="cover-foot">Prepared by {E(brand['name'])}{(' &middot; ' + ' &middot; '.join(contact_links)) if contact_links else ''}</p>
</section>"""]

    # --- Summary ---
    stats = [("Addresses checked", cnt["urls_checked"]), ("Pages that load", cnt["live_pages"]),
             ("Pages Google can index", cnt["indexable_pages"]), ("Missing pages (404)", cnt["missing_pages"]),
             ("Redirects", cnt["redirects"]), ("Pages in the sitemap", f["crawl"].get("sitemap_urls", 0))]
    stat_html = "".join(f'<div class="stat"><b>{v:,}</b><span>{E(k)}</span></div>' for k, v in stats)
    summary_note = f'<p class="lead-note">{E(notes["summary"])}</p>' if notes.get("summary") else ""
    limit = ('<p class="small muted">The crawl stopped at its page limit, so some pages were not checked.</p>'
             if f["crawl"].get("hit_page_limit") else "")
    out.append(f"""
<section class="page">
  <h2>What we found</h2>
  <p class="lead">We crawled {E(host)} the way Google does, page by page, and ran {len(checks)} checks.
  Everything in this report is counted from the site itself. Nothing is estimated.</p>
  {summary_note}
  <div class="stats">{stat_html}</div>{limit}
  <h3>The checklist</h3>
  <table class="checklist"><thead><tr><th>Check</th><th>Found</th><th>Result</th></tr></thead><tbody>
  {''.join(f'<tr><td>{E(c["label"])}</td><td class="num">{E(c["count"])}</td><td><span class="pill {c["status"]}">{STATUS_WORD[c["status"]]}</span></td></tr>' for c in checks)}
  </tbody></table>
</section>""")

    # --- Priorities ---
    if order:
        cards = []
        for i, c in enumerate(order[:4], 1):   # four fit on one printed page
            t = CHECKS.get(c["id"], {})
            cards.append(f"""<div class="card {c['status']}"><div class="num-badge">{i}</div><div>
  <h4>{E(c['label'])}</h4><p>{E(t.get('why', ''))}</p>
  <p><b>Fix:</b> {E(t.get('fix', ''))}</p><p class="small muted">Found: {E(c['count'])} &middot; Time: {E(t.get('time', ''))}</p></div></div>""")
        out.append(f"""
<section class="page">
  <h2>Fix these first</h2>
  <p class="lead">Ordered the way Google looks at a site: first whether pages can be found and indexed,
  then whether pages compete with each other, then titles and headings, then content, then links.</p>
  {''.join(cards)}
</section>""")

    # --- Details by stage ---
    for sid, question in STAGES:
        items = [c for c in checks if CHECKS.get(c["id"], {}).get("stage") == sid]
        if not items:
            continue
        blocks = []
        for c in items:
            t = CHECKS.get(c["id"], {})
            ev = detail(c["id"], f) if c["status"] != "pass" else ""
            note = f'<div class="note"><b>Our take:</b> {E(notes[c["id"]])}</div>' if notes.get(c["id"]) else ""
            body = (f"<p>{E(t.get('why', ''))}</p><p><b>How to fix it:</b> {E(t.get('fix', ''))}</p>{note}{ev}"
                    if c["status"] != "pass" else f"<p class='muted'>Nothing to fix here.</p>{note}")
            blocks.append(f"""<div class="check"><div class="check-head"><h4>{E(c['label'])}</h4>
  <span class="pill {c['status']}">{STATUS_WORD[c['status']]}</span></div>{body}</div>""")
        out.append(f'<section class="page detail"><p class="eyebrow">In detail</p><h2>{E(question)}</h2>{"".join(blocks)}</section>')

    # --- Screenshots ---
    if shots and os.path.isdir(shots):
        imgs = sorted(p for p in os.listdir(shots) if p.lower().endswith((".jpg", ".jpeg", ".png")))
        pairs = {}
        for p in imgs:
            m = re.match(r"(.+)-(desktop|mobile)\.\w+$", p)
            if m:
                pairs.setdefault(m.group(1), {})[m.group(2)] = os.path.join(shots, p)
        figs = []
        for slug, d in list(pairs.items())[:4]:
            label = "/" if slug == "home" else "/" + slug + "/"
            figs.append(f"""<div class="shot"><p class="small"><code>{E(label)}</code></p><div class="shot-row">
  {f'<img class="desk" src="{data_uri(d["desktop"])}" alt="Laptop view">' if "desktop" in d else ''}
  {f'<img class="mob" src="{data_uri(d["mobile"])}" alt="Phone view">' if "mobile" in d else ''}</div></div>""")
        if figs:
            out.append(f"""<section class="page"><h2>What visitors see first</h2>
  <p class="lead">The first screen on a laptop and on a phone. This is where a visitor decides to stay or leave,
  so it should say what you do, where, and how to reach you.</p>{''.join(figs)}</section>""")

    # --- Full audit: 30 moves ---
    if mode == "full":
        rows = []
        for n, name, needs in MOVES:
            st = move_status(n, needs)
            rows.append(f'<tr><td class="num">{n}</td><td>{E(name)}</td><td class="muted">{E(needs)}</td>'
                        f'<td><span class="pill {st[1]}">{E(st[0])}</span></td></tr>')
        out.append(f"""<section class="page"><h2>The 30 moves</h2>
  <p class="lead">The full XRSEO audit works through 30 moves in a set order. The crawl side of the moves marked
  "Started in this report" is done here. The rest use your Search Console and analytics data, your business notes,
  and a look at who ranks on Google.</p>
  <table class="moves"><thead><tr><th>#</th><th>Move</th><th>Uses</th><th>Status</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</section>""")

    # --- Closing ---
    if mode == "quick":
        cta = ""
        link = brand.get("booking_link")
        if link:
            cta = f'<p class="cta-btn"><a class="btn" href="{E(link)}">Book a call to go through this report</a></p>'
            if brand.get("booking_embed") and "calendly.com" in link:
                # Calendly's own inline widget, for people reading the HTML in a browser.
                # A PDF can't run it, so print shows only the button above.
                sep = "&" if "?" in link else "?"
                src = f"{link}{sep}hide_gdpr_banner=1&primary_color={brand['colors']['blue'].lstrip('#')}"
                cta = (f'<div class="booking-embed"><p class="booking-title">Pick a time for a free 30 minute call</p>'
                       f'<div class="calendly-inline-widget" data-url="{E(src)}" style="min-width:320px;height:700px;"></div>'
                       '<script type="text/javascript" src="https://assets.calendly.com/assets/external/widget.js" async></script></div>'
                       + cta.replace('class="cta-btn"', 'class="cta-btn print-only"'))
        out.append(f"""<section class="page closing">
  <img class="close-logo" src="{logo_dark}" alt="{E(brand['name'])}">
  <h2>What the full XRSEO audit adds</h2>
  <p class="lead">This quick scan only looks at the website itself. The full audit adds your own Google data, so every fix is ranked by what it's worth to your business.</p>
  <ul class="adds">
    <li><b>Your Search Console data.</b> Which searches you already show up for, which pages Google dropped, and which pages compete for the same search.</li>
    <li><b>Money pages first.</b> Pages ranked by the calls and leads they bring in, not by traffic.</li>
    <li><b>All 30 moves</b>, run in order, with the exact changes written out for each page.</li>
    <li><b>Monthly measurement.</b> Every change is logged and checked against the rest of the site, so you can see what worked.</li>
  </ul>
  {cta}
  <p class="cover-foot light">{E(brand['name'])}{(' &middot; ' + ' &middot; '.join(contact_links)) if contact_links else ''}</p>
</section>""")

    return TEMPLATE.format(title=E(f"{title}: {business}"), body="".join(out), icon=icon,
                           brand=E(brand["name"]), host=E(host), date=E(date), **brand["colors"])


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="{icon}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@600;700&display=swap" rel="stylesheet">
<style>
:root {{ --navy:{navy}; --navy2:{navy_mid}; --blue:{blue}; --sky:{sky};
  --ink:#1B2333; --muted:#5B6477; --line:#DDE3EE; --soft:#F3F6FB;
  --pass:#15803D; --pass-bg:#E7F6EC; --warn:#B45309; --warn-bg:#FDF2DE; --fail:#B91C1C; --fail-bg:#FDE8E8; }}
* {{ box-sizing:border-box; }}
html {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
body {{ margin:0; background:#E9EDF4; color:var(--ink); font:15px/1.55 Inter, "Segoe UI", Arial, sans-serif; }}
h1, h2, h3, h4 {{ font-family:Poppins, "Segoe UI", Arial, sans-serif; color:var(--navy); line-height:1.2; margin:0 0 .5em; }}
h2 {{ font-size:28px; }} h3 {{ font-size:18px; margin-top:1.6em; }} h4 {{ font-size:16px; margin:0; }}
p {{ margin:0 0 .8em; }}
code {{ font:12.5px/1.4 Consolas, "SF Mono", monospace; background:var(--soft); padding:1px 5px; border-radius:4px; overflow-wrap:break-word; color:var(--navy2); }}
section {{ background:#fff; max-width:8.5in; margin:24px auto; padding:.7in .75in; box-shadow:0 2px 14px rgba(12,26,56,.08); }}
.eyebrow {{ text-transform:uppercase; letter-spacing:.14em; font-size:12px; font-weight:600; color:var(--blue); margin-bottom:.6em; }}
.lead {{ font-size:16.5px; color:var(--muted); max-width:60ch; }}
.lead-note {{ border-left:4px solid var(--blue); padding:.6em 1em; background:var(--soft); }}
.small {{ font-size:13px; }} .muted {{ color:var(--muted); }}

.cover {{ min-height:10.4in; display:flex; flex-direction:column; padding:.8in .75in .6in; position:relative; overflow:hidden;
  background:linear-gradient(180deg,#fff 0%,#fff 62%,var(--soft) 100%); }}
.cover::after {{ content:""; position:absolute; right:-1.6in; bottom:-1.9in; width:5.2in; height:5.2in; border-radius:50%;
  border:28px solid rgba(82,179,255,.13); }}
.cover-logo {{ width:3.6in; }}
.cover-body {{ margin-top:1.3in; }}
.cover h1 {{ font-size:44px; margin-bottom:.2em; }}
.cover .site {{ font-size:20px; color:var(--blue); font-weight:600; margin:0; }}
.cover .date {{ color:var(--muted); }}
.cover-score {{ display:flex; gap:28px; align-items:center; margin-top:.8in; position:relative; z-index:1; }}
.ring {{ --p:0; width:132px; height:132px; border-radius:50%; flex:none; display:grid; place-items:center;
  background:conic-gradient(var(--blue) calc(var(--p)*1%), #DCE6F5 0); }}
.ring span {{ width:104px; height:104px; border-radius:50%; background:#fff; display:grid; place-items:center;
  font:700 40px Poppins, "Segoe UI", sans-serif; color:var(--navy); }}
.score-label {{ font:600 20px Poppins, "Segoe UI", sans-serif; color:var(--navy); margin:0; }}
.score-sub {{ color:var(--muted); margin:.2em 0 0; max-width:34ch; }}
.cover-foot {{ margin-top:auto; font-size:13px; color:var(--muted); position:relative; z-index:1; }}

.stats {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin:1.2em 0; }}
.stat {{ background:var(--soft); border-radius:10px; padding:14px 16px; }}
.stat b {{ display:block; font:700 26px Poppins, "Segoe UI", sans-serif; color:var(--navy); }}
.stat span {{ font-size:13px; color:var(--muted); }}

table {{ width:100%; border-collapse:collapse; margin:.6em 0 1em; font-size:13.5px; }}
th {{ text-align:left; font-weight:600; color:var(--navy); border-bottom:2px solid var(--navy); padding:7px 8px; font-size:12.5px; }}
td {{ border-bottom:1px solid var(--line); padding:7px 8px; vertical-align:top; }}
tr {{ break-inside:avoid; }}
td.num {{ text-align:right; font-variant-numeric:tabular-nums; width:3.5em; }}
.checklist td:last-child {{ width:8.5em; }}
.more {{ font-size:12.5px; color:var(--muted); margin-top:-.4em; }}
.pill {{ display:inline-block; font-size:12px; font-weight:600; padding:2px 10px; border-radius:999px; white-space:nowrap; }}
.pill.pass {{ color:var(--pass); background:var(--pass-bg); }}
.pill.warn {{ color:var(--warn); background:var(--warn-bg); }}
.pill.fail {{ color:var(--fail); background:var(--fail-bg); }}
.pill.done {{ color:var(--blue); background:#E4EFFD; }}
.pill.wait {{ color:var(--muted); background:var(--soft); }}
.tag {{ font-size:11.5px; color:var(--warn); }}

.card {{ display:flex; gap:16px; border:1px solid var(--line); border-left:5px solid var(--warn); border-radius:10px;
  padding:16px 18px 6px; margin:0 0 14px; break-inside:avoid; }}
.card.fail {{ border-left-color:var(--fail); }}
.card h4 {{ margin-bottom:.4em; }}
.num-badge {{ flex:none; width:30px; height:30px; border-radius:50%; background:var(--navy); color:#fff; display:grid; place-items:center;
  font:600 14px Poppins, "Segoe UI", sans-serif; }}
.check {{ border-top:1px solid var(--line); padding:18px 0 4px; }}
.check-head {{ display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:.6em; }}
.check-head h4 {{ break-after:avoid; }}
.note {{ background:#EEF5FF; border-radius:8px; padding:10px 14px; margin:0 0 .8em; }}

.shot {{ margin:0 0 22px; break-inside:avoid; }}
.shot-row {{ display:flex; gap:16px; align-items:flex-start; }}
.shot img {{ border:1px solid var(--line); border-radius:8px; }}
.shot .desk {{ width:74%; }} .shot .mob {{ width:22%; }}

.closing {{ background:var(--navy); color:#DCE6F5; }}
.closing h2 {{ color:#fff; margin-top:.6em; }}
.closing .lead {{ color:#B9C8E4; }}
.close-logo {{ width:2.6in; }}
.adds {{ padding-left:1.1em; }} .adds li {{ margin-bottom:.7em; }} .adds b {{ color:#fff; }}
.btn {{ display:inline-block; background:var(--blue); color:#fff; text-decoration:none; font-weight:600; padding:10px 20px; border-radius:8px; }}
.cover-foot.light {{ color:#8FA3C8; margin-top:2em; }}
.cover-foot a {{ color:inherit; text-decoration:none; }}
.cover-foot.light a {{ color:#DCE6F5; }}
.booking-embed {{ background:#fff; border-radius:12px; padding:18px 18px 4px; margin:1.4em 0 0; }}
.booking-title {{ font:600 17px Poppins, "Segoe UI", sans-serif; color:var(--navy); margin:0 0 .4em; }}
.print-only {{ display:none; }}

@media (max-width:700px) {{
  section {{ padding:28px 18px; margin:0 0 12px; }}
  .cover {{ min-height:auto; }} .cover h1 {{ font-size:32px; }} .cover-logo {{ width:70%; }} .cover-body {{ margin-top:48px; }}
  .stats {{ grid-template-columns:repeat(2,1fr); }}
  table {{ display:block; overflow-x:auto; }}
}}
@media print {{
  body {{ background:#fff; font-size:13px; }}
  .booking-embed {{ display:none; }} .print-only {{ display:block; }}
  /* Detail sections run on from each other, so a leftover table row never gets a page to itself. */
  section.detail {{ break-after:auto; padding-bottom:.35in; }}
  section.detail .eyebrow, section.detail h2, .check-head {{ break-after:avoid; }}
  section.detail {{ break-inside:auto; }} section.detail > .eyebrow {{ break-before:auto; page-break-after:avoid; }}
  .lead-note {{ margin-bottom:.6em; }}
  .checklist td {{ padding:4px 7px; }}
  h2 {{ font-size:24px; }} h3 {{ margin-top:1.1em; }}
  .lead {{ font-size:14.5px; }}
  .stats {{ gap:8px; margin:.8em 0; }} .stat {{ padding:9px 12px; }} .stat b {{ font-size:22px; }}
  table {{ font-size:12px; }} th, td {{ padding:5px 7px; }}
  .card {{ padding:12px 14px 4px; margin-bottom:10px; }}
  .check {{ padding-top:14px; }}
  /* to_pdf.js adds .5in margins and page numbers, so sections only need a little padding. */
  section {{ box-shadow:none; margin:0; max-width:none; break-after:page; padding:.15in .2in; }}
  .cover {{ height:9.8in; min-height:0; padding:.3in .3in .2in; }}
  .closing {{ min-height:9.6in; padding:.4in; border-radius:6px; }}
  section:last-child {{ break-after:auto; }}
  section:not(.detail):not(:first-child) {{ break-before:page; }}
}}
</style></head>
<body>{body}</body></html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("crawl_dir")
    ap.add_argument("--business", required=True, help="Business name for the cover")
    ap.add_argument("--mode", choices=["quick", "full"], default="quick")
    ap.add_argument("--shots", help="Folder of screenshots from screenshots.js")
    ap.add_argument("--notes", help="JSON file of extra notes keyed by check id, plus optional 'summary'")
    ap.add_argument("--out", help="Output file (default CRAWL_DIR/xrseo-report.html)")
    a = ap.parse_args()
    with open(os.path.join(a.crawl_dir, "findings.json"), encoding="utf-8") as fh:
        f = json.load(fh)
    with open(os.path.join(ASSETS, "brand.json"), encoding="utf-8") as fh:
        brand = json.load(fh)
    notes = {}
    if a.notes:
        with open(a.notes, encoding="utf-8") as fh:
            notes = json.load(fh)
    out = a.out or os.path.join(a.crawl_dir, "xrseo-report.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build(f, a.business, a.mode, brand, a.shots, notes))
    print(out)


if __name__ == "__main__":
    main()
