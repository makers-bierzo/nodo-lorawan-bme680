# Render 3D de las placas adaptadoras CubeCell v0 y v1 montadas en la caja.
# Ejecutar con el Python incluido en FreeCAD (trae numpy y matplotlib):
#   /Applications/FreeCAD.app/Contents/Resources/bin/python render_pcb_caja.py
# Las alturas de componentes son aproximadas; la geometría de la PCB sale de los .kicad_pcb.

import math
import os
import re
import struct

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, ".."))
OUT_DIR = os.path.join(ROOT, "renders")

BOARDS = {
    "v0": os.path.join(REPO, "hardware", "Adaptador_CubeCell_v0", "AdaptaddorCubeCell.kicad_pcb"),
    "v1": os.path.join(REPO, "hardware", "Adaptador_CubeCell_v1", "AdaptadorCubeCellV1.kicad_pcb"),
}

# Mismos valores que CubeCell_BME680_v1.FCMacro.
CASE_OFFSET = 7.0
BOARD_Z0 = 8.3
BOARD_T = 1.6
BOARD_TOP = BOARD_Z0 + BOARD_T
LID_OFFSET_Z = 28.0
EXPLODED_LID_OFFSET_Z = 36.0
BATTERY_CENTER_BOARD = (40.2, 11.43)
BATTERY_DIAMETER = 18.6
BATTERY_LENGTH = 65.0
BATTERY_CELL_Z = BOARD_Z0 + 9.3 + 1.0

COLORS = {
    "board": (0.10, 0.45, 0.22),
    "hole": (0.03, 0.03, 0.03),
    "header": (0.08, 0.08, 0.08),
    "pin": (0.80, 0.70, 0.30),
    "cubecell": (0.12, 0.25, 0.55),
    "resistor": (0.80, 0.68, 0.45),
    "capacitor": (0.90, 0.55, 0.15),
    "switch": (0.30, 0.30, 0.30),
    "holder": (0.25, 0.25, 0.25),
    "cell": (0.55, 0.58, 0.62),
    "other": (0.60, 0.60, 0.60),
    "case": (0.78, 0.80, 0.83),
    "lid": (0.25, 0.42, 0.62),
}


def tokenize_sexpr(text):
    stack = [[]]
    for match in re.finditer(r'\(|\)|"((?:[^"\\]|\\.)*)"|[^\s()"]+', text):
        token = match.group(0)
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            stack[-1].append(node)
        elif token.startswith('"'):
            stack[-1].append(match.group(1))
        else:
            stack[-1].append(token)
    return stack[0]


def children(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def child(node, name, default=None):
    found = children(node, name)
    return found[0] if found else default


def rotate(x, y, deg):
    t = math.radians(deg)
    return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)


def edge_bounds(root):
    xs, ys = [], []
    for node in children(root, "gr_line") + children(root, "gr_arc") + children(root, "gr_rect"):
        if child(node, "layer", ["layer", ""])[1] != "Edge.Cuts":
            continue
        for key in ("start", "end", "mid"):
            point = child(node, key)
            if point:
                xs.append(float(point[1]))
                ys.append(float(point[2]))
    return min(xs), max(xs), min(ys), max(ys)


def read_board(path):
    with open(path, "r", encoding="utf-8") as handle:
        root = tokenize_sexpr(handle.read())[0]

    x_min, x_max, y_min, y_max = edge_bounds(root)
    width = x_max - x_min
    length = y_max - y_min

    components = []
    for node in children(root, "footprint") + children(root, "module"):
        name = node[1]
        at = child(node, "at")
        fx, fy = float(at[1]), float(at[2])
        frot = float(at[3]) if len(at) > 3 else 0.0

        pads = []
        for pad in children(node, "pad"):
            pad_at = child(pad, "at")
            size = child(pad, "size")
            px, py = float(pad_at[1]), float(pad_at[2])
            prot = float(pad_at[3]) if len(pad_at) > 3 else 0.0
            w, h = float(size[1]), float(size[2])
            pads.append({
                "type": pad[2],
                "center": (px, py),
                "prot": prot,
                "size": (w, h),
                "frame": (fx, fy, frot),
            })

        if not pads:
            continue

        corners = []
        centers = []
        holes = []
        for pad in pads:
            px, py = pad["center"]
            w, h = pad["size"]
            fx, fy, frot = pad["frame"]
            cx, cy = rotate(px, py, frot)
            centers.append((fx + cx - x_min, fy + cy - y_min))
            if pad["type"] == "np_thru_hole":
                holes.append(((fx + cx - x_min, fy + cy - y_min), w))
            for sx, sy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
                rx, ry = rotate(sx, sy, pad["prot"])
                gx, gy = rotate(px + rx, py + ry, frot)
                corners.append((fx + gx - x_min, fy + gy - y_min))

        xs = [c[0] for c in corners]
        ys = [c[1] for c in corners]
        components.append({
            "name": name,
            "bbox": (min(xs), max(xs), min(ys), max(ys)),
            "centers": centers,
            "pads": [p for p in pads if p["type"] != "np_thru_hole"],
            "holes": holes,
        })

    return {"width": width, "length": length, "components": components}


def read_binary_stl(path):
    with open(path, "rb") as handle:
        data = handle.read()
    count = struct.unpack_from("<I", data, 80)[0]
    dtype = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("a", "<u2")])
    arr = np.frombuffer(data, dtype=dtype, count=count, offset=84)
    return arr["v"].astype(float)


def box_faces(x0, x1, y0, y1, z0, z1):
    return [
        [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
        [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
        [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
    ]


def prism_faces(cx, cy, r, z0, z1, n=12):
    angles = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angles]
    faces = [[(x, y, z0) for x, y in ring], [(x, y, z1) for x, y in ring]]
    for i in range(n):
        j = (i + 1) % n
        faces.append([
            (ring[i][0], ring[i][1], z0), (ring[j][0], ring[j][1], z0),
            (ring[j][0], ring[j][1], z1), (ring[i][0], ring[i][1], z1),
        ])
    return faces


def cylinder_x_faces(cy, cz, r, x0, x1, n=24):
    angles = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = [(cy + r * math.cos(a), cz + r * math.sin(a)) for a in angles]
    faces = [[(x0, y, z) for y, z in ring], [(x1, y, z) for y, z in ring]]
    for i in range(n):
        j = (i + 1) % n
        faces.append([
            (x0, ring[i][0], ring[i][1]), (x0, ring[j][0], ring[j][1]),
            (x1, ring[j][0], ring[j][1]), (x1, ring[i][0], ring[i][1]),
        ])
    return faces


def component_items(comp, width_board):
    name = comp["name"]
    x0, x1, y0, y1 = comp["bbox"]
    ox, oy = CASE_OFFSET, CASE_OFFSET
    items = []

    def add(faces, color):
        for face in faces:
            items.append((face, color))

    def case_xy(x, y):
        return x + ox, y + oy

    cx0, cy0 = case_xy(x0, y0)
    cx1, cy1 = case_xy(x1, y1)

    if "CubeCell" in name:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP + 8.5, BOARD_TOP + 8.5 + 1.6), COLORS["cubecell"])
        add(box_faces(cx0 + 2, cx1 - 2, cy0 + 2, cy1 - 2, BOARD_TOP + 8.5 + 1.6, BOARD_TOP + 8.5 + 4.0), COLORS["other"])
    elif "PinHeader" in name:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP, BOARD_TOP + 2.5), COLORS["header"])
        for (px, py) in comp["centers"]:
            add(prism_faces(px + ox, py + oy, 0.32, BOARD_TOP + 2.5, BOARD_TOP + 8.5, n=6), COLORS["pin"])
    elif "R_Axial" in name:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP, BOARD_TOP + 2.5), COLORS["resistor"])
    elif "C_Disc" in name:
        mx = (cx0 + cx1) / 2.0
        my = (cy0 + cy1) / 2.0
        add(prism_faces(mx, my, 2.5, BOARD_TOP, BOARD_TOP + 5.0, n=16), COLORS["capacitor"])
    elif "SW_PUSH" in name:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP, BOARD_TOP + 5.0), COLORS["switch"])
    elif "BatteryHolder" in name:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP, BOARD_TOP + 8.0), COLORS["holder"])
    else:
        add(box_faces(cx0, cx1, cy0, cy1, BOARD_TOP, BOARD_TOP + 3.0), COLORS["other"])

    for (hx, hy), diameter in comp["holes"]:
        add(prism_faces(hx + ox, hy + oy, diameter / 2.0, BOARD_TOP, BOARD_TOP + 0.05, n=16), COLORS["hole"])

    return items


def board_items(board):
    items = []
    faces = box_faces(
        CASE_OFFSET, CASE_OFFSET + board["width"],
        CASE_OFFSET, CASE_OFFSET + board["length"],
        BOARD_Z0, BOARD_TOP,
    )
    items.extend((face, COLORS["board"]) for face in faces)

    for comp in board["components"]:
        items.extend(component_items(comp, board["width"]))
        if "BatteryHolder" in comp["name"]:
            battery_cy = BATTERY_CENTER_BOARD[1] + CASE_OFFSET
            battery_cx = BATTERY_CENTER_BOARD[0] + CASE_OFFSET
            cell_x0 = battery_cx - BATTERY_LENGTH / 2.0
            cell_x1 = battery_cx + BATTERY_LENGTH / 2.0
            cell_z = BATTERY_CELL_Z
            items.extend(
                (face, COLORS["cell"])
                for face in cylinder_x_faces(battery_cy, cell_z, BATTERY_DIAMETER / 2.0, cell_x0, cell_x1)
            )
    return items


def case_items(base_tris, lid_tris=None, lid_offset_z=LID_OFFSET_Z):
    items = [(tri.tolist(), COLORS["case"]) for tri in base_tris]
    if lid_tris is not None:
        shifted = lid_tris.copy()
        shifted[:, :, 2] += lid_offset_z
        items.extend((tri.tolist(), COLORS["lid"]) for tri in shifted)
    return items


def shade(color, normal, light):
    lum = 0.35 + 0.65 * abs(np.dot(normal, light))
    return tuple(min(1.0, c * lum) for c in color) + (1.0,)


def triangulate(items, light):
    tris = []
    colors = []
    for verts, color in items:
        pts = np.asarray(verts, dtype=float)
        for i in range(1, len(pts) - 1):
            tri = np.stack([pts[0], pts[i], pts[i + 1]])
            n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            length = np.linalg.norm(n)
            if length < 1e-12:
                continue
            tris.append(tri)
            colors.append(shade(color, n / length, light)[:3])
    return np.array(tris), np.array(colors)


def render(
    items, title, out_path, width=1500, height=1050, elev=32, azim=-62,
    top_margin=40,
):
    light = np.array([-0.45, -0.65, 0.9])
    light = light / np.linalg.norm(light)
    tris, colors = triangulate(items, light)

    elev = math.radians(elev)
    azim = math.radians(azim)
    eye = np.array([
        math.cos(elev) * math.cos(azim),
        math.cos(elev) * math.sin(azim),
        math.sin(elev),
    ])
    forward = -eye
    right = np.cross(forward, [0.0, 0.0, 1.0])
    right = right / np.linalg.norm(right)
    up = np.cross(right, forward)

    pts = tris.reshape(-1, 3)
    sx = pts @ right
    sy = pts @ up
    depth = (pts @ eye).reshape(-1, 3)

    margin = 40
    scale = min(
        (width - 2 * margin) / (sx.max() - sx.min()),
        (height - top_margin - margin) / (sy.max() - sy.min()),
    )
    px = margin + (sx - sx.min()) * scale
    py = height - margin - (sy - sy.min()) * scale
    px = px.reshape(-1, 3)
    py = py.reshape(-1, 3)

    zbuf = np.full((height, width), -np.inf)
    img = np.ones((height, width, 3))
    for k in range(len(tris)):
        x = px[k]
        y = py[k]
        d = depth[k]
        x0 = max(int(math.floor(x.min())), 0)
        x1 = min(int(math.ceil(x.max())), width - 1)
        y0 = max(int(math.floor(y.min())), 0)
        y1 = min(int(math.ceil(y.max())), height - 1)
        if x0 > x1 or y0 > y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        denom = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(denom) < 1e-12:
            continue
        l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / denom
        l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / denom
        l2 = 1.0 - l0 - l1
        eps = -1e-6
        mask = (l0 >= eps) & (l1 >= eps) & (l2 >= eps)
        if not mask.any():
            continue
        z = l0 * d[0] + l1 * d[1] + l2 * d[2]
        region = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        update = mask & (z > zbuf[region])
        zbuf[region][update] = z[update]
        img[region][update] = colors[k]

    fig = plt.figure(figsize=(width / 110.0, height / 110.0), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(img)
    ax.set_axis_off()
    fig.text(0.5, 0.96, title, ha="center", fontsize=15)
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)


def render_enclosure_previews():
    base_tris = read_binary_stl(os.path.join(ROOT, "caja_base_v1.stl"))
    lid_tris = read_binary_stl(os.path.join(ROOT, "caja_tapa_v1.stl"))
    assembly = case_items(base_tris, lid_tris, EXPLODED_LID_OFFSET_Z)
    render(
        assembly,
        "Carcasa — base y tapa (vista explosionada)",
        os.path.join(ROOT, "vista_previa_base_tapa.png"),
        width=1600,
        height=1200,
    )
    render(
        assembly,
        "Carcasa — vista lateral del soporte de antena",
        os.path.join(ROOT, "vista_previa_soporte_antena.png"),
        width=1600,
        height=1200,
        elev=35.264,
        azim=45,
        top_margin=100,
    )
    print("Vistas previas guardadas: base/tapa y soporte de antena")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base_tris = read_binary_stl(os.path.join(ROOT, "caja_base_v1.stl"))
    lid_tris = read_binary_stl(os.path.join(ROOT, "caja_tapa_v1.stl"))
    print("Caja base: x %.2f..%.2f, y %.2f..%.2f, z %.2f..%.2f" % (
        base_tris[:, :, 0].min(), base_tris[:, :, 0].max(),
        base_tris[:, :, 1].min(), base_tris[:, :, 1].max(),
        base_tris[:, :, 2].min(), base_tris[:, :, 2].max(),
    ))

    for version, path in BOARDS.items():
        board = read_board(path)
        print("PCB %s: %.3f x %.3f mm, %d componentes" % (
            version, board["width"], board["length"], len(board["components"]),
        ))
        for comp in board["components"]:
            if "BatteryHolder" in comp["name"]:
                x0, x1, y0, y1 = comp["bbox"]
                print("  holder centro (%.2f, %.2f) vs macro %s" % (
                    (x0 + x1) / 2.0, (y0 + y1) / 2.0, BATTERY_CENTER_BOARD,
                ))

        board_part = board_items(board)
        open_items = case_items(base_tris) + board_part
        closed_items = case_items(base_tris, lid_tris)

        render(
            open_items,
            "PCB %s montada en la caja (tapa retirada)" % version,
            os.path.join(OUT_DIR, "pcb_%s_caja_abierta.png" % version),
        )
        render(
            closed_items,
            "Caja cerrada con PCB %s (vista exterior)" % version,
            os.path.join(OUT_DIR, "pcb_%s_caja_cerrada.png" % version),
        )
        print("  renders guardados para %s" % version)


if __name__ == "__main__":
    main()
