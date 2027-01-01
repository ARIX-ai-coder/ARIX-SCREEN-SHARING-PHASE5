# ARIX Android Security Audit — Target 2: Accessibility source review

Audit date: 2027-01-01
Repository: ARIX-ai-coder/ARIX-SCREEN-SHARING-PHASE5
Scope: extracted Android source printed by the successful GitHub Actions run #53104299222. This is a source review, not a Play Protect verdict.

## Observed implementation

1. `onAccessibilityEvent(event)` is empty. The reviewed service does not process or store accessibility event streams.
2. Gesture operations are exposed as explicit methods: tap, scroll and drag. Normalized coordinates are range-checked; drag duration is constrained to 100–1200 ms.
3. Text insertion obtains `rootInActiveWindow`, finds the currently focused input node, checks `isEditable`, and calls `ACTION_SET_TEXT`. Input is limited to 500 characters and rejects NUL.
4. Service singleton is cleared on destruction.
5. The service is declared exported but protected by `android.permission.BIND_ACCESSIBILITY_SERVICE`; this is the standard Android accessibility binding permission.
6. The XML service configuration enables `canRetrieveWindowContent` and `canPerformGestures`. Window-content retrieval appears to support the focused editable-node text insertion path. The code reviewed does not show broad traversal or event harvesting.

## Findings

### A11Y-01 — Window-content capability enabled
Severity: Medium / capability review (not a confirmed vulnerability)
Evidence: `canRetrieveWindowContent=true`; `insertText` accesses `rootInActiveWindow` and focused input node.
Rationale: This capability can expose UI content to an AccessibilityService. The current code uses it for focused editable text insertion, not continuous event collection. The app should clearly disclose that remote text insertion can act on the currently focused editable field, and only process commands during an approved remote-control session.
Action: Keep only if text insertion is an intentional feature. Otherwise remove root-window access and set the XML capability false; this would disable the current text insertion implementation. Do not silently remove it without a product decision.

### NET-01 — App-wide cleartext traffic enabled
Severity: Medium / configuration review (not a confirmed exploit)
Evidence: `android:usesCleartextTraffic="true"`.
Rationale: This permits cleartext HTTP at the app level. It may be used for LAN/local-network signalling, but it is broader than necessary if remote signalling is HTTPS/WSS.
Action: Inventory all signalling/media endpoints and local-network use before changing. Prefer HTTPS/WSS for remote traffic. A blanket false setting could break intentional LAN mode, so no manifest change is made in this target.

### APK-01 — Debug APK is not a production trust signal
Severity: Release-readiness gap
Evidence: workflow currently assembles `assembleDebug`.
Action: Create a separately signed release build after signing configuration and security review. Never commit signing keys or passwords.

## Positive observations
- No SMS, contacts, call-log, camera, microphone, overlay, package-install, or broad-storage permission appeared in the final APK permission dump.
- Screen capture consent data is passed from the Android consent result into the service; the source comment states the token is single-use and not stored.
- ScreenShareService is not exported.
- The Accessibility service is bound through Android's system permission, not a public unauthenticated service endpoint.
- `allowBackup=false`.

## Remaining verification
- Inspect the full command-dispatch call path to prove all remote input commands are rejected unless the current control session is approved and active.
- Inspect server URL parsing and transport policy, including local HTTP exceptions.
- Review every third-party dependency and runtime data flow.
- Test stop/revoke, service disconnect, projection callback and app process-death behaviour on devices.
- Obtain Play Protect/Google review feedback if the warning persists after a properly signed release and policy-compliant distribution.

## Conclusion
The reviewed Accessibility implementation does not show an event-harvesting loop. The enabled window-content capability is associated with focused-field text insertion. The broad cleartext setting remains the clearest manifest hardening candidate, but must be narrowed without breaking documented LAN functionality. Neither finding alone proves why Play Protect blocked the APK.
