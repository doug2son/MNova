---
name: xrseo
description: AEOXR's XRSEO website SEO audit. Crawls a business website, checks it against the XRSEO checklist (built on the 30-move SEO playbook), and produces an AEOXR-branded report as HTML and PDF. Use this skill whenever someone asks for an XRSEO scan or audit, an AEOXR SEO report, a quick scan or lead magnet report for a prospect, a website SEO audit for a local business, or a crawl of a site to find broken links, title problems, thin pages or pages competing for the same search. Also use it for the monthly XRSEO measurement report for a client. Always use it, even if the person just pastes a URL and says "run XRSEO" or "scan this site".
---

# XRSEO

XRSEO is AEOXR's website SEO audit. It finds what stops a business site from ranking, in a fixed order, and turns it into a report a business owner can read.

## Two modes

| Mode | Who it's for | Data | Output |
| --- | --- | --- | --- |
| **Quick scan** | Prospects (lead magnet) | Crawl only | Short branded report that ends with what the full audit adds |
| **Full audit** | Paying clients | Crawl, plus Search Console, analytics and business notes | Report with all findings and the 30-move progress table, then the moves themselves, then monthly measurement |

If the person doesn't say which, ask. If it's a prospect or they say "quick", it's a quick scan.

## Ground rules

Read `references/rules.md` before writing anything for a client. The short version:

- Only use numbers counted from the data. No industry averages, no made-up benchmarks, no traffic guesses.
- Plain, natural language. No em-dashes. Write for a business owner, not an SEO.
- Reports are branded AEOXR, never with the client's logo.
- Diagnose in order: can Google index it, do pages compete, is the format right, is it thin, does it lack internal links, does it lack backlinks. Don't skip to links.
- Never suggest exact-match keyword anchor text, paid links, or anything against Google's spam policies.
- Ask before changing a live website. Back up a page before editing it and log every change.

## Steps

### 1. Intake

Get the business name, website, and the areas it serves. For a full audit, go through `references/intake.md` (business notes and data files). For a quick scan, the name, site and areas are enough.

### 2. Crawl

```
python scripts/crawl.py https://example.com OUT_DIR --max-pages 500
```

- Needs Python with the packages in `requirements.txt` (`pip install -r requirements.txt`). `truststore` is optional but stops certificate errors on computers whose antivirus checks HTTPS traffic.
- It obeys robots.txt, waits between requests, and identifies as a normal browser because some site firewalls block unknown bots.
- If the crawl stops at the page limit, say so in the report (the builder does this automatically).
- If the environment has no internet access, the crawl can't run. Say so and ask the person to run it on their own computer.

### 3. Analyze

```
python scripts/analyze_crawl.py OUT_DIR --brand "Business Name" --areas "Town, Town, County"
```

Writes `OUT_DIR/findings.json` with 15 pass/warn/fail checks and the evidence behind each.

- `--brand` keeps the business name out of the topic matching.
- `--areas` tells the competing-pages check which words are places, so a Clearwater page and a Seminole page for the same service aren't flagged, but two Clearwater pages are. Always pass it when you know the areas.

Then read findings.json yourself. The script counts; you judge. Look especially at:

- `topic_overlap`: suspected competing pages. These are a starting point. Use page titles and word counts to say which page should probably win, and say Search Console must confirm before merging.
- `broken_links` and `redirect_links`: work out what each link should point to.
- `title_suffix`: if one long site name is added to every title, that's one setting, not 40 fixes.
- `business_names`: should match the Google Business Profile name exactly.

### 4. Screenshots (optional, recommended)

```
node scripts/screenshots.js SHOTS_DIR https://example.com/ https://example.com/main-service/
```

The homepage plus one or two money pages. Needs Node with Playwright (`npm install` in this folder, then `npx playwright install chromium`).

### 5. Notes

Write a small JSON file with your judgment calls, keyed by check id, plus a `summary`. Keep each note to two or three plain sentences.

```json
{
  "summary": "The site is in decent shape for Google to read. The biggest wins are 81 links pointing at old or dead pages and one long site name that pushes most titles past 60 characters.",
  "overlap": "The two Largo Central Park pages target the same neighborhood. Keep the longer one and redirect the other once Search Console confirms neither gets clicks.",
  "title_length": "Changing the WordPress site title to just the business name fixes 37 of these at once."
}
```

Check ids: `pages_load`, `robots`, `broken_links`, `redirect_links`, `orphans`, `title_length`, `title_unique`, `descriptions`, `h1`, `archives`, `business_name`, `duplicates`, `overlap`, `thin`, `dated`.

### 6. Build the report

```
python scripts/build_report.py OUT_DIR --business "Business Name" --mode quick --shots SHOTS_DIR --notes notes.json
node scripts/to_pdf.js OUT_DIR/xrseo-report.html OUT_DIR/xrseo-report.pdf
```

- `--mode full` adds the 30-move progress table.
- The HTML is one self-contained file with the logos and screenshots inside it.
- Brand details (website, email, phone, booking link) come from `assets/brand.json`. Empty fields are left out of the report.
- If Playwright isn't available, hand over the HTML file. It prints well from any browser (Print, Save as PDF, Letter size).

Look at the result before handing it over. Check the cover, the score, and that every "Fix first" item makes sense for this business.

### 7. Full audit only: the 30 moves

After the report, work through `references/moves.md` in order, one move at a time, with the client's data. Every change that gets made goes in a change log (date, page, what changed). Move 30, measuring what worked, is impossible without it.

## Files

| Path | What it is |
| --- | --- |
| `scripts/crawl.py` | Polite site crawler |
| `scripts/analyze_crawl.py` | Turns a crawl into findings.json |
| `scripts/build_report.py` | Turns findings.json into the AEOXR report |
| `scripts/screenshots.js` | First-screen screenshots, laptop and phone |
| `scripts/to_pdf.js` | HTML report to PDF |
| `references/rules.md` | The rules every analysis follows |
| `references/moves.md` | The 30 moves: what each needs and how to run it |
| `references/intake.md` | Intake checklist: business notes and data files |
| `assets/` | AEOXR logos and `brand.json` |
