# Strelitzia + Shark-en design

## Intent and approved scope
Fork SukiSU-Nova and Shark-en under Anemonastrum. Produce a custom-signed root manager named `Strelitzia`, application ID `com.anemona.strelitzia`, and a Shark-en build that selects it. Build/sign only on GitHub-hosted Actions. Target ARM64 POCO F7 / Redmi onyx model `25053RT47C`, fingerprint `Redmi/onyx/onyx:17/CP2A.260605.016/OS4.0.4.0.XOLCNXM:user/release-keys`, kernel `6.6.118-android15-8-g0908354dac1b-ab16143355-4k`.

## Approaches
1. Rename and re-sign APK only: smallest diff, but kernel certificate authorization fails. Rejected.
2. Use dynamic-manager registration: current Nova UID authorization does not consult its certificate-verification state; not suitable for this trust boundary. Rejected for this delivery.
3. Compile a matched `android15-6.6` ARM64 LKM with Strelitzia package and signer DER length/SHA-256, embed in matched ksud, then package manager. Recommended refinement of approved certificate-preserving compatibility scope. No authentication bypass.

## Design
- Keep Kotlin namespace/JNI classes `com.sukisu.nova`; change install identity and label using upstream configuration points. Stable class names preserve late-load launcher reference.
- Create one persistent unique manager key outside source control; store encrypted keystore/passwords as Actions secrets. Use APK v2 signing; disable v3/v3.1 because upstream kernel parser rejects those blocks. Export public DER metadata for compile-time binding and verification.
- GitHub workflow builds only ARM64 `android15-6.6` LKM, then AArch64 ksud with that LKM, then release APK. Preserve release R8/resource shrinking and Rust/native dead-code elimination. Do not remove functional features or license/runtime metadata.
- Shark-en adds Strelitzia selection in Kotlin, package visibility and native runner mapping. Rebuild ARM64 k66118 runner from source on Actions before release APK assembly. Do not change device offsets, exploit primitives, SELinux handling or existing device profiles. Custom-manager daemon discovery must not fall back to another manager's installed daemon.
- Sign Shark-en with its own persistent key. Existing upstream installations cannot be updated with a different signer; custom Shark-en install identity may be used to avoid that collision.
- Workflow tokens have read-only repository permissions unless a specific publishing operation needs more. Never place user PAT in workflows, Actions secrets, binaries, artifacts or committed files.

## Verification and limits
Static checks cover identity, architecture, trust inputs, native selector mapping and selected-daemon failure behavior. Actions must run manager unit tests/lint, compile native payloads and APKs, independently verify APK signing/alignment, certificate binding, embedded LKM and ARM64-only contents. Report exact commit/run/artifact URLs.
No local compilation, automatic device installation/flashing, root exploit execution or DuckDetector-pass claim. Exact kernel matches upstream profile; supplied CN firmware has not been physically tested. Existing loaded drivers are not replaced automatically; device verification requires a clean boot and controlled manual test. Custom key addresses known upstream-certificate identification, not arbitrary root detection.
