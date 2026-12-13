# Kitchen tablet kiosk backup

The [settings snapshot](./kitchen-fire-tablet.settings.json) comes from the
Kitchen Fire Tablet export. It includes reverse portrait orientation, adaptive
brightness from the kitchen FP2, the one-minute idle timer, and dashboard
styling and tap feedback.

## Unattended app updates

Home Assistant automatically installs releases reported by
`update.kitchen_fire_tablet_update`. It queries the tablet before each install
to confirm that the update can run silently and reopen the kiosk. The tablet
has its own update automation and is excluded from the Telegram update menu.

The Fire tablet's [update helper][update-helper] survives app updates and stops
when the tablet reboots. If a release is waiting and the helper is unavailable,
Home Assistant leaves the release pending and posts a persistent notification.
Reconnect the tablet to the authorized Mac with a USB data cable while logged
in. Its `local.kitchen-tablet.update-helper` login agent runs the
[USB watcher](../../scripts/kitchen_tablet_update_helper.sh) for the configured
tablet serial. The tablet can return to its wall charger once **Device →
Optional update helper** shows ready. Home Assistant retries pending releases
every 15 minutes.

[update-helper]: https://kiosksatellite.com/docs/updates/#optional-update-helper

## Restore

For a full restore, use **Device → Configuration → Import configuration** in
Kiosk Satellite Remote Admin with the original export from private storage.

The JSON in this directory is a partial snapshot. It excludes credentials,
server addresses, and browser local storage. Use it as a settings reference or
send it as the body of an authenticated `PATCH /api/settings` request to Kiosk
Satellite. Supply the Home Assistant connection details separately. Use your
Home Assistant server address with the following paths.

| Setting | Value |
| --- | --- |
| Start URL | `/kitchen-tablet/ambient` |
| Idle timeout | 60 seconds |
| Screensaver mode | Dim |
| Dim level | 100% ceiling with adaptive brightness |
| Double tap to dismiss | Off in both Dashboard and Website modes |
| Scheduled screensavers | Off |

Grant the required tablet permissions and set the RTSP credentials on the
tablet. Restore the dashboard itself from a Home Assistant backup.

See the [Kiosk Satellite remote API documentation][remote-api] for details.

[remote-api]: https://kiosksatellite.com/docs/remote-api/

## Weather screensaver and parcel tables

Kiosk Satellite's Home Assistant Dashboard screensaver captures the first tap
when double-tap dismissal is off. **Dim** keeps the Home Assistant page
touchable. The live `browser.inject_js` keeps `/kitchen-tablet/ambient`
mounted and puts `/kitchen-weather/ambient` in a fullscreen iframe while the
Dim saver is active. A background tap hides the iframe and dismisses the saver;
parcel and gallery controls continue to work in the weather view. If the kiosk
starts on the weather route, the script waits for the weather frame to render,
then switches the underlying Home Assistant route to controls without a full
page reload. The script waits for the weather frame to render before showing
it. The overlay keeps checking until the weather dashboard is ready, even if
Home Assistant takes more than a few seconds to load. When the screensaver
becomes active, it restores the iframe's weather route with Home Assistant's
in-page navigation event. A background pointer shields the controls page for
700 ms so the same touch cannot activate a control after dismissing the saver.
The controls dashboard's “Back to
screensaver” tile turns on Kiosk Satellite's screensaver-active switch without
navigating away from the controls page.

The overlay also hides on a noninteractive `pointerup`, while retaining its
`click` fallback. The Fire tablet can complete a touch without synthesizing a
click. Clinic, parcel, and post-office chips, plus the album, keep the weather
frame open. The tap guard includes the clinic's `data-kitchen-clalit-open`
selector and checks the album's rendered `hui-card` config as well as the
`album-slideshow-card` element so touches delivered to its card wrapper remain
interactive. After a background touch, the iframe stays mounted until the
browser dispatches its click or a 200 ms touch-only fallback expires; this keeps
the dismissing press from activating a control beneath the overlay.

### Physical touch regression checks

After changing the weather card or `browser.inject_js`, check these paths on the
physical tablet in its normal orientation. Remote screenshots do not send
touches:

- Empty weather background returns to the controls view without activating an
  underlying control.
- Parcel, post-office, and Clalit chips open their popups and leave the weather
  view visible.
- Taps inside a popup do not navigate away; **סגירה** hides the popup and stays
  on the weather view.
- Tapping an album photo or its card wrapper stays on the weather view.

The Fire tablet may send `pointerup` and `touchend` without synthesizing a
`click`. Keep the desktop `click` path too, and do not dismiss on `pointerdown`.

The UI-managed weather card remembers a primary touch that starts on a parcel,
post-office, or clinic chip or the popup close button. If the release lands on
an ancestor within 30 CSS pixels, it still handles the original target. It also
suppresses a trailing click from that handled touch so it cannot reach the
card's background-navigation handler. A new touch clears that suppression;
ordinary background taps and desktop clicks keep their existing behavior.

The latest Web Console check found 23 control tiles and both Home Assistant
connections loaded. After reloading the kiosk page, the weather header was
hidden; removing its injected style and dispatching a route-change event
reapplied the rule. A refreshed, full-size tablet capture now shows the weather
view in portrait with album photos and date captions, and no visible Home
Assistant header or white strip. This confirms the screen after reload. A
physical tablet check has since confirmed the album tap guard. See the
[dashboard load measurements](./performance.md).

Kiosk Satellite applies adaptive brightness to the Dim level. Its separate
screensaver brightness switch does not control Dim mode.

The Home Assistant automation `Kitchen tablet - Dim weather screensaver when
kitchen is empty` toggles that separate switch according to room presence and
Away mode. It does not set the native Dim level. The weather card also hides
its contents against a black background when the room is unoccupied. The
tablet's backlight dims through Kiosk Satellite's native Dim saver after its
idle timeout, independently of the presence automation.

The snapshot is a partial restore reference; check **Web Browsing → Inject
JavaScript on the HA dashboard** after importing it. Reload the kiosk page
after changing that field. The weather view's Home Assistant card renders the
chips and tables. See the [dashboard map](../dashboards.md#kitchen-tablet).

To verify, let the tablet idle and tap each parcel chip once. Its table should
open. Tap **סגירה** to close the table and stay on the weather view. A tap on
the weather background should return to Kitchen Tablet controls.

On November 27, 2026, the physical Fire Tablet test confirmed that both parcel
chips open their tables with one tap and that **סגירה** returns to the weather
view. A separate check in the tablet WebView confirmed that a background tap
returns to Kitchen Tablet controls.

On November 28, 2026, the live settings showed the Dim saver enabled with a
60-second idle timeout, a 100% bright-room ceiling, and adaptive brightness.
The presence automation was enabled; at the time of inspection, presence was
on, Away mode was off, and the separate screensaver-brightness switch was off.
This verified the configuration and current occupied state, not the physical
backlight level after the room becomes empty.

See the [dashboard load measurements](./performance.md) for the under-one-
second target in both directions.
