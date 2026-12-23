# -*- coding: utf-8 -*-
"""Motor da v11: pecas em mascara, na grade nativa. Reusa os peixes da v3/v10 (nao redesenha o G).
Uma marca e uma matriz de indices: 0 vazio, 1 vermelho, 2 neutro do tema."""
import functools, os, sys
sys.dont_write_bytecode = True
import cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
_path = os.path.join(HERE, '..', 'rodada-10', 'build_v10.py')
V = {'__file__': _path, '__name__': 'v10'}
exec(open(_path, encoding='utf-8').read(), V)
N3 = V['ns']
VERM, FG = 1, 2


def size(small):
    S = 40 if small else 64
    V.update(S=S, M=8 if not small else 6)
    V['T'] = S + 2 * V['M']
    return S


def mono(rgba):
    return np.array(N3['mono'](Image.fromarray(rgba, 'RGBA'), '#d8452b'))[..., 3] > 0


def trim(m):
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def apart(a, b, need=1):
    """True se ha pelo menos `need` px vazios entre as duas mascaras."""
    k = np.ones((2 * need + 1, 2 * need + 1), np.uint8)
    return not (cv2.dilate(a.astype(np.uint8), k).astype(bool) & b).any()


@functools.lru_cache(None)
def gmark(small):
    """O G de dois koi da base: o dourado sobe inteiro ate abrir o vao."""
    size(small)
    gold, koi = V['g_fishes']()
    g, k = mono(gold), mono(koi)
    for up in range(0, 8):
        moved = np.roll(g, -up, axis=0)
        if apart(moved, k, 1):
            break
    assert apart(moved, k, 1)
    return trim(moved | k)


@functools.lru_cache(None)
def koiletter(small, ch):
    """Letra de koi da 5E, com os recuos da v10 (peixes inteiros e separados)."""
    S = size(small)
    if ch == 'G':
        return gmark(small)
    f = V['scale_of'](ch)
    # recuo minimo: o menor que ainda deixa `need` px vazios entre os peixes em uma cor
    need = 1 if small else 2
    for k in (0, .15, .3, .45, .55, .65, .75, .85, 1.0, 1.15, 1.3):
        ls = _layers(small, ch, f, S, k)
        if all(apart(a, b, need) for i, a in enumerate(ls) for b in ls[i + 1:]):
            break
    assert all(apart(a, b, 1) for i, a in enumerate(ls) for b in ls[i + 1:]), ch
    return trim(np.logical_or.reduce(ls))


def _layers(small, ch, f, S, k):
    out = []
    for i, spec in enumerate(N3['LET'][ch]):
        e, r = V['EDIT'].get((ch, i), {}), S / 64 * k
        mv = tuple(v * r for v in e.get('move', (0, 0, 0)))
        spec = V['raised'](V['moved'](spec, mv), e.get('lift', 0) * r)
        out.append(mono(V['fish'](f, spec, i + 1, tuple(c * r for c in e.get('cut', (0, 0))), e.get('bend', 0.0) * min(k, 1))))
    print(ch, small, 'recuo', k)
    return out


def fish(small, path, W, L, seed=4, kind='kohaku', pec=.085, f=1.0, bend=0.0):
    """Um koi inteiro num caminho qualquer (coordenadas 0..1 da grade)."""
    size(small)
    spec = dict(kind=kind, path=N3['C'](*path), W=W, L=L, seed=seed, pec=pec)
    a = V['fish'](f, spec, 1, (0, 0), bend)
    assert not V['edge'](a), 'peixe encosta na borda'
    return trim(mono(a))


def height(small):
    return gmark(small).shape[0]


def lh(small):
    """Altura e espessura das letras neutras (como na v3)."""
    H = round(height(small) * .74)
    return H, max(5, round(H * .2) | 1)


@functools.lru_cache(None)
def letter(ch, H, w):
    return np.array(N3['glyph'](ch, 'redonda', H, w))


def paint(mask, col=VERM):
    return np.where(mask, col, 0).astype(np.uint8)


def row(items, gap):
    h = max(i.shape[0] for i in items)
    gaps = gap if isinstance(gap, list) else [gap] * (len(items) - 1)
    W = sum(i.shape[1] for i in items) + sum(gaps)
    out = np.zeros((h, W), np.uint8)
    x = 0
    for i, g in zip(items, gaps + [0]):
        y = (h - i.shape[0]) // 2
        out[y:y + i.shape[0], x:x + i.shape[1]] = i
        x += i.shape[1] + g
    return out


def stamp(canvas, img, x, y):
    part = canvas[y:y + img.shape[0], x:x + img.shape[1]]
    assert part.shape == img.shape, (part.shape, img.shape)
    part[img > 0] = img[img > 0]


def disc(d):
    y, x = np.mgrid[0:d, 0:d]
    c = (d - 1) / 2
    return (x - c) ** 2 + (y - c) ** 2 <= (d / 2) ** 2


def ring(d, w):
    out = disc(d)
    inner = disc(d - 2 * w)
    out[w:d - w, w:d - w] &= ~inner
    return out
