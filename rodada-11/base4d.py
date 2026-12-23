# -*- coding: utf-8 -*-
"""Conceitos 1 a 6, a partir da 4D (G de koi vermelho + ODRI neutro)."""
import math
import cv2, numpy as np
from motor import (FG, VERM, N3, disc, fish, gmark, height, letter, lh, paint, ring, row, size, stamp)


def odri(small, chars='ODRI'):
    H, w = lh(small)
    return [paint(letter(c, H, w), FG) for c in chars]


def lago(small):
    """O O e uma gota na agua: aneis que afinam, e ondas que escapam por cima e por baixo."""
    H, w = lh(small)
    G = height(small)
    out_d = G if small else G - 1
    o = np.zeros((out_d, H), np.uint8)
    top = (out_d - H) // 2
    rings = ((0, 4), (6, 2), ) if small else ((0, 6), (9, 3), (16, 2))
    for inset, t in rings:
        stamp(o, paint(ring(H - 2 * inset, t)), inset, top + inset)
    dot = 5 if small else 3
    stamp(o, paint(disc(dot)), (H - dot) // 2, top + (H - dot) // 2)
    # arcos soltos: so o topo e a base de um circulo maior que o O
    for extra in ((3,) if small else (3, 7)):
        d = H + 2 * extra
        arc = ring(d, 1)
        cut_ = extra + (1 if extra == 3 else 0)
        y0 = (out_d - d) // 2
        ys, xs = np.nonzero(arc)
        keep = (np.abs(xs - (d - 1) / 2) < d * (.27 if extra == 3 else .17)) & (ys + y0 >= 0) & (ys + y0 < out_d)
        o[ys[keep] + y0, xs[keep] - extra] = VERM
    return row([paint(gmark(small)), o] + odri(small, 'DRI'), [1 if small else 3] + [2 if small else 4] * 3)


def cursor(small):
    """O I e um koi em pe dentro do cursor de texto."""
    h = height(small)
    size(small)
    f = fish(small, ((.5, .18), (.515, .31), (.49, .45), (.5, .60)), .085 if not small else .09, .16, 11, 'ogon')
    cap, t, air = (13, 2, 2) if small else (23, 3, 3)
    W = max(cap, f.shape[1])
    c = np.zeros((f.shape[0] + 2 * (t + air), W), np.uint8)
    assert c.shape[0] <= h + 4, (c.shape, h)
    stamp(c, paint(f), (W - f.shape[1]) // 2, t + air)
    left, mid = (W - cap) // 2, W // 2
    for top in (True, False):
        for x in range(cap):
            dip = 1 if abs(left + x - mid) <= (1 if small else 3) else 0  # o entalhe do cursor
            y = dip * (1 if small else 2) if top else c.shape[0] - t - dip * (1 if small else 2)
            c[y:y + t, left + x] = VERM
    return row([paint(gmark(small))] + odri(small, 'ODR') + [c], [1 if small else 3] + [2 if small else 4] * 2 + [3 if small else 6])


def arc(a0, a1, r, n=9):
    """Caminho em anel (graus, anti-horario), em coordenadas 0..1 da grade."""
    ang = [math.radians(a0 + (a1 - a0) * i / (n - 1)) for i in range(n)]
    return tuple((round(.5 + r * math.cos(t), 3), round(.5 - r * math.sin(t), 3)) for t in ang)


def sol(small):
    """O O e o sol nascente; um koi inteiro, em negativo, nada em roda dentro dele."""
    d = 35 if small else 57
    size(small)
    f = fish(small, arc(60, 340, .255), .10, .17, 4, 'ogon' if small else 'kohaku', .13)
    s = paint(disc(d))
    y, x = (d - f.shape[0]) // 2, (d - f.shape[1]) // 2
    assert x >= 1 and y >= 1, (f.shape, d)
    part = s[y:y + f.shape[0], x:x + f.shape[1]]
    assert (part[f] == VERM).all(), 'o koi sai do sol'
    part[f] = 0
    return row([paint(gmark(small)), s] + odri(small, 'DRI'), [2 if small else 4] * 4)


# glifos proprios 5x5, na linha dos katakana
KANA = ['#####....#..##..#...#....', '..#..#####..#....#...#...', '.#...#####.#..#...#...#..',
        '#####....#....#...#.##...', '..#..#####..#..#.#.#...#.', '....#...#..##..#.#...#...',
        '#...##...#....#...#..##..', '.###......#####..#..##...', '#..#.#..#.#..#....#..##..',
        '#####...#...#...##.##...#']
BITMAP = {'O': ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
          'D': ('####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'),
          'R': ('####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'),
          'I': ('#', '#', '#', '#', '#', '#', '#')}


def terminal(small):
    """ODRI digitado em glifos, um por celula, como no terminal; o G nada na frente."""
    cell, gl_n = (4, 3) if small else (7, 5)
    pad = 0 if small else cell
    cols = sum(len(BITMAP[c][0]) for c in 'ODRI') + 3
    out = np.zeros((7 * cell - 1 + 2 * pad, cols * cell - (cell - gl_n)), np.uint8)
    x, n = 0, 3
    bitmap = dict(BITMAP, O=('.###.', '##.##', '#...#', '#...#', '#...#', '##.##', '.###.')) if small else BITMAP
    where = []
    for c in 'ODRI':
        for i in range(len(BITMAP[c][0])):
            where.append((x + i) * cell)
            for j in range(7):
                if bitmap[c][j][i] != '#':
                    continue
                n = (n * 7 + 3 + i) % 97
                bits = '#' * 9 if small else KANA[n % len(KANA)]  # a 40 px o glifo vira bloco
                gl = np.array([ch == '#' for ch in bits]).reshape(gl_n, gl_n)
                if not small:  # traco de 2 px na horizontal para a letra ler cheia
                    gl = gl | np.pad(gl, ((0, 0), (1, 0)))[:, :-1]
                    gl = np.pad(gl, ((0, 0), (0, 1)))
                yy, xx = pad + j * cell, (x + i) * cell
                part = out[yy:yy + gl.shape[0], xx:xx + gl.shape[1]]
                part[gl[:part.shape[0], :part.shape[1]]] = FG
        x += len(BITMAP[c][0]) + 1
    if not small:  # chuva: poucos glifos vermelhos soltos, acima e abaixo, uma tinta
        for k, (col, rowi) in enumerate(((1, -1), (6, -1), (11, -1), (15, -1), (9, 7), (14, 7))):
            gl = np.array([ch == '#' for ch in KANA[(k * 3 + 1) % len(KANA)]]).reshape(5, 5)
            yy, xx = pad + rowi * cell, where[col]
            out[yy:yy + 5, xx:xx + 5][gl[:out.shape[0] - yy]] = VERM
    return row([paint(gmark(small)), out], 2 if small else 6)


def reflexo(small):
    """A marca na beira da agua: o reflexo, todo vermelho, vem em fios que ondulam."""
    g = paint(gmark(small))
    letters = odri(small)
    gap = [1 if small else 3] + [2 if small else 4] * 3
    W = row([g] + letters, gap).shape[1]
    h = g.shape[0]
    top = np.zeros((h, W), np.uint8)
    x = 0
    for im, gg in zip([g] + letters, gap + [0]):  # todos apoiados na mesma linha d'agua
        stamp(top, im, x, h - im.shape[0])
        x += im.shape[1] + gg
    m = 1 if small else 3
    depth = 3 if small else 11
    skip = 1 if small else 2
    out = np.zeros((h + skip + depth, W + 2 * m), np.uint8)
    out[:h, m:m + W] = top
    flip = top[::-1] > 0
    rows = (0, 2) if small else (0, 1, 3, 4, 6, 7, 10)
    shift = (0, 1) if small else (0, 0, 1, 1, -1, -1, 2)
    for r, dx in zip(rows, shift):
        src = min(h - 1, r + 3 if small else r * 2 if r > 7 else r)
        out[h + skip + r, m + dx:m + dx + W][flip[src]] = VERM
    return out


def seigaiha(h, w, R, step):
    """Escamas em ondas: cada fileira cobre a de cima. True = fio vazado."""
    out = np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w]
    for row_ in range(h // (R // 2) + 3):
        cy = row_ * (R // 2 + 1)
        off = R if row_ % 2 else 0
        for cx in range(-off, w + 2 * R, 2 * R):
            d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            disc_ = d <= R + .4
            out[disc_] = (np.floor(R + .4 - d[disc_]).astype(int) % step) == step - 1
    return out


def escamas(small):
    """ODRI grosso, vestido de seigaiha: as escamas do koi passam para as letras."""
    h = height(small)
    H, w = (30, 9) if small else (48, 17)
    letters = [letter(c, H, w) for c in 'ODRI']
    word = row([paint(m, FG) for m in letters], 2 if small else 4)
    m = word > 0
    k = np.ones((3, 3), np.uint8)
    core = cv2.erode(np.pad(m.astype(np.uint8), 1), k, iterations=1 if small else 2)[1:-1, 1:-1] > 0
    lines = seigaiha(*m.shape, 6 if small else 8, 4 if small else 3)
    word[core & lines] = 0
    assert h >= H
    return row([paint(gmark(small)), word], 2 if small else 4)
