# ARIX Screen Sharing — Remote Control & ARIX Fluid

## Implemented in the current Android/browser build
- Screen owner must start screen sharing through Android's system MediaProjection consent.
- The paired browser can send a remote-control request over the WebRTC data channel.
- The phone owner must open the request notification and explicitly choose **Review & allow**. Denial is also available.
- Android Accessibility is opt-in in system Settings. Remote tap, scroll, drag and focused-field text insertion are gated by the phone-side approval flag.
- The browser shows a visible ARIX Fluid pointer indicator. Tap, drag and scroll coordinates are mapped against the displayed video while ignoring letterbox margins.
- Repeated pending requests are suppressed; the browser request expires locally after 30 seconds.
- The phone's persistent screen-sharing notification includes **Revoke control** and **Stop sharing** actions.
- Connection interruption, data-channel closure, renegotiation, or stopping screen sharing clears the phone-side grant. A new connection requires fresh approval.

## Security and platform boundaries
- No hidden screen overlay or silent approval is used. ARIX Fluid is visible feedback in the controller UI.
- Android may block Accessibility actions in protected system UI, secure surfaces, or apps that disallow them.
- Text insertion only targets a currently focused editable accessibility node.
- Accessibility service must be enabled by the phone owner. Screen capture and sharing also require Android's visible system permission and ongoing notification.
- Remote control is intended only for devices and people who explicitly consent.

## Automated validation
- Browser JavaScript syntax is checked with node --check.
- Workflow checks for the drag event and Android drag implementation.
- Android unit tests and debug APK compilation run in GitHub Actions.

## Still requires physical-device testing
- Two Android devices, one as screen owner and one as controller (the current receiver web UI can be opened in Chrome on the second device).
- Permission prompt, notification actions, request/deny/approve/revoke.
- Tap, scroll, drag and text insertion across portrait/landscape and different screen sizes.
- Reconnect and revoke behaviour under Wi-Fi/mobile-network changes.
- Protected screens and unsupported apps must remain inaccessible to remote input.

A successful APK build proves compilation and automated checks only. It does not prove real-device remote control, every device's coordinate accuracy, or reliable connectivity.