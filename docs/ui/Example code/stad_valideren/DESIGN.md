# Design System Document: The Civic Curator

## 1. Overview & Creative North Star

**Creative North Star: The Civic Curator**
This design system moves beyond the "utilitarian municipal tool" and enters the realm of "Editorial Authority." We are designing for the Dutch municipal context—a landscape that values transparency, reliability, and precision. "The Civic Curator" treats data validation not as a chore, but as a high-end auditing experience.

To break the "SaaS template" look, we utilize **Intentional Asymmetry** and **Tonal Depth**. We reject the rigid, boxed-in layouts of the past decade in favor of an expansive, breathable environment. By prioritizing whitespace as a functional element rather than "empty" space, we create a sense of calm control over complex data.

---

## 2. Colors & Surface Philosophy

The palette is rooted in the deep blue of Dutch institutional trust, but it is executed through a sophisticated layering of tonal whites and cool greys.

### The "No-Line" Rule
**Explicit Instruction:** Designers are prohibited from using 1px solid borders to section off content. Traditional "dividers" are a sign of lazy hierarchy. Instead, boundaries must be defined solely through:
1.  **Background Color Shifts:** Placing a `surface-container-low` section against a `surface` background.
2.  **Generous Negative Space:** Using the spacing scale to let the eye perceive groupings naturally.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers—like stacked sheets of fine vellum.
*   **Base:** `surface` (#fbf8ff) - The canvas.
*   **Sectioning:** `surface-container-low` (#f4f2fc) - Large layout blocks.
*   **Interaction/Focus:** `surface-container-lowest` (#ffffff) - High-priority cards or input areas.
*   **Active Overlays:** `surface-bright` (#fbf8ff) with Glassmorphism.

### The "Glass & Gradient" Rule
To elevate the "Modern" requirement, use `surface_tint` (#3755c3) at 5-10% opacity with a `backdrop-blur` of 12px for floating navigation or header elements. For primary CTAs, use a subtle linear gradient from `primary` (#00288e) to `primary_container` (#1e40af) at a 135-degree angle to give the element "soul" and a tactile, curved appearance.

---

## 3. Typography

We use **Inter** exclusively, but we treat it with editorial intent. The contrast between massive `display` sizes and tiny, tracked-out `labels` creates an authoritative hierarchy.

*   **Display (lg/md/sm):** Use for high-level data summaries. Letter spacing should be -0.02em to feel "tight" and professional.
*   **Headline (lg/md/sm):** The primary narrative driver. Headlines should have generous `line-height` (1.4) to ensure readability in a data-heavy environment.
*   **Body (lg/md):** Set in `on_surface_variant` (#444653) to reduce visual vibration and eye strain during long validation sessions.
*   **Labels (md/sm):** Used for metadata and micro-copy. These should be all-caps with a +0.05em letter spacing to differentiate them from interactive text.

---

## 4. Elevation & Depth

In this system, depth is a function of light and tone, not structure.

### The Layering Principle
Do not use shadows for static elements. A `surface-container-lowest` card sitting on a `surface-container-low` background provides enough "natural lift" to be perceived as a separate interactive object.

### Ambient Shadows
When an element must float (e.g., a modal or a floating action button), use an **Ambient Shadow**:
*   **Blur:** 24px to 48px.
*   **Opacity:** 4% to 6%.
*   **Color:** Use a tinted version of `on_surface` (#1a1b22) mixed with `primary`. Never use pure #000000.

### The "Ghost Border" Fallback
If accessibility requirements (WCAG) demand a container definition that tonal shifts cannot provide, use a **Ghost Border**:
*   Token: `outline_variant` (#c4c5d5).
*   Opacity: 15% (maximum).
*   Weight: 1px.

---

## 5. Components

### Buttons
*   **Primary:** Gradient fill (`primary` to `primary_container`), `xl` (0.75rem) rounded corners. Text: `on_primary`.
*   **Secondary:** No background, no border. Use `primary` text with a subtle `surface-container-high` background only on hover.
*   **Tertiary:** `on_surface_variant` text, lowercase for a modern, understated feel in utility bars.

### Input Fields
*   **Architecture:** Avoid the "four-sided box." Use a `surface-container-highest` background with a 2px bottom-accent of `outline` when focused.
*   **States:** Error states use `error` (#ba1a1a) text but the background of the field should shift to `error_container` (#ffdad6) at 20% opacity.

### Cards & Lists
*   **Strict Rule:** No dividers. Separate list items using 12px of vertical white space.
*   **Validation Items:** Use a `secondary_container` (#6cf8bb) vertical accent bar (4px width) on the far left of a list item to indicate a "Validated" status, rather than a heavy green background.

### Data Chips
*   Use `surface-container-high` for inactive states.
*   Use `secondary_fixed` (#6ffbbe) with `on_secondary_fixed` (#002113) for "Success/Valid" tags. The high contrast ensures the data "pops" against the light UI.

---

## 6. Do’s and Don’ts

### Do:
*   **Do** use asymmetrical margins. A wider left-hand margin for a page title creates a high-end editorial feel.
*   **Do** lean into `surface_container_lowest` (#ffffff) for the actual data entry points to draw the eye to the "work."
*   **Do** use `display-lg` typography for "zero-state" screens to make them feel like a design choice rather than an empty page.

### Don’t:
*   **Don’t** use 100% opaque borders. They "trap" the data and make the app feel like a legacy spreadsheet.
*   **Don’t** use pure black (#000000) for text. Use `on_surface` (#1a1b22) to keep the "Civic Curator" warmth.
*   **Don’t** use standard "drop shadows" with 20% or higher opacity. If the shadow is noticeable, it is too heavy.