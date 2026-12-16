# Strelitzia Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver persistent-key signed ARM64 Strelitzia and Shark-en APKs from GitHub Actions, with a certificate-bound POCO F7 root-manager handoff.

**Architecture:** Build the `android15-6.6` ARM64 Nova module with the exact Strelitzia package and signer certificate metadata, embed that module into AArch64 ksud, then package/sign the manager. Add a device-scoped Strelitzia selection in Shark Kotlin and its k66118 native runner; rebuild that runner on Actions before APK packaging. Preserve existing signature authentication and device profiles.

**Tech Stack:** Existing Gradle/Kotlin/Android SDK 37.0/JDK 21, Rust Android target, NDK, DDK container, OpenSSL and Python stdlib verification.

**Spec:** `docs/superpowers/specs/2026-12-17-strelitzia-design.md`

## Global Constraints
- App label `Strelitzia`; install ID `com.anemona.strelitzia`; Kotlin/JNI namespace remains `com.sukisu.nova`.
- Only `arm64-v8a`, `aarch64-linux-android`, `android15-6.6` module output for this delivery.
- All compilation, APK alignment/signing and Android checks run on GitHub-hosted Actions; no local builds.
- Device `25053RT47C` / onyx, kernel `6.6.118-android15-8-g0908354dac1b-ab16143355-4k`. CN fingerprint not device-verified.
- Forks `Anemonastrum/SukiSU-Nova` and `Anemonastrum/Shark-en`; preserve GPL notices. Publish scoped changes to fork default branches only.
- Never commit private signing material or PAT; never give the user PAT to Actions. Preserve existing working features, exploit primitives/offsets and unrelated dirty files.
- Use persistent signing keys, manager APK v2-only signing, release code/resource shrinking. Disable neither certificate checks nor manager integration.

## Review Focus
- Wrong/missing signer secret: workflow must fail before delivering an APK whose module trusts another certificate.
- Missing selected APK daemon: Strelitzia path must fail rather than use another manager's /data/adb daemon.
- Unsupported device/KMI: offer Strelitzia only for matching F7 profile; no unsupported compatibility claim.
- Existing loaded driver: cold-boot requirement documented; do not claim module replacement happened.
- Fork defaults: unrelated upstream publish/external CI jobs must not receive signer secrets or run as part of custom build.

### Task 1: Matched Strelitzia manager, daemon and kernel release

**Files:**
- Modify `manager/app/build.gradle.kts`: default label/install ID, ARM64 ABI filter only.
- Modify `userspace/ksud/build.rs`: default package to custom ID (also set environment in workflow).
- Create `.github/workflows/strelitzia.yml`: dedicated manual hosted workflow for LKM, daemon, tests/lint, APK build, v2-only sign, verification and artifacts.
- Create `.github/strelitzia-signing.pem` and signer metadata file: public certificate only.
- Modify `manager/gradle/wrapper/gradle-wrapper.properties`: trusted distribution SHA-256 checksum.
- Create `scripts/check_strelitzia.py`: stdlib source/APK contract checks; retain runnable check in fork.

**Interfaces:**
- Consumes: original Nova source at `1439545f12bffe0263690ba862139b70ee5f20cf`; persistent signer secret values set through GitHub encrypted secret API.
- Produces: `Strelitzia*.apk`, public DER signer SHA-256/byte count, `android15-6.6_kernelsu.ko` embedded in `libksud.so`, exact run/commit metadata.

- [ ] Step 1: Write source checks asserting `com.anemona.strelitzia`, `Strelitzia`, sole `arm64-v8a` filter, `KSU_EXPECTED_HASH` and `KSU_EXPECTED_SIZE` populated from public cert metadata, no debug UID or authentication bypass, exact embedded module path, v3/v4 disabled. Run check against baseline; expect failure for unchanged identity/ABI/workflow.
- [ ] Step 2: Generate persistent RSA certificate/PKCS12 using OpenSSL outside repository under private vault; upload keystore/passwords as encrypted fork Actions secrets. Export public certificate metadata and assert DER size <=1024; private files mode 0600 and never staged. Fork through authenticated GitHub API, verify fork parent and push permission.
- [ ] Step 3: Make minimal identity/ABI edits and checksum pin. Implement hosted jobs using upstream DDK image `ghcr.io/ylarod/ddk-min:android15-6.6-20260828`; pass `KSU_PACKAGE_NAME`, `KSU_EXPECTED_SIZE`, `KSU_EXPECTED_HASH`; place module under `userspace/ksud/bin/aarch64/` before `cargo build --locked --release --target aarch64-linux-android --manifest-path userspace/ksud/Cargo.toml`.
- [ ] Step 4: Hosted APK job copies matched daemon as `manager/app/src/main/jniLibs/arm64-v8a/libksud.so`; runs manager unit tests, lint and release assembly with existing toolchain. Align/sign final APK using persistent signer, explicitly `--v2-signing-enabled true --v3-signing-enabled false --v4-signing-enabled false`; verify signature/alignment and compare signer DER hash with compiled module metadata.
- [ ] Step 5: Run stdlib source check locally (not compilation), Actions native/Android checks remotely. APK check asserts ZIP CRC valid, install ID/label correct, sole ABI ARM64, daemon present and public cert matches expected. Upload APK plus verification reports with missing-file failures. Stage explicit files, scan added content for exact PAT and credential patterns, commit and verify pushed SHA.

### Task 2: Shark-en Strelitzia selection and native handoff

**Files:**
- Modify `app/app/src/main/java/com/shark/kty/MainActivity.kt`: Strelitzia selector, restricted to F7 matching profile.
- Modify `app/app/src/main/AndroidManifest.xml`: package visibility for custom manager.
- Modify `exploit/rust-kplant/src/main.rs`: custom selector/package mapping, selected-APK-only daemon discovery for Strelitzia.
- Create `.github/workflows/strelitzia.yml`: rebuild `k66118` runner then sign/verify release APK on hosted Actions.
- Create `scripts/check_strelitzia.py`: source and packaged runner/ABI checks.
- Modify `app/gradle/wrapper/gradle-wrapper.properties`: trusted checksum pin.
- Create scoped compatibility README documenting source revisions, fingerprints, signer and device verification boundary.

**Interfaces:**
- Consumes: Task 1 APK and matched daemon; Shark baseline `69659aa128bf87f32576cabfd371336a264274d5`.
- Produces: signed custom Shark-en APK with source-built `libk66118.so`, selector `strelitzia`, package `com.anemona.strelitzia`.

- [ ] Step 1: Write failing checks for Kotlin/native selector agreement, manifest queries, F7-only availability, and fail-closed missing daemon. Assert kernel profile and exploit C source unchanged. Run baseline check; expect missing custom selection.
- [ ] Step 2: Fork Shark-en through authenticated API and verify parent/push permission. Preserve existing dirty CRLF-only `lkm/susfs4ksu-lkm/kernel/sus_path.c`; do not stage it. Keep Shark install identity unchanged, since user requested manager rename only; document different-signer update conflict.
- [ ] Step 3: Add exact custom mapping in Kotlin/Rust and manifest query. Preserve existing Nova choice; restrict custom selection to `CVE66118_F7`. Return missing-daemon failure before generic `/data/adb` fallbacks for custom package. Do not edit exploit primitives, native profiles or module loader.
- [ ] Step 4: Hosted workflow uses JDK 21, SDK 37.0/build tools 37.0.0, NDK 28.2.13676358, Rust 1.98.1 and Linux linker override. Run `cargo build --locked --release --target aarch64-linux-android --no-default-features --features k66118` in `exploit/rust-kplant`, copy kplant output to `app/app/src/main/jniLibs/arm64-v8a/libk66118.so`, then Gradle lint/release assembly and persistent-key sign.
- [ ] Step 5: Run source checks; hosted APK verification asserts custom package string in source-built runner, ARM64-only payload and valid signature/alignment. Assert no exploit/profile diffs. Stage scoped paths only, secret-scan, commit/push and verify exact remote SHA.

### Task 3: Review and remote delivery

**Files:** No feature changes except fixes justified by review/build failures; keep progress in ignored local ledger.

**Interfaces:** Consumes both committed snapshots; produces reviewed exact SHAs, successful Actions run IDs and artifact URLs, or precise blockers.

- [ ] Step 1: Fresh-context review both scoped diffs with focus on signer binding, daemon provenance, unsupported profiles and secret exposure. Fix important findings with a failing check then green check.
- [ ] Step 2: Dispatch workflows on exact reviewed commits. Inspect actual job logs; diagnose failures before minimal corrections. Never substitute local builds or fabricated artifacts.
- [ ] Step 3: Read terminal run states and enumerate artifacts for exact SHAs. Verify signing report and ARM64/package/embedded module checks. Report physical root authorization and DuckDetector testing as not performed, not passed.
