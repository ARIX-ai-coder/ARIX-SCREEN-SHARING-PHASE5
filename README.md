# ARIX Screen Sharing

<p align="center">
  <strong>Your Screen. Your Control.</strong><br>
  Share an Android phone screen with a computer through a browser-based receiver.
</p>

<p align="center">
  <a href="https://arix-screen-sharing.onrender.com">Live Web App</a> ·
  <a href="https://github.com/ARIX-ai-coder/ARIX-SCREEN-SHARING-PHASE5">GitHub Repository</a>
</p>

---

## Download Android APK

**Latest debug build:** [Download from GitHub Actions](https://github.com/ARIX-ai-coder/ARIX-SCREEN-SHARING-PHASE5/actions/runs/47482258696)

1. Open the GitHub Actions run linked above.
2. Scroll to the **Artifacts** section at the bottom.
3. Download **ARIX-SCREEN-SHARING-REMOTE-CONTROL-debug-apk**.
4. Extract the downloaded ZIP file to get `app-debug.apk`.

> The APK is currently published as a GitHub Actions artifact (about 26.6 MB), not committed as a binary in the source tree. GitHub Actions artifacts expire after the retention period shown by GitHub. This is a development/debug build, not a production release.

## Overview

**ARIX Screen Sharing** is an experimental screen-sharing project by **ARIX AI CODER**. It is designed to let a user share an Android device's screen with a laptop or desktop browser using a temporary pairing code.

The project is being developed with a focus on a straightforward connection flow, a clean black-and-gold interface, and useful controls for viewing a phone screen on a larger display.

> **Project status:** Active development. Features, performance, compatibility and security are still being improved. This repository should not be treated as a production-ready remote-access product.

## App screenshots

### ARIX Android app — Home screen

![ARIX Screen Sharing Android home screen](Screenshot_20261204_145733_com.arix.screenshare.jpg)

### ARIX Android app — Previous connection screen

![ARIX Screen Sharing previous connection screen](Screenshot_20261204_145741_com.arix.screenshare.jpg)

### ARIX Android app — Pairing code generated

![ARIX Screen Sharing generated pairing code screen](ARIX_pairing_code_redacted.jpg)

The earlier screenshots are retained to show the project's interface history. The latest screenshot demonstrates the pairing-code generation state. The code has been obscured for public sharing.

## Documentation

| Guide | What it covers |
| --- | --- |
| [User Guide](docs/USER_GUIDE.md) | Phone-to-browser pairing flow, Android capture permission and privacy checklist |
| [Backend Setup](docs/BACKEND_SETUP.md) | Local backend startup and the verified Docker/Render configuration |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Pairing, screen viewing, connection and deployment checks |

## Project links

| Resource | Link |
| --- | --- |
| Live web app | https://arix-screen-sharing.onrender.com |
| Source repository | https://github.com/ARIX-ai-coder/ARIX-SCREEN-SHARING-PHASE5 |

## Current capabilities

- Android-to-browser screen-sharing workflow.
- Pairing flow using a temporary connection code.
- The app displays a countdown for the pairing code.
- Android screen-capture permission must be approved by the device user before screen sharing can begin.
- Browser-based receiver for viewing the shared phone screen.
- FastAPI backend served with Uvicorn.
- Docker-based deployment configuration for Render.
- Black-and-gold ARIX visual identity.
- Remote-control interface work is experimental and may vary by device/build.

Availability and behavior can differ by Android version, browser, network conditions and the build being tested. Code expiry and session authorization should be verified against the exact deployed backend version.

## Technology

The currently visible deployment configuration includes:

- **Python 3.12**
- **FastAPI** application backend
- **Uvicorn** ASGI server
- **Docker** containerization
- **Render** deployment
- **Android client** and **browser-based web receiver**

The Android client implementation and its dependencies are included in the source archive in this repository. Refer to that source before assuming a particular Android language, framework or SDK version.

## How it works

1. Open the ARIX Screen Sharing web receiver on a computer.
2. Start the sharing flow in the Android app.
3. Generate a temporary pairing code in the app.
4. Enter the code in the receiver while it is still valid.
5. Approve Android's screen-capture permission prompt on the phone.
6. View the shared screen in the browser.
7. End the session from the app when screen sharing is no longer needed.

The pairing code and Android's screen-capture approval serve different purposes: the code is used for pairing, while Android permission controls whether the app can capture the phone screen. The exact screens and labels may change between development builds.

## Run the backend

The repository's deployment setup uses Docker and installs the backend dependencies from the Android/web source archive.

To run the backend locally, first extract the source archive and inspect its backend requirements and configuration. A typical launch command for the backend package is:

```bash
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 10000
```

Run the command from the directory that contains the `backend` package. Depending on your environment, you may need to configure the port and any required environment variables.

## Deployment

A Render deployment configuration and Dockerfile are included in the repository. The current configuration uses:

- Docker runtime
- Render web service
- Health-check path: `/api/health`
- Configurable service port through the `PORT` environment variable

Deployment behavior may change as the project evolves.

## Safety and privacy

Screen sharing can expose notifications, messages, files and other private information visible on your phone.

- Start a session only when you intend to share your screen.
- Share the pairing code only with the person or computer you trust.
- Keep pairing codes private while they are active; public screenshots should not reveal a usable code.
- Review Android's screen-capture permission prompt before approving.
- Stop sharing when you finish.
- Do not use this development build to access another person's device or information without their clear permission.
- Do not assume that a connection is end-to-end encrypted unless that has been independently verified for the exact build you use.

## Roadmap

Planned areas of improvement include:

- Better connection stability and reduced viewing latency.
- More reliable session handling across devices and networks.
- Clearer connection and permission states.
- Security review and stronger protection for sharing sessions.
- Further testing and refinement of remote-control functionality.

Roadmap items are goals, not guarantees that a feature is already available.

## Contributing and feedback

This is an evolving independent project. Suggestions, reproducible bug reports and constructive feedback are welcome through the repository's GitHub Issues.

When reporting a problem, include the Android version, browser, device model, network type and the steps needed to reproduce it. Never include passwords, pairing codes or private screen recordings in a public issue.

## Project

**ARIX Screen Sharing**  
Created under **ARIX AI CODER**  
Tagline: *Your Screen. Your Control.*

---

*This project is provided for development and educational use. Test carefully before relying on it.*
