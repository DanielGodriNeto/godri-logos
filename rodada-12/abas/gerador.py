# -*- coding: utf-8 -*-
"""v12, tema ABAS (A1 a A5). Uso: python -B gerador.py
Reusa os koi e as letras de ../../rodada-11. Matriz de indices: 0 vazio, 1 vermelho, 2 neutro."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rodada-11'))

import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from motor import FG, VERM, N3, gmark, koiletter, letter, lh, paint, row, stamp
from build_v11 import THEMES, on_bg, rgba, scale

WORD = 'GODRI'


def kois(small):
    return [koiletter(small, c) for c in WORD]


def plain(small, ch):
    H, w = lh(small)
    return letter(ch, H, w)


def put(out, mask, x, y, col, inside=None, air=0):
    """Pinta a mascara. `inside` = cor do fundo que precisa cercar a mascara com `air` px."""
    h, w = mask.shape
    assert y >= 0 and x >= 0 and y + h <= out.shape[0] and x + w <= out.shape[1], (x, y, mask.shape, out.shape)
    if inside is not None:
        k = np.ones((2 * air + 1, 2 * air + 1), np.uint8)
        full = np.zeros(out.shape, np.uint8)
        full[y:y + h, x:x + w] = mask
        grown = cv2.dilate(full, k) > 0
        assert (out[grown] == inside).all(), ('sem folga', x, y, mask.shape, air)
    out[y:y + h, x:x + w][mask] = col


def inner(shape, t):
    """Miolo da forma, a `t` px da borda."""
    p = np.pad(shape.astype(np.uint8), 1)
    return cv2.erode(p, np.ones((3, 3), np.uint8), iterations=t)[1:-1, 1:-1] > 0


def noren(small):
    """Vara neutra, alcas, cinco panos vermelhos de barra irregular, koi vazado."""
    ls = kois(False) if not small else [gmark(True)] + [plain(True, c) for c in 'ODRI']
    H = 40 if small else 74
    side, gap, end = (3, 3, 1) if small else (4, 4, 9)
    top = 1 if small else 8
    drop = [0, 0, 0, 0, 0] if small else [1, 0, 0, 2, 0]
    ws = [max(m.shape[1] + 2 * side, 13 if small else 30) for m in ls]
    W = sum(ws) + gap * 4 + 2 * end
    out = np.zeros((H, W), np.uint8)
    out[0 if small else 2:1 if small else 5] = FG
    if not small:  # ponteiras da vara
        for x in (0, W - 3):
            out[0:7, x:x + 3] = FG
    x = end
    for i, (m, w) in enumerate(zip(ls, ws)):
        bottom = H - drop[i]
        out[top:bottom, x:x + w] = VERM
        if not small:  # barra balancando: a beirada sobe em tres degraus
            for k in range(3):
                cut = w * (3 - k) // 6
                xs = slice(x, x + cut) if i % 2 == 0 else slice(x + w - cut, x + w)
                out[bottom - k - 1, xs] = 0
        if not small:  # duas alcas por pano, abracando a vara
            for lx in (x + 3, x + w - 8):
                out[0:top, lx:lx + 5] = VERM
                out[2:5, lx + 2:lx + 3] = FG
        y = top + (bottom - top - m.shape[0]) // 2
        put(out, m, x + (w - m.shape[1]) // 2, y, 0, VERM, 0 if small else 1)
        x += w + gap
    return out


def piece(w, h, apex, lean):
    """Peca de shogi: cinco lados, ponta baixa, base mais larga que os ombros, em degraus."""
    out = np.zeros((h, w), bool)
    mid = (w - 1) / 2
    for y in range(h):
        if y < apex:
            half = (w / 2 - lean) * (y + 1) / (apex + 1) + 1
        else:
            half = w / 2 - lean * (1 - (y - apex) / max(1, h - 1 - apex))
        out[y] = np.abs(np.arange(w) - mid) <= half - .5
    return out


def shogi(small):
    """Cinco pecas; a do G e a promovida (contorno e koi vermelhos)."""
    if small:
        out = [paint(gmark(True))]  # o G ocupa os 40 px: entra solto, sem peca
        for c in 'ODRI':
            m = plain(True, c)
            w = max(m.shape[1] + 8, 15)
            p = paint(piece(w, 38, 4, 1), FG)
            put(p, m, (w - m.shape[1]) // 2, 7, 0, FG, 1)
            out.append(p)
        return row(out, [3, 2, 2, 2])
    ls = kois(False)
    ws = [max(m.shape[1] + (12 if c != 'G' else 16), 34) for c, m in zip(WORD, ls)]
    parts = []
    for c, m, w in zip(WORD, ls, ws):
        shape = piece(w, 74, 8, 3)
        if c == 'G':
            p = paint(shape & ~inner(shape, 3))
            put(p, m, (w - m.shape[1]) // 2, 12, VERM, 0, 2)
        else:
            p = paint(shape, FG)
            y = 8 + (66 - m.shape[0]) // 2
            put(p, m, (w - m.shape[1]) // 2, y, 0, FG, 1)
        parts.append(p)
    return row(parts, 4)


def card_tab(w, h, cut):
    """Aba de fichario: canto alto direito chanfrado."""
    out = np.ones((h, w), bool)
    for y in range(cut):
        out[y, w - (cut - y):] = False
    out[0, 0] = False
    return out


def fichario(small):
    """Uma aba ativa (cheia) na frente; quatro pastas esperando, cada vez mais baixas."""
    ls = kois(small)
    H = 40 if small else 74
    base = 1 if small else 3
    step, gap, t = (0, 1, 1) if small else (2, 3, 2)
    side = 2 if small else 6
    ms = ls if not small else [ls[0]] + [plain(True, c) for c in 'ODRI']
    ws = [max(m.shape[1] + 2 * side, 13 if small else 28) for m in ms]
    W = sum(ws) + gap * 4 + 2 * (2 if small else 6)
    out = np.zeros((H, W), np.uint8)
    out[H - base:] = VERM
    x = 2 if small else 6
    for i, (m, w) in enumerate(zip(ms, ws)):
        top = step * i
        h = H - base - top
        shape = card_tab(w, h, 2 if small else 6)
        left = x + (w - m.shape[1]) // 2
        y = H - base - m.shape[0] - (1 if small else 2)
        if i == 0:
            out[top:H - base, x:x + w][shape] = VERM
            put(out, m, left, y - (0 if small else 1), 0, VERM, 0 if small else 1)
        else:
            open_ = np.vstack([shape, np.ones((t + 1, w), bool)])  # aberta embaixo
            rim = shape & ~inner(open_, t)[:h]
            out[top:H - base, x:x + w][rim] = FG
            if small:
                y = top + (h - m.shape[0]) // 2 + 1
            put(out, m, left, y, FG, 0, 0 if small else 1)
        x += w + gap
    return out


def aba(small):
    """A marca inteira numa aba aberta: G no lugar do icone da pagina."""
    g = paint(gmark(small))
    rest = [paint(plain(small, c), FG) for c in 'ODRI']
    word = row([g] + rest, [2 if small else 7] + [2 if small else 4] * 3)
    H = 40 if small else 72
    t = 1 if small else 3
    pad = 5 if small else 14
    ext = 6 if small else 24
    w = word.shape[1] + 2 * pad
    out = np.zeros((H, w + 2 * ext), np.uint8)
    step = (2, 1) if small else (10, 7, 5, 3, 2, 1, 1)
    shape = np.ones((H + t + 1, w), bool)
    for y, s in enumerate(step):
        shape[y, :s] = False
        shape[y, w - s:] = False
    rim = (shape & ~inner(shape, t))[:H]
    out[:, ext:ext + w][rim] = FG
    out[H - t:, :ext + t] = FG
    out[H - t:, ext + w - t:] = FG
    y = (H - word.shape[0]) // 2
    stamp(out, word, ext + pad, y)
    return out


def carta(w, h):
    out = np.ones((h, w), bool)
    out[0, 0] = out[0, -1] = out[-1, 0] = out[-1, -1] = False
    return out


def hanafuda(small):
    """Cinco cartas de moldura vermelha grossa, papel neutro, desenho chapado."""
    ms = kois(False) if not small else [gmark(True)] + [plain(True, c) for c in 'ODRI']
    H = 40 if small else 74
    t, side, gap = (1, 2, 2) if small else (4, 3, 3)
    parts = []
    for i, m in enumerate(ms):
        w = max(m.shape[1] + 2 * (t + side), 13 if small else 30)
        card = paint(carta(w, H))
        card[t:H - t, t:w - t] = FG
        if not small:  # canto de dentro em degrau
            for yy in (t, H - t - 1):
                for xx in (t, w - t - 1):
                    card[yy, xx] = VERM
        y = (H - m.shape[0]) // 2
        put(card, m, (w - m.shape[1]) // 2, y, VERM, FG, 0 if small else 1)
        parts.append(card)
    return row(parts, gap)


CONCEPTS = [('a1-noren', 'A1. Noren', noren), ('a2-shogi', 'A2. Shogi', shogi),
            ('a3-fichario', 'A3. Fichário', fichario), ('a4-aba-unica', 'A4. Aba única', aba),
            ('a5-hanafuda', 'A5. Hanafuda', hanafuda)]


def export(stem, big, small):
    path = os.path.join(HERE, stem)
    for theme in THEMES:
        on_bg(rgba(big, theme), theme, 8, 6).save(f'{path}-{theme}.png')
        on_bg(rgba(small, theme), theme, 0, 1).save(f'{path}-40px-{theme}.png')
    scale(rgba(big, 'claro'), 6).save(f'{path}-transparente.png')
    with open(f'{path}.svg', 'w', encoding='utf-8', newline='\n') as f:
        f.write(N3['pix_svg'](rgba(big, 'claro')))


def sheet_row(title, big, small):
    font = ImageFont.truetype('bahnschrift.ttf', 24)
    r = Image.new('RGB', (1960, 300), '#777777')
    dr = ImageDraw.Draw(r)
    for x0, theme in ((0, 'escuro'), (980, 'claro')):
        bg, fg = THEMES[theme]
        dr.rectangle([x0, 0, x0 + 979, 297], fill=bg)
        dr.text((x0 + 20, 8), title, font=font, fill=fg)
        z = scale(rgba(big, theme), 3)
        assert z.width <= 960 and z.height <= 222, (title, z.size)
        r.paste(z, (x0 + (980 - z.width) // 2, 36 + (214 - z.height) // 2), z)
        mini = rgba(small, theme)
        r.paste(mini, (x0 + 965 - mini.width, 255), mini)
    return r


def build(concepts):
    sheet = Image.new('RGB', (1960, 300 * len(concepts)), '#777777')
    for j, (stem, title, make) in enumerate(concepts):
        big, small = make(False), make(True)
        assert small.shape[0] <= 40, (stem, small.shape)
        top = (40 - small.shape[0]) // 2
        small = np.pad(small, ((top, 40 - small.shape[0] - top), (0, 0)))
        export(stem, big, small)
        sheet.paste(sheet_row(title, big, small), (0, 300 * j))
        print(stem, big.shape, small.shape)
    sheet.save(os.path.join(HERE, 'prancha.png'))


if __name__ == '__main__':
    build(CONCEPTS)
