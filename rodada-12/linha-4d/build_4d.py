# -*- coding: utf-8 -*-
"""Linha 4D: G de dois koi vermelho + ODRI neutro. Uso: python -B build_4d.py [pasta de saida]
Caixa: G com 56 px (36 no desenho de 40 px), ODRI com 41 (27)."""
import math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'linha-5e'))
import cv2
import numpy as np
from scipy import ndimage
from koi import N3, gmark
from saida import export
from angular import raster

RED, FG = 1, 2
SQ = np.ones((3, 3), bool)


def lh(small):
    return 27 if small else 41


def letter(ch, small, w):
    return N3['glyph'](ch, 'redonda', lh(small), w)


def trim(m):
    xs = np.nonzero(m.any(0))[0]
    return m[:, xs[0]:xs[-1] + 1]


def word(small, odri, gaps=None, g_gap=None):
    """G vermelho + quatro letras neutras, centradas na altura do G."""
    g = gmark(small)
    h = 36 if small else 56
    parts = [g.astype(np.uint8) * RED] + [m.astype(np.uint8) * FG for m in odri]
    gaps = [g_gap if g_gap is not None else (1 if small else 3)] + (gaps or [2 if small else 4] * 3)
    out = []
    for i, p in enumerate(parts):
        top = (h - p.shape[0]) // 2
        p = np.pad(p, ((top, h - p.shape[0] - top), (gaps[i - 1] if i else 0, 0)))
        out.append(p)
    return np.concatenate(out, 1)


# ---------------------------------------------------------------- D1: sandan
# manchas de borda reta, em fracao da letra; o desenho de 40 px usa uma por letra e duas no O
SANDAN = {'O': [[(-.05, .22), (.40, -.05), (.58, .34), (-.05, .60)], [(.60, .48), (1.05, .36), (1.05, .78), (.68, .72)],
                [(.14, .76), (.50, .66), (.58, 1.05), (.28, 1.05)]],
          'D': [[(.50, -.05), (1.05, .04), (1.05, .42), (.48, .32)], [(.46, .66), (1.05, .56), (1.05, .94), (.60, 1.05)]],
          'R': [[(.54, -.05), (1.05, .00), (1.05, .40), (.48, .36)], [(.44, .66), (.92, .60), (1.08, 1.05), (.58, 1.05)]],
          'I': [[(-.1, .10), (1.1, .18), (1.1, .44), (-.1, .36)], [(-.1, .58), (1.1, .52), (1.1, .82), (-.1, .90)]]}


def d1(small):
    w, keep = (8, 1) if small else (13, 2)
    out = []
    for ch in 'ODRI':
        m = letter(ch, small, w)
        h, mw = m.shape
        core = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=keep,
                         borderType=cv2.BORDER_CONSTANT, borderValue=0).astype(bool)
        cells = SANDAN[ch][:(2 if ch == 'O' else 1)] if small else SANDAN[ch]
        out.append(m & ~(core & raster([[(x * mw, y * h) for x, y in c] for c in cells], m.shape)))
    return word(small, out)


# ---------------------------------------------------------------- D2: koi no vazio
def koi_void(small, H, W):
    """O proprio koi pequeno que mora dentro do G, girado 90 graus (cabeca para cima), sem perder um pixel."""
    lab = ndimage.label(gmark(small), SQ)[0]
    ys, xs = ndimage.find_objects(lab)[1]
    k = np.rot90(lab[ys, xs] == 2, -1)
    v = np.zeros((H, W), bool)
    top, left = (H - k.shape[0]) // 2, (W - k.shape[1]) // 2
    v[top:top + k.shape[0], left:left + k.shape[1]] = k
    return v


def d2(small):
    H = lh(small)
    W = 29 if small else 41
    n = 2.3  # superelipse: um O pesado, um pouco mais cheio que o circulo
    y, x = np.mgrid[0:H, 0:W]
    o = (np.abs((x - (W - 1) / 2) / (W / 2)) ** n + np.abs((y - (H - 1) / 2) / (H / 2)) ** n) <= 1
    o &= ~koi_void(small, H, W)
    return word(small, [o] + [letter(c, small, 5 if small else 9) for c in 'DRI'])


# ---------------------------------------------------------------- D3: edomoji
def cubic(p0, p1, p2, p3, n=16):
    t = np.linspace(0, 1, n)[:, None]
    p = np.array([p0, p1, p2, p3], float)
    return list((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t ** 2 * (1 - t) * p[2] + t ** 3 * p[3])


def shape_(w, h, outer, holes=(), k=1.0):
    """Letra desenhada numa caixa w x h de 41 px; k reduz para o desenho de 40 px."""
    size = (round(h * k), round(w * k))
    m = raster([[(x * k, y * k) for x, y in outer]], size)
    for hole in holes:
        m &= ~raster([[(x * k, y * k) for x, y in hole]], size)
    return m


def oval(x0, y0, x1, y1, r):
    """Retangulo de cantos cheios (curvas em degrau)."""
    a = r * .45
    return (cubic((x0, y0 + r), (x0, y0 + a), (x0 + a, y0), (x0 + r, y0)) +
            cubic((x1 - r, y0), (x1 - a, y0), (x1, y0 + a), (x1, y0 + r)) +
            cubic((x1, y1 - r), (x1, y1 - a), (x1 - a, y1), (x1 - r, y1)) +
            cubic((x0 + r, y1), (x0 + a, y1), (x0, y1 - a), (x0, y1 - r)))


def d3(small):
    k = 27 / 41 if small else 1.0
    o = shape_(37, 41, oval(0, 0, 37, 41, 14), [oval(14, 12, 23, 29, 4)], k)
    # D: barriga pesada embaixo, miolo alto
    d_out = (cubic((0, 3), (0, 1), (1, 0), (3, 0)) + [(17, 0)] +
             cubic((17, 0), (31, 0), (37, 14), (37, 25)) + cubic((37, 25), (37, 35), (30, 41), (20, 41)) +
             [(3, 41)] + cubic((3, 41), (1, 41), (0, 40), (0, 38)))
    d = shape_(37, 41, d_out, [oval(13, 11, 22 if not small else 23, 27, 4)], k)
    # R: olho pequeno e perna curva e gorda
    r_out = (cubic((0, 3), (0, 1), (1, 0), (3, 0)) + [(20, 0)] + cubic((20, 0), (31, 0), (36, 5), (36, 13)) +
             cubic((36, 13), (36, 20), (33, 23), (28, 25)) + cubic((28, 25), (33, 28), (34, 34), (39, 36)) +
             cubic((39, 36), (40, 40), (36, 41), (30, 41)) + cubic((30, 41), (23, 41), (23, 31), (14, 31)) +
             [(13, 31), (13, 38)] + cubic((13, 38), (13, 40), (11, 41), (9, 41)) + [(3, 41)] +
             cubic((3, 41), (1, 41), (0, 40), (0, 38)))
    r = shape_(40, 41, r_out, [oval(13, 11, 24, 19, 3)], k)
    # I: cintura leve
    i_out = (cubic((0, 4), (0, 0), (15, 0), (15, 4)) + cubic((15, 6), (12, 14), (12, 27), (15, 35)) +
             cubic((15, 37), (15, 41), (0, 41), (0, 37)) + cubic((0, 35), (3, 27), (3, 14), (0, 6)))
    i = shape_(15, 41, i_out, k=k)
    return word(small, [o, d, r, i], gaps=[1 if small else 3] * 3, g_gap=1 if small else 2)


# ---------------------------------------------------------------- D4: cauda na letra
def stroke(shape, pts, hw, tail=False):
    """Traco de largura 2*hw pela linha pts; tail = termina na cauda bifurcada do G."""
    P = np.array(pts, float)
    d = np.diff(P, axis=0)
    u = d / np.hypot(*d.T)[:, None]
    nr = np.c_[-u[:, 1], u[:, 0]]
    mids = [(nr[i - 1] + nr[i]) / (1 + nr[i - 1] @ nr[i]) for i in range(1, len(u))]
    normals = [nr[0]] + mids + [nr[-1]]
    left = [p + n * hw for p, n in zip(P, normals)]
    right = [p - n * hw for p, n in zip(P, normals)]
    end = []
    if tail:
        e, uu, nn = P[-1], u[-1], nr[-1]
        big = hw > 3
        neck, length, fan, notch = (3.0, 9.0, 8.5, 6.0) if big else (1.5, 5.0, 4.5, 3.0)
        end = [e + uu * 2 + nn * neck, e + uu * length + nn * fan, e + uu * notch,
               e + uu * length - nn * fan, e + uu * 2 - nn * neck]
    return raster([left + end + right[::-1]], shape)


def arc(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(a), cy - ry * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]


def d4(small):
    if small:
        o = letter('O', True, 5)
        d = letter('D', True, 5)
        r = stroke((27, 24), [(2.5, 27), (2.5, 2.5), (11, 2.5), (14.5, 4.5), (15.5, 8), (14.5, 12), (11, 14), (2.5, 14)], 2.5)
        r |= stroke((27, 24), [(8, 13.5), (15, 22)], 2.5, tail=True)
        i = stroke((27, 9), [(4.5, 0), (4.5, 22)], 2.5, tail=True)
        return word(True, [o, d, trim(r), trim(i)])
    # O fechado, sem cauda: aberto ele lia como U
    o = letter('O', False, 9)
    # D: cauda no pe da haste, para a esquerda
    d = stroke((45, 50), [(18, 4.5), (33, 4.5), (39, 7.5), (42.5, 13), (43.5, 20.5), (42.5, 28), (39, 33.5),
                          (33, 36.5), (19, 36.5)], 4.5)
    d |= stroke((45, 50), [(18.5, 0), (18.5, 41)], 4.5)
    d |= stroke((45, 50), [(16, 36.5), (10, 36.5)], 4.5, tail=True)
    r = stroke((48, 46), [(8, 4.5), (18, 4.5), (23, 7), (25.5, 12.5), (23, 19), (17, 21.5), (8, 21.5)], 4.5)
    r |= stroke((48, 46), [(4.5, 0), (4.5, 41)], 4.5)
    r |= stroke((48, 46), [(12, 21), (26, 35)], 4.5, tail=True)
    i = stroke((41, 19), [(9.5, 0), (9.5, 31)], 4.5, tail=True)
    return word(False, [o, trim(d), trim(r[:41]), trim(i)], gaps=[2, 4, 3])


# ---------------------------------------------------------------- D5: katagami
BRIDGES = {'O': ([((-.02, .14), (.42, .36)), ((.58, .70), (1.02, .94))], [((-.02, .12), (.42, .38))]),
           'D': ([((.10, .34), (.40, -.04)), ((.10, 1.04), (.40, .66))], [((.14, .34), (.42, -.04))]),
           'R': ([((.10, .34), (.40, -.04)), ((.56, .86), (.98, .68))], [((.54, .84), (1.0, .68))]),
           'I': ([((-.2, .58), (1.2, .42))], [((-.2, .60), (1.2, .40))])}


def d5(small):
    out = []
    for ch in 'ODRI':
        m = letter(ch, small, 5 if small else 9)
        h, w = m.shape
        cut = np.zeros((h, w), np.uint8)
        for (x0, y0), (x1, y1) in BRIDGES[ch][small]:
            cv2.line(cut, (round(x0 * w), round(y0 * h)), (round(x1 * w), round(y1 * h)), 1, 1 if small else 2,
                     cv2.LINE_8)
        out.append(m & ~cut.astype(bool))
    return word(small, out)


ITEMS = [('D1', 'sandan', 'Sandan', d1),
         ('D2', 'koi-no-vazio', 'Koi no vazio', d2),
         ('D3', 'edomoji', 'Edomoji', d3),
         ('D4', 'cauda-na-letra', 'Cauda na letra', d4),
         ('D5', 'katagami', 'Katagami', d5)]

if __name__ == '__main__':
    export(sys.argv[1] if len(sys.argv) > 1 else HERE, ITEMS)
