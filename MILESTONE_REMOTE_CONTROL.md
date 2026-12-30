# ARIX Screen Sharing — Milestone 10: ARIX Fluid consent protocol foundation

## Implemented in the backend
- Receiver can send a remote-control request to the paired screen-sharing phone.
- Server creates a one-time request ID and forwards the request to the sender.
- Only the sender role can approve or deny a matching pending request.
- Control input messages are rejected until approval is recorded.
- Only the sender role can revoke an active grant.
- A pending request or active grant is cleared when either peer disconnects.
- Repeated requests while pending or granted are rejected.
- Consent events and control messages travel over the authenticated signaling WebSocket.

## Critical integration status
This is the **backend protocol foundation only**. It does not by itself make Android touch control work. The Android sender must display a clear request UI, require the phone owner's explicit acceptance, show a persistent active-control indicator, and locally enforce the grant before invoking Android Accessibility actions. The controller client must send supported input events through this protocol. Those Android/client integrations and physical-device tests remain pending.

## Required Android-side safeguards
- User-visible accept and reject controls; no automatic approval.
- Android Accessibility Service remains opt-in through system Settings.
- Sender-side code independently checks the active grant before every interaction.
- Stop/revoke immediately disables input and clears pending requests.
- No interaction with protected system UI or apps that disallow accessibility actions.
- Keep the screen-sharing notification and a clear stop action visible.

## Next implementation stages
1. Android sender permission UI + active/revoked state handling.
2. Controller UI and typed input event transport.
3. Screen metrics/orientation reporting and coordinate calibration.
4. Physical Android-to-Android tests across display sizes and Android versions.

## Test scope
Backend unit tests verify request, approval, denial, input gating, sender-only revoke, and disconnect revocation. These tests do not verify actual Android touch dispatch or phone-to-phone behaviour.
