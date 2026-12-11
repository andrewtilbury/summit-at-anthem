# December 11, 2026 — Summit at Anthem leasing preview v18

Approved review build for 2560 Anthem Village Drive, Henderson. [Live preview](https://summit-at-anthem-review.andrew445589.chatgpt.site/) · [Footer](https://summit-at-anthem-review.andrew445589.chatgpt.site/?review=18#footer) · [Build instructions](../../site/README.md)

## Checkpoint boundary

This records the ten Sites source commits after December 10’s header, footer and ground-floor checkpoint. The previous [GitHub release record](https://github.com/andrewtilbury/summit-at-anthem/commit/a1a7e025b73bfacaf3b0909ed39bc282f839d175) referenced Sites source `27bb4b0d8feab5c23655ebdc42c1f474e6fbbf59`. The approved v18 source is `023cf6237530e36e52669c7f0e4e8dea9bb3966f`. GitHub now includes the working static site, build script, editable content, drawing tools and all deployed assets under `site/`. The original survey PDFs and private source links remain in the Sites source repository.

## Copy, navigation and leasing flow

- Replaced “Reimagined Executive Suites” with “Boutique executive suites in the heart of Henderson.” The hero gives the 350–2,000 square foot range and immediate occupancy. Removed the renovation and floor-count tile section.
- Rewrote building details around the 2026 renovation, finishes, two shared kitchens and break rooms, shared conference room, residential proximity, dedicated internet, common-area Wi-Fi, daily janitorial and management. Added the established Anthem Village office park and second-floor Las Vegas Strip views.
- Set the navigation to right-aligned, evenly spaced links with visible hover and focus. Availability is the label in both header states. The compact header uses the animated mark alone. “Schedule a tour” remains the primary action, with the copper hover treatment throughout.
- Simplified the tour form to required name and email, plus optional company, phone, message and updates opt-in. Removed move-in timing, suite choice, team size, redundant directions and the landlord’s brokerage label. The selected suite can still travel in the tour URL.

- Updated the disclosures to explain Modified Gross and Full Service Gross expenses, estimated interior dimensions, plan-derived exposures and the contents of the leasing brochure. Clarified which fields each local test receipt stores.

## Getting here and photography

- Enlarged the responsive destination map to fill its frame and align with the adjacent column. Fixed the Distance heading and added ten destination markers and a regional Henderson inset. Desktop rollover and keyboard focus emphasize the matching label and marker. Added Green Valley Ranch and St. Rose Dominican Hospital, Siena Campus. Simplified destination names, removed the GIS and drive-time captions, and removed the pizza and grocery references.
- Expanded the property gallery to nine archival photos. The final design uses an inline horizontal gallery with native touch scrolling, keyboard and button controls, image motion and copper-accented captions. Earlier standalone gallery links resolve to the homepage gallery. The collection includes the kitchen, lobby, suite corridor, grounds and entrances.
- Added restrained parallax, staggered text entrances and reduced-motion support. The single-tile logo animation also runs in the footer.

## Floor plans, suite details and brochures

- Floor selection and full-floor overview now precede individual suites. Both full-floor maps use a letterbox frame, separate shading for shared spaces, gradual suite highlights, keyboard access and an upper-right compass. The availability table omits its redundant floor column, uses “Estimated square feet,” and lists a single rounded monthly rent and Available status.
- From either a map or a table row, suite details slide in from the right. Closing restores the floor, selection and focus. Back and Forward work, and standalone suite links remain available. The drawer includes the suite drawing, estimated square feet, rent, lease structure, exposure, team size, highlighted floor location, tour action and PDF.
- Enlarged and straightened survey-derived wall lines, checked door swings and placed 38 estimated interior dimensions directly on the drawings in smaller type. Removed in-plan suite numbers, redundant descriptions, overall spans, usable area, the room-size dropdown, estimated outlook and shared-space measurements. The field-verification disclosure remains.
- All 11 branded US-letter brochures fit on one page. The measured suite plan is largest, followed by the highlighted full-floor locator and Henderson map. Each has one upper-right compass, leasing contacts, and square-footage, availability and change disclosures. Removed the visible survey vendor caption. Both current and legacy PDF filenames serve the updated sheets.

## Monthly asking rents

| Suite | Monthly rent | Lease structure |
|---|---:|---|
| 140 | $2,655 | Modified Gross |
| 220 | $4,272 | Modified Gross |
| 230 | $4,571 | Modified Gross |
| 240 | $4,873 | Modified Gross |
| 250 | $1,771 | Full Service Gross |
| 255 | $1,495 | Full Service Gross |
| 260 | $1,845 | Full Service Gross |
| 265 | $1,862 | Full Service Gross |
| 270 | $1,246 | Full Service Gross |
| 275 | $990 | Full Service Gross |
| 280 | $3,150 | Full Service Gross |

The four Modified Gross monthly figures match page 6 of the brokerage flyer. Suite 140 is absent from the live broker list and Suite 240’s live entry labels its rate as annual. The flyer confirms their monthly totals. The other seven use the December 3 reductions, signed December 4, which agree with the updated online listing when rounded to the nearest dollar. The August flyer still gives the old amounts for those seven. [Broker listings](https://www.cevegas.com/our-properties/#/property/5c6f118636245f00013587c0) · [Broker flyer](https://img-resized-cache.catylist.com/o/OG/media/user_uploads/6a7bea172062687457f76d8e_2560_anthem_village_marketing_pkg.pdf#page=6)

## Approved footer

A muted sage elevation traced from the actual front-entry photograph shows the arched entrance, stone piers and roofline. Its edges fade into charcoal. The single-line “Schedule a tour” link has a copper underline that extends on hover or keyboard focus. Building resources, leasing and Regent Partners have more room. The bottom row retains the address, legal link and © 2027 Anthem Properties LLC. Tenant services remains in the footer.

## Verification and next session

The preview is publicly accessible to anyone with the link and carries noindex instructions. The legal copy still refers to private sign-in. Align that description with the hosting setting before launch.

The review covered desktop, phone and iPad footer layouts, gallery navigation, map and table entry to the suite drawer, focus restoration, tour routing and the single-line tour heading. The published set contains 16 HTML documents plus 11 distinct one-page brochures served under 22 PDF filenames. Pricing was checked across availability, suite details and downloads.

1. Replace the archival imagery and interim hero film with the January property and drone shoot. Check desktop and phone crops, alt text and actual suite sightlines.
2. Recheck live availability and broker rates before launch. Preserve a single numeric monthly asking rent per suite and regenerate the PDFs after changes.
3. For WordPress, connect leasing inquiries to the restricted Google Sheet and broker notifications, opted-in marketing to Flodesk, and maintenance to the verified property-management destination. Test routing and update privacy and preview-access language against the actual configuration. Current forms generate test receipts only.
