# -*- coding: utf-8 -*-
"""Conceitos 7 a 10, a partir da 5E (GODRI inteiro em koi, uma cor, manchas vazadas)."""
import cv2, numpy as np
from motor import FG, VERM, fish, gmark, koiletter, paint, row, size, stamp

WORD = 'GODRI'


def letters(small):
    return [koiletter(small, c) for c in WORD]


def abas(small):
    """Cinco abas do navegador, cada uma com sua letra de koi em negativo."""
    ls = letters(small)
    hmax = max(m.shape[0] for m in ls)
    H = 40 if small else 68
    bar = 1 if small else 5
    flare, r = (2, 3) if small else (6, 7)
    side = 2 if small else 6
    widths = [max(m.shape[1] + 2 * side, 16 if small else 34) for m in ls]
    W = sum(widths) + flare * (len(ls) + 1)
    out = np.zeros((H, W), np.uint8)
    x = flare
    for m, w in zip(ls, widths):
        body = H - bar
        for y in range(body):
            inset = 0
            if y < r:  # canto redondo em degraus
                inset = int(round(r - (r * r - (r - y - .5) ** 2) ** .5))
            out[y, x + inset:x + w - inset] = VERM
            k = y - (body - flare)
            if k >= 0:  # pe da aba abre para a barra
                e = int(round(flare - (flare * flare - (k + .5) ** 2) ** .5))
                out[y, x - e:x] = VERM
                out[y, x + w:x + w + e] = VERM
        top = max(0, (body - m.shape[0]) // 2)
        assert m.shape[0] <= body, (m.shape, body)
        left = x + (w - m.shape[1]) // 2
        out[top:top + m.shape[0], left:left + m.shape[1]][m] = 0
        x += w + flare
    out[H - bar:] = VERM
    assert hmax < H
    return out


# um unico koi por letra: (caminho na grade 0..1, espessura, cauda)
ONE = {
    'O': (((.62, .19), (.75, .30), (.79, .50), (.72, .70), (.52, .80), (.31, .73), (.21, .53), (.25, .31), (.38, .19)), .082, .15),
    'D': (((.30, .66), (.30, .42), (.31, .21), (.47, .19), (.66, .27), (.74, .47), (.69, .67), (.55, .79), (.38, .80)), .080, .15),
    'R': (((.29, .72), (.29, .45), (.31, .21), (.48, .18), (.65, .24), (.68, .37), (.59, .48), (.45, .50), (.55, .57),
           (.63, .66), (.71, .73)), .068, .13),
    'I': (((.50, .13), (.52, .32), (.48, .52), (.50, .72)), .090, .16),
}


def one_fish(small, ch):
    path, W, L = ONE[ch]
    S = size(small)
    return fish(small, path, W + (.006 if small else 0), L, {'O': 6, 'D': 4, 'R': 9, 'I': 4}[ch], 'ogon', .09)


def um_peixe(small):
    """Um traco, um peixe: cada letra e um unico koi que se dobra (o G e o par de sempre)."""
    ls = [gmark(small)] + [one_fish(small, c) for c in 'ODRI']
    return row([paint(m) for m in ls], 3 if small else 5)


def contour(m):
    k = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    inner = cv2.erode(np.pad(m.astype(np.uint8), 1), k)[1:-1, 1:-1] > 0
    return m & ~inner


def linha(small):
    """Os mesmos koi so em fio de 1 px, manchas e olhos como na gravura."""
    ls = []
    for m in letters(small):
        ls.append(paint(contour(m)))
    return row(ls, 2 if small else 4)


def agua(small):
    """Acima da linha d'agua, koi vermelho; abaixo, a agua e vermelha e o koi e vazio."""
    ls = [gmark(small)] + [one_fish(small, c) for c in 'ODRI']
    word = row([paint(m) for m in ls], 2 if small else 4) > 0
    mx, my = (2, 1) if small else (9, 4)
    H = 40 if small else word.shape[0] + 2 * my
    out = np.zeros((H, word.shape[1] + 2 * mx), bool)
    top = (H - word.shape[0]) // 2
    out[top:top + word.shape[0], mx:mx + word.shape[1]] = word
    mid = int(H * .60)  # abaixo do peixinho de dentro do G
    wave = (0, 0, 0, 1, 1, 1) if small else (0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1, 1)
    res = out.copy()
    cut = 1 if small else 3  # cantos de baixo em degrau
    for x in range(out.shape[1]):
        y = mid + wave[x % len(wave)]
        edge = min(x, out.shape[1] - 1 - x)
        bottom = H - max(0, cut - edge)
        res[y:bottom, x] = ~out[y:bottom, x]
    return paint(res)
