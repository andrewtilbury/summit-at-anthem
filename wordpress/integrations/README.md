# Summit WordPress integrations
Staging branch based on the approved version 28. The public theme still uses browser-only demo forms. Do not collect genuine inquiries until commissioning succeeds in both languages.

## Install
Run bash install.sh from the preview WordPress root using WP Engine SSH Gateway. The script verifies each official plugin and skips packages already installed. If the upgrader reports “Could not copy file,” check installation storage and use WP Engine’s file permissions reset or ask WP Engine support to restore upgrader writes. Keep the demo theme as the rollback point.

## Forms and routing
Activate Fluent Forms and import forms.json once in Tools → Import Forms. It contains English and Spanish leasing and tenant-service forms. Set fixed leasing notifications to bobbi@cevegas.com and soozi@cevegas.com. Use a verified Regent Partners service mailbox for both maintenance forms. Use an authenticated domain sender and the submitter as Reply-To. Activate FluentSMTP and manually connect the approved sending account before testing delivery.

Render each form through its Fluent Forms shortcode in its corresponding WordPress template. Replace the demo submit handler and receipt text together. Carry the validated suite number from the drawer or URL into the hidden leasing suite field. Adjust preview-only CSP narrowly for the real form endpoints. Confirm iPad and keyboard submission and translated validation errors. Leave forms in demo mode until then.

## Sheets
Import leasing-inquiries.csv into a restricted Google Sheet with a tab named Leasing inquiries. Activate GSheetConnector for Fluent Forms, manually authorize the designated property Google account and map only the two leasing forms to that tab. Map entry ID and UTC timestamp from server submission metadata. Map the other columns by field name. Use plain text for visitor-entered values and test formula-like input as literal text. Deduplicate by entry ID. Keep maintenance and service details out of this Sheet.

## Flodesk
Install summit-flodesk.php in its own WordPress plugin directory and activate it. It remains dormant until SUMMIT_FLODESK_ENABLED is boolean true. Supply SUMMIT_FLODESK_API_KEY through private server configuration, SUMMIT_FLODESK_SEGMENT_ID for the property's leasing segment, and SUMMIT_LEASING_FORM_IDS as an array of the two integer leasing form IDs. Never commit credentials. The adapter processes only a saved leasing entry with the optional updates box checked. It requests double opt-in for a new address, adds an already active subscriber to the selected segment and skips all other existing statuses. Transient failures retry via WP-Cron. Check that WP-Cron runs.

## Cookie settings and measurement
Run npm ci and npm run build. Serve build/consent.css and build/consent.js locally on each English and Spanish page. Activate Site Kit and manually connect Search Console and GA4 for the production property. Disable Site Kit tag placement when using this consent loader so there is one tag owner. Supply the verified measurement ID in a summit-ga4 meta tag only on the production hostname. Disable GA4 enhanced measurement for automatic form interactions and downloads if they would duplicate custom measurement. Keep advertising functions off. For confirmed leasing submissions dispatch summit:leasing-confirmed with an optional three-digit suite in detail.suite. Mark generate_lead as the primary key event. The bundle records suite detail clicks, suite PDF downloads and click-to-call separately. Verify before and after consent and after withdrawal. Inspect browser storage and network traffic on both languages and with video and forms in use. Review disclosures against observed behavior.

## SEO and publication
Activate Yoast. Move static subpages into WordPress routes, preserving the approved English and Spanish copy, suite deep links and historical download paths. Use reciprocal en/es hreflang, self-canonicals, distinct page titles and descriptions and one sitemap. Preserve noindex on the WP Engine preview. Enable indexing only on the verified production hostname and submit its sitemap to Search Console. Update both privacy notices with the live providers, retention and contact routes before enabling intake. Test the full path using designated test recipients before switching on real notifications.
