# ARIX Screen Sharing — Troubleshooting

Use this checklist for common connection and viewing problems. Exact behavior can vary by Android version, browser, network and app build.

## Pairing code is not accepted

- Generate a fresh code in the Android app.
- Enter it before the app's countdown expires.
- Check that the code was typed correctly.
- If it still fails, end the attempt and start a new sharing session.
- Never post an active pairing code in a public issue or screenshot.

## Browser does not show the phone screen

- Confirm that the phone and browser are both online.
- Keep the ARIX app open while starting the connection.
- Check whether Android displayed a screen-capture permission prompt.
- Approve that prompt only when you intend to share the phone screen.
- Refresh the receiver page and retry with a newly generated code if needed.

## Screen sharing stops or freezes

- Check the network connection on both devices.
- Keep the phone awake while testing.
- Close and restart the sharing session.
- Try again with a stable network.
- Record the Android version, phone model, browser and network type when reporting a reproducible issue.

## Backend or deployment is unavailable

- Check the Render service's deployment and runtime logs.
- Confirm that the Docker build completed successfully.
- Confirm that the health-check path is still `/api/health`.
- Check that the service starts Uvicorn using the platform-provided `PORT` variable.
- Verify that the source archive still contains the backend files expected by the Dockerfile.

## Report a bug

Open an issue in the [GitHub repository](https://github.com/ARIX-ai-coder/ARIX-SCREEN-SHARING-PHASE5/issues) and include:

- Android device model and Android version
- Browser name and version
- Network type (Wi-Fi or mobile data)
- What you expected to happen
- What happened instead
- Steps to reproduce the problem

Do not include passwords, active pairing codes, private screen recordings or personal information in a public issue.
