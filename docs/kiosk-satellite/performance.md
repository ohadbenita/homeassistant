# Kitchen tablet dashboard loading

Updated 2026-12-06. The target is under one second for each direction between
the weather screensaver and usable controls, while keeping the current cards,
photos, and touch behavior.

## Current setup

Kiosk Satellite remains in Dim mode. The live script keeps
`/kitchen-tablet/ambient` mounted under `/kitchen-weather/ambient` in a
fullscreen iframe. A background tap hides the weather frame and lets the Dim
saver dismiss. Parcel and gallery taps remain interactive. The script also
handles a page that starts on the weather route: after the weather frame has a
Home Assistant view root and the saver state is known, it changes the parent
route to controls without reloading the WebView.

The previous “Back to screensaver” tile navigated the parent WebView to the
weather route. A physical touch trace showed the controls page then unloading,
which discarded the preloaded controls and caused later returns to load slowly.
The live tile now toggles `switch.kitchen_fire_tablet_screensaver_active`;
this switches the existing iframe back on without changing the parent route.
Home Assistant currently reads the switch as `on` after the dashboard action.

This handles the route mismatch seen after reload and keeps controls loaded
behind the weather view. Kiosk Remote's live capture remained black, so the
physical layout and top edge are not visually confirmed. The computed weather
header is `display:none`, the view container's top padding is `0px`, and its
rectangle fills the 602×963 WebView. The status and navigation bars are enabled
to hide in Kiosk Satellite. The user still sees a white strip, so its source is
outside the measured header and padding or comes from a layer the WebView probe
cannot inspect. No current physical screenshot is available.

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
| Controls → weather, after correction | 88 ms | Real tablet Web Console: switch state changed to on, then the weather iframe was painted within two animation frames. The parent stayed on `/kitchen-tablet/ambient` and its WebSocket remained ready. This excludes the physical tap and HA action transport. |
| Post-correction physical tap-to-screen timing | Not yet measured | A fresh recorder is armed. The physical tap events have not appeared in it yet; the device-side state-to-paint timings above are not a substitute. |
| White top bar | Still visible | User report. Kiosk Remote's screenshot is black and cannot identify the source; a current physical photo is pending. |

The earlier 800×1280 controls capture is saved at
`backups/kitchen-tablet-controls-2026-12-06.jpg` (`backups/` is ignored by
Git). It predates the route bootstrap update and is not visual verification of
the current weather overlay. The kiosk app was not restarted; its Dim mode,
100% ceiling, adaptive brightness, and 60-second idle timeout were left alone.

Kiosk Satellite's Pause dashboard during screensaver option is enabled, but
the selected Dim mode keeps the dashboard visible and does not apply that
pause. No kiosk setting was changed in this investigation. The under-one-second
target is not confirmed until repeated post-correction physical taps show both
views usable within that time, including HA action transport. The live capture
refreshes every five seconds and cannot measure touch latency. The physical
screen capture is currently black, so the white strip and full visual layout
remain unverified.
