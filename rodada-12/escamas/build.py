# -*- coding: utf-8 -*-
"""v12, tema escamas: E1 a E5. Uso: python -B build.py"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rodada-11'))
import cv2, numpy as np
from PIL import Image

import build_v11 as B
from motor import FG, N3, VERM, gmark, koiletter, letter, paint, row, stamp

K = np.ones((3, 3), np.uint8)


def erode(m, n):
    return cv2.erode(np.pad(m.astype(np.uint8), 1), K, iterations=n)[1:-1, 1:-1] > 0


def dilate(m, n):
    return cv2.dilate(m.astype(np.uint8), K, iterations=n) > 0


def shape(rows):
    return np.array([[c == '#' for c in line] for line in rows])


def punch(m, hole, inside, px, py, off):
    """Abre `hole` em fileiras alternadas, so onde o desenho cabe inteiro em `inside`."""
    h, w = hole.shape
    out = m.copy()
    for r, y in enumerate(range(0, m.shape[0] - h + 1, py)):
        for x in range(-px + (off if r % 2 else 0), m.shape[1], px):
            if x >= 0 and x + w <= m.shape[1] and inside[y:y + h, x:x + w][hole].all():
                out[y:y + h, x:x + w][hole] = False
    return out


def centred(m, hole, y):
    """Um furo no meio de cada haste que a linha `y` atravessa (formato pequeno)."""
    out = m.copy()
    h, w = hole.shape
    edge = np.flatnonzero(np.diff(np.r_[0, m[y + h - 1].astype(int), 0]))
    for a, b in zip(edge[::2], edge[1::2]):
        if b - a >= w + 2:
            x = (a + b - w) // 2
            out[y:y + h, x:x + w][hole] = False
    return out


def join(g, ls, gap_g, gap):
    return row([paint(g)] + [paint(m, FG) for m in ls], [gap_g] + [gap] * (len(ls) - 1))


def chamfer(ch, H, w, W):
    """Letra pesada de cantos cortados a 45 graus, traco w."""
    c = round(w * .75)
    m = np.zeros((H, W if ch != 'I' else w), np.uint8)

    def octa(x0, y0, x1, y1, cl, cr, v=1):
        pts = [(x0 + cl, y0), (x1 - cr, y0), (x1, y0 + cr), (x1, y1 - cr), (x1 - cr, y1),
               (x0 + cl, y1), (x0, y1 - cl), (x0, y0 + cl)]
        cv2.fillPoly(m, [np.array(pts, np.int32)], v)

    R, Bt = m.shape[1] - 1, H - 1
    if ch == 'I':
        m[:] = 1
    elif ch == 'O':
        octa(0, 0, R, Bt, c, c)
        octa(w, w, R - w, Bt - w, 3, 3, 0)
    elif ch == 'D':
        octa(0, 0, R, Bt, 0, c + 3)
        octa(w, w, R - w, Bt - w, 0, 4, 0)
    else:
        mid = round(H * .62)
        octa(0, 0, R, mid, 0, c)
        octa(w, w - 1, R - w, mid - w + 1, 0, 3, 0)
        m[:, :w] = 1
        x = round(m.shape[1] * .32)
        cv2.fillPoly(m, [np.array([(x, mid - 3), (x + w, mid - 3), (R, Bt), (R - w, Bt)], np.int32)], 1)
    return m > 0


# ---------------------------------------------------------------- E1 uroko
def uroko(small):
    g = gmark(small)
    ls = []
    for ch in 'ODRI':
        m = chamfer(ch, 30, 8, 22) if small else chamfer(ch, 48, 13, 37)
        if small:
            tri = shape(('..#..', '.###.', '#####'))
            m = centred(m, tri, 14)
        else:
            tri = shape(('...#...', '..###..', '.#####.', '#######'))
            m = punch(m, tri, erode(m, 2), 8, 6, 4)
        ls.append(m)
    return join(g, ls, 3 if small else 7, 2 if small else 5)


# ---------------------------------------------------------------- E2 ginrin
def ginrin(small):
    g = gmark(small)
    ls = []
    for ch in 'ODRI':
        m = letter(ch, 30, 9) if small else letter(ch, 48, 14)
        band = np.zeros_like(m)
        if small:
            band[12:16] = True
            m = punch(m, shape(('#.#', '.#.')), erode(m, 1) & band, 4, 3, 2)
        else:
            band[2:18] = True  # o dorso: escamas encostadas, como malha
            u = shape(('#....#', '.#..#.', '..##..'))
            m = punch(m, u, erode(m, 2) & band, 6, 4, 3)
        ls.append(m)
    return join(g, ls, 3 if small else 7, 2 if small else 6)


# ---------------------------------------------------------------- E3 sashiko
def dashes(paths, size, width, on=5, off=3):
    """Alinhavo: tracos regulares ao longo de cada caminho."""
    out = np.zeros(size, np.uint8)
    for pts in paths:
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
            dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        dense.append(pts[-1])
        run = max(1, round((len(dense) + off) / (on + off)))
        step = (len(dense) + off) / run  # comeca e termina em traco inteiro
        for i, (x, y) in enumerate(dense):
            if i % step < step - off:
                cx, cy = int(x + .5) - width // 2, int(y + .5) - width // 2
                out[cy:cy + width, cx:cx + width] = 1
    return out > 0


def axis(ch, m, t):
    """Linha do meio do traco, a `t` px da borda."""
    H, W = m.shape
    if ch in 'OD':
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        full = np.zeros((H, W), np.uint8)
        cv2.drawContours(full, cs, -1, 1, -1)
        cs, _ = cv2.findContours(erode(full > 0, t).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        pts = [tuple(int(v) for v in p) for p in cv2.approxPolyDP(cs[0], 1.0, True)[:, 0, :]]
        return [pts + pts[:1]]
    if ch == 'I':
        return [[(W // 2, t), (W // 2, H - 1 - t)]]
    mid = round(H * .58)
    bowl = [(t, t), (W - t - 7, t), (W - t - 2, t + 5), (W - t - 2, mid - 8), (W - t - 7, mid - 3), (t + 9, mid - 3)]
    return [[(t, H - 1 - t), (t, t + 8)], bowl, [(round(W * .52), mid + 4), (W - t - 1, H - 1 - t)]]


def sashiko(small):
    """Letras cheias, como o tecido, atravessadas pelo ponto corrido."""
    g = gmark(small)
    ls = []
    for ch in 'ODRI':
        if small:
            m = letter(ch, 30, 9)
            ls.append(m & ~dashes(axis(ch, m, 4), m.shape, 1, 2, 2))
        else:
            m = letter(ch, 48, 15)
            ls.append(m & ~dashes(axis(ch, m, 7), m.shape, 3, 5, 4))
    return join(g, ls, 3 if small else 7, 2 if small else 5)


# ---------------------------------------------------------------- E4 telhado
def telhado(small):
    g = gmark(small)
    ls = []
    for ch in 'ODRI':
        if small:
            m = letter(ch, 30, 9)
            off = [0, 1, 2, 2, 1, 0]  # uma so fiada de meias-luas, no meio
            keep = np.array([[y != 15 + off[x % 6] for x in range(m.shape[1])] for y in range(30)])
        else:
            m = chamfer(ch, 48, 12, 38)
            off = [0, 2, 3, 3, 3, 3, 2, 0]
            keep = np.array([[y - off[x % 8] < 0 or (y - off[x % 8]) % 12 < 10 for x in range(m.shape[1])]
                             for y in range(48)])
            keep &= np.array([[y < 45 + off[x % 8] for x in range(m.shape[1])] for y in range(48)])
        ls.append(m & keep)
    return join(g, ls, 3 if small else 7, 2 if small else 5)


# ---------------------------------------------------------------- E5 matsuba
def koi_ogon(small, ch):
    """Letra de koi de cor cheia: mesmo desenho, sem as manchas."""
    base = N3['LET'][ch]
    N3['LET'][ch] = [dict(s, kind='ogon') for s in base]
    koiletter.cache_clear()
    try:
        return koiletter(small, ch)
    finally:
        N3['LET'][ch] = base
        koiletter.cache_clear()


def needles(m, step, size, depth):
    """Pontos neutros (um por escama) no miolo do corpo; nada e apagado do peixe."""
    core = erode(m, depth)
    dist = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 3)
    dots = np.zeros_like(m)
    for r, y in enumerate(range(0, m.shape[0] - size + 1, step - 1)):
        for x in range((r % 2) * (step // 2), m.shape[1] - size + 1, step):
            if core[y:y + size, x:x + size].all() and dist[y, x] >= depth:
                dots[y:y + size, x:x + size] = True
    return dots


def matsuba(small):
    ls = [gmark(small)] + [koi_ogon(small, c) for c in 'ODRI']
    out = []
    for m in ls:
        p = paint(m)
        if m is not ls[0]:  # o G da base fica intocado
            p[needles(m, 5, 1, 1) if small else needles(m, 5, 2, 1)] = FG
        out.append(p)
    return row(out, 2 if small else 5)


CONCEPTS = [
    ('E1-uroko', 'E1. Uroko, o triângulo', uroko), ('E2-ginrin', 'E2. Gin-rin, escama de prata', ginrin),
    ('E3-sashiko', 'E3. Sashiko', sashiko), ('E4-telhado', 'E4. Telhado em escama', telhado),
    ('E5-matsuba', 'E5. Matsuba', matsuba),
]


def build(concepts, folder):
    B.HERE = folder
    sheet = Image.new('RGB', (1960, 1500), '#777777')
    for j, (stem, name, make) in enumerate(concepts):
        big, small = make(False), B.pad40(make(True))
        print(stem, 'grande', big.shape[::-1], '40px', small.shape[::-1])
        assert big.shape[0] <= 70 and big.shape[1] <= 320, (stem, big.shape)
        B.export(stem, big, small)
        code, title = name.split('. ', 1)
        sheet.paste(B.sheet_row(code, title, big, small), (0, 300 * j))
    sheet.save(os.path.join(folder, 'prancha.png'))


if __name__ == '__main__':
    build(CONCEPTS, HERE)
