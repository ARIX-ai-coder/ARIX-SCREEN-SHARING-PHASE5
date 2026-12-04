# ARIX Screen Sharing — User Guide

This guide describes the connection flow documented by the current project README.

## Before you start

- An Android device with the ARIX Screen Sharing app installed from a trusted project build.
- A computer or other supported device with a modern web browser.
- A working network connection on both devices.
- Permission to capture the Android screen when Android displays its system prompt.

The repository root currently contains source archives, not a verified public APK download. Do not install APK files from unknown sources.

## Connect an Android phone to the browser

1. On the computer, open the [ARIX web receiver](https://arix-screen-sharing.onrender.com).
2. On the Android phone, open ARIX Screen Sharing and start its sharing flow.
3. Generate a temporary pairing code in the Android app.
4. Enter that code in the browser receiver while the app's countdown indicates it is still valid.
5. Read the Android screen-capture permission prompt and approve it only if you intend to share that phone's screen.
6. Confirm that the phone screen appears in the browser.
7. When finished, end the sharing session from the app.

The exact screen labels may differ between app builds.

## Understand the two permissions

- **Pairing code:** used to associate the browser receiver with the phone's sharing session.
- **Android screen-capture approval:** a separate Android system permission that allows screen capture.

Approving Android screen capture does not, by itself, prove that pairing or session authorization is secure. The exact deployed backend should be reviewed before making security guarantees.

## Privacy checklist

- Share a pairing code only with the intended receiver.
- Do not post active pairing codes publicly.
- Remember that notifications and other private information visible on the phone may appear in the shared screen.
- Stop sharing when finished.
- Do not connect to or control another person's device without their clear permission.
- Do not assume end-to-end encryption unless it has been independently verified for the exact build.
