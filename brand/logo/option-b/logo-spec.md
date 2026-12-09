# Summit at Anthem — Option B Logo Specification

**Revision:** Option B / 3×3 mosaic mark  
**Selected:** 2026-12-09  
**Use:** Approved working lockup and companion mark assets for the brand style book.  
**Animation:** Approved subtle, repeating one-tile flip. The upper-right copper square rotates to sage, pauses, then rotates back to copper. Every other mark tile and the wordmark stay fixed.

## 1. Lockup summary

Option B pairs the 3×3 modular mosaic with a left-aligned two-line wordmark. The first line reads **SUMMIT** in full-height capitals. The second reads **AT ANTHEM** at a smaller cap height. The visible left ink edges of the initial **S** and **A** share one vertical axis. The lower line’s cap height exactly matches the height of the mark’s bottom row and shares the mark’s bottom baseline.

The wordmark uses natural glyph spacing and is not stretched to force both lines to a common right edge. The upper line therefore determines the lockup’s rightmost visible extent.

## 2. Construction units and mark

The mark occupies a **400 × 400 unit** square. It uses 125-unit square tiles and 12.5-unit gutters between separate tiles. Coordinates are measured from the mark’s top-left corner.

| Element | X | Y | Width | Height | Fill |
|---|---:|---:|---:|---:|---|
| Top-left tile | 0 | 0 | 125 | 125 | Limestone |
| Top-center tile | 137.5 | 0 | 125 | 125 | Limestone |
| Top-right tile | 275 | 0 | 125 | 125 | Copper |
| Middle-left tile | 0 | 137.5 | 125 | 125 | Limestone |
| Middle-center tile | 137.5 | 137.5 | 125 | 125 | Sage |
| Right vertical stem | 275 | 137.5 | 125 | 262.5 | Copper |
| Bottom-left tile | 0 | 275 | 125 | 125 | Sage |
| Bottom-center tile | 137.5 | 275 | 125 | 125 | Sage |

The right column is one continuous copper stem from y=137.5 through y=400. The open tile gaps are part of the mark. Do not close them, outline the tiles, or add separators.

## 3. Lockup measurements

The outlined primary lockup uses a **1,780 × 400 unit** SVG viewBox. The mark occupies x=0–400 and y=0–400. The visible wordmark axis is **x=466.66667**, leaving a **66.66667-unit visible gap** from the mark’s right edge to the first ink of the wordmark.

| Measurement | Option B value | Alignment |
|---|---:|---|
| Mark bounds | x 0–400; y 0–400 | Full 400-unit square |
| Visible S / A left axis | x 466.66667 | Shared by both lines |
| Mark edge to visible wordmark | 66.66667 | Measured to glyph ink, not font origin |
| Top line cap height | 233.33333 | Top aligns to mark top, y=0 |
| Top line baseline | y=233.33333 | Neue Swiss Light outlines |
| Lower line cap height | 125 | Equals bottom-row tile height |
| Lower line top | y=275 | Equals top of bottom mark row |
| Lower line baseline | y=400 | Equals bottom of mark |
| Upper font size used to construct outlines | 341.13060 | Neue Swiss Light, 300 |
| Lower font size used to construct outlines | 186.01190 | Neue Swiss Light, 300 |
| Added tracking | 25 units | Applied consistently within each line |

The type’s two font origins differ because the initial glyphs have different sidebearings: the upper origin is x=451.65692 and the lower origin is x=459.97024. Those are deliberate optical corrections. The actual S and A ink edges—not their text-object origins—align at x=466.66667.

Option B reduces line 2 from the comparison version’s 133.33333-unit cap height to 125 units, a **6.25% reduction**. Its baseline remains at y=400, so the top of the lower line moves to y=275 and meets the bottom-row tile edge exactly.

## 4. Grid shown on the comparison board

The board’s construction overlay uses **33.33333-unit minor divisions** and **133.33333-unit major divisions** to inspect the wordmark axis and vertical relationships. It is an alignment guide, not a claim that every mosaic tile edge falls on a node of that typographic grid. The mark’s actual tile geometry is defined by the 125-unit tiles and 12.5-unit spacing in §2. The production SVGs contain no grid lines.

This distinction keeps the current approved composition faithful to the reviewed board. If a single shared snap grid is required for every mark and type edge, that should be treated as a separate geometry revision and compared visually before replacing Option B.

## 5. Color tokens

| Token | Hex | Role |
|---|---|---|
| Limestone | `#E8E2D7` | Light tiles and primary light field |
| Sage | `#78816D` | Secondary mosaic tiles |
| Copper | `#AE6944` | Accent tiles and continuous right stem |
| Ink | `#181A18` | Wordmark and primary dark type |
| White | `#FFFFFF` | Light monochrome artwork and white fields |
| Black | `#000000` | Dark monochrome artwork and dark fields |

The grayscale SVGs use luminance conversion values: limestone `#E2E2E2`, sage `#7E7E7E`, and copper `#757575`. Ink remains `#181A18`. Black-on-white and white-on-black convert every tile and the wordmark to one solid color; the inter-tile negative space remains the background.

## 6. Typography and vector behavior

- Typeface source: **Neue Swiss Light**, weight 300.
- Upper line: full capitals, `SUMMIT`.
- Lower line: small-cap presentation, `AT ANTHEM`, sized to a 125-unit visible cap height.
- Tracking in the outlined artwork: 25 design units.
- The SVG wordmarks are converted to vector paths. They do not rely on a locally installed font and will render consistently in design and production software.
- The separate licensed Neue Swiss WOFF2 files remain the source for live text in web and style-book layouts. Do not use these logo outlines as a substitute for setting Neue Swiss in ordinary copy.

## 7. Asset manifest

| Asset | Background | Use |
|---|---|---|
| `logo-option-b-primary.svg` | Transparent | Primary color lockup |
| `logo-option-b-grayscale.svg` | Transparent | Grayscale reproduction |
| `logo-option-b-black-on-white.svg` | White, opaque | Monochrome light-field reproduction |
| `logo-option-b-white-on-black.svg` | Black, opaque | Monochrome dark-field reproduction |
| `mark-option-b-primary.svg` | Transparent | Primary mark-only use |
| `mark-option-b-grayscale.svg` | Transparent | Grayscale mark-only use |
| `mark-option-b-black.svg` | Transparent | Black mark-only use |
| `mark-option-b-white.svg` | Transparent | White mark-only use; place on a dark field |
| `option-b-five-treatments.png` | Comparison board | Review image; not a production logo |
| `option-b-single-tile-copper-to-sage.gif` | Subtle repeating motion preview | Upper-right square only; copper → sage, pause, then sage → copper |
| `option-b-single-tile-final-sage.png` | Static end-state preview | Final animation frame, with all other logo elements unchanged |

## 8. Use and production notes

- Prefer the primary color lockup on a clean, light field. Use grayscale when color reproduction is unavailable. Use one-color variants for one-color printing, signage, and dark backgrounds.
- Keep the SVG aspect ratio fixed. Do not stretch, skew, rotate, re-space, or independently scale the wordmark lines.
- Do not add strokes, tile outlines, gradients, shadows, or additional colors.
- The four lockup SVGs are artwork, not text templates. Use the outlined paths for fabrication and print.
- Clear-space and minimum-size rules have not been ratified in this Option B refinement. The style book should mark any such numbers as recommendations until reviewed.
- The approved subtle repeating animation changes only the top-right 125 × 125 copper tile to sage with a vertical-axis flip, pauses for 3.6 seconds, then flips back to copper. Each rotation lasts 1.5 seconds, with 3.6-second holds on both colors. The adjoining copper stem below remains copper; the other tiles and wordmark do not move or change color. The primary SVG remains the source logo artwork; the GIF is a motion treatment.

## 9. Quality-control record

- Measured S and A visible path bounds and corrected the lower line’s sidebearing so both ink edges begin at x=466.66667.
- Re-solved the lower line to exactly 125 units of visible cap height and aligned it to y=275–400, the mark’s lower-row bounds.
- Kept the top line’s top edge aligned with the mark’s top at y=0.
- Exported outlined SVG artwork for each requested production treatment.
- Compared color with grid, color without grid, grayscale, black-on-white, and white-on-black in the review board.
- Confirmed the animation isolates the top-right tile, leaves the lower copper stem and all other logo elements unchanged, and returns to copper before the loop restarts.
- This is a geometric and visual check of the delivered assets. No automated Mosaic CLI score is claimed.
