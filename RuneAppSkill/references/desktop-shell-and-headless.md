# Desktop Shell, Native Menus & Headless Verification

## 1. Inspect Rune's Current Shell APIs First

Before writing `main.rs` or `menu.rs`, inspect the pinned `anomalyco/rune` checkout (`crates/rune/README.md` and `examples/`) to confirm current signatures for:
- `App` / `AppSpec` / `WindowOptions`
- Native menus (`standard_menus()`, `MenuItem`, `Shortcut`, `AppHandle::set_menu(...)`, or newer cross-platform menu APIs)
- File dialogs (`FileDialogOptions`, `Tx::open_file`, `Tx::save_file`)
- Async helpers (`AppHandle::update(...)`, `rune::Latest`, background tasks)
- Headless CLI flags (`--snap`, `--scene`, tree dump, scripted input)

---

## 2. Native Desktop Menu Bar Philosophy

Treat the app as a **native desktop application**, not a browser tab wrapped in a window:
- **Belongs in the OS menu bar**:
  - **App menu** (macOS) / **Help + File** (Windows/Linux): About, Check for Updates (if applicable), Settings/Preferences (`Cmd+,` / `Ctrl+,`), Quit (`Cmd+Q` / `Alt+F4`).
  - **File**: New, Open (`Mod+O`), Save (`Mod+S`), Save As (`Mod+Shift+S`), Import…, Export…, Close Window.
  - **Edit**: Undo (`Mod+Z`), Redo (`Mod+Shift+Z` / `Ctrl+Y`), Cut/Copy/Paste/Select All (preserve Rune's standard editing items).
  - **View**: Navigation tabs (`Mod+1..9`), Theme toggle (Light/Dark), Sidebar/Inspector toggles, Refresh/Sync (`Mod+R`).
  - **Window / Help**: Standard window commands and documentation/shortcuts reference.
- **Keep in the window**: Primary navigation, active document context controls, and high-frequency primary CTAs relevant to the current screen.
- **Keep menu state in sync**: Whenever state affecting menu labels, enabled flags (e.g., Undo/Redo availability), or checkmarks (active view, dark mode, toggles) changes, refresh the native menu snapshot (e.g. `handle.set_menu(build_native_menu_items(s))`).
- **Cross-platform fallback**: Check whether the pinned Rune revision renders native window menu bars on Windows and Linux. If `set_menu` is macOS-only in the pinned revision, gate an equivalent compact in-window desktop menubar strip (`File | Edit | View | Help`, ~28px tall) behind `#[cfg(not(target_os = "macos"))]` so Windows and Linux users get the exact same menu hierarchy.

---

## 3. Keyboard Shortcuts & Modal Layering

- Handle global keyboard shortcuts in `AppSpec.on_key` using platform-agnostic modifier detection (`let cmd = ev.mods.cmd || ev.mods.ctrl;`).
- Support `Escape` in strict top-most priority order: active tooltip -> open modal -> open dropdown -> open menu -> detail subview.
- Render floating dropdowns, modals, and tooltips at the root frame layer using `.absolute(x, y)`, `.raise()`, and a transparent backdrop with `.on_background_press(...)` to dismiss cleanly on outside click.
- Never attach slide/fade transition animations to modals, dropdowns, or tab switches—show and dismiss them immediately.

---

## 4. State Management & Background Tasks

- Keep a centralized application state struct (`AppState`) with:
  - Core domain state (from `<app>-core`)
  - UI/view state (active tab, selection, open modals, hover indices, `rune::TextEdit` form buffers)
  - `Option<AppHandle<AppState>>` (or Rune's current async/latest primitive) for dispatching background results back to the UI thread
- Never block the UI thread on disk I/O, network requests, or heavy computation. Spawn work on a background thread or async runtime (`tokio`) and push completed updates back via `handle.update(|s, tx| { ... })`.
- Persist lightweight user preferences (theme mode, window preferences, recent files) in a standard OS config directory (`dirs` / XDG / `Application Support` / `%APPDATA%`).

---

## 5. Headless Visual Verification Workflow

One of Rune's biggest advantages is headless rendering. Always wire deterministic `scenes` in `AppSpec` so both developers and agents can verify visuals without manual clicking:

```rust
let spec = AppSpec::<MyApp> {
    on_key: Some(on_key),
    scenes: &[
        ("home-light", |s| s.theme_mode = ThemeMode::Light),
        ("home-dark", |s| s.theme_mode = ThemeMode::Dark),
        ("settings", |s| s.tab = Tab::Settings),
        ("modal-open", |s| s.create_modal_open = true),
    ],
    ..AppSpec::new("MyApp", window_size, MyApp::new, root_view)
};
```

### Verification Loop
1. Build the debug binary: `cargo build -p <app>-app`
2. Render scenes offscreen (check the exact CLI flags in the pinned Rune checkout; typically `--snap <output.png> --scene <scene-name>`):
   ```bash
   target/debug/<app>-app --snap /tmp/home-light.png --scene home-light
   target/debug/<app>-app --snap /tmp/home-dark.png --scene home-dark
   ```
3. Inspect the PNGs directly to verify:
   - Contrast and legibility in **both** Light and Dark modes
   - No clipped/overlapping text, broken alignment, or unexpected scrollbars
   - Proper spacing, hover tooltips, charts, and modal centering
4. If the app enforces a fixed window size interactively, allow resizing when `--snap` is passed (or keep window sizing consistent with snapshot dimensions) so headless renders remain predictable.
