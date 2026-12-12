# Summit preview deployment

The deploy branch targets only the theme directory of summitatanthem.wpenginepowered.com. The public site stays on its current release until the deploy job succeeds.

In WP Engine, open Sites → summitatanthem → SFTP users → Add SFTP user. Limit its path to /wp-content/themes/summit-at-anthem/. Keep the full generated username and password. Obtain the SHA256 SSH host key fingerprint for summitatanthem.sftp.wpengine.com:2222 through authenticated WP Engine support. The GitPush fingerprint belongs to a different endpoint.

In GitHub → andrewtilbury/summit-at-anthem → Settings → Secrets and variables → Actions, add SUMMIT_SFTP_USER, SUMMIT_SFTP_PASSWORD and SUMMIT_SFTP_HOST_SHA256. After configuration, push this reviewed commit to refs/heads/deploy/summit-preview. Inspect the Deploy Summit WP Engine preview run. Purge the Summit environment cache after a successful deploy. Verify the English and Spanish home and tenant form frames and cookie controls, suite selection on iPad, PDF downloads, and that production tags stay off. Keep Google, Meta, Sheets, Flodesk and email accounts disconnected until commissioning. Remove the scoped SFTP user after handoff if ongoing deployments are unnecessary.
