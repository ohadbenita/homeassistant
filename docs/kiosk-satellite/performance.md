# Kitchen tablet controls load target

Updated 2026-12-06. The target is an average of 1–2 seconds from a touch on the
weather screensaver to usable controls.

## Current path

The tablet uses Kiosk Satellite's Dim mode. Its injected script switches the
same Home Assistant WebView from `/kitchen-tablet/ambient` to
`/kitchen-weather/ambient` while the saver is active. A background tap calls
`stopScreensaver()` without waiting for its response, then switches the route
back to controls. The 550 ms timer is only the fallback for a saver dismissed
without a background tap.

The script previously initialized `ambient` to `false` even when loaded on the
weather route. It now initializes from the current path so a background tap is
recognized after a dashboard reload. This fixes a missed tap; it does not yet
prove a faster render.

## Measurements on 2026-12-06

| Measurement | Result | Scope |
| --- | ---: | --- |
| Control view reloads | 2.014 s, 2.016 s, 2.124 s; mean 2.051 s | Three Home Assistant page reloads in desktop Chrome, stopping when the controls accessibility tree appeared. This is not a Fire Tablet touch measurement. |
| Earlier cold control load | About 3.4 s | One desktop Chrome observation; not an average. |
| Tablet status while dashboard was open | CPU varied from 3–19%; 1.3–1.4 GB RAM free; 31 entities watched | Point-in-time Kiosk Satellite readings, not a performance trace. |

The physical 800×1280 capture after the dashboard edit showed the controls in
the tablet's normal portrait orientation, with no clipped controls or missing
entity card. The screenshot is saved locally at
`backups/kitchen-tablet-controls-2026-12-06.jpg` (the `backups/` directory is
ignored by Git). Kiosk's Screensaver checkbox was left off, mode remained Dim,
dim level remained 100%, and idle timeout remained 60 seconds. The kiosk app
was not restarted.

## Preloading candidate

Kiosk Satellite's built-in **Home Assistant Dashboard** screensaver is the
closest supported option to keeping controls ready behind the weather view. It
shows a selected dashboard view using in-page navigation and returns to the
view that was open before the saver, without reloading the Home Assistant page.
With **Double tap to dismiss** enabled, single taps still reach dashboard cards
and a double tap dismisses the saver. See the [Kiosk Satellite screensaver
documentation](https://kiosksatellite.com/docs/screensavers/#home-assistant-dashboard).

This is not a second hidden copy of the controls cards, and the return time on
this tablet has not been measured in that mode. It also changes the current
single-tap background behavior to a double tap. Keep the current Dim flow until
a physical comparison confirms both the timing and the weather-card touch
behavior.

## Next measurement

For a valid target check, record at least five physical tablet runs from initial
finger contact to the first usable controls, then calculate the mean. Compare
the existing Dim flow with the built-in Home Assistant Dashboard screensaver
only after saving the current Kiosk configuration. Keep the same weather and
controls views, and restore the original Screensaver state, mode, and dim level
after the comparison. The remote live capture is useful for checking the
rendered screen, but its five-second live refresh is too coarse to measure a
1–2 second touch response.
