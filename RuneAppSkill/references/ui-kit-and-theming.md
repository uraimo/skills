# Custom UI Kit, Theming, Components & Charts

## 1. Why a Self-Contained `<app>-ui-kit` Crate?

Unless the user explicitly asks to start from and extend a pre-existing kit (such as `rune-kit`), build the application's design system in its own workspace crate (`crates/<app>-ui-kit`) directly on top of core `rune` primitives.

Design rules so the crate stays reusable and extractable into a standalone repository later:
- **Zero dependency on `<app>-app`**.
- **Stateless builder functions returning `rune::El`**. Interactive components accept generic state `S: 'static` closures (`impl Fn(&mut S) + 'static` or `impl Fn(&mut S, &mut Tx) + 'static`), never a concrete `AppState` type.
- **Explicit theme passing**: Pass `t: AppTheme` (a `Copy` struct of semantic `Color` tokens) into every component rather than reading hidden globals.
- **Clean module split**:
  ```text
  crates/<app>-ui-kit/src/
  ├── lib.rs          # #![forbid(unsafe_code)] + pub mod + re-exports
  ├── theme.rs        # Theme struct (light & dark OKLCH), typo scale, layout tokens
  ├── components.rs   # Cards, buttons, pills, tabs, badges, inputs, dividers, icons
  └── charts.rs       # Optional custom vector charts / data visualizations
  ```

---

## 2. Light & Dark Themes from Day One (OKLCH)

Use Rune's `oklch(l, c, h)` and `oklcha(l, c, h, a)` constructors to define perceptually uniform semantic tokens for both `light()` and `dark()`. Never scatter raw hex/RGB values inside view files.

```rust
use rune::{Color, oklch, oklcha};

#[derive(Clone, Copy, Debug)]
pub struct AppTheme {
    pub dark: bool,
    pub bg: Color,
    pub surface: Color,
    pub surface_subtle: Color,
    pub surface_hover: Color,
    pub border: Color,
    pub border_subtle: Color,
    pub text: Color,
    pub text_secondary: Color,
    pub text_muted: Color,
    pub primary: Color,
    pub primary_fg: Color,
    pub primary_soft: Color,
    pub positive: Color,
    pub positive_soft: Color,
    pub negative: Color,
    pub negative_soft: Color,
    pub warning: Color,
    pub series: [Color; 6],
}

impl AppTheme {
    pub fn light() -> Self { /* OKLCH light palette */ todo!() }
    pub fn dark() -> Self { /* OKLCH dark palette */ todo!() }
    pub fn for_dark(dark: bool) -> Self {
        if dark { Self::dark() } else { Self::light() }
    }
}
```

### Typography & Layout Tokens

Keep all `TextStyle` constants in `theme::typo` and spacing/radii in `theme::layout`:
- Use OpenType tabular figures (`features: "'tnum' 1, 'zero' 1"`) with `Family::SystemMono` (or proportional tabular numerals) for tables, counters, metrics, and axis ticks so numbers align vertically and never jitter when values change.
- Centralize structural metrics (`TOP_BAR_H`, `CARD_RADIUS`, `CARD_PAD`, `ROW_HEIGHT`, `SECTION_GAP`) in `theme::layout`.

---

## 3. Disabling Transition Effects & Unnatural Animations

Desktop tools should feel crisp, predictable, and immediate—not like an over-animated web app:
- **Do not attach `.transition(...)` or `.transition_motion(...)`** to route/tab switches, panels, sidebars, dropdowns, tooltips, or modals.
- **Do not animate layout geometry or visibility with springs** when switching views or toggling controls.
- **Check the pinned Rune version's default motion behavior:**
  - Avoid calling `.motion(...)` with spring presets on UI chrome.
  - Where Rune automatically interpolates changes on keyed elements, opt out using `El::instant_changes()` or `El::motion(Spring::NONE)` (verify the exact method names in the pinned Rune checkout).
- Keep subtle, instant affordances like `.hover(t.surface_hover)` fill feedback, crisp focus rings, and normal scroll mechanics.

---

## 4. Reusable Component Patterns

Keep components composable, accessible (`.role(...)`, `.label(...)`), and keyed cleanly:

```rust
use crate::theme::{AppTheme, layout, typo};
use rune::{Color, El, Tx, col, row, text};

pub fn card(t: AppTheme) -> El {
    col()
        .w_full()
        .radius(layout::CARD_RADIUS)
        .fill(t.surface)
        .border(1.0, t.border)
        .padding(layout::CARD_PAD)
        .gap(12.0)
}

pub fn primary_button<S: 'static>(
    key: impl Into<String>,
    label: impl Into<String>,
    t: AppTheme,
    on_press: impl Fn(&mut S, &mut Tx) + 'static,
) -> El {
    let lbl = label.into();
    row()
        .key(key.into())
        .role("button")
        .label(lbl.clone())
        .h(32.0)
        .px(14.0)
        .center()
        .radius(8.0)
        .fill(t.primary)
        .on_press_tx(on_press)
        .child(text(lbl).font(typo::BODY_SEMIBOLD).color(t.primary_fg))
}
```

### Vector Icons & Embedded Raster Assets
- **Crisp vector icons**: Build small icons with `rune::Shape::new()` (`.stroke_svg(...)`, `.line(...)`, etc.) wrapped in `canvas(shape.view_box(24.0, 24.0)).size(16.0, 16.0)`. They automatically inherit any theme `Color` and stay sharp at all DPI scales.
- **Embedded PNGs/emblems**: Embed bytes via `include_bytes!(...)` and decode once into a `OnceLock<(ImageCache, Image)>` so frames never re-decode assets, picking resolution-appropriate variants (e.g., 64px / 128px / 512px) for the target display size.

---

## 5. Custom Interactive Charts (`Shape` + `canvas` + Overlays)

Rune's `Shape` + `canvas` primitive enables fast GPU-rendered data visualizations without external charting libraries:

1. **Vector layer (`Shape` + `canvas`)**:
   - Compute clean rounded axis ticks ("nice numbers") and linear coordinate mapping closures `x_of` / `y_of`.
   - Downsample dense series cleanly when point count exceeds pixel resolution (preserving endpoints).
   - Draw dashed gridlines, sharp polylines (`stroke_with(..., LineCap::Butt, ...)`), filled envelopes/polygons (`fill(...)`), and crosshair/dot markers onto a single `Shape`, then wrap with `canvas(shape.view_box(w, h)).w(w).h(h)`.
2. **Interactive container (`el()`)**:
   - Wrap the `canvas` in a keyed container with `.w(w).h(h)`.
   - Attach `.on_pointer_move_local(...)` to map `PointerEvent` local coordinates (`p.x`, `p.y`) back to the nearest data index or 2D scatter point, invoking a generic `on_hover: impl Fn(&mut S, Option<...>) + Copy + 'static`.
   - Attach `.on_hover_change(...)` to clear hover state when `inside == false`.
3. **Text & tooltip overlay layer**:
   - Place crisp axis tick labels, rotated vertical axis titles (`.rotate(-FRAC_PI_2)`), inline annotations, and floating hover tooltip cards as `.absolute(x, y)` children on the same container.
   - Clamp tooltip `x`/`y` against the plot bounds so tooltips never clip off the right or bottom edge.
4. **Simple proportional bars**:
   - For segmented allocation bars or simple bar charts, plain flexbox layout (`row`/`col` with `.grow(weight)` and `.clip_rounded(...)`) is often cleaner and automatically responsive to width.
