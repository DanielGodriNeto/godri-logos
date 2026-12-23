# -*- coding: utf-8 -*-
"""Letras de koi da linha 5E: o motor de peixe das bases, com caminhos em pixels da letra.
Caixa da letra: 56 px de altura (a do G); a 40 px, 36."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rodada-11'))
import numpy as np
from motor import N3, V, apart, gmark

E, SC, A, PT, PROF = (V[k] for k in ('E', 'SC', 'A', 'PT', 'PROF'))
T, OFF = 128, 32


def scale(small):
    return 36 / 56 if small else 1.0


def fish(small, pts, r, L, patches=(), bend=0.0, pec=5.0, seed=4, eye=True):
    """Um koi inteiro. pts = linha central (cabeca -> cauda) e r = meia largura, em px da caixa 56.
    Devolve (silhueta, corpo com manchas vazadas) na tela de trabalho."""
    k, S = scale(small), 40 if small else 64
    cfg = {n: (lambda g: lambda _s: g(S))(v) if callable(v) else v for n, v in SC.cfg_for(S).items()}
    path = E.catmull([((x * k + OFF) / T, (y * k + OFF) / T) for x, y in pts], 60)
    out = []
    for marks in ((), list(patches)):
        cv = SC.Canvas(T)
        cv.under = None
        spec = dict(path=path, W=r * k / T, prof=PROF, tail=dict(L=L * k / T, sp=1.1, bend=bend), pec=pec * k / T,
                    pec_t=.22, seed=seed, eye_t=.11 if eye else -1, patches=marks)
        F = E.build_fish(E.Ctx(T), T, cfg, spec)
        cv.under = [row[:] for row in cv.px]
        kind = 'kohaku' if marks else 'ogon'
        SC.paint_fish(cv, F, cfg, A['kinds'][kind], 1, kind)
        a = np.zeros((T, T, 4), np.uint8)
        for y in range(T):
            for x in range(T):
                if cv.px[y][x]:
                    a[y, x] = E.rgb(cv.px[y][x]) + (255,)
        out.append(np.array(N3['mono'](V['Image'].fromarray(a, 'RGBA'), '#d8452b'))[..., 3] > 0)
    return out


def box(small, masks, need=None):
    """Junta os peixes de uma letra: confere o vao e recorta na altura da caixa."""
    need = need or (1 if small else 2)
    for i, a in enumerate(masks):
        for b in masks[i + 1:]:
            assert apart(a, b, need), 'peixes encostados'
    u = np.logical_or.reduce(masks)
    h = 36 if small else 56
    ys, xs = np.nonzero(u)
    assert ys.min() >= OFF and ys.max() < OFF + h, ('fora da caixa', ys.min() - OFF, ys.max() - OFF, h)
    return xs.min(), xs.max() + 1


def crop(small, m, x):
    return m[OFF:OFF + (36 if small else 56), x[0]:x[1]]


def g_letter(small):
    g = gmark(small)
    h = 36 if small else 56
    top = (h - g.shape[0]) // 2
    return np.pad(g, ((top, h - g.shape[0] - top), (0, 0)))


# ---------------------------------------------------------------- caminhos das letras (caixa de 56)
# O: dois koi espelhados, cabecas no alto e caudas embaixo (letra em pe, sem giro).
_OL = [(18.6, 6), (10, 11), (6, 21), (6, 33), (8.5, 41), (13, 47)]
O = [dict(pts=_OL, r=5.6, L=8.5, seed=5, pec=4),
     dict(pts=[(46 - x, y) for x, y in _OL], r=5.6, L=8.5, seed=6, pec=4)]
# D: haste reta; o bojo nasce colado na haste e volta colado nela, com topo e base retos.
D = [dict(pts=[(6, 5), (6.3, 18), (5.8, 33), (6, 46)], r=5.4, L=8.5, seed=3, pec=2.5),
     dict(pts=[(18, 6), (27, 7), (34, 15), (36, 28), (33.5, 40), (28, 47.5), (21, 49.5)], r=5.6, L=8.5, seed=4, pec=4)]
# R: a haste e um peixe; o outro faz o bojo e desce como perna, num corpo so.
R = [dict(pts=[(6, 5), (6.3, 18), (5.8, 33), (6, 46)], r=5.2, L=8.5, seed=7, pec=2.5),
     dict(pts=[(19, 6.5), (28, 7), (33, 14), (31.5, 23), (25, 28), (19, 30), (25, 34), (31, 41), (34.5, 47)],
          r=5.4, L=8, seed=9, pec=4)]
I = [dict(pts=[(8, 6), (8.4, 19), (7.6, 33), (8, 46)], r=6.0, L=8.5, seed=11, pec=5)]
SPECS = {'O': O, 'D': D, 'R': R, 'I': I}


def fishes(small, ch, patches, **over):
    """patches[i] = manchas do peixe i. Devolve [(silhueta, vazado)] na tela."""
    return [fish(small, patches=patches[i], **dict(s, **over)) for i, s in enumerate(SPECS[ch])]
