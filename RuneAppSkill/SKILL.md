---
name: rune-app
description: >-
  Guides the creation, architecture, UI kit design, headless verification, and
  multi-platform packaging of native Rust desktop applications built with Rune
  (github.com/anomalyco/rune). Use whenever the user asks to create, scaffold,
  structure, extend, or package a desktop project using Rune.
---

# Building Cross-Platform Desktop Apps with Rune

Create fast, GPU-rendered native Rust desktop applications with [Rune](https://github.com/anomalyco/rune), structured around a reusable custom UI kit, proper native desktop ergonomics, zero gratuitous transitions, and full 6-target distribution readiness.

## Core Principles

1. **Always check the live Rune version first.** Rune is pre-release and evolves quickly. Before writing `Cargo.toml` patches, menu glue, or runtime hooks, inspect the pinned `anomalyco/rune` checkout (`Cargo.toml`, `README.md`, `crates/rune/README.md`, and `examples/`). Never assume an API from memory when the source is right in the checkout.
2. **Build a self-contained `<app>-ui-kit` crate by default.** Unless the user explicitly asks to start from and extend a pre-existing kit (such as `rune-kit`), build custom UI components directly on core `rune` primitives inside a dedicated workspace crate (`crates/<app>-ui-kit`). Design components to be clean, decoupled, and extractable into an independent library later.
3. **Light and Dark themes from day one.** Define a single semantic theme struct (using OKLCH color tokens) with both `light()` and `dark()` palettes before building views. Never hardcode colors inside screens or components.
4. **Desktop-first ergonomics, not web-app UI.** Put application-level commands (About, Settings, File Open/Save/Import/Export, Edit Undo/Redo/Clipboard, View toggles, Help) into the **native OS menu bar** rather than cluttering the window with web-style chrome. Keep platform-appropriate shortcuts (`Cmd` on macOS, `Ctrl` on Windows/Linux).
5. **Disable transition effects.** Aim for a clean, cohesive custom multiplatform visual identity rather than mimicking 100% OS-native widgets—and keep interactions crisp and immediate. Do **not** add view/tab/modal transition animations (no fade/slide/scale enter-exit `.transition(...)` or bouncy layout springs).
6. **Instrument for all 6 desktop targets; develop on the host.** Always structure code, assets, packaging scripts, and CI for **macOS, Windows, and Linux on both ARM64 and x86_64**, while keeping day-to-day local builds fast on the developer's host machine (e.g., `aarch64-apple-darwin`).
7. **Sign when keys exist; ad-hoc sign otherwise.** Packaging scripts and workflows must automatically sign (and notarize on macOS) when developer credentials are present, and fall back cleanly to ad-hoc signing (or unsigned packages with checksums) when no signing key is configured.

---

## Workflow

### Step 1: Align on App Specification & Rune Revision
Before scaffolding code:
- Confirm the app's name, bundle identifier (e.g., `com.example.myapp`), core screens/features, visual direction, and whether the user wants a custom UI kit (default) or to extend a pre-existing kit.
- Resolve the latest `dev` revision of `https://github.com/anomalyco/rune` (or the revision specified by the user) and inspect its root `Cargo.toml` for the exact `[patch.crates-io]` table and supported crate features.

See [references/workspace-and-rune-setup.md](./references/workspace-and-rune-setup.md) for workspace layout, dependency pinning, versioning (`VERSION` / `BUILD_NUMBER`), and `build.rs` metadata wiring.

### Step 2: Scaffold the Workspace
Organize the repository as a Cargo workspace (Rust Edition 2024, `resolver = "3"`) separating domain logic, reusable UI, and the desktop shell:

```text
<project-root>/
├── Cargo.toml                  # Workspace members, shared deps, Rune pin + [patch.crates-io]
├── VERSION                     # SemVer (e.g. 0.1.0)
├── BUILD_NUMBER                # Monotonic integer build number
├── assets/
│   └── icons/                  # Source PNGs + generated .icns (macOS), .ico (Windows), PNG sizes (Linux)
├── crates/
│   ├── <app>-core/             # Pure domain logic, persistence, services (zero UI deps)
│   ├── <app>-ui-kit/           # Self-contained theme, typography, components, custom charts
│   └── <app>-app/              # Rune desktop shell: AppSpec, native menus, views, dialogs, scenes
├── scripts/
│   ├── version.sh              # Show / bump / set / tag versions cleanly
│   ├── package-macos.sh        # .app bundle (+ optional .dmg) with conditional/ad-hoc signing
│   ├── package-windows.ps1     # Portable zip / installer staging with optional Authenticode signing
│   └── package-linux.sh        # .tar.gz / AppImage / .deb staging with .desktop & icons
└── .github/workflows/
    └── release.yml             # 6-target matrix build & packaging workflow
```

Keep `<app>-core` completely independent of `rune` so business logic is fast to unit-test and reusable from a CLI or future frontend.

### Step 3: Build the Self-Contained `<app>-ui-kit` Crate
Build `<app>-ui-kit` on core `rune` primitives (`el`, `row`, `col`, `text`, `text_input`, `canvas`, `Shape`, `ImageCache`, `oklch`/`oklcha`, `TextStyle`):
- **No dependency on `<app>-app` state:** Interactive components take generic `S: 'static` callbacks (`impl Fn(&mut S) + 'static` or `impl Fn(&mut S, &mut Tx) + 'static`) so the crate stays reusable and extractable.
- **No transition animations:** Omit `.transition(...)` and avoid spring-animated layout/visibility transitions; opt out of unwanted motion with `instant_changes()` / `Spring::NONE` as supported by the pinned Rune revision.
- **Custom graphics & charts:** Build crisp vector icons and interactive charts with `rune::Shape` + `canvas(...)`, pairing GPU geometry with `.absolute(x, y)` labels/tooltips and `.on_pointer_move_local` / `.on_hover_change` handlers.

See [references/ui-kit-and-theming.md](./references/ui-kit-and-theming.md) for module structure, OKLCH theming, typography, component signatures, and chart patterns.

### Step 4: Build the Desktop Shell & Views (`<app>-app`)
- Wire up `AppSpec` with global keyboard shortcuts (`on_key`), native menus, window options, and named headless `scenes`.
- Place standard application commands in the native OS menu bar (inspect the pinned Rune version's menu API first; add a platform-gated fallback menubar on platforms where native menu bars aren't yet supported by Rune).
- Keep background I/O and compute off the UI thread, pushing results back via Rune's `AppHandle` (or `rune::Latest` / current async helpers).
- Use native file dialogs (e.g. Rune's `native-file-dialog` feature) for open/save/import/export flows.

See [references/desktop-shell-and-headless.md](./references/desktop-shell-and-headless.md) for shell architecture, menus, overlays, and headless visual verification.

### Step 5: Verify Headlessly and Iteratively
Use Rune's built-in headless capabilities on the host machine before finishing any UI milestone:
1. Run `cargo test --workspace` to verify domain logic and build health.
2. Register deterministic `scenes` in `AppSpec` covering key screens, states, modals, and **both light and dark themes**.
3. Render PNG snapshots headlessly (e.g., `--snap <path.png> --scene <name>`) and inspect the generated screenshots directly to verify layout, contrast, alignment, and text truncation in both themes.

### Step 6: Instrument Multi-Platform Packaging & Signing
Even when only compiling locally for the host target (e.g., macOS Apple Silicon):
- Add `VERSION`, `BUILD_NUMBER`, `build.rs` compile-time embedding, and `scripts/version.sh`.
- Provide platform packaging scripts (`macOS`, `Windows`, `Linux`) covering both `aarch64` and `x86_64`, plus a `.github/workflows/release.yml` 6-target matrix.
- Ensure every signing step auto-detects credentials and falls back to ad-hoc signing (`codesign --force --deep --sign -` on macOS) or unsigned + SHA-256 checksums without erroring.

See [references/packaging-and-signing.md](./references/packaging-and-signing.md) for target triples, bundle templates, signing/notarization logic, and CI matrix setup.

---

## Completion Checklist

Before considering a new Rune project scaffolded or ready:
- [ ] Rune git revision and `[patch.crates-io]` match the pinned upstream `anomalyco/rune` `Cargo.toml`.
- [ ] `<app>-ui-kit` is self-contained (zero app-state coupling), reusable, and supports both Light and Dark themes.
- [ ] No transition effects (fade/slide/scale/spring view transitions) are attached to navigation, tabs, panels, or modals.
- [ ] Native OS menu bar owns standard desktop actions (About, Settings, File, Edit, View) with platform-correct shortcuts.
- [ ] `cargo test --workspace` passes and host release build succeeds (`cargo build --release -p <app>-app`).
- [ ] Headless `--snap` scenes verify both Light and Dark modes with no visual regressions.
- [ ] Packaging scripts and CI matrix cover all 6 targets (`macos`/`windows`/`linux` × `arm64`/`x64`) with conditional signing + ad-hoc fallback.
