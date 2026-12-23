#!/usr/bin/env python3
"""Draw the transmitter board's e-paper screens on this computer.

    pio run -e transmitter_board            # once, to download U8g2
    python3 tools/screen_preview/preview.py out.png

Needs a C++ compiler and Pillow. The pictures come from the firmware's own drawing
code. They are turned the way the case holds the screen, ribbon on the left.
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image

root = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "screens.png")
u8g2 = os.path.join(root, ".pio/libdeps/transmitter_board/U8g2/src")
if not os.path.isdir(u8g2):
    sys.exit("U8g2 not found: run `pio run -e transmitter_board` first")

with tempfile.TemporaryDirectory() as tmp:
    jobs = str(os.cpu_count() or 2)
    objs = os.path.join(tmp, "o")
    os.mkdir(objs)
    c_files = glob.glob(os.path.join(u8g2, "clib", "*.c"))
    subprocess.run(["xargs", "-P", jobs, "-n", "16", "cc", "-c", "-O0", "-w", "-ffunction-sections", "-fdata-sections"],
                   input="\n".join(c_files), text=True, cwd=objs, check=True)
    subprocess.run(["c++", "-std=c++17", "-DBOARD_SCOTCH_TRANSMITTER", f"-I{u8g2}", f"-I{root}/src/remote",
                    f"-I{root}/lib/logic/src", f"-I{root}/lib/proto/src", f"{root}/tools/screen_preview/main.cpp",
                    f"{root}/src/remote/epaper_draw.cpp", *glob.glob(f"{root}/lib/logic/src/*.cpp"),
                    *glob.glob(f"{root}/lib/proto/src/*.cpp"), *glob.glob(f"{objs}/*.o"), "-Wl,--gc-sections",
                    "-o", f"{tmp}/preview"], check=True)
    subprocess.run([f"{tmp}/preview"], cwd=tmp, check=True)
    # The panel's own bottom, where the ribbon is, goes to the left.
    pics = [Image.open(p).convert("L").transpose(Image.Transpose.ROTATE_270) for p in sorted(glob.glob(f"{tmp}/*.pbm"))]
scale, gap, cols = 2, 24, 4
cell = 200 * scale + gap
sheet = Image.new("L", (cols * cell + gap, -(-len(pics) // cols) * cell + gap), 200)
for i, p in enumerate(pics):
    sheet.paste(p.resize((200 * scale,) * 2, Image.Resampling.NEAREST), (gap + i % cols * cell, gap + i // cols * cell))
sheet.save(out)
print("Wrote", out)
