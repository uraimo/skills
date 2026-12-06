# Multi-Platform Packaging, 6-Target Matrix & Conditional Signing

Every Rune desktop project should be **instrumented from day one** to produce distributable packages for all 6 desktop targets, even if local development only builds the host architecture (e.g., macOS Apple Silicon).

## 1. Supported Target Matrix (3 OSes × 2 Architectures)

| OS | Architecture | Rust Target Triple | Distributable Artifacts |
| --- | --- | --- | --- |
| macOS | Apple Silicon (ARM64) | `aarch64-apple-darwin` | `.app` bundle + `.dmg` (or `.zip`) |
| macOS | Intel (x86_64) | `x86_64-apple-darwin` | `.app` bundle + `.dmg` (or universal binary via `lipo`) |
| Windows | x64 | `x86_64-pc-windows-msvc` | Portable `.zip` + installer (`.msi` via WiX / `.exe` via NSIS) |
| Windows | ARM64 | `aarch64-pc-windows-msvc` | Portable `.zip` + installer (`.msi` / `.exe`) |
| Linux | x64 | `x86_64-unknown-linux-gnu` | `.tar.gz` + `.AppImage` and/or `.deb` |
| Linux | ARM64 | `aarch64-unknown-linux-gnu` | `.tar.gz` + `.AppImage` and/or `.deb` |

Always emit a `SHA256SUMS.txt` file alongside release artifacts.

---

## 2. Signing & Notarization Policy (Conditional + Ad-Hoc Fallback)

Never fail a local or CI package build solely because a developer certificate is missing. Every packaging script must branch cleanly on whether signing credentials are present:

### macOS (`scripts/package-macos.sh`)
- Accept `--target <aarch64-apple-darwin|x86_64-apple-darwin|universal>` (defaulting to host arch, e.g., `aarch64-apple-darwin`).
- Assemble `<AppName>.app` (`Contents/MacOS/<AppName>`, `Contents/Resources/<AppName>.icns`, `Contents/Info.plist` with `CFBundleShortVersionString` from `VERSION`, `CFBundleVersion` from `BUILD_NUMBER`, `NSHighResolutionCapable = true`, and any `CFBundleDocumentTypes`).
- **Signing logic**:
  ```bash
  if [[ -n "${APPLE_SIGNING_IDENTITY:-}" ]]; then
    echo "Signing with Developer ID: ${APPLE_SIGNING_IDENTITY}"
    codesign --force --deep --options runtime --timestamp \
      --sign "$APPLE_SIGNING_IDENTITY" "$APP_DIR"
    codesign --verify --deep --strict --verbose=2 "$APP_DIR"
  else
    echo "No APPLE_SIGNING_IDENTITY set; applying ad-hoc signature"
    codesign --force --deep --sign - "$APP_DIR"
  fi
  ```
- **Optional DMG + Notarization**:
  - Package `<AppName>-<version>-<arch>.dmg` with `hdiutil create` (and optionally sign the `.dmg` when `APPLE_SIGNING_IDENTITY` is set).
  - Only run notarization + stapling when `APPLE_SIGNING_IDENTITY` **and** notary credentials (`APPLE_NOTARY_PROFILE` or `APPLE_ID` + `APPLE_TEAM_ID` + `APPLE_APP_PASSWORD`) are set:
    ```bash
    if [[ -n "${APPLE_SIGNING_IDENTITY:-}" && -n "${APPLE_NOTARY_PROFILE:-}" ]]; then
      xcrun notarytool submit "$DMG_PATH" --keychain-profile "$APPLE_NOTARY_PROFILE" --wait
      xcrun stapler staple "$DMG_PATH"
    fi
    ```

### Windows (`scripts/package-windows.ps1`)
- Accept `-Target` (`x86_64-pc-windows-msvc` or `aarch64-pc-windows-msvc`).
- Embed app icon and version resource in the `.exe` via `build.rs` (e.g., `winresource` under `[target.'cfg(windows)'.build-dependencies]`) and set `#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]` in `main.rs` so release builds don't pop up a console window.
- **Signing logic**:
  - If `WINDOWS_CERT_PFX` (or `WINDOWS_SIGN_THUMBPRINT` / Azure Trusted Signing / `signtool.exe`) is configured, sign the `.exe` (and `.msi`/installer if built) with a RFC 3161 timestamp server.
  - Otherwise, log `"No Windows signing key configured; skipping Authenticode signing"` and continue packaging cleanly.
- Package a portable `<AppName>-<version>-windows-<arch>.zip` (and optional `.msi` when WiX / `cargo-wix` is available).

### Linux (`scripts/package-linux.sh`)
- Accept `--target <x86_64-unknown-linux-gnu|aarch64-unknown-linux-gnu>`.
- Generate a freedesktop `.desktop` file (`<app-id>.desktop`) and install standard icon sizes (`assets/icons/hicolor/{64x64,128x128,256x256,512x512}/apps/<app>.png`).
- Produce:
  - Portable `<app>-<version>-linux-<arch>.tar.gz` containing binary, `.desktop`, icon, and `README`/`LICENSE`.
  - Optional `.deb` (via `dpkg-deb` or `cargo-deb`) and/or `.AppImage` (via `appimagetool` if present on `PATH`).
- **Signing logic**: If `GPG_KEY_ID` is configured, generate detached `.asc` signatures for release archives and `SHA256SUMS.txt`; otherwise emit unsigned archives + `SHA256SUMS.txt`.

---

## 3. Application Icons & Asset Pipeline

Keep a single high-resolution master icon (`1024x1024` PNG) under `assets/icons/` and generate/commit platform derivatives:
- **macOS**: `<AppName>.icns` (via `iconutil -c icns`)
- **Windows**: `<AppName>.ico` (multi-size 16/32/48/64/128/256)
- **Linux**: `64x64`, `128x128`, `256x256`, `512x512` PNGs

---

## 4. CI Release Matrix (`.github/workflows/release.yml`)

Instrument a tag-triggered (and `workflow_dispatch`) GitHub Actions workflow covering all 6 targets so distribution is one push away:

| Matrix Entry | Runner | Rust Target | Packaging Script |
| --- | --- | --- | --- |
| `macos-arm64` | `macos-14` (or `macos-15`) | `aarch64-apple-darwin` | `./scripts/package-macos.sh --target aarch64-apple-darwin` |
| `macos-x64` | `macos-14` (cross-compile `rustup target add x86_64-apple-darwin`) or `macos-13` | `x86_64-apple-darwin` | `./scripts/package-macos.sh --target x86_64-apple-darwin` |
| `windows-x64` | `windows-latest` | `x86_64-pc-windows-msvc` | `./scripts/package-windows.ps1 -Target x86_64-pc-windows-msvc` |
| `windows-arm64` | `windows-11-arm` (or MSVC cross-compile with `aarch64-pc-windows-msvc`) | `aarch64-pc-windows-msvc` | `./scripts/package-windows.ps1 -Target aarch64-pc-windows-msvc` |
| `linux-x64` | `ubuntu-24.04` | `x86_64-unknown-linux-gnu` | `./scripts/package-linux.sh --target x86_64-unknown-linux-gnu` |
| `linux-arm64` | `ubuntu-24.04-arm` | `aarch64-unknown-linux-gnu` | `./scripts/package-linux.sh --target aarch64-unknown-linux-gnu` |

Pass signing secrets as optional environment variables (`APPLE_SIGNING_IDENTITY`, `APPLE_CERT_P12_BASE64`, `APPLE_NOTARY_PROFILE`, `WINDOWS_CERT_PFX_BASE64`, `GPG_KEY_ID`). When secrets are absent (e.g., on forks, PR dry runs, or pre-certificate releases), the scripts automatically fall back to ad-hoc / unsigned artifacts so the entire 6-target pipeline always stays green and testable.
