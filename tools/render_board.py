"""Render the board to outputs/board-*.png.

Run with the Python that ships with KiCad. The installed 3D library has no model for some
parts (connectors, module, buttons, fuse, choke). On a temporary copy they get a plain box:
length and width from the Fab layer, height as listed here. The board file is not changed.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
KICAD = Path(r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
# footprint name part: (height mm, colour, extra round button height, box limits x1 y1 x2 y2 in the footprint)
BOXES = {
    "MicroFit_43045-1600": (9.0, "0.10 0.10 0.10", 0, (-3.58, -8.92, 24.58, 0.99)),
    "USB_C_Receptacle_HRO": (3.2, "0.75 0.75 0.78", 0, (-4.47, -3.65, 4.47, 3.65)),
    "ESP32-S3-WROOM-1U": (3.2, "0.78 0.78 0.80", 0, (-9.0, -9.6, 9.0, 9.6)),
    "TS-1187A": (1.2, "0.70 0.70 0.72", 0.5, (-2.55, -2.55, 2.55, 2.55)),
    "Fuse_Littelfuse-NANO2": (2.7, "0.85 0.85 0.80", 0, (-3.05, -1.35, 3.05, 1.35)),
}
VIEWS = {"top": ["--side", "top"], "bottom": ["--side", "bottom"],
         "3d": ["--perspective", "--rotate", "-45,0,25"]}


def box(limits, z1, z2, colour):
    """VRML box. KiCad reads one VRML unit as 2.54 mm, with y pointing up."""
    x1, y1, x2, y2 = limits
    centre = ((x1 + x2) / 2, -(y1 + y2) / 2, (z1 + z2) / 2)
    size = (x2 - x1, y2 - y1, z2 - z1)
    c, s = (" ".join(f"{v / 2.54:.5f}" for v in t) for t in (centre, size))
    return (f"Transform {{ translation {c} children [ Shape {{ appearance Appearance {{ material Material "
            f"{{ diffuseColor {colour} }} }} geometry Box {{ size {s} }} }} ] }}\n")


def main():
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "board.kicad_pcb"
        shutil.copy(ROOT / "robot-service-probe.kicad_pcb", copy)
        board = pcbnew.LoadBoard(str(copy))
        for fp in board.GetFootprints():
            for key, (height, colour, button, limits) in BOXES.items():
                if key in fp.GetFPIDAsString():
                    text = "#VRML V2.0 utf8\n" + box(limits, 0, height, colour)
                    if button:
                        text += box((-1, -1, 1, 1), height, height + button, "0.1 0.1 0.1")
                    path = Path(folder) / f"{key}.wrl"
                    path.write_text(text, encoding="utf-8")
                    model = pcbnew.FP_3DMODEL()
                    model.m_Filename = str(path)
                    fp.Models().clear()
                    fp.Models().push_back(model)
        pcbnew.SaveBoard(str(copy), board, True)

        def view(item):
            out = ROOT / "outputs" / f"board-{item[0]}.png"
            return subprocess.run([str(KICAD), "pcb", "render", "--quality", "basic", "-w", "1800", "--height", "1100",
                                   "--zoom", "1.35" if item[0] in ("top", "bottom") else "1.1", "--background",
                                   "opaque", *item[1], "-o", str(out), str(copy)], capture_output=True).returncode

        with ThreadPoolExecutor(3) as pool:
            codes = list(pool.map(view, VIEWS.items()))
    print("rendered:", dict(zip(VIEWS, codes)))
    sys.exit(any(codes))


if __name__ == "__main__":
    main()
