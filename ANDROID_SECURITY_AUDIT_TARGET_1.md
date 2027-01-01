# ARIX Android Security Audit — Target 1

## Scope
This target adds repeatable static checks for the Android manifest and Accessibility Service configuration, then records the permission list from the built APK. It is an initial configuration audit, not a full source-code, dependency, network, cryptographic, or malware audit, and it cannot reproduce Google's Play Protect verdict.

## Current review points
- MediaProjection and the foreground service permissions are expected for user-started screen sharing.
- Accessibility is opt-in and requires a separate phone-side approval for each remote-control session. The configured service currently declares window-content retrieval; the implementation must be reviewed to confirm the capability is not used to harvest screen or accessibility content.
- App-wide cleartext traffic is enabled in the manifest for local-network mode. Verify the app's host validation and consider replacing this broad setting with a narrowly scoped Network Security Configuration if compatible with the LAN design.
- The current CI output is a Debug APK. Release signing and release-track review are separate follow-up work.

## CI outputs
The build workflow runs `scripts/android_security_audit.py` against the extracted source manifest and, after packaging, dumps permissions from the final APK. Both text reports are uploaded as the `ARIX-ANDROID-SECURITY-AUDIT-TARGET-1` artifact.

## Interpretation
Lines marked REVIEW are manual-review flags, not proof of a vulnerability. Do not remove a permission or disable a feature solely to make the report quiet. Every change must preserve user-visible consent, an ongoing sharing notification, and immediate stop/revoke controls.

## Not covered yet
- Full Kotlin call-path review for Accessibility and MediaProjection.
- Dependency/SBOM and vulnerability analysis.
- Runtime traffic inspection and data-retention verification.
- Release APK signing/certificate validation.
- Independent Play Protect review or Google Play policy assessment.
