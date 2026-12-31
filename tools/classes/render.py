"""Orthographic pixel-art plate. Reads only exported meshes and atlases."""

import numpy as np
from PIL import Image, ImageFilter
from oaths import geo, tex, ui, json, Path


def rot(r):
    x, y, z = np.radians(r)
    a, b, c = np.cos([x, y, z])
    d, e, f = np.sin([x, y, z])
    return (
        np.array([[c, -f, 0], [f, c, 0], [0, 0, 1]])
        @ [[b, 0, e], [0, 1, 0], [-e, 0, b]]
        @ np.array([[1, 0, 0], [0, a, -d], [0, d, a]])
    )


def mesh(name, stance):
    data = json.loads((geo / f"{name}.json").read_text())
    trans = {None: (np.eye(3), np.zeros(3))}
    for k, node in data["nodes"].items():
        mount = data.get("mounts", {}).get(stance, {}).get(k, {})
        p, t = trans[mount.get("parent", node["parent"])]
        t = t + p @ mount.get("offset", node["offset"])
        p = p @ rot(mount.get("rotation", data["poses"].get(stance, data["poses"]["neutral"])[k]))
        trans[k] = (p, t)
        for box in node["boxes"]:
            center = t + p @ box["center"]
            mat = p @ rot(box["rotation"])
            axes = mat * np.array(box["size"]) / 2
            a, b, c = axes.T
            for key, (normal, u, v) in zip(
                ("north", "south", "east", "west", "up", "down"),
                [(-c, a, -b), (c, -a, -b), (a, c, -b), (-a, -c, -b), (b, a, -c), (-b, a, c)],
            ):
                yield center + normal, u, v, normal / np.linalg.norm(normal), box["uv"][key]


def draw(name, stance, yaw, pitch=-7, scale=None):
    faces = list(mesh(name, stance))
    atlas = np.array(Image.open(tex / f"{name}.png"))
    cam = rot([pitch, 0, 0]) @ rot([0, yaw, 0])
    cam[1] *= -1
    pts = np.array([cam @ (o + i * u + j * v) for o, u, v, n, uv in faces for i in (-1, 1) for j in (-1, 1)])
    lo = pts.min(0)
    hi = pts.max(0)
    s = min(1370 / (hi[0] - lo[0]), 1130 / (hi[1] - lo[1]))
    off = np.array([720 - s * (hi[0] + lo[0]) / 2, 1175 - s * hi[1], 0])
    size = (1600, 1440)
    if scale is not None:
        s = scale * 2
        off = np.array([720 - s * (hi[0] + lo[0]) / 2, 1360, 0])
    z = np.full(size, 1e5)
    rgb = np.zeros(size + (4,), np.uint8)
    for o, u, v, n, uv in faces:
        normal = cam @ n
        if normal[2] > -0.001:
            continue
        O = cam @ o * s + off
        U = cam @ u * s
        V = cam @ v * s
        r = abs(U) + abs(V)
        x, y, _ = np.floor(O - r).astype(int)
        X, Y, _ = np.ceil(O + r).astype(int)
        yy, xx = np.mgrid[y:Y, x:X]
        dx = xx - O[0]
        dy = yy - O[1]
        det = U[0] * V[1] - U[1] * V[0]
        a = (dx * V[1] - dy * V[0]) / det
        b = (dy * U[0] - dx * U[1]) / det
        depth = O[2] + U[2] * a + V[2] * b
        hit = (abs(a) <= 1) & (abs(b) <= 1) & (depth < z[y:Y, x:X])
        i, j = yy[hit], xx[hit]
        z[i, j] = depth[hit]
        l, t, h, w = uv
        col = atlas[
            np.minimum(w - 1, (t + (b[hit] + 1) * (w - t) / 2).astype(int)),
            np.minimum(h - 1, (l + (a[hit] + 1) * (h - l) / 2).astype(int)),
        ]
        key = max(0, normal @ [-0.52, -0.67, -0.54])
        rim = max(0, normal @ [0.87, -0.48, 0.13])
        light = (
            np.array([0.43, 0.46, 0.55])
            + key * np.array([0.96, 0.88, 0.73])
            + rim * np.array([0.54, 0.73, 1.02])
        )
        glow = atlas.shape[0] == 64 and ((t >= 32 and l // 32 == 3) or (t < 32 and l // 32 == 7))
        rgb[i, j, :3] = np.clip(col * (1.22 if glow else light), 0, 255)
        rgb[i, j, 3] = 255
    # short-range contact shading
    ao = np.zeros(size, np.float32)
    for step in (6, 18, 42):
        for axis in [0, 1]:
            for sign in [-1, 1]:
                d = z - np.roll(z, step * sign, axis)
                ao += ((d > step * 0.76) & (d < 210)) * 0.055
    shade = Image.fromarray((ao * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5))
    rgb[:, :, :3] = (rgb[:, :, :3] * (1 - np.asarray(shade)[:, :, None] / 255)).astype("uint8")
    return Image.fromarray(rgb).resize((720, 800), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    from proof import plates

    plates()
