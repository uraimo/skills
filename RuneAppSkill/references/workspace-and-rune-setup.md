# Workspace & Rune Setup Reference

## 1. Checking the Latest Rune Revision & Patches

Rune (`https://github.com/anomalyco/rune`) is pre-release and pins several patched upstream crates in its root `Cargo.toml`. Because Cargo does **not** inherit `[patch.crates-io]` from dependencies, the host project's root `Cargo.toml` must mirror the exact `[patch.crates-io]` entries at the **same git `rev`**.

Before writing or bumping `Cargo.toml`:
1. Fetch the target commit SHA on Rune's `dev` branch (e.g., `git ls-remote https://github.com/anomalyco/rune refs/heads/dev`).
2. Inspect Rune's root `Cargo.toml` at that revision to copy the exact `[patch.crates-io]` list.
3. Inspect `crates/rune/Cargo.toml` for available features (such as `native-file-dialog`) and `crates/rune/README.md` for any API changes in menus, window options, text inputs, or headless flags.

### Root `Cargo.toml` Template

```toml
[workspace]
resolver = "3"
members = [
    "crates/myapp-core",
    "crates/myapp-ui-kit",
    "crates/myapp-app",
]

[workspace.package]
version = "0.1.0"
edition = "2024"
authors = ["Your Name"]
license = "MIT"

[workspace.dependencies]
myapp-core = { path = "crates/myapp-core" }
myapp-ui-kit = { path = "crates/myapp-ui-kit" }

# Pin a specific commit on Rune's `dev` branch and enable needed features.
rune = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>", features = ["native-file-dialog"] }
# Only add `rune-kit` if the user explicitly requested building on top of it.

# Mirror the exact [patch.crates-io] block from Rune's own Cargo.toml at <RUNE_REV>:
[patch.crates-io]
winit = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
sctk-adwaita = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
parley_engine = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
wgpu-hal = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
naga = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
accesskit_windows = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
accesskit_macos = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }
accesskit_atspi_common = { git = "https://github.com/anomalyco/rune", rev = "<RUNE_REV>" }

# Fast incremental dev builds (keeps backtraces readable while slashing link time/size)
[profile.dev]
debug = "line-tables-only"

[profile.dev.package."*"]
debug = false
```

### Crate Dependency Boundaries

- **`crates/<app>-core/Cargo.toml`**: Pure Rust domain, storage, networking, and algorithms. **No `rune` dependency.**
- **`crates/<app>-ui-kit/Cargo.toml`**: Depends on `rune` (plus lightweight utility crates like `chrono` if needed for chart axes). **Never depends on `<app>-app`**, and avoid coupling it tightly to `<app>-core` domain types unless intentionally creating domain-specific widgets in a separate module—prefer plain Rust slices, structs, and generic callbacks so the UI kit can be extracted cleanly later.
- **`crates/<app>-app/Cargo.toml`**: Depends on `rune`, `<app>-ui-kit`, and `<app>-core`. Add `#![forbid(unsafe_code)]` to crate roots unless FFI is genuinely required.

---

## 2. Single Source of Truth for Versioning

Track app version and build number in two tiny root files:
- `VERSION` — SemVer string (e.g., `0.1.0`)
- `BUILD_NUMBER` — Monotonic positive integer (e.g., `1`)

Embed `BUILD_NUMBER` at compile time via `crates/<app>-app/build.rs` (and read `CARGO_PKG_VERSION` for SemVer):

```rust
use std::fs;
use std::path::Path;

fn main() {
    let build_file = Path::new("../../BUILD_NUMBER");
    println!("cargo:rerun-if-changed=../../BUILD_NUMBER");
    println!("cargo:rerun-if-changed=../../VERSION");
    let build = fs::read_to_string(build_file)
        .ok()
        .map(|s| s.trim().to_string())
        .filter(|s| !s.is_empty())
        .unwrap_or_else(|| "1".into());
    println!("cargo:rustc-env=APP_BUILD_NUMBER={build}");
}
```

Include a `scripts/version.sh` helper supporting:
- `show` — prints current version and build number
- `bump <major|minor|patch>` — bumps SemVer, increments `BUILD_NUMBER`, updates `[workspace.package] version` in root `Cargo.toml`, and refreshes `Cargo.lock`
- `set <X.Y.Z> [build]` — sets explicit version and build number
- `tag [--push] [--force]` — creates an annotated git tag `vX.Y.Z`

---

## 3. Windows & Linux Toolchain Notes

- **Windows**: Prefer MSVC targets (`x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc`) with Visual Studio C++ Build Tools. Avoid MinGW/GNU unless specifically requested (it requires MSYS2 `dlltool` + `as` on `PATH` due to `windows-link` `raw-dylib`).
- **Linux**: Document required native dev packages for CI/contributors (Wayland/X11, libxkbcommon, Vulkan/Mesa, pkg-config, GTK/portal libraries for `native-file-dialog` as required by the pinned Rune revision).
- **macOS**: Xcode Command Line Tools (`metal`, `codesign`, `lipo`, `iconutil`, `hdiutil`, `xcrun notarytool`).
