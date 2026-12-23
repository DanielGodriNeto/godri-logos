# -*- coding: utf-8 -*-
"""Koi de 45 graus: corpo de largura fixa, eixo so em 0, 45 e 90, cabeca em dois degraus, cauda em V."""
import numpy as np
from PIL import Image, ImageDraw

SS = 8  # amostra o centro de cada pixel


def raster(polys, shape):
    im = Image.new('L', (shape[1] * SS, shape[0] * SS), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([(x * SS, y * SS) for x, y in p], fill=255)
    return np.array(im)[SS // 2::SS, SS // 2::SS] > 127


def koi45(pts, small, patches, shape, fin=9.0):
    """pts: eixo da cabeca ate a ponta da cauda. patches: posicoes (0..1) das faixas vazadas; fin: onde nascem as nadadeiras."""
    hw = 3.0 if small else 5.5
    tail, neck = (4.0, 1.0) if small else (8.0, 2.0)
    P = np.array(pts, float)
    seg = np.diff(P, axis=0)
    ln = np.hypot(*seg.T)
    u = seg / ln[:, None]
    nr = np.c_[-u[:, 1], u[:, 0]]
    cum = np.r_[0, np.cumsum(ln)]
    total = cum[-1]

    def at(s, d):
        i = int(np.clip(np.searchsorted(cum, s, side='right') - 1, 0, len(u) - 1))
        return P[i] + u[i] * (s - cum[i]) + nr[i] * d

    def miter(i, d):
        return P[i] + (nr[i - 1] + nr[i]) / (1 + nr[i - 1] @ nr[i]) * d

    chamfer = [(0, hw - 1.5), (1.0, hw - .7), (2.0, hw)] if small else [(0, hw - 3), (1, hw - 1), (3, hw)]
    root = total - tail
    sides = []
    for sign in (1, -1):
        side = [at(s, sign * d) for s, d in chamfer]
        side += [miter(i, sign * hw) for i in range(1, len(u)) if cum[i] < root - 2 * neck]
        side += [at(root - neck, sign * hw * .8), at(root, sign * neck), at(total, sign * hw)]
        sides.append(side)
    body = sides[0] + [at(total - (2.0 if small else 4.0), 0)] + sides[1][::-1]
    polys = [body]
    if not small:  # duas nadadeiras
        for sign in (1, -1):
            polys.append([at(fin, sign * (hw - .5)), at(fin + 4, sign * (hw + 3)), at(fin + 7, sign * (hw + 3)),
                          at(fin + 6, sign * (hw - .5))])
    ink = raster(polys, shape)
    holes = []
    half, edge = (1.0, 1.0) if small else (2.5, 2.0)
    for t in patches:
        s = t * total
        holes.append([at(s - half, hw - edge), at(s + half, hw - edge), at(s + half, edge - hw),
                      at(s - half, edge - hw)])
    if holes:
        ink &= ~raster(holes, shape)
    if not small:  # olhos quadrados, sem girar
        for sign in (1, -1):
            x, y = np.rint(at(4, sign * 2.3)).astype(int)
            ink[y - 1:y + 1, x - 1:x + 1] = False
    return ink
