# Known limitations (honest list)

**Verification gaps**
- The Android app has never been built by Gradle, installed, or run. Only a Kotlin compile against hand-written API stubs was done (language-level; it cannot prove the stubs match the real Android/WebRTC/OkHttp signatures).
- Real phone → browser streaming, Android 8–15 behaviour, MediaProjection/foreground-service behaviour, hotspot modes, TURN and cross-network use are all **untested**.
- The e2e test uses a *simulated* sender in Chromium on loopback/host candidates, not the Android WebRTC stack.

**Functional**
- Android 14+: after rotating the phone the picture is letter-boxed instead of resized (this WebRTC version's `changeCaptureFormat` would create a second VirtualDisplay, which Android 14 forbids). Fix = custom capturer using `VirtualDisplay.resize()`.
- No audio. Android 15 lets the user share a single app instead of the whole screen; the app does not prevent that choice. A backend consent-gated remote-control signaling foundation has been added, but Android sender UI, controller input integration, local grant enforcement, and physical-device touch testing remain pending.
- Video only; capture profiles include Low/Balanced/High and an Ultra profile requesting up to 100 FPS. Actual FPS is device/receiver/network limited; the Ultra profile is not a 100 FPS guarantee. Bitrate adaptation is receiver-feedback based, but capture resolution/profile does not automatically change during a session.
- Cross-network signaling/ICE configuration supports STUN and time-limited TURN credentials, but global connectivity is not verified until a public TURN relay is provisioned and tested across restrictive networks.
- One viewer per session. Stopping always ends the session (new code needed). If the phone is offline when Stop is pressed, the server session lingers ≤ 2 minutes.
- Refreshing the browser keeps the session only in the same tab (token in `sessionStorage`); a new tab/browser needs a new code.
- Debug build only: release signing, R8/ProGuard keep rules and Play-Store packaging are not done. `google-webrtc:1.0.32006` native libraries are not 16 KB-page-aligned (matters for Play Store targeting Android 15+ and 16 KB-page devices).
- Chrome hides its LAN IP behind mDNS names; the connection is expected to work because the phone's real address is reachable (browser-initiated ICE checks), but this is untested with a real phone.
- `usesCleartextTraffic` is on (needed for LAN `http://`); the app itself refuses `http://` to non-local hosts.
- Offline LAN signaling is unencrypted on the local network; use HTTPS/WSS beyond a trusted LAN.
- Wi-Fi Direct is not implemented (future investigation).


## Android 9 native crash investigation (2026-11-22)

A user bug report from HONOR LLD-L21 / Android 9 (arm64) records repeated `SIGABRT` events in the app's
`network_thread`. The tombstone only contains `abort()` plus an unsymbolicated offset into `base.apk`; it does
not identify a specific WebRTC function. The Android dependency has therefore been moved from the legacy
`org.webrtc:google-webrtc:1.0.32006` artifact to `io.github.webrtc-sdk:android:150.7871.08`. This is a
mitigation candidate, not a verified fix. Rebuild, install, and test on the affected Android 9 device before
claiming the crash is resolved or the video stream works.

**Update 0.3.1:** the crash is reported at pairing time (PeerConnection creation), not at app start. The manifest was
missing `ACCESS_NETWORK_STATE`, which WebRTC's network monitor requires; it is added in 0.3.1 as the leading suspect.
Still unverified. If it still crashes, capture `adb logcat -b crash -d` (or an Android bug report) and the exact
`#00 pc ... base.apk!...so` lines; the `Log.i("ARIX", "WebRTC ...")` lines show the last step reached.


## ARIX Fluid remote-control status (Milestone 10)
- Backend protocol now supports sender-approved control requests, denial, input gating, sender revocation, and disconnect revocation.
- This is not yet end-to-end Android remote control. The APK client must consume these events and independently enforce consent before dispatching Accessibility actions.
- Screen analysis, live coordinate calibration, orientation remapping, controller controls, and two-Android-device validation remain pending.
