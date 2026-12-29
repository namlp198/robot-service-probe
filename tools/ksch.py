"""Small writer for KiCad 10 schematics: symbols, wires, labels, automatic junctions.

Positions are given in grid units (1 unit = 2.54 mm), y down, as on the sheet.
"""
import re
import uuid
from pathlib import Path

G = 2.54
SYMBOL_DIR = Path(r"C:\Program Files\KiCad\10.0\share\kicad\symbols")
NAMESPACE = uuid.UUID("6f0f3a52-6d1e-4f0b-9b0e-5f2d7c1a9e10")
TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', re.S)


class Str(str):
    """A quoted string in an s-expression."""


def parse(text):
    """Parse an s-expression into nested lists. Quoted strings become Str."""
    out, stack = [], []
    stack.append(out)
    for m in TOKEN.finditer(text):
        if m.group(2) == "(":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif m.group(2) == ")":
            stack.pop()
        elif m.group(3) is not None:
            stack[-1].append(m.group(3))
        else:
            stack[-1].append(Str(m.group(1)))
    return out[0]


def dump(node, depth=0):
    """Write nested lists back as an s-expression."""
    if isinstance(node, Str):
        return f'"{node}"'
    if not isinstance(node, list):
        return str(node)
    if not any(isinstance(x, list) for x in node):
        return "(" + " ".join(dump(x) for x in node) + ")"
    pad = "\t" * (depth + 1)
    text = "("
    for i, item in enumerate(node):
        if isinstance(item, list):
            text += "\n" + pad + dump(item, depth + 1)
        else:
            text += (" " if i else "") + dump(item)
    return text + "\n" + "\t" * depth + ")"


def child(node, key):
    """First child list whose head is key, or None."""
    return next((x for x in node if isinstance(x, list) and x and x[0] == key), None)


def children(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]


def uid(*parts):
    """Stable UUID, so that a second run gives the same file."""
    return Str(uuid.uuid5(NAMESPACE, "/".join(map(str, parts))))


def num(value):
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def escape(text):
    return Str(text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n"))


class Library:
    """Loads stock and project symbols and flattens 'extends'."""

    def __init__(self, project_lib):
        self.project_name, self.project_path = project_lib
        self.files, self.cache = {}, {}

    def _file(self, name):
        if name not in self.files:
            single = SYMBOL_DIR / f"{name}.kicad_sym"
            if name == self.project_name:
                paths = [self.project_path]
            elif single.is_file():
                paths = [single]
            else:
                paths = sorted((SYMBOL_DIR / f"{name}.kicad_symdir").glob("*.kicad_sym"))
            table = {}
            for path in paths:
                for s in children(parse(path.read_text(encoding="utf-8")), "symbol"):
                    table[str(s[1])] = s
            self.files[name] = table
        return self.files[name]

    def get(self, lib_id):
        if lib_id not in self.cache:
            lib, name = lib_id.split(":")
            self.cache[lib_id] = Symbol(lib_id, self._flatten(self._file(lib), name))
        return self.cache[lib_id]

    @staticmethod
    def _flatten(table, name):
        source = parse(dump(table[name]))
        parent = child(source, "extends")
        if parent is None:
            return source
        base = Library._flatten(table, str(parent[1]))
        old = str(base[1])
        base[1] = Str(name)
        for unit in children(base, "symbol"):
            unit[1] = Str(name + str(unit[1])[len(old):])
        for prop in children(source, "property"):
            same = [i for i, x in enumerate(base)
                    if isinstance(x, list) and x[0] == "property" and x[1] == prop[1]]
            if same:
                base[same[0]] = prop
            else:
                last = max(i for i, x in enumerate(base) if isinstance(x, list) and x[0] == "property")
                base.insert(last + 1, prop)
        return base


class Symbol:
    """Pins and body size of a library symbol, in grid units, y up."""

    def __init__(self, lib_id, tree):
        self.lib_id, self.tree = lib_id, tree
        self.pins, xs, ys = {}, [], []
        for unit in children(tree, "symbol"):
            for pin in children(unit, "pin"):
                at = child(pin, "at")
                self.pins[str(child(pin, "number")[1])] = (float(at[1]) / G, float(at[2]) / G)
            for shape in ("rectangle", "polyline", "circle", "arc"):
                for item in children(unit, shape):
                    points = [child(item, k) for k in ("start", "end", "center", "mid")]
                    points += children(child(item, "pts") or [], "xy")
                    for p in filter(None, points):
                        xs.append(float(p[1]) / G)
                        ys.append(float(p[2]) / G)
        self.box = (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

    def for_schematic(self):
        tree = parse(dump(self.tree))
        tree[1] = Str(self.lib_id)
        return tree


class Part:
    def __init__(self, symbol, x, y, rot, mirror):
        self.symbol, self.x, self.y, self.rot, self.mirror = symbol, x, y, rot, mirror

    def place(self, px, py):
        """Library point (y up) to sheet point (y down)."""
        for _ in range(self.rot // 90):
            px, py = -py, px
        if self.mirror == "y":
            px = -px
        elif self.mirror == "x":
            py = -py
        return round(self.x + px, 4), round(self.y - py, 4)

    def __getitem__(self, number):
        return self.place(*self.symbol.pins[str(number)])


class Sheet:
    """One .kicad_sch file."""

    def __init__(self, project, title, paper, library, path, page):
        self.project, self.title, self.paper = project, title, paper
        self.library, self.path, self.page = library, path, page
        self.items, self.segments, self.pin_points, self.used = [], [], [], {}
        self.label_points = []
        self.power_count = 0
        self.dx = self.dy = 0

    # --- drawing -----------------------------------------------------------
    def _xy(self, point):
        return round(point[0] + self.dx, 4), round(point[1] + self.dy, 4)

    def part(self, lib_id, ref, value, x, y, rot=0, mirror=None, fp="", fields=None,
             dnp=False, in_bom=True, texts=None, hide_value=False, rating=None):
        """Place a symbol. texts = {"Reference": (dx, dy, justify), ...} in grid units."""
        symbol = self.library.get(lib_id)
        self.used[lib_id] = symbol
        part = Part(symbol, x, y, rot, mirror)
        for number in symbol.pins:
            self.pin_points.append(self._xy(part[number]))
        px, py = self._xy((x, y))
        node = ["symbol", ["lib_id", Str(lib_id)], ["at", num(px * G), num(py * G), str(rot)]]
        if mirror:
            node.append(["mirror", mirror])
        node += [["unit", "1"], ["exclude_from_sim", "no"],
                 ["in_bom", "yes" if in_bom else "no"], ["on_board", "yes"],
                 ["dnp", "yes" if dnp else "no"], ["uuid", uid(self.title, ref)]]
        fields = dict(fields or {})
        if rating:
            fields["Rating"] = rating
        library_text = {str(p[1]): str(p[2]) for p in children(symbol.tree, "property")}
        layout = self._layout(part, bool(rating))
        layout.update(texts or {})
        properties = [("Reference", ref), ("Value", value), ("Footprint", fp),
                      ("Datasheet", fields.pop("Datasheet", library_text.get("Datasheet", ""))),
                      ("Description", library_text.get("Description", ""))]
        properties += list(fields.items())
        angle = 90 if rot in (90, 270) else 0
        for name, text in properties:
            spot = layout.get(name)
            shown = spot and text and not (name == "Value" and hide_value)
            dx, dy, just = spot or (0, 0, None)
            fx, fy = self._xy((x + dx, y + dy))
            effects = ["effects", ["font", ["size", "1.27", "1.27"]]]
            if just:
                flip = {"left": "right", "right": "left"}
                turned = rot in (90, 180)
                if mirror == "y" and rot in (0, 180) or mirror == "x" and rot in (90, 270):
                    turned = not turned
                effects.append(["justify", flip[just] if turned else just])
            prop = ["property", Str(name), escape(str(text)),
                    ["at", num(fx * G), num(fy * G), str(angle)]]
            if not shown:
                prop.append(["hide", "yes"])
            prop.append(effects)
            node.append(prop)
        for number in symbol.pins:
            node.append(["pin", Str(number), ["uuid", uid(self.title, ref, number)]])
        node.append(["instances", ["project", Str(self.project),
                                   ["path", Str(self.path), ["reference", Str(ref)], ["unit", "1"]]]])
        self.items.append(node)
        return part

    @staticmethod
    def _layout(part, rated):
        """Default text positions: beside vertical parts, above and below horizontal ones."""
        corners = [part.place(x, y) for x in part.symbol.box[::2] for y in part.symbol.box[1::2]]
        left = min(c[0] for c in corners) - part.x
        right = max(c[0] for c in corners) - part.x
        top = min(c[1] for c in corners) - part.y
        bottom = max(c[1] for c in corners) - part.y
        if len(part.symbol.pins) == 2:
            ends = [part[n] for n in part.symbol.pins]
            if ends[0][0] == ends[1][0]:
                x, first = right + 0.45, -0.75 if rated else -0.4
                return {"Reference": (x, first, "left"), "Value": (x, first + 0.8, "left"),
                        "Rating": (x, first + 1.6, "left")}
            return {"Reference": (0, top - 0.5, None), "Value": (0, bottom + 0.55, None),
                    "Rating": (0, bottom + 1.3, None)}
        return {"Reference": (left, top - 1.15, "left"), "Value": (left, top - 0.45, "left")}

    def wire(self, *points):
        """Polyline of horizontal and vertical segments."""
        points = [self._xy(p) for p in points]
        for a, b in zip(points, points[1:]):
            if a == b:
                continue
            assert a[0] == b[0] or a[1] == b[1], f"{self.title}: diagonal wire {a} {b}"
            self.segments.append((a, b))

    def label(self, name, point, rot=0):
        x, y = (round(v * 2) / 2 for v in self._xy(point))  # stay on the 1.27 mm grid
        self.label_points.append((x, y))
        just = ["justify", "right" if rot == 180 else "left", "bottom"]
        self.items.append(["label", Str(name), ["at", num(x * G), num(y * G), str(rot)],
                           ["effects", ["font", ["size", "1.27", "1.27"]], just],
                           ["uuid", uid(self.title, "label", name, x, y)]])

    def port(self, name, point, rot=0, shape="bidirectional"):
        """Global label: the net continues on another sheet."""
        x, y = self._xy(point)
        self.label_points.append((x, y))
        just = "right" if rot in (180, 270) else "left"
        self.items.append(
            ["global_label", Str(name), ["shape", shape], ["at", num(x * G), num(y * G), str(rot)],
             ["effects", ["font", ["size", "1.27", "1.27"]], ["justify", just]],
             ["uuid", uid(self.title, "global", name, x, y)],
             ["property", Str("Intersheetrefs"), Str("${INTERSHEET_REFS}"),
              ["at", num(x * G), num(y * G), "0"], ["hide", "yes"],
              ["effects", ["font", ["size", "1.27", "1.27"]]]]])

    def power(self, name, point, rot=0):
        """Power symbol: GND, +3V3, +5V, VBUS or PWR_FLAG."""
        self.power_count += 1
        prefix = "#FLG" if name == "PWR_FLAG" else "#PWR"
        ref = f"{prefix}{self.page}{self.power_count:02d}"
        symbol = self.library.get(f"power:{name}")
        at = next(child(p, "at") for p in children(symbol.tree, "property") if p[1] == "Value")
        spot = (float(at[1]) / G, -float(at[2]) / G, None)
        self.part(f"power:{name}", ref, name, *point, rot=rot, texts={"Reference": None, "Value": spot})

    def gnd(self, *points):
        for point in points:
            self.power("GND", point)

    def nc(self, *points):
        for point in points:
            x, y = self._xy(point)
            self.items.append(["no_connect", ["at", num(x * G), num(y * G)],
                               ["uuid", uid(self.title, "nc", x, y)]])

    def text(self, content, point, size=1.27, bold=False):
        x, y = self._xy(point)
        font = ["font", ["size", num(size), num(size)]]
        if bold:
            font.append(["bold", "yes"])
        self.items.append(["text", escape(content), ["exclude_from_sim", "no"],
                           ["at", num(x * G), num(y * G), "0"],
                           ["effects", font, ["justify", "left", "top"]],
                           ["uuid", uid(self.title, "text", x, y)]])

    def frame(self, x1, y1, x2, y2, title):
        """Dashed box with a title around one function block."""
        (ax, ay), (bx, by) = self._xy((x1, y1)), self._xy((x2, y2))
        self.items.append(["rectangle", ["start", num(ax * G), num(ay * G)],
                           ["end", num(bx * G), num(by * G)],
                           ["stroke", ["width", "0.15"], ["type", "dash"], ["color", "110", "110", "110", "1"]],
                           ["fill", ["type", "none"]], ["uuid", uid(self.title, "frame", title)]])
        self.text(title, (x1 + 0.5, y1 + 0.45), 1.8, True)

    # --- output ------------------------------------------------------------
    @staticmethod
    def _inside(p, a, b):
        return (a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1])
                or a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]))

    def _trim(self):
        """Cut a wire end that leads nowhere back to the last label, pin or branch on it."""
        for i, (a, b) in enumerate(self.segments):
            for start, end in ((a, b), (b, a)):
                others = [s for j, s in enumerate(self.segments) if j != i]
                fixed = self.pin_points + self.label_points + [p for s in others for p in s]
                if end in fixed or any(self._inside(end, *s) for s in others):
                    continue
                stops = [p for p in fixed if self._inside(p, a, b)]
                assert stops, f"{self.title}: wire {a} {b} ends nowhere"
                last = min(stops, key=lambda p: abs(p[0] - end[0]) + abs(p[1] - end[1]))
                a, b = start, last
            self.segments[i] = (a, b)

    def _junctions(self):
        ends = [p for s in self.segments for p in s] + self.pin_points
        found = []
        for p in sorted(set(ends)):
            count = ends.count(p)
            for a, b in self.segments:
                count += 2 * self._inside(p, a, b)
            on_wire = any(p in s for s in self.segments) or count > self.pin_points.count(p)
            if count >= 3 and on_wire:
                found.append(p)
        return found

    def tree(self, rev, date, extra=()):
        self._trim()
        node = ["kicad_sch", ["version", "20250610"], ["generator", Str("eeschema")],
                ["generator_version", Str("10.0")], ["uuid", uid(self.title, "file")],
                ["paper", Str(self.paper)],
                ["title_block", ["title", Str(f"Robot service probe - {self.title}")],
                 ["date", Str(date)], ["rev", Str(rev)],
                 ["comment", "1", Str("Board A. USE J1 OR J2, NOT BOTH. 3.3 V targets only.")]],
                ["lib_symbols"] + [s.for_schematic() for _, s in sorted(self.used.items())]]
        for x, y in self._junctions():
            node.append(["junction", ["at", num(x * G), num(y * G)], ["diameter", "0"],
                         ["color", "0", "0", "0", "0"], ["uuid", uid(self.title, "j", x, y)]])
        for a, b in self.segments:
            node.append(["wire", ["pts", ["xy", num(a[0] * G), num(a[1] * G)],
                                  ["xy", num(b[0] * G), num(b[1] * G)]],
                         ["stroke", ["width", "0"], ["type", "default"]],
                         ["uuid", uid(self.title, "w", a, b)]])
        node += self.items + list(extra)
        return node
