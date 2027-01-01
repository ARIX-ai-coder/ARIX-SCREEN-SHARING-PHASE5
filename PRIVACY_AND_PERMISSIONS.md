# ARIX Screen Sharing — Privacy and permissions

## Screen capture
Android displays its own MediaProjection consent prompt for each sharing session. While a session is active, the screen video is sent to the paired browser peer using WebRTC. ARIX does not save a recording in the app. The paired computer can see the content that Android allows the app to capture, so only pair with a device you trust.

## Optional remote control
Remote control is optional. The user must enable the ARIX Accessibility service in Android Settings and separately approve each incoming control request on the phone. The service accepts tap, scroll, and text-insertion commands only while that phone-side approval is active and the peer connection is live. Text insertion is limited to the currently focused editable field. The service does not process or store accessibility event history; its accessibility-event callback is empty. Some protected screens and apps may block capture or interaction.

## Stop and revoke
The Android foreground notification remains visible during sharing and includes **Stop sharing** and **Revoke control** actions. Stop sharing immediately releases MediaProjection, revokes remote control, closes the session, and removes the ongoing notification. The app screen also provides a movable **Stop Streaming** control while the app is open.

## Network and security
The signaling service relays pairing and WebRTC negotiation messages. Screen media normally travels peer-to-peer, or through a configured TURN relay when needed. WebRTC media and data channels are encrypted in transit, but this project has not undergone an independent security audit and must not be described as certified end-to-end encrypted.

## Android warnings
Android may show prominent warnings for MediaProjection and Accessibility because these capabilities can expose screen content or interact with other apps. Clear disclosure does not suppress those system warnings. Do not disable Play Protect or ignore an Android warning. If Play Protect blocks an install, inspect the exact warning and submit the app for review through Google's official process.
