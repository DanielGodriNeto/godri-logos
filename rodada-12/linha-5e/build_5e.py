# -*- coding: utf-8 -*-
"""Linha 5E: GODRI inteiro em koi. Uso: python -B build_5e.py [pasta de saida]"""
import os, sys
sys.dont_write_bytecode = True
import cv2
import numpy as np
from scipy import ndimage
from koi import HERE, OFF, E, SPECS, apart, box, crop, fish, fishes, g_letter, scale
from angular import koi45
from saida import export

RED, FG = 1, 2
SQ = np.ones((3, 3), bool)


def word(small, letters, gap=None):
    gap = gap or (2 if small else 5)
    return np.concatenate([np.pad(l, ((0, 0), (gap if i else 0, 0))) for i, l in enumerate(letters)], 1)


def paint(small, parts, need=None):
    """parts = [(silhueta, tinta, cor)] de uma letra."""
    x = box(small, [p[0] for p in parts], need)
    out = np.zeros(parts[0][0].shape, np.uint8)
    for _, ink, col in parts:
        out[ink] = col
    return crop(small, out, x)


def band(t, rt, rv=1.5, v=0.0, ang=0.0):
    """Mancha que atravessa o corpo, de borda reta."""
    return (t, v, rt, rv, ang, 0.0)


# ---------------------------------------------------------------- K1: kohaku de verdade
def contour(sil, ink, small):
    """Corpo vazado: contorno + as manchas (o que o peixe de base deixa oco)."""
    edge = sil & ~ndimage.binary_erosion(sil, SQ, iterations=1 if small else 2)
    return edge | (sil & ~ink)


def k1(small):
    g = g_letter(small)
    lab, n = ndimage.label(g, SQ)
    areas = ndimage.sum(g, lab, range(1, n + 1))
    main = lab == 1 + int(np.argmax(areas))
    full = ndimage.binary_fill_holes(main)
    gk = contour(full, main, small) | ndimage.binary_fill_holes(g & ~main)
    solid = [band(.5, .7, 2.0)]
    pats = {'O': ([band(.34, .09), band(.70, .09)],) * 2,
            'D': (solid, [band(.30, .10), band(.68, .11)]),
            'R': ([band(.34, .09), band(.68, .09)], [band(.30, .08), band(.86, .17)]),
            'I': ([band(.30, .07), band(.58, .08), band(.85, .06)] if not small else [band(.36, .09), band(.72, .09)],)}
    out = [gk.astype(np.uint8)]
    for ch in 'ODRI':
        fs = [fish(small, patches=p, **dict(q, r=q['r'] + .6)) for q, p in zip(SPECS[ch], pats[ch])]
        out.append(paint(small, [(s, contour(s, m, small), RED) for s, m in fs]))
    return word(small, out)


# ---------------------------------------------------------------- K2: duas tintas
def k2(small):
    g = g_letter(small)
    lab, n = ndimage.label(g, SQ)
    main = lab == 1 + int(np.argmax(ndimage.sum(g, lab, range(1, n + 1))))
    gk = np.where(main, RED, np.where(ndimage.binary_fill_holes(g & ~main), FG, 0)).astype(np.uint8)
    # olho do peixe pequeno
    gk[g_eye(g, main)] = 0
    pat = [band(.36, .09), band(.66, .10)]
    cols = {'O': (RED, FG), 'D': (FG, RED), 'R': (FG, RED), 'I': (FG,)}
    out = [gk]
    for ch in 'ODRI':
        fs = fishes(small, ch, [pat if c == RED else () for c in cols[ch]])
        out.append(paint(small, [(s, m, c) for (s, m), c in zip(fs, cols[ch])]))
    return word(small, out)


def g_eye(g, main):
    """Furos pequenos (ate 4 px) do peixe pequeno do G: os olhos."""
    small_fish = g & ~main
    holes = ndimage.binary_fill_holes(small_fish) & ~small_fish
    lab, n = ndimage.label(holes)
    sizes = ndimage.sum(holes, lab, range(1, n + 1))
    return np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s <= 4])


# ---------------------------------------------------------------- K3: cinco variedades
def inazuma(small, spec, sil, t0=.24, t1=.9):
    """Faixa em zigue-zague correndo pelo dorso do koi."""
    k = scale(small)
    pts = np.array(E.catmull(spec['pts'], 60))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    zig = []
    n = 3 if small else 5
    for i, t in enumerate(np.linspace(t0, t1, n)):
        j = int(np.searchsorted(d, t * d[-1]).clip(1, len(pts) - 2))
        tx, ty = pts[j + 1] - pts[j - 1]
        nx, ny = -ty / np.hypot(tx, ty), tx / np.hypot(tx, ty)
        s = spec['r'] * .62 * (1 if i % 2 else -1)
        zig.append(((pts[j][0] + nx * s) * k + OFF, (pts[j][1] + ny * s) * k + OFF))
    line = np.zeros(sil.shape, np.uint8)
    cv2.polylines(line, [np.rint(zig).astype(np.int32)], False, 1, 2 if small else 3, cv2.LINE_8)
    return line.astype(bool) & ndimage.binary_erosion(sil, SQ)


def k3(small):
    nidan = [band(.45, .17, 1.15)] if small else [band(.37, .11, 1.2), band(.70, .11, 1.2)]
    stem3 = [band(.50, .12, 1.15)] if small else [band(.31, .065, 1.2), band(.53, .065, 1.2), band(.74, .065, 1.2)]
    out = [g_letter(small).astype(np.uint8)]
    for ch, pats in (('O', (nidan, nidan)), ('D', ((), ())), ('R', (stem3, [band(.50, .09, 1.2)])), ('I', ((),))):
        fs = fishes(small, ch, pats)
        if ch == 'D':
            s, m = fs[1]
            fs[1] = (s, m & ~inazuma(small, SPECS['D'][1], s))
        out.append(paint(small, [(s, m, RED) for s, m in fs]))
    return word(small, out)


# ---------------------------------------------------------------- K4: koi de 45 graus
K4 = {'G': (46, [([(37, 11), (31.5, 5.5), (16, 5.5), (5.5, 16), (5.5, 40), (16, 50.5), (30, 50.5), (40.5, 40),
                  (40.5, 30.5), (21, 30.5)], (.15, .375, .625))]),
      'O': (44, [([(21, 5.5), (16, 5.5), (5.5, 16), (5.5, 40), (16, 50.5), (21, 50.5)], (.38, .62)),
                 ([(23, 5.5), (28, 5.5), (38.5, 16), (38.5, 40), (28, 50.5), (23, 50.5)], (.38, .62))]),
      'D': (43, [([(5.5, 0), (5.5, 56)], (.34, .72), 24),
                 ([(13, 5.5), (27, 5.5), (37.5, 16), (37.5, 40), (27, 50.5), (13, 50.5)], (.50,))]),
      'R': (47, [([(5.5, 0), (5.5, 56)], (.40, .66), 13),
                 ([(13, 5.5), (25, 5.5), (33.5, 14), (33.5, 19), (23.5, 29), (44, 49.5)], (.24, .72), 30)]),
      'I': (11, [([(5.5, 0), (5.5, 56)], (.40, .66))])}


def k4(small):
    def m(c):
        return 3 + (c - 5.5) * 2 / 3 if small else c

    h = 36 if small else 56
    out = []
    for ch, (w, specs) in K4.items():
        pad = 0 if small else 4
        shape = (h, int(m(w - 5.5) + (3 if small else 5.5) + .99) + 2 * pad)
        parts = [koi45([(m(x) + pad, m(y)) for x, y in pts], small, pats[:1] if small else pats, shape, *fin)
                 for pts, pats, *fin in specs]
        for i, a_ in enumerate(parts):
            for b_ in parts[i + 1:]:
                if not apart(a_, b_, 1 if small else 2):
                    print('encostados', ch, small)
        u = np.logical_or.reduce(parts)
        xs = np.nonzero(u.any(0))[0]
        out.append(u[:, xs[0]:xs[-1] + 1].astype(np.uint8))
    return word(small, out, 2 if small else 5)


# ---------------------------------------------------------------- K5: grande e pequeno
def k5(small):
    big = [band(.34, .09, 1.2), band(.66, .10, 1.2)]
    eye = not small
    r_big = 4.8
    letters = {
        'O': [dict(pts=[(32, 11), (39.5, 18), (41, 29), (38.5, 40), (31, 48), (20, 49.5), (11, 45), (6.8, 39),
                        (6, 33)], r=6.2, L=8, seed=5, pec=4.5),
              dict(pts=[(7.5, 19), (10.5, 11), (16, 6.5), (22.5, 5.2)], r=4.8, L=5.5, seed=6, pec=2.5)],
        'D': [dict(SPECS['D'][1], pts=[(17, 6.5), (27, 7), (35, 15), (37, 28), (34.5, 40), (28, 46.5), (21, 48)],
                   r=6.6, L=9),
              dict(pts=[(5, 6), (5.3, 19), (4.8, 33), (5, 45)], r=4.6, L=8, seed=3, pec=2.5)],
        'R': [dict(pts=[(17, 29.5), (26, 28), (32.5, 21), (31.5, 11), (24, 6), (13, 6), (7, 10), (5.8, 20),
                        (6, 34), (6, 47)], r=r_big, L=8.5, seed=9, pec=4),
              dict(pts=[(23.5, 40.5) if small else (21.8, 38.6), (28.5, 43.5), (33.5, 47)], r=4.6, L=8, seed=8, pec=3)],
        'I': [dict(pts=[(9, 7), (9.4, 19), (8.6, 33), (9, 45.5)], r=7.0, L=9.5, seed=11, pec=5.5)]}
    out = [g_letter(small).astype(np.uint8)]
    for ch, specs in letters.items():
        parts = []
        for i, s in enumerate(specs):
            sil, ink = fish(small, patches=big if i == 0 else (), **s)
            parts.append((sil, ink, RED))
        out.append(paint(small, parts))
    return word(small, out)


ITEMS = [('K1', 'kohaku-vazado', 'Kohaku de verdade', k1),
         ('K2', 'duas-tintas', 'Duas tintas', k2),
         ('K3', 'variedades', 'Cinco variedades', k3),
         ('K4', 'angulos', 'Koi de 45 graus', k4),
         ('K5', 'grande-pequeno', 'Grande e pequeno', k5)]

if __name__ == '__main__':
    export(sys.argv[1] if len(sys.argv) > 1 else HERE, ITEMS)
