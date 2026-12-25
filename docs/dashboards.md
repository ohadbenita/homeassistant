# Home Assistant dashboard map

Home Assistant stores these dashboards as UI-managed configuration. Their card YAML is not present in this repository, so make visual changes through **Settings → Dashboards** in the live instance. Use the dashboard list and each view's URL to confirm the target before editing.

## Kitchen tablet

| Dashboard / view | URL | What it contains | Where to change it |
| --- | --- | --- | --- |
| Kitchen Tablet / Controls | `/kitchen-tablet/ambient` | Kitchen tablet controls, dimming, a screensaver return button, and room/device sections | Edit the **Kitchen Tablet** dashboard in Home Assistant. |
| מזג האוויר / Ambient | `/kitchen-weather/ambient` | Kitchen screensaver weather with current feels-like temperature, active family calendar reminders, and post-office, parcel, and כללית להבים chips with detail popups | Edit the **מזג האוויר** dashboard's `ambient` view. Its main card is a `custom:mod-card` containing `custom:button-card` JavaScript and styles. |

The screensaver's chip counts, popup matching, and parcel details live together in that custom card. Keep the in-transit list/count excluding packages classified as pickup ready (`נשלח מסרון הגעה ליחידה`), and keep pickup-ready packages in the pickup popup with their tracking number, pickup code, status, update text, and date. Match pickup codes from `input_text.kitchen_tablet_pickup_codes` by tracking number; do not hardcode codes in the dashboard.

Show parcel chips only when there is at least one parcel to pick up or in transit. Keep the post-office opens/closes chip visible even when there are no parcels. The כללית להבים area has extra room for easier tapping; its branch and pharmacy details and next-opening information come from existing Home Assistant entities.

The weather card reads the active event from the existing `calendar.family` entity. It shows event details only while the event is active and its description includes `#kitchenreminders`.

Keep the clinic display label as **כללית להבים**; do not hardcode its branch or pharmacy hours into the dashboard.

The [Kiosk Satellite setup](kiosk-satellite/README.md#weather-screensaver-and-parcel-tables) owns the idle view and background tap. Keep the card's `data-kitchen-parcel-open`, `data-kitchen-post-office-open`, `data-kitchen-clalit-open`, and `.parcel-popup-content` selectors in sync with the kiosk script so that chips and table controls receive taps. The popup's **סגירה** button only hides the popup; the weather card must not have a card-wide `tap_action` that navigates to controls, because that action also fires for taps on child controls. Background navigation belongs to the card's dedicated listener, which must return when the event path is inside the open popup.

On 2026-11-28, a card-wide `tap_action: navigate` was found to be the cause of the close-button regression. The close button's event handler could not cancel the independent card navigation. Removing that card action and routing background taps through the dedicated listener fixed the issue. The listener postpones the native screensaver before navigating when it is active; with the screensaver inactive, it navigates directly to Kitchen Tablet controls.

On 2026-12-11, physical Fire tablet taps on the chips produced trusted primary `pointerdown`/`pointerup` and `touchstart`/`touchend` events, but no `click`. The tablet handler now opens a chip popup on primary-touch `pointerup`, passing the chip to the existing popup renderer, and stops the trailing `touchend` from reaching other tap handlers. The popup close button also closes on touch release. Keep the desktop `click` path. Avoid opening or closing on `pointerdown`: the touch is still in progress and can fall through to background navigation. Synthetic tablet-WebView checks covered the parcel, post-office, clinic, and close actions; a physical tablet retest confirmed the parcel popup. Remote screenshots are read-only, so verify touch behavior on the tablet itself.

On 2026-12-12, the kiosk overlay was updated to hide on a noninteractive background `pointerup` as well as `click`, so a touch-only tablet returns to the mounted controls view without relying on a synthesized click. Keep the iframe visible until the click is handled or the 200 ms touch-only fallback expires, and keep the 700 ms controls-page shield active so the dismissing press cannot activate an underlying control. The album tap guard recognizes both `album-slideshow-card` and its rendered `hui-card` wrapper by config type. A live DOM inspection found the clinic chip uses `data-kitchen-clalit-open`; the overlay selector had omitted it, so a clinic tap was treated as a background tap. The selector now includes it. The user reported that the tablet behaved normally; the saved matcher was then synced and the dashboard script reloaded. A later physical tablet check confirmed the album tap guard.

The iOS Messages automation should POST its SMS text as JSON `{ "message": "..." }` to the Home Assistant webhook configured by `kitchen_tablet_receive_israel_post_pickup_sms` in the kitchen tablet package. Home Assistant extracts the tracking number and the Hebrew pickup letter plus four-digit code, and stores only those parsed values for the dashboard. The iPhone Shortcut configuration is device-local and is not in this repository.

## YAML-backed entities

Dashboard cards are UI-managed, but their data sources belong in packages:

- [Kitchen tablet package](../packages/kitchen_tablet/kitchen_tablet.yaml): tablet automations and template sensors, including active parcel details and pickup/transit counts.
- [Post office package](../packages/post_office.yaml): post-office opening state and next opening/closing sensors used by the screensaver chip and schedule popup.
- [Dashboard package](../packages/dashboard.yaml): shared time-of-day template sensor only; it does not define dashboard layouts.

When a card references a new entity, add its template/helper to the owning YAML package and keep the live dashboard reference in sync. Check **Settings → Dashboards** for other dashboards and views; do not infer dashboard locations from package filenames.

## Study NUC and 3D printing

The Overview dashboard's [3D printing view](https://hass.benita.click/lovelace/3d-printing) shows the Study Room cameras side by side on desktop and stacked on narrow screens. Job details, print review and temperatures appear below the feeds. Both use TCP transport through the NUC proxy, which accepts RTSP from the Home Assistant host only.

| View | Camera entity | Stream source |
| --- | --- | --- |
| Left or top, Creality Nebula | `camera.study_room_study_nuc_creality_nebula` | `rtsp://192.168.1.77:8554/nebula` |
| Right or bottom, Logitech C920 | `camera.study_room_study_nuc_logitech_c920` | `rtsp://192.168.1.77:8557/c920` |

Use the HA camera cards for authenticated playback. The OpenVINO score, timelapse and Telegram snapshots still use the Nebula. The [NUC dashboard](http://192.168.1.77:1984/print.html) and [timelapses](http://192.168.1.77:1984/clips/) open directly on the home LAN.

The [3D printing package](../packages/3d_printing.yaml) reads one observer response every ten seconds. It supplies `sensor.print_observer_last_check`, `sensor.print_failure_score`, `sensor.print_timelapse_frames` and `binary_sensor.print_review_needed`. The percentage is the model score, not a calibrated probability. A review requires three consecutive scores of at least 90%. Scores and review status are unavailable outside printing or when stale. These entities do not control the printer.

### Telegram print review

The [review automation](../packages/print_ai_telegram.yaml) sends the existing Home Assistant Notifications group a live camera link and action buttons on a new review warning. It uploads the current job's latest review MP4 separately. A failed upload does not disable controls. The NUC samples every ten seconds and keeps up to 60 frames or 6 MB for the alert.

Only the Telegram user in local secret `print_telegram_owner_id` can act, in the group configured by `telegram_homeassistant_notifications_chat_id`. Use a numeric Telegram user ID, never a display name. The first choice expires after five minutes. A separate confirmation expires after 30 seconds. Dismiss, Keep printing, stale data, changed jobs, expired buttons and automation reloads do not send printer commands.

- **Stop print** presses Moonraker's normal Cancel Print button and leaves power connected.
- **Cut power** turns off only `switch.weto_03`. This interrupts cooling and should be reserved for when cutting power is necessary.
- A warning alone never changes printer state. The follow-up reports whether the requested state was observed.
