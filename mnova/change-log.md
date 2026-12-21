# mnova.net change log

## 2026-12-21

- Backed up the old home page (id 103) before touching it: `mnova/backups/page-103-2026-12-21.json`.
- Made a new inner page, id 433, at `/text-alerts/`. It holds the full old home page (the text alerts content and the SMS consent wording), copied word for word. Nothing was deleted.
- Replaced the home page (id 103) with a short group page: Marshall Nova Group LLC, a list of the group's businesses, contact details with the business address, the sentence that mobile numbers and opt-in data are never shared, and links to the Privacy Policy, SMS Terms and the text alerts page.
- Left alone: `/privacy-policy/` (417), `/sms-terms/` (411), `/sms-opt-in/` (431), and every other page.
- Cleared the Elementor cache. The server cache cleared itself once that was done.
- To undo: put `_elementor_data` and content from the backup file back on page 103, then clear the Elementor cache.

- Second edit on the home page (id 103): the list now shows only Doug's own businesses: Largo Home Buyers, Guerrilla Home Buyers, Easy House Deals, Radom, SXR and AEOXR. Client businesses were removed. Backup of the page before this edit: `mnova/backups/page-103-2026-12-21-group-v1.json`. Elementor cache cleared.

- Third edit on the home page (id 103): fixed "Radom" to "RateM", and put the digital marketing businesses (RateM, SXR, AEOXR) in the top row with the real estate ones (Largo Home Buyers, Guerrilla Home Buyers, Easy House Deals) below. Backup before this edit: `mnova/backups/page-103-2026-12-21-group-v2.json`. Elementor cache cleared.
