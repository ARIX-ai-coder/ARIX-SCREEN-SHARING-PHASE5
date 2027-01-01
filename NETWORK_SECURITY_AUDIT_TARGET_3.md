# ARIX Network Security Audit — Target 3

Audit date: 2027-01-01
Scope: backend signalling implementation, browser WebSocket construction, Android endpoint validation pending source export from CI.

## Confirmed backend observations

- The signalling server relays JSON signalling messages; media is intended to flow peer-to-peer or through TURN.
- Sender sessions use a cryptographically random sender token. Receiver access is claimed once and subsequent reconnects require the receiver token.
- Tokens are compared with `hmac.compare_digest`.
- Pairing codes expire; session creation and failed joins have rate limits; message rate and message size are bounded.
- WebSocket Origin is checked against the request host or `ARIX_ALLOWED_ORIGINS`. Native clients without an Origin header are accepted by design.
- TURN credentials are generated server-side from `ARIX_TURN_SECRET`; secret values are not returned by public config/health endpoints.
- HTTP responses include `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and an HTML Content Security Policy.
- Browser WebSocket scheme follows page scheme: HTTPS uses WSS; HTTP uses WS.
- The Android manifest enables cleartext globally and documents that local HTTP is intended for LAN mode; it also says Android `ServerAddress.kt` rejects HTTP for non-local hosts. That claim must be verified against the actual helper source and tested before relying on it.

## Review findings

### NET-01 — Global Android cleartext allowance
Severity: Medium / hardening review.
Evidence: `android:usesCleartextTraffic="true"`.
Risk: If the endpoint validator has a bypass or accepts an unexpected hostname, HTTP traffic could expose pairing/session metadata on an untrusted network.
Required action: Inspect `ServerAddress.kt` and add tests for HTTPS/WSS remote hosts, HTTP/WS loopback/private-LAN hosts, and rejection of HTTP public hosts. Preserve explicit LAN mode if it is a supported feature. Do not globally disable cleartext until LAN transport is replaced or proven compatible with a scoped Network Security Configuration.

### NET-02 — Authentication tokens in WebSocket query strings
Severity: Medium / operational exposure review.
Evidence: Android and browser connect using `?token=...` query parameters; server authenticates these tokens.
Risk: URLs can be captured by verbose client/proxy/access logs or crash diagnostics. HTTPS/WSS protects transport but does not prevent endpoint logs from recording query strings.
Required action: Ensure application/proxy logs redact query strings and never log full WebSocket URLs. Review token lifetime, storage, and reconnect handling. Consider a short-lived, single-use WebSocket ticket or authenticated first-message protocol as a future protocol change; do not change wire protocol without compatibility tests.

### NET-03 — Native WebSocket clients have no Origin header
Severity: Low / expected platform behaviour, verify authentication.
Evidence: `origin_ok` accepts missing Origin headers to support native apps.
Risk: Origin is not an authentication factor for native clients. Session tokens and rate limits remain the security controls.
Required action: Keep strong token validation, expiry, rate limits and TLS for remote endpoints. Never treat Origin alone as authentication.

### NET-04 — Browser CSP permits ws: and wss:
Severity: Low / deployment review.
Evidence: `connect-src 'self' ws: wss:`.
Risk: The policy permits WebSocket connections to any ws/wss host if compromised page code initiates them.
Required action: Determine whether cross-host WebSocket connections are required. Prefer a same-origin-only policy if the app does not require external signalling endpoints.

## CI review support
The Android workflow now exports the actual `ServerAddress.kt`, `SignalingClient.kt`, backend `main.py`, browser `app.js`, and backend tests into its job log so endpoint validation and token handling can be reviewed against source rather than assumptions.

## Not yet verified
- Actual `ServerAddress.kt` parser and host allowlist behaviour.
- Android client TLS certificate/hostname validation and any custom trust manager.
- Whether reverse-proxy access logs redact query parameters.
- Runtime endpoint behaviour on public Wi-Fi and local LAN.
- Full WebRTC ICE/media encryption configuration in a live session.
- TURN transport and credential expiry under real deployment settings.

## Decision
No network permission or cleartext setting is changed in this target. First verify the endpoint validator and add focused tests. A blanket cleartext change could break supported LAN mode. This audit does not establish the cause of the Play Protect warning.
