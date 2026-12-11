# Summit at Anthem leasing preview v27

Approved December 11, 2026. [Live preview](https://summit-at-anthem-review.andrew445589.chatgpt.site/) · [Previous GitHub checkpoint, v18](https://github.com/andrewtilbury/summit-at-anthem/commit/c993df3e602a01d26195028f6eee3ee7483d1287)

This checkpoint covers nine published revisions, v19–v27. The v27 Sites source is `8754e2d0063cc371982a793b25d50fc9f348ea35`. The deployed files are under `site/dist/`.

## Changes since v18

- **v19–21 · Gallery.** Replaced the wide horizontal gallery with expanding photo panels. Hover or focus previews a photo, click or tap pins it, and keyboard controls move through the collection. Enabled the accordion on iPads and other layouts at least 700 pixels wide. Narrow phones keep swipe navigation. Inactive photos have a sage overlay that fades as the panel opens. Direct photo links and reduced-motion behavior are preserved.
- **v22–24 · Suite comparison and footer.** Added private-office count, private conference room, in-suite kitchen and lease structure to the comparison alongside suite, estimated area and monthly rent. The compact table keeps rent visible and groups features with each suite. Visitors can choose “Show all columns.” Confirmed the private conference rooms and kitchenettes for 220, 230 and 240 across the table, detail views and leasing sheets. Removed the duplicate tour CTA from the footer. The header and form retain it.
- **v25 · English, Spanish and privacy.** Added paired English and Spanish home, directory, tenant, legal and suite pages, translated controls, drawings, forms, receipts and downloadable sheets. Language switching retains navigation context. Updated disclosures for public preview access, contact purposes, opt-in email, hosting cookies, local session storage and privacy requests. Visitors can clear preview receipts and suite history. The production handoff covers restricted routing, proposed retention, consent records, vendor review and optional advertising/tracking controls.
- **v26 · Responsive and accessibility fixes.** The inventory now switches layout at the table’s actual width. Short landscape screens show the hero tour action, and language controls have a minimum 44 × 44 pixel target. Scroll entrances retain full text contrast. Assistive technology announces the footer home link once. Regenerated all 22 bilingual single-page PDFs with document languages, authored reading order, tagged headings, figures and contact links. Improved the weight and size of the printed suite-locator number. Legacy English PDF names remain available.
- **v27 · Tour context and measured plans.** The tour form displays the selected suite and includes its number in the local request record and confirmation, without another input. General requests stay generic. Updated both privacy notices to describe that record. All 22 PDFs have directional room labels in the drawing and screen-reader descriptions. Suite 220’s reference drawing supports the upper-center kitchenette sink. The owner confirmed the private conference room, but the drawing labels no room for that use. Both languages distinguish the confirmed amenity from its unverified position.

## Verification

The post-v26 review covered 36 browser layout cases and 14 English/Spanish page states with axe and HTML_CodeSniffer. Neither scanner reported a violation in those states. The v27 checks separately covered drawer-to-receipt navigation, repeat submissions, standalone suite links, general requests and invalid suite numbers in both languages. The build checked local links and fingerprints, paired translations, the eleven prices and all 22 single-page directional PDFs. Physical iPad VoiceOver testing and printed proofs remain outstanding.

## Resume here

1. Obtain an updated as-built plan or verify Suite 220 on site before identifying the conference room on the drawing. Preserve the owner-confirmed amenities.
2. Replace the interim photography and video after the January shoot. Optimize desktop and mobile footage, then check crops, motion preferences and bilingual alternatives.
3. Reconfirm availability and rents with leasing. Run both PDF builds before the HTML build after any change to plans or pricing. See the site README.
4. Before accepting live inquiries, connect and test broker and management routing separately. Enable Flodesk only for opted-in contacts. Confirm the privacy contact, retention decisions and final WordPress configuration. Use the bilingual notices and production privacy handoff in the repository. The public preview uses local test receipts.
