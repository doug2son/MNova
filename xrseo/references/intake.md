# XRSEO intake checklist

## Quick scan

- [ ] Business name, exactly as on the Google Business Profile
- [ ] Website
- [ ] Areas served (towns, neighborhoods, county). Passed to `analyze_crawl.py --areas`.
- [ ] Main service, in the business owner's words

That's all a quick scan needs.

## Full audit: business notes

One page, written by or with the client:

- What we sell, and to who:
- Money pages (5 to 20 URLs where customers call, book or fill in the form):
- Rough value of one customer or closed deal:
- Areas we serve:
- 3 to 5 competitors we lose customers to (real businesses, not directories):
- Brand name to leave out of every analysis:
- 10 questions customers ask before they say yes (from calls, texts and emails):

## Full audit: data files

| # | File | Where it comes from | Used by moves |
| --- | --- | --- | --- |
| 1 | Searches and pages (`Queries.csv`, `Pages.csv`) | Search Console > Performance > compare last 3 months to the 3 months before > Export | 1, 4, 19, 22 |
| 2 | Which page ranks for which search (`query-page-now.csv`, `query-page-before.csv`) | Google Sheets add-on "Search Analytics for Sheets", grouped by Query and Page | 2, 7, 10, 17, 20 |
| 3 | Pages Google won't show | Search Console > Indexing > Pages > export each reason | 5 |
| 4 | Links | Search Console > Links > export "Top linked pages" and "Internal links" | 16, 24 |
| 5 | Site crawl | `scripts/crawl.py` | 5, 6, 11, 15, 16, 21, 23 |
| 6 | What makes money | Google Analytics landing pages with key events, or the money pages list above | 1, 8, 29 |

**Easier option for files 1, 2 and 4:** connect Google Search Console in Windsor.ai so Claude can pull the data directly. File 3 still has to be exported by hand.

## Access (only if AEOXR will make the changes)

- [ ] Website admin login (the client sets it up; never ask for it in chat)
- [ ] Written OK to change the live site
- [ ] A backup before the first change
- [ ] A change log started (date, page, what changed, why)
