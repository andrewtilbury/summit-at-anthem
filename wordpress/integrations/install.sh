#!/usr/bin/env bash
set -euo pipefail
# Run from the Summit WordPress root after the WP Engine upgrader can write.
site="$(wp option get home)"
case "$site" in
  https://summitatanthem.wpenginepowered.com|https://summitatanthem.wpenginepowered.com/) ;;
  *) echo 'Expected the Summit WP Engine preview.' >&2; exit 1 ;;
esac
for slug in wordpress-seo google-site-kit fluentform fluent-smtp gsheetconnector-for-fluentform; do
  wp plugin is-installed "$slug" || wp plugin install "$slug"
  wp plugin verify-checksums "$slug"
done
# Leave provider setup, production indexing and outgoing traffic for commissioning.
wp plugin list --fields=name,status,version
