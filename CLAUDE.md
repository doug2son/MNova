# Working notes for Claude

Read this first. It carries what earlier sessions learned, so nothing has to be re-explained.

## How I like to work

- Write in plain, natural language, not technical writing.
- Don't use em-dashes.
- Every business gets its own Claude session. Don't mix work for two businesses in one session.
- The goal is better rankings for real businesses. Fix things on the live site when allowed; don't stop at reports.
- Ask before changing a live website. Back up a page before editing it, and log every change.

## What this repo is

- Notes on Google Business Profiles and website SEO: `articles/`, `checklists/`, `ideas/`, `how-i-judge-advice.md` (what advice I keep, test or trash).
- `audits/<business>/`: crawl data and findings for each business site.
- `xrseo/`: the XRSEO audit kit (see below).

## AEOXR and XRSEO

- AEOXR is my brand. The spelling is AEOXR (confirmed by the logo files). Logo files are in `D:\AEOXR\LOGOS` on my PC, and copies the kit uses are in `xrseo/assets/`.
- The current logo is the navy "AEOXR" wordmark with the blue X and orbit ring (PNG files, Nov 10). `logo colors.pdf` in the logos folder is an older radar-ring concept; only its Deep Navy (#0C1A38) carried over.
- Brand colors used in reports: navy #0C1A38, mid navy #1C3466, blue #1570E6, sky #52B3FF (sampled from the logos). Set in `xrseo/assets/brand.json`.
- Report contact details (in `brand.json`): aeoxr.com, doug@aeoxr.com, (727) 263-4468 (added Nov 21), and the Calendly link https://calendly.com/aeoxrai/30min. All are clickable in the HTML and PDF (tap to call). The HTML report embeds the Calendly calendar on its closing page, and the PDF shows a "Book a call" button instead.
- aeoxr.com/book/ (added Nov 21) is the booking page with the same Calendly calendar, linked from a "Book a 30 minute call" button by the homepage contact form. The site's source is `I:\CLAUDE CODE\aeoxr`; the change log is in its `backups/2026-11-21-book-page/CHANGES.md`.
- XRSEO is AEOXR's website SEO audit process, built from the 30-move playbook in `articles/2026-11-thirty-seo-moves.md` and tracked in `checklists/website-seo-30-moves.md`.
- Two modes:
  - **Quick scan:** crawl only. Used as a lead magnet report for prospects.
  - **Full audit:** uses Search Console and analytics, covers all 30 moves, and includes monthly measurement for clients.
- Reports are branded AEOXR, never with a client's logo.

### Kit status (Nov 21, 2026)

- Done:
  - `xrseo/scripts/crawl.py`: crawls any site politely and obeys robots.txt.
  - `xrseo/scripts/analyze_crawl.py`: turns a crawl into findings.json with a pass/warn/fail checklist.
  - `xrseo/scripts/screenshots.js` and `xrseo/scripts/to_pdf.js`.
  - `xrseo/scripts/build_report.py`: findings.json to an AEOXR-branded HTML report (`--mode quick` or `full`, optional `--shots` and `--notes`). `to_pdf.js` turns it into a Letter PDF.
  - Topic-overlap (competing pages) rule, fixed Nov 21: drop brand and filler words, drop words on more than 15% of pages, treat place names separately (`--areas`, plus words after "in"/"near" in titles). Two pages compete when they share a place and most of their service words. On the Largo crawl it finds the same groups as the hand review.
  - `xrseo/SKILL.md`, `xrseo/references/` (rules, moves, intake).
  - `xrseo/scripts/package_skill.py` builds `dist/xrseo-skill.zip` to upload to Claude.
- Still open:
  - Upload `dist/xrseo-skill.zip` in Claude's skill settings and test it on a prospect site.
  - Later: Search Console analysis scripts, monthly report and change log.

### Running the kit on this PC

- Python packages: `pip install -r xrseo/requirements.txt`. `truststore` matters here: without it every crawl fails with CERTIFICATE_VERIFY_FAILED (antivirus checks HTTPS).
- PDF and screenshots: `npm install` in `xrseo/`, then `npx playwright install chromium`.
- `dist/` is ignored by git. It holds the skill zip and sample reports.

## Businesses

| Business | Site | Status |
| --- | --- | --- |
| Largo Home Buyers | largohomebuyers.com | A real, live site. Its SEO work happens in a desktop session, not in the cloud. Earlier crawl findings are in `audits/largohomebuyers/2026-11-crawl-findings.md` for reference. |

Other businesses in my accounts: Alternative Realization Hypnotherapy, Lincoln Hypnosis Center, Advanced Medical Weight Loss and Wellness Center, RateM.

## Lessons from earlier sessions

- largohomebuyers.com blocks unknown crawlers, so crawl with a normal browser user agent.
- The long name "Largo Home Buyers We Are Personal and Honest" is the WordPress site title (the website name in schema). The business name in schema is already correct.
- aeoxr.com (SiteGround) caches pages, so an uploaded change doesn't show until the cache is flushed: over SSH, `site-tools-client domain-all update id=1 flush_cache=1`. Details are in `I:\CLAUDE CODE\aeoxr\backups\2026-11-21-book-page\CHANGES.md`.
- The aeoxr.com footer lives in `assets/aeoxr-v2.js`, which browsers keep for a year. After changing it, bump the `?v=` on every page (and `V_JS` in the two `design-v2` builders) or past visitors keep the old footer. See `backups/2026-11-21-phone/CHANGES.md` in the site folder.
- AEOXR phone: (727) 263-4468. On aeoxr.com since Nov 21 (footer, contact section, /book/, schema). XRSEO reports show it too.
- Cloud sessions started from the phone can't see files on my PC. Use Google Drive or a desktop session for local files.
