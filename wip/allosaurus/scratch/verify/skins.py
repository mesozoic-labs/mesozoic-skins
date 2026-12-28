"""Read, write and pose MuJoCo skins. Shared by the checks in this folder."""
import struct
from pathlib import Path

import mujoco
import numpy as np


class Skin:
    """One skin: v and f as bound, uv, the bones' names, their bind frames and w, one row per vertex, one column per bone."""

    def __init__(self, name, v, f, uv, bones, at, turned, w):
        self.name, self.v, self.f, self.uv, self.bones = name, v, f, uv, bones
        self.at, self.turned, self.w = at, turned, w


def read_skn(path):
    raw = Path(path).read_bytes()
    nv, nt, nf, nb = struct.unpack_from("<4i", raw, 0)
    at = 16
    v = np.frombuffer(raw, "<f4", 3 * nv, at).reshape(-1, 3).astype(float); at += 12 * nv
    uv = np.frombuffer(raw, "<f4", 2 * nt, at).reshape(-1, 2); at += 8 * nt
    f = np.frombuffer(raw, "<i4", 3 * nf, at).reshape(-1, 3).astype(np.int64); at += 12 * nf
    names, place, turned, w = [], np.empty((nb, 3)), np.empty((nb, 4)), np.zeros((nv, nb), np.float32)
    for i in range(nb):
        names.append(raw[at : at + 40].split(b"\0")[0].decode()); at += 40
        frame = np.frombuffer(raw, "<f4", 7, at); at += 28
        place[i], turned[i] = frame[:3], frame[3:]
        n = struct.unpack_from("<i", raw, at)[0]; at += 4
        ids = np.frombuffer(raw, "<i4", n, at); at += 4 * n
        w[ids, i] = np.frombuffer(raw, "<f4", n, at); at += 4 * n
    if at != len(raw):
        raise ValueError(f"{path}: {len(raw) - at} bytes too many")
    return Skin(Path(path).stem, v, f, uv, names, place, turned, w)


def write_skn(path, v, f, w, names, at, turned, uv=None):
    """w has one column per name. uv has one row per vertex."""
    used = np.flatnonzero((w > 0).any(0))
    with open(path, "wb") as out:
        out.write(struct.pack("<4i", len(v), 0 if uv is None else len(uv), len(f), len(used)))
        out.write(np.ascontiguousarray(v, "<f4").tobytes())
        if uv is not None:
            out.write(np.ascontiguousarray(uv, "<f4").tobytes())
        out.write(np.ascontiguousarray(f, "<i4").tobytes())
        for i in used:
            ids = np.flatnonzero(w[:, i] > 0)
            out.write(struct.pack("<40s7fi", names[i].encode(), *at[i], *turned[i], len(ids)))
            out.write(ids.astype("<i4").tobytes())
            out.write(w[ids, i].astype("<f4").tobytes())


def moves(skin, model, data):
    """The turn and shift of every bone of the skin since it was bound: arrays (bones, 3, 3) and (bones, 3)."""
    r, t = np.empty((len(skin.bones), 3, 3)), np.empty((len(skin.bones), 3))
    r0 = np.empty(9)
    for i, name in enumerate(skin.bones):
        b = model.body(name).id
        mujoco.mju_quat2Mat(r0, skin.turned[i])
        r[i] = data.xmat[b].reshape(3, 3) @ r0.reshape(3, 3).T
        t[i] = data.xpos[b] - r[i] @ skin.at[i]
    return r, t


def posed(skin, model, data, ids=None):
    """Where the vertices are now, moved with their bones as MuJoCo and Blender do it. ids picks some of them."""
    r, t = moves(skin, model, data)
    v, w = (skin.v, skin.w) if ids is None else (skin.v[ids], skin.w[ids])
    m = (w @ np.concatenate([r.reshape(-1, 9), t], axis=1).astype(np.float32)).astype(float)
    return np.einsum("nij,nj->ni", m[:, :9].reshape(-1, 3, 3), v) + m[:, 9:]


def load(folder):
    """The model and all its skins, in the order of skin.json."""
    import json

    folder = Path(folder)
    model = mujoco.MjModel.from_xml_path(str(folder / "adult.xml"))
    entries = json.loads((folder / "demo_skin/skin.json").read_text())["skins"]
    skins = [read_skn(folder / "demo_skin" / e["file"]) for e in entries]
    for skin, e in zip(skins, entries):
        skin.name = e["name"]
    return model, skins


def below(model, body):
    """The numbers of a body and all bodies that hang on it."""
    root = model.body(body).id if isinstance(body, str) else body
    out = {root}
    for i in range(root + 1, model.nbody):
        if model.body_parentid[i] in out:
            out.add(i)
    return out


def opened(q):
    """A recording without its last pose, if that is the first one again, one loop farther on, as the website needs it.
    And that way in meters, or None if the recording ends one step earlier."""
    if len(q) > 2 and np.abs(q[-1, 1:] - q[0, 1:]).max() < 1e-9 and np.abs(q[-2, 1:] - q[0, 1:]).max() > 1e-9:
        return q[:-1], q[-1, :3] - q[0, :3]
    return q, None


def motion(folder):
    """(qpos, seconds between frames) of the recorded motion beside a model."""
    path = next(iter(sorted(Path(folder).glob("*.npz"))))
    with np.load(path) as f:
        return opened(f["qpos"])[0], float(f["times"][1] - f["times"][0])
