# Agent instructions

## Starting work

- Before starting a task, discard local changes, fetch `origin`, and reset the local `master` branch to `origin/master`. Create the task branch from that clean, up-to-date `master`; do not carry changes between tasks.

## Repository changes

- Finish repository changes with validation and a reviewable pull request. Push the task branch and open a PR; do not leave completed changes only in the local workspace.

## Home Assistant dashboards

- Dashboard layouts and Lovelace cards are UI-managed in the live Home Assistant instance; they are not stored in this repository. Start at **Settings → Dashboards**, select the dashboard, and inspect its views before editing. Do not assume `packages/dashboard.yaml` contains dashboard cards; it only defines shared template sensors.
- Read [the dashboard map](docs/dashboards.md) for known dashboard names, URLs, and their repository-backed entities.
- The kitchen weather screensaver includes custom JavaScript inside a `custom:mod-card`. Keep the visible chips, tap behavior, and popup filters consistent when changing parcel or post-office behavior.
- Keep entity logic and automations in YAML packages. The screensaver's visual card configuration remains in the Home Assistant dashboard editor.

## Beelink

- Connect to the Beelink with the SSH alias `beelink` (`ssh beelink`). The alias and key are configured in `~/.ssh/config`; do not copy or expose private key material.
- Jellyfin and the media stack run on the Beelink. The active Compose file is `/opt/stacks/media/compose.yaml`.
- Its tracked config is `/opt/stacks/docker-config/beelink/media/docker-compose.yaml` in the `codex/shared-container-configs` branch. Keep the active and tracked copies in sync when changing the stack.
- WUD mounts the active media directory at `/compose/media` inside `admin-wud`; its Compose trigger reads `/compose/media/compose.yaml`.
- For services whose WUD Compose-trigger image pulls repeatedly fail with registry `retry-after`, route that service to `docker.local` (`wud.trigger.include=docker.local,telegram.infra`), set `wud.trigger.dockercompose.media.enabled=false`, and `wud.rollback.enable=true`. The Beelink's opt-in Docker trigger is auto-enabled with rollback and supports registry retries; the Compose trigger does not retry these failures.
- Mutable tags such as `latest` need `wud.watch.digest=true`; update or remove the tag filter so it admits the mutable tag.
- Keep the active and tracked Compose copies aligned and recreate only the affected service so WUD sees its updated labels. Validate the Compose file and service health afterward.
- Inspect or manage the stack remotely, for example: `ssh beelink 'docker ps'` and `ssh beelink 'docker compose -f /opt/stacks/media/compose.yaml ps'`.

## Kitchen tablet dashboard verification

- Verify every visual dashboard change on the physical kitchen tablet in its normal full-screen orientation before calling the change complete. Capture a screenshot after the change and check that the intended content fills its space without clipping or leaving unintended gaps.
- The Kitchen Fire Tablet is currently reachable at `192.168.1.47`; its Kiosk Satellite Remote is `http://192.168.1.47:2324`. Use that address for live screen captures and supported kiosk controls during testing. The captured screen is read-only: clicks on the screenshot do not reach the tablet, so verify touch interactions using actual tablet input.
- If dimming hides the layout, record the current **Screensaver** checkbox state in Kiosk Satellite Remote, temporarily turn off that top checkbox, save the dashboard, reload the tablet page, and wait for the dashboard to finish loading. Use the live capture's **Refresh** and **Full size** controls to inspect and save the screenshot; the **Take snapshot** control captures the tablet's physical camera instead of its screen.
- If reload and capture do not show the dashboard, restart the kiosk app only when authorized, wait for remote control to reconnect, and retry once. A black, stale, or loading capture is not visual verification; report the limitation and leave the change unverified.
- Restore the Screensaver checkbox to its recorded state after capturing the screenshot, preserve its existing mode and dim level, and confirm the restored setting. Leave the tablet on its normal dashboard view.

## Tests to run: kitchen tablet

For every change to the kitchen tablet dashboards, screensaver, kiosk configuration, or related navigation and touch handling, all of the following checks are mandatory before calling the change complete:

- On the physical tablet, activate the weather screensaver and repeatedly tap the post-office chip. Each tap must open its hours popup and remain on weather; closing the popup must leave weather visible. Repeat the open-and-close check for the visible parcel and Clalit chips, and check that an album photo tap stays on weather.
- Tap an empty weather background on the physical tablet and confirm it opens the controls dashboard without activating a control. From controls, use the return button and confirm weather returns. Also verify the configured automatic return when changing the automation or its triggers.
- Exercise a retargeted touch in the tablet WebView: begin on each available interactive chip, deliver the release and a trailing click to its surrounding card at a nearby position, and confirm the correct popup opens and weather remains visible. Check the popup close button similarly. Test a genuine background touch separately so it still returns to controls. Synthetic events supplement physical touch checks; they do not replace them.
- When changing overlay initialization or page loading, test a weather dashboard load that takes longer than four seconds and confirm that an active screensaver displays weather after it finishes loading.
- Follow the physical capture and settings-restoration procedure above. If a chip is absent, the tablet is unavailable, or any required check cannot be performed, state exactly what remains unverified and do not report the change as fully verified.
