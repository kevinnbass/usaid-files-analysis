"""Plain reader for the Natural Earth 1:110m countries shapefile in build/inputs/naturalearth_lowres (polygons and the .dbf
table), and an Equal Earth projection. No GIS library needed. (The drawing house's own reader, unchanged but for the folder.)"""
import os
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NE = os.path.join(HERE, 'inputs', 'naturalearth_lowres', 'naturalearth_lowres')


def read_dbf(path):
    with open(path, 'rb') as f:
        data = f.read()
    n_rec, hdr_len, rec_len = struct.unpack('<IHH', data[4:12])
    fields, pos = [], 32
    while data[pos] != 0x0D:
        name = data[pos:pos + 11].split(b'\x00')[0].decode('ascii')
        ftype = chr(data[pos + 11])
        flen = data[pos + 16]
        fields.append((name, ftype, flen))
        pos += 32
    recs = []
    for i in range(n_rec):
        off = hdr_len + i * rec_len + 1          # one deletion byte
        rec = {}
        for name, ftype, flen in fields:
            raw = data[off:off + flen].decode('utf-8', errors='replace').strip()
            off += flen
            rec[name] = raw
        recs.append(rec)
    return recs


def read_shp(path):
    """Return a list (one per record) of lists of rings; each ring an (n, 2) array of lon, lat."""
    with open(path, 'rb') as f:
        data = f.read()
    pos, out = 100, []
    while pos < len(data):
        _num, clen = struct.unpack('>II', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + clen * 2]
        pos += 8 + clen * 2
        stype = struct.unpack('<i', body[:4])[0]
        if stype == 0:
            out.append([])
            continue
        if stype not in (5, 15, 25):
            raise ValueError(f'shape type {stype} not handled')
        nparts, npts = struct.unpack('<ii', body[36:44])
        parts = list(struct.unpack(f'<{nparts}i', body[44:44 + 4 * nparts]))
        p0 = 44 + 4 * nparts
        pts = np.frombuffer(body[p0:p0 + 16 * npts], dtype='<f8').reshape(npts, 2)
        rings = []
        for k, s in enumerate(parts):
            e = parts[k + 1] if k + 1 < nparts else npts
            rings.append(pts[s:e].copy())
        out.append(rings)
    return out


def countries():
    """[{name, iso_a3, continent, rings}] for every record."""
    recs = read_dbf(NE + '.dbf')
    shapes = read_shp(NE + '.shp')
    if len(recs) != len(shapes):
        raise ValueError('dbf and shp disagree on the number of records')
    return [dict(r, rings=s) for r, s in zip(recs, shapes)]


# Equal Earth projection (Savric, Patterson, Jenny 2018)
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = np.sqrt(3) / 2


def equal_earth(lon, lat):
    lam = np.radians(lon)
    phi = np.radians(lat)
    th = np.arcsin(M * np.sin(phi))
    th2 = th * th
    th6 = th2 * th2 * th2
    x = 2 * np.sqrt(3) * lam * np.cos(th) / (3 * (9 * A4 * th6 * th2 + 7 * A3 * th6 + 3 * A2 * th2 + A1))
    y = th * (A4 * th6 * th2 + A3 * th6 + A2 * th2 + A1)
    return x, y
