# The 30 moves

Run them in order, one move at a time. File numbers refer to the data files in `intake.md`. "Crawl check" means `analyze_crawl.py` already does the counting and findings.json has the evidence.

## Week 1: Know what matters, and fix what stops Google

| # | Move | Needs | Crawl check |
| --- | --- | --- | --- |
| 1 | Rank pages by money, not traffic | Files 1, 6, notes | |
| 2 | Give every page one main keyword | Files 2, 5, notes | |
| 3 | Find the real competitors | Notes, Google top 10 | |
| 4 | Find pages Google quietly dropped | Files 1, 2 | |
| 5 | Fix indexing problems on pages that matter | Files 3, 5, notes | `pages_load`, `robots`, `broken_links`, `redirect_links` |
| 6 | Fix template problems | File 5 | `h1`, `archives`, `business_name`, `title_suffix` |
| 7 | Find pages competing for one search | File 2 | `overlap` (suspected groups) |
| 8 | Merge, redirect or retarget the losers | Files 1, 2, 6 | |

1. **Money first.** Join file 1 with file 6. Sort pages by leads or sales, not clicks. A page with 50 clicks that brings in customers beats a blog post with 2,000 that never does.
2. **One keyword per page.** From file 2, give each page the one search it should win. Two pages with the same main keyword go to move 7.
3. **Real competitors.** Who shows up for the 5 biggest searches? Drop directories, list posts and national brands. If directories own the top 10, the fix is getting listed there.
4. **Quiet drops.** Pages and searches that had clicks in the earlier 3 months and lost most of them.
5. **Indexing.** Money pages must load, be set to index, have a canonical pointing to themselves, be in the sitemap, and have links pointing to them. Fix links to dead or redirected pages.
6. **Template problems.** One fix that repairs many pages: a long site name in every title, theme H1 plus page builder H1, indexable category pages, the business name in the schema.
7. **Competing pages.** Confirm the crawl's suspected groups with file 2: two pages getting impressions for the same search. Only confirmed pairs go to move 8.
8. **Merge or retarget.** Keep the page that already earns more clicks or leads. Move anything useful from the loser into it, then 301 the loser, or give it a different job and title.

## Week 2: Match what Google ranks, rewrite, internal links

| # | Move | Needs | Crawl check |
| --- | --- | --- | --- |
| 9 | Check format against the top 10 | Google top 10 | |
| 10 | Check price intent | File 2, notes | |
| 11 | Find thin pages | File 5, top 3 competitors | `thin` (our side) |
| 12 | Find missing subtopics | Google top 10, one URL at a time | |
| 13 | Answer buyer questions on the page | Notes, file 2 | |
| 14 | Rewrite the top of every money page | Notes, one URL at a time | screenshots |
| 15 | Fix near-duplicate pages | File 5 | `duplicates` |
| 16 | Find under-linked pages | Files 4, 5 | `orphans`, `weakly_linked` |
| 17 | Write the internal links | Files 2, 5 | |
| 18 | Connect guides and money pages | File 5, notes | |

9. **Format.** If the top 10 are lists, guides or calculators and ours is a sales page (or the other way round), the format is the problem, not the words.
10. **Price intent.** Searches with "cost", "price", "how much" need a page that gives real numbers or ranges.
11. **Thin pages.** Compare word count and coverage with the median of the top 3, not with a fixed number. The crawl's 300-word line only flags the obvious ones.
12. **Missing subtopics.** What do the top pages cover that ours doesn't? One URL at a time.
13. **Buyer questions.** Put the answers to the 10 questions from the business notes on the money pages that match them.
14. **The first screen.** It should say what the business does, where, for who, and how to reach them, before any scrolling.
15. **Near-duplicates.** Rewrite one so it says something different, or merge.
16. **Under-linked pages.** Money pages with fewer links pointing to them than the site's median.
17. **Write the links.** For each under-linked page, name 2 or 3 source pages, the sentence to put the link in, and descriptive link text (not exact-match keywords).
18. **Guides to money pages.** Every guide links to the service page it supports, and the service page links back.

## Week 3: Lost traffic and more clicks

| # | Move | Needs | Crawl check |
| --- | --- | --- | --- |
| 19 | Find what fell, and why | Files 1, 2 | |
| 20 | Push positions 11 to 20 onto page one | File 2 | |
| 21 | Set refresh dates | File 5 | `dated` |
| 22 | Rewrite titles only where the numbers say so | Files 1, 2 | |
| 23 | Fix titles and H1s across the site | File 5, move 2 | `title_length`, `title_unique`, `descriptions`, `h1` |

19. **What fell.** For each drop, go through the diagnosis order: indexing, competing page, format, thin, links. Check Google's Search Status Dashboard before blaming an update.
20. **Positions 11 to 20.** These are the cheapest wins. Usually better internal links and a few missing subtopics.
21. **Refresh dates.** Pages with years, prices or rates in them get a date to be checked again.
22. **Titles by the numbers.** Only rewrite a title on page one whose click rate is well below the site's own rate at that position, with brand searches left out.
23. **Titles and H1s.** Main keyword from move 2 near the front, 60 characters or less, one H1 per page.

## Month 2: Links and new pages (only where the data says so)

| # | Move | Needs |
| --- | --- | --- |
| 24 | Decide which pages actually need links | File 4, link tool, Google top 10 |
| 25 | Size the link plan | Move 24 |
| 26 | Find sites linking to competitors, not us | Backlink exports |
| 27 | Find link-worthy data we already have | Notes, file 6 |
| 28 | Fill gaps competitors already proved | Keyword gap export, file 2 |
| 29 | Prune safely | Files 1, 4, 5, 6 |
| 30 | Measure what worked | Fresh exports, change log |

24. **Which pages need links.** Only pages that already passed moves 5 to 23 and still sit behind competitors with clearly more links.
25. **Size the plan.** Small and steady. Use the business name or web address as link text, never exact-match keywords. No paid links.
26. **Competitor links.** Local sites, associations, suppliers and directories that link to competitors. Run anything found through the checking-competitors checklist first.
27. **Our own data.** Local numbers the business already has (prices, timelines, what customers ask) make pages people want to link to.
28. **Proved gaps.** Searches competitors rank for that we don't have a page for. New pages only here, after existing pages are fixed.
29. **Prune.** Pages with no clicks, no leads and no links over 12 months: improve, merge or remove. Never remove a page that has links pointing to it without a redirect.
30. **Measure.** Every month, compare each change in the change log: 28 days before against 30 to 90 days after, against the whole site over the same days.
