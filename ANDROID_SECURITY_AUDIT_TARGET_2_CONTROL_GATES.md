# ARIX Android Security Audit — Target 2: Accessibility and control-gate review

Audit date: 2027-01-01
Source: Android source export from successful GitHub Actions run #53104299222.

## Accessibility service review

- `onAccessibilityEvent` is empty; no accessibility event stream is consumed in the reviewed implementation.
- Tap, scroll and drag are explicit methods with normalized-coordinate bounds checks; drag duration is limited to 100–1200 ms.
- Text insertion uses only the currently focused input node, verifies `isEditable`, rejects NUL and limits input to 500 characters.
- `rootInActiveWindow` is used for this explicit text-insertion operation. This is why the Accessibility XML currently enables window-content retrieval.
- The service instance is cleared on destruction.

## Remote-control authorization review

The inspected ScreenShareService source contains a pending-request state and an approval state:
- Control request is only queued when not stopping, not already approved, not already pending, and the active DataChannel matches the control channel.
- Tap, scroll, drag and text command handlers check `controlApproved` before invoking the Accessibility service.
- Approval checks a pending request; denial, timeout and reset paths clear pending/approved state.
- The UI's browser-side controls are gated on `controlGranted`.

This is a positive static-code indication, not a substitute for runtime testing of race conditions, disconnects, stale channels, or service lifecycle.

## Findings carried forward

### A11Y-01 — Window-content retrieval enabled
Severity: Medium / capability review.
Reason: needed by current focused-field text insertion. No event harvesting observed.
Recommendation: retain only if remote text insertion is an advertised feature and clearly disclose that it operates on the currently focused editable field during an approved session. If text insertion is removed, remove root-window access and disable this capability.

### NET-01 — App-wide cleartext enabled
Severity: Medium / configuration review.
Reason: broad cleartext setting may be needed by LAN HTTP mode, but should not apply unnecessarily to remote traffic.
Recommendation: map all endpoint schemes and host validation before changing it. Prefer TLS for remote signalling. Do not blanket-disable cleartext until LAN mode has a tested alternative.

### APK-01 — Debug build
Severity: Release-readiness gap.
Recommendation: create a separately signed Release build after audit and signing setup.

## Next required technical work
1. Audit URL parsing, signalling endpoints and cleartext/LAN host validation.
2. Add tests that prove unapproved, expired and revoked control requests cannot execute commands.
3. Run device tests for approval, denial, timeout, disconnect and stop-sharing.
4. Audit dependencies and sensitive data flows.
5. Obtain an official Play Protect review if warning persists.

## Conclusion
Static review did not find continuous Accessibility event collection in the inspected service. Remote input command handlers are gated by the approval state in the inspected code. The app-wide cleartext setting remains a hardening review item. None of these observations establishes the specific reason for Google's Play Protect block.
