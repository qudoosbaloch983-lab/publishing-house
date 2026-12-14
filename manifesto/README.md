# Concept Manifesto: Connection Without Losing Privacy

An A3 portrait concept-manifesto sheet built only from the project's own D5 Render views.

## Outputs (`out/`)
- `Concept_Manifesto_A3_300dpi.png`: print raster, 300 dpi, A3 portrait.
- `Concept_Manifesto_A3.pdf`: A3 PDF with vector text and diagrams, for printing.

## Editable source
- `manifesto.html` is the sheet. Every element is placed in mm. Open it in a browser or edit it as text.
- `scripts/build_sheet.py` generates `manifesto.html`. All text, positions, crops and axonometric diagrams are set here.
- `scripts/clean_renders.py` turns the screenshots upright and removes the D5 light-marker icons.
- `scripts/make_assets.py` makes the crops in `assets/` and the line sketches traced from the renders.
- `scripts/render.js` exports the PNG and PDF (Playwright/Chromium).

Rebuild:

    python3 scripts/clean_renders.py src && python3 scripts/make_assets.py && python3 scripts/build_sheet.py && node scripts/render.js 300

Fonts: Inter / Inter Display.

## Versions
- `manifesto.html` (`scripts/build_sheet.py`): hand-drawn style with the ink-wash street hero.
- `manifesto_palette.html` (`scripts/build_sheet_palette.py`): the courtyard-circle collage in the rose / sage / terracotta / peach palette
  (#B68275, #B2B4A9, #CA7966, #E4B7A0, cream #FDE7D3; text #4E3631). Render it with:

      python3 scripts/build_sheet_palette.py && node scripts/render.js 300 manifesto_palette.html Concept_Manifesto_A3_palette
- `scripts/build_sheet_v2.py`: the same collage in the original terracotta colours (writes `manifesto_v2.html`).
