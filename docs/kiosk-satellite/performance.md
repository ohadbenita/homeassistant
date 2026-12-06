# Kitchen tablet dashboard loading

Updated 2026-12-07. The target is under one second for each direction between
the weather screensaver and usable controls, while keeping the current cards,
photos, and touch behavior.

## Current setup

Kiosk Satellite remains in Dim mode. The live script keeps
`/kitchen-tablet/ambient` mounted under `/kitchen-weather/ambient` in a
fullscreen iframe. A background tap hides the weather frame and lets the Dim
saver dismiss. Parcel and gallery taps remain interactive. The script waits
for the weather iframe's Home Assistant view root before showing it. If the
parent starts on the weather route, it changes the parent route to controls
without reloading the WebView once the weather frame and saver state are ready.

The previous “Back to screensaver” tile navigated the parent WebView to the
weather route. A physical touch trace showed the controls page then unloading,
which discarded the preloaded controls and caused later returns to load slowly.
The live tile turns on `switch.kitchen_fire_tablet_screensaver_active`; this
switches the existing iframe back on without changing the parent route. When
the saver becomes active, the script also restores the iframe route to
`/kitchen-weather/ambient` if Home Assistant has changed it to controls.
An interactive photo or parcel pointer down is remembered through the
browser-synthesized click, so that click does not hide the weather iframe. A
background pointer temporarily shields the controls page; the shield is
released 700 ms after pointer up, with a 550 ms fallback if the pointer-up
event is lost when the iframe hides.

This handles the route mismatch seen after reload and keeps controls loaded
behind the weather view. The after-change, full-size Kiosk Remote capture made
while the HA dimming helper was temporarily off shows the portrait weather
screen and album dates with no visible header or white strip. The WebView probe
also reports the header at `display:none` and top padding at `0px`. After
restoring dimming, the live capture returned black, so the weather layout under
the restored dimming state has no final visual confirmation. Neither capture
confirms the physical touch sequence.

## Measurements on 2026-12-06

| Measurement | Result | Scope |
| --- | ---: | --- |
| Control view reloads | 2.014 s, 2.016 s, 2.124 s; mean 2.051 s | Three Home Assistant page reloads in desktop Chrome, stopping when the controls accessibility tree appeared. This is not a Fire Tablet touch measurement. |
| Earlier cold control load | About 3.4 s | One desktop Chrome observation; not an average. |
| Parent WebView navigation | DOMContentLoaded 252 ms; load 625 ms | PerformanceNavigationTiming after reload. The app then changed the route from weather to controls; this is not the SPA control view's usable time. |
| Weather iframe navigation | DOMContentLoaded 756 ms; load 2,509 ms | PerformanceNavigationTiming in the iframe. The load event includes subresources and does not identify when the weather first became usable. |
| Current WebView state | 23 control tiles; both parent and weather iframe complete and Home Assistant-connected | Remote Web Console inspection only; not physical timing or visual proof. |
| Weather → controls | 76 ms | Physical touchscreen trace before the return-button correction. At reveal, all 23 control tiles were present and Home Assistant was connected. |
| Controls → weather, before correction | 46 ms to route change; page unload followed | Physical touchscreen trace showed the old button changing the parent route to `/kitchen-weather/ambient`; `beforeunload` and `pagehide` followed. This explains why later controls returns were slower. |
| Weather → controls, after correction | 21 ms | Real tablet Web Console: Home Assistant switch state changed to off, then the controls frame was painted within two animation frames. The 23 tiles and WebSocket stayed ready. This excludes the physical tap and HA action transport. |
| Controls → weather, after correction | 162 ms | Real tablet Web Console after the dashboard return action, with a stale iframe route corrected to weather. The parent stayed on `/kitchen-tablet/ambient`; the measurement starts after the switch event and excludes the physical touch. |
| Header route-change recovery | Passed | After page reload, the live Web Console found the header hidden. Removing its style and dispatching `location-changed` re-added the style and kept the header at `display:none`. |
| Photo and overlay interactions | Passed synthetically before the latest guard | Web Console pointer events opened fullscreen, showed the photo date, moved Next and Previous, and closed to weather. Single tap advanced and double tap moved to the previous photo. The added synthesized-click guard still needs a physical check. |
| Controls tap shield release | Partially checked | Web Console pointer events engaged the shield; the latest probe still saw it engaged at 200 ms. The implementation releases it 700 ms after pointer up, so that timer and the physical tap-through behavior still need confirmation. |
| Post-correction physical tap-to-screen timing | Not yet measured | A fresh recorder is armed. The physical tap events have not appeared in it yet; the device-side state-to-paint timings above are not a substitute. |
| Weather screenshot after latest reload | Visually checked with helper temporarily off | Full-size device capture is saved at `backups/kitchen-tablet-weather-after-touch-guard-2026-12-07.jpg` (`backups/` is ignored by Git); the weather layout fills portrait, album photos and dates are visible, and no white strip appears. |
| Capture after restoring dimming | Black | A fresh Kiosk Remote capture after the HA dimming helper returned to on showed a black screen; do not treat this as visual verification. |

The earlier 800×1280 controls capture is saved at
`backups/kitchen-tablet-controls-2026-12-06.jpg` (`backups/` is ignored by
Git). It predates the route bootstrap update and is not visual verification of
the current weather overlay. The kiosk app was not restarted. The Kiosk
Screensaver checkbox was temporarily disabled to inspect the dashboard and
then restored to enabled. Dim mode, 100% dim level, adaptive brightness, and
the 60-second idle timeout were preserved. The HA dimming helper is back on;
no Kiosk setting change was left in place. The restored-dimming capture is
black, and physical touch behavior remains unverified.

Kiosk Satellite's Pause dashboard during screensaver option is enabled, but
the selected Dim mode keeps the dashboard visible and does not apply that
pause. The under-one-second target is not confirmed until repeated
post-correction physical taps show both views usable within that time,
including HA action transport. The live capture refreshes every five seconds
and cannot measure touch latency. The album gestures and background-tap
containment also need the physical touchscreen check before this is complete.
