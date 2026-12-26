"""Fit the eight already modelled bronze ferrules to the cast antler for camera 13.
Positions in the base mesh are in metres. All dimensions below are in mm.
"""

import hashlib

import numpy as np

mesh_name = "D01　梅花公鹿 · 八叉鹿角及角端铜眼"
key_name = "角泉 · 内收铜套"
vertex_fp = "c11dff9eb3733d4e3f2d7a221333dd82706fe1415d2a09da8359f84eb3c40f88"
loop_fp = "ca23b84be7b588d85a94e5611e90832638be425ca0b43dc82b8085013861b6c8"
tips = np.array(
    [[0.969, 0.14, 2.593], [0.714, 0.365, 2.815], [0.526, 0.73, 2.918], [0.264, 0.55, 3.035]]
)
directions = np.array(
    [[0.31, 0.298, 1], [0.135, 0.225, 1], [-0.136, 0.313, 1], [-0.311, 0.225, 1]], dtype=float
)
directions /= np.linalg.norm(directions, axis=1)[:, None]
index = [
    (-1, 0, 3952, 4377),
    (-1, 1, 5288, 5645),
    (-1, 2, 6421, 6778),
    (-1, 3, 0, 902),
    (1, 0, 13409, 13834),
    (1, 1, 14715, 15072),
    (1, 2, 15843, 16200),
    (1, 3, 9442, 10344),
]


def digest(x):
    return hashlib.sha256(x.tobytes()).hexdigest()


def unit(x):
    return x / np.linalg.norm(x)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def parts(faces, n):
    edges = np.column_stack((faces.ravel(), np.roll(faces, 1, axis=1).ravel()))
    roots = np.arange(n, dtype=np.int32)
    for k in range(100):
        z = roots.copy()
        np.minimum.at(roots, edges[:, 0], z[edges[:, 1]])
        np.minimum.at(roots, edges[:, 1], z[edges[:, 0]])
        roots = roots[roots]
        if np.array_equal(z, roots):
            return roots
    raise RuntimeError("Mesh grouping")


def sections(points, faces, z, n=180):
    """Triangle-plane contours intersected by n radial half-rays. Measure the outer metal cross section."""
    p = points[faces]
    cross = (p[:, :, 2].min(axis=1) < z) & (p[:, :, 2].max(axis=1) > z)
    t = p[cross]
    tri = np.concatenate([t[:, [0, 1, 2]], t[:, [2, 3, 0]]])
    a = tri
    b = np.roll(a, 1, axis=1)
    sel = (a[:, :, 2] < z) != (b[:, :, 2] < z)
    a = a[sel]
    b = b[sel]
    t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
    line = (a[:, :2] + (b - a)[:, :2] * t[:, None]).reshape(-1, 2, 2)
    ang = np.arange(n) * (2.0 * np.pi / n) + 0.00137
    ray = np.stack((np.cos(ang), np.sin(ang)))
    perp = np.stack((-np.sin(ang), np.cos(ang)))
    y = line @ perp
    x = line @ ray
    meet = (y[:, 0] < 0) != (y[:, 1] < 0)
    s = np.divide(y[:, 0], y[:, 0] - y[:, 1], out=np.zeros_like(y[:, 0]), where=meet)
    dist = np.where(meet, x[:, 0] + s * (x[:, 1] - x[:, 0]), -1.0)
    reach = dist.max(0)
    assert np.all(reach > 0), (z, reach.min(), reach.max())
    return reach


def fix(co, faces):
    assert co.shape == (72472, 3) and digest(co.astype("f")) == vertex_fp
    assert faces.shape == (72040, 4) and digest(faces.astype("i")) == loop_fp
    roots = parts(faces, len(co))
    orig = co.astype("d")
    out = orig.copy()
    checks = []
    for side, k, body, nozzle in index:
        sign = np.array([1, side, 1.0])
        q = tips[k] * sign
        axis = directions[k] * sign
        u = unit(np.cross(axis, [0.0, 1.0, 0.0]))
        v = np.cross(axis, u)
        mat = np.stack((u, v, -axis)).T
        shell = np.where(roots == nozzle)[0]
        skin = np.where(roots == body)[0]
        assert len(shell) == 560 and len(skin) in (1668, 1396, 3566)
        p = (orig[shell] - q) @ mat * 1000
        z = p[:, 2]
        r = np.linalg.norm(p[:, :2], axis=1)
        seat = z > 50.5
        assert int(seat.sum()) == 40 and np.ptp(r[seat]) < 0.005
        orig_z = float(z[seat].mean())
        orig_radius = float(r[seat].max())

        def bounds(x, depth, diam_radius, q=q, mat=mat, body=body, nozzle=nozzle):
            xyz = (x - q) @ mat * 1000
            reach = sections(xyz, faces[roots[faces[:, 0]] == body], depth)
            ferrule = sections(xyz, faces[roots[faces[:, 0]] == nozzle], depth - 0.001)
            margin = reach - ferrule
            return {
                "z": round(depth, 4),
                "radius": round(diam_radius, 4),
                "min_cover": round(float(margin.min()), 4),
                "max_cover": round(float(margin.max()), 4),
                "protruding": int((margin < 0).sum()),
                "rays": len(reach),
            }

        initial = bounds(orig, orig_z, orig_radius)
        # Keep the polished lip, the bore opening and water axis fixed. Replace the buried straight end
        # with a short tapered seat. Its inner and outer wall rows retain their order and positive thickness.
        y = p.copy()
        for anchor, dep, rr in [
            (50.93, 38.40, 16.25),
            (49.00, 37.10, 15.10),
            (41.09, 34.15, 13.74),
            (29.4, 29.4, 17.25),
        ]:
            mask = np.abs(z - anchor) < 0.15
            assert int(mask.sum()) == 40
            y[mask, :2] *= (rr / r[mask])[:, None]
            y[mask, 2] = dep
        changed = np.where(np.max(abs(y - p), axis=1) > 1.0e-5)[0]
        out[shell[changed]] = q + 0.001 * y[changed] @ mat.T
        zmax = float(np.max(abs(out[shell[z < 12.5]] - orig[shell[z < 12.5]])))
        assert zmax == 0.0
        # Shape a short seating surface on the existing cast, easing out into the natural tine.
        a = (orig[skin] - q) @ mat * 1000
        dep = a[:, 2]
        dist = np.linalg.norm(a[:, :2], axis=1)
        control = (dep >= 4.0) & (dep < 44.0) & (dist > 11.5) & (dist < 24.0)
        local = a[control].copy()
        a0 = dep[control]
        r0 = dist[control]
        w = (1.0 - smoothstep((a0 - 27.5) / 16.5)) * smoothstep((r0 - 11.5) / 3.7) * 0.945
        target = 16.70 + 0.054 * (a0 - 8.0) + 0.0005 * (a0 - 8.0) ** 2
        # Constrain the short transition to a small fraction of the casting radius.
        local[:, :2] *= (1.0 + w * (target - r0) / r0)[:, None]
        delta = np.linalg.norm(local - a[control], axis=1)
        out[skin[control]] = q + 0.001 * local @ mat.T
        post = bounds(out, 38.4, 16.25)
        keep = roots[faces[:, 0]] == body
        # The visible overlap should progress outward only once along the taper.
        xyz = (out - q) @ mat * 1000
        da = faces[keep]
        db = faces[roots[faces[:, 0]] == nozzle]
        depths = np.linspace(11.85, 38.35, 54)
        overlap = np.stack(
            [sections(xyz, da, depth) - sections(xyz, db, depth) for depth in depths]
        )
        signum = overlap > 0
        assert not signum[0].any() and signum[-1].all()
        changes = (signum[1:] != signum[:-1]).sum(0)
        seam = depths[signum.argmax(0)]
        transition = {
            "levels": len(depths),
            "directions": 180,
            "single_crossings": int((changes == 1).sum()),
            "depth_min": round(float(seam.min()), 3),
            "depth_max": round(float(seam.max()), 3),
        }
        checks.append(
            {
                "side": int(side),
                "tine": int(k + 1),
                "original": initial,
                "adjusted": post,
                "transition": transition,
                "lip_shift_mm": zmax,
                "wall_points": len(changed),
                "cast_points": int(control.sum()),
                "max_cast_shift_mm": round(float(delta.max()), 4),
            }
        )
    out = out.astype("f")

    def normals(q, ind):
        pts = q[faces[:, ind]].astype("d")
        a = pts[:, 1] - pts[:, 0]
        b = pts[:, 2] - pts[:, 0]
        n = np.cross(a, b)
        areas = np.linalg.norm(n, axis=1)
        return n / np.maximum(areas, 1e-15)[:, None], areas

    quality = []
    for ix in ([0, 1, 2], [2, 3, 0]):
        a, x = normals(orig, ix)
        b, y = normals(out, ix)
        dot = (a * b).sum(axis=1)
        changed = abs(x - y) > 1e-14
        quality.append(
            {
                "reversed": int((dot[changed] <= 0).sum()),
                "min_dot": round(float(dot[changed].min()), 6),
                "smallest_ratio": round(float(np.min(y[changed] / x[changed])), 5),
                "smallest_area_mm2": round(float(y[changed].min() * 0.5e6), 5),
            }
        )
    count = int((orig != out).any(1).sum())
    info = {
        "mesh": mesh_name,
        "total": len(out),
        "faces": len(faces),
        "changed": count,
        "units": "mm",
        "initial_fingerprint": vertex_fp,
        "adjusted_fingerprint": digest(out),
        "topology": loop_fp,
        "joints": checks,
        "triangles": quality,
    }
    return out, info


def certify(info):
    assert 0 < info["changed"] < 0.06 * info["total"] and len(info["joints"]) == 8
    assert min(q["adjusted"]["min_cover"] for q in info["joints"]) > 0.5
    assert max(q["max_cast_shift_mm"] for q in info["joints"]) < 3.1
    assert all(q["reversed"] == 0 and q["smallest_ratio"] > 0.2 for q in info["triangles"])
    assert all(q["transition"]["single_crossings"] == 180 for q in info["joints"])
    assert all(q["lip_shift_mm"] == 0 and q["adjusted"]["protruding"] == 0 for q in info["joints"])
