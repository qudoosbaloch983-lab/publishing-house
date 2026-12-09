#!/usr/bin/env bash
# Rebuild the A3 manifesto sheet: textures -> SVG/HTML -> PNG/PDF -> finished JPG/PNG
set -e
cd "$(dirname "$0")"
mkdir -p build/fonts && cp fonts/*.woff2 build/fonts/
python3 src/textures.py build
python3 src/compose.py build
node src/render.js build 2
python3 src/finish.py build/sheet_raw.png Manifesto_Interconnected_Yet_Private_A3.png
python3 src/finish.py build/sheet_raw.png Manifesto_Interconnected_Yet_Private_A3.jpg
python3 -c "from PIL import Image; Image.open('Manifesto_Interconnected_Yet_Private_A3.jpg').convert('RGB').save('Manifesto_Interconnected_Yet_Private_A3.pdf', resolution=254.0, quality=92)"
