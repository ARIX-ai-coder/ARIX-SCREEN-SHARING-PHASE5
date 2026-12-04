# ARIX Screen Sharing — Backend Setup

This guide is based on the repository's current `Dockerfile` and `render.yaml`.

## Verified deployment configuration

- Runtime image: Python 3.12 slim
- ASGI server: Uvicorn
- Application import path: `backend.main:app`
- Backend dependency file: `backend/requirements.txt`
- Default container port: `10000`
- Render health-check path: `/api/health`
- Render service name: `arix-screen-sharing`
- Render runtime: Docker

## Run the backend locally

### Requirements

- Python 3.12
- The source archive named `ARIX_SCREEN_SHARING_REMOTE_CONTROL_SOURCE (2).zip` from this repository
- A terminal

### 1. Extract the source archive

Extract the archive. The repository Dockerfile expects the extracted project directory to be named `ARIX_SCREEN_SHARING` and to contain a `backend` folder.

Open a terminal in the extracted `ARIX_SCREEN_SHARING` directory — the same directory that contains the `backend` folder.

### 2. Install backend dependencies

```bash
python -m pip install -r backend/requirements.txt
```

### 3. Start the ASGI application

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 10000
```

The command above follows the application import path and default port declared in the repository Dockerfile. If your environment requires a different port or environment configuration, check the current backend source before changing deployment settings.

## Render deployment

The repository includes a Render Blueprint file named `render.yaml`. It configures a Docker web service with:

- Dockerfile: `./Dockerfile`
- Docker context: repository root
- Health check: `/api/health`
- Auto deploy: enabled
- Environment variable: `ARIX_STUN_URLS`

The Dockerfile installs dependencies from `/app/ARIX_SCREEN_SHARING/backend/requirements.txt` and starts Uvicorn using the platform-provided `PORT` variable, falling back to `10000`.

Live web receiver: https://arix-screen-sharing.onrender.com

## Notes

- Do not commit credentials, private keys, pairing codes or other secrets.
- Keep the Dockerfile and Render configuration in sync with backend changes.
- A successful health check confirms that the configured health endpoint responds; it does not constitute a complete security audit.
