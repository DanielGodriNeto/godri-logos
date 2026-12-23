# -*- coding: utf-8 -*-
"""v12, tema terminal japones: T1 a T5. Uso: python -B build.py"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rodada-11'))
import cv2, numpy as np
from PIL import Image

import build_v11 as B
from motor import FG, VERM, gmark, height, letter, paint, row, stamp

B.HERE = HERE

# katakana de 7 linhas (conferidos contra fonte japonesa)
K7 = {
    'go': ('#####.#.#', '....#....', '....#....', '....#....', '....#....', '....#....', '#####....'),
    'do': ('.#...#.#', '.#......', '.#......', '.###....', '.#..#...', '.#......', '.#......'),
    'ri': ('#...#', '#...#', '#...#', '#...#', '....#', '...#.', '.##..'),
}
# os mesmos glifos redesenhados maiores: retangulos (x, y, largura, altura) na grade
KR = {
    9: {  # traco de 2 px
        'go': [(0, 2, 7, 2), (5, 2, 2, 7), (0, 7, 7, 2), (8, 0, 1, 2), (10, 0, 1, 2)],
        'do': [(1, 0, 2, 9), (3, 3, 2, 2), (5, 4, 2, 2), (5, 0, 1, 2), (7, 0, 1, 2)],
        'ri': [(0, 1, 2, 5), (5, 0, 2, 6), (4, 5, 2, 3), (2, 7, 3, 2)]},
    11: {  # traco de 2 px
        'go': [(0, 2, 8, 2), (6, 2, 2, 9), (0, 9, 8, 2), (9, 0, 1, 2), (10, 1, 1, 2), (12, 0, 1, 2), (13, 1, 1, 2)],
        'do': [(1, 0, 2, 11), (3, 4, 2, 2), (5, 5, 2, 2), (7, 6, 2, 2), (6, 0, 1, 2), (7, 1, 1, 2), (9, 0, 1, 2), (10, 1, 1, 2)],
        'ri': [(0, 1, 2, 6), (7, 0, 2, 7), (6, 6, 2, 3), (5, 8, 2, 2), (2, 9, 4, 2)]},
    17: {  # traco de 3 px
        'go': [(0, 4, 13, 3), (10, 4, 3, 13), (0, 14, 13, 3), (12, 0, 2, 2), (13, 1, 2, 2), (16, 0, 2, 2), (17, 1, 2, 2)],
        'do': [(2, 0, 3, 17), (5, 6, 3, 3), (7, 7, 3, 3), (9, 8, 3, 3), (11, 9, 3, 3),
               (9, 0, 2, 2), (10, 1, 2, 2), (13, 0, 2, 2), (14, 1, 2, 2)],
        'ri': [(1, 1, 3, 9), (11, 0, 3, 10), (10, 9, 3, 3), (9, 11, 3, 3), (7, 13, 3, 3), (4, 14, 4, 3)]},
}


def k7(name):
    return np.array([[c == '#' for c in line] for line in K7[name]])


def kana(name, h):
    rects = KR[h][name]
    m = np.zeros((h, max(x + w for x, _, w, _ in rects)), bool)
    for x, y, w, rh in rects:
        m[y:y + rh, x:x + w] = True
    return m


def word(h, gap):
    return row([paint(kana(n, h), FG) for n in ('go', 'do', 'ri')], gap) > 0


# ---------------------------------------------------------------- T1 painel
def painel(small):
    g = gmark(small)
    H, w = (27, 5) if small else (41, 9)
    ph = 38 if small else 59
    gap = 1 if small else 2
    side = 3 if small else 7
    mid = ph // 2
    plates = []
    for ch in 'GODRI':
        m = g if ch == 'G' else letter(ch, H, w)
        pw = g.shape[1] + (2 if small else 8) if ch == 'G' else max(m.shape[1] + 2 * side, 13 if small else 27)
        p = np.full((ph, pw), FG, np.uint8)
        x, y = (pw - m.shape[1]) // 2, (ph - m.shape[0]) // 2
        area = p[y:y + m.shape[0], x:x + m.shape[1]]
        if ch == 'G':
            full = np.zeros((ph, pw), np.uint8)
            full[y:y + m.shape[0], x:x + m.shape[1]] = m
            air = 1 if small else 2
            keep = cv2.dilate(full, np.ones((2 * air + 1, 2 * air + 1), np.uint8)) > 0
            for side_ in (slice(None), slice(None, None, -1)):  # so da borda ate perto do koi
                line, near = p[mid][side_], keep[mid][side_]
                line[:int(np.argmax(near))] = 0
            area[m] = VERM
        else:
            area[m] = 0
            p[mid] = np.where(p[mid] == FG, 0, FG)  # o corte atravessa a letra, como na lamina
        nw, nh = (1, 3) if small else (2, 5)  # eixo da lamina nas duas bordas
        p[mid - nh // 2:mid + nh // 2 + 1, :nw] = 0
        p[mid - nh // 2:mid + nh // 2 + 1, -nw:] = 0
        for cy in (0, -1):  # canto de 1 px
            p[cy, 0] = p[cy, -1] = 0
        plates.append(p)
    board = row(plates, gap)
    if small:
        return board
    jp = word(9, 3)
    out = np.zeros((ph + 2 + jp.shape[0], board.shape[1]), np.uint8)
    out[:ph] = board
    stamp(out, paint(jp, FG), board.shape[1] - jp.shape[1], ph + 2)
    return out


# ---------------------------------------------------------------- T2 chuva
def chuva(small):
    """Letras cheias; de cada haste cai uma coluna que so escreve o nome."""
    g = gmark(small)
    H, w = (27, 5) if small else (39, 9)
    ls = [letter(c, H, w) for c in 'ODRI']
    gaps = [2 if small else 6] + [2 if small else 7] * 3
    xs, x = [], g.shape[1] + gaps[0]
    for m, gap in zip(ls, gaps[1:] + [0]):
        xs.append(x)
        x += m.shape[1] + gap
    total = x
    top = 9 if small else 21
    Ht = 40 if small else top + H + 10
    out = np.zeros((Ht, total + (0 if small else 1)), np.uint8)
    stamp(out, paint(g), 0, top + (H - g.shape[0]) // 2)
    for m, x0 in zip(ls, xs):
        stamp(out, paint(m, FG), x0, top)
    # (letra, haste: esquerda ou direita, kana acima de baixo para cima, kana abaixo)
    cols = [(i, side, ('do', 'go'), 'ri') for i, side in ((0, 0), (0, 1), (1, 0), (2, 0), (3, 0))]
    for i, side, up, down in cols:
        cx = xs[i] + (0 if side == 0 else ls[i].shape[1] - w)
        if small:  # gota com rastro: cabeca vermelha, comprimento desigual
            mx = cx + w // 2 - 1
            n = (6, 3, 4, 6, 3)[cols.index((i, side, up, down))]
            out[top - 1 - n:top - 3, mx:mx + 3] = FG
            out[top - 3:top - 1, mx:mx + 3] = VERM
            if (i, side) in ((0, 0), (1, 0), (2, 0)):  # no 40 px, gota de baixo so em tres
                out[top + H + 1:top + H + 3, mx:mx + 3] = VERM
            continue
        seq = []
        y = top - 1
        for name in up:
            gl = kana(name, 9)
            y -= gl.shape[0]
            seq.append((gl, y))
            y -= 2
        if down:
            seq.append((kana(down, 9), top + H + 1))
        last = max(seq, key=lambda s: s[1])
        for gl, gy in seq:
            col = VERM if gy == last[1] else FG
            stamp(out, paint(gl, col), cx + (w - gl.shape[1]) // 2, gy)
    return out


# ---------------------------------------------------------------- T3 LED
DOT = {'O': ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
       'D': ('###..', '#..#.', '#...#', '#...#', '#...#', '#..#.', '###..'),
       'R': ('####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'),
       'I': ('###', '.#.', '.#.', '.#.', '.#.', '.#.', '###')}


def led(small):
    g = gmark(small)
    cell, d = (4, 3) if small else (6, 5)
    dot = np.ones((d, d), bool)
    if not small:
        dot[0, 0] = dot[0, -1] = dot[-1, 0] = dot[-1, -1] = False
    gap_cells = 2 if small else 8
    widths = [len(DOT[c][0]) * cell - 1 for c in 'ODRI']
    wl = sum(widths) + gap_cells * 3
    gg = 2 if small else 9
    Ht = 40 if small else 66
    out = np.zeros((Ht, g.shape[1] + gg + wl), np.uint8)
    lh = 7 * cell - 1
    top = (40 - lh) // 2 if small else 0
    stamp(out, paint(g), 0, (Ht - g.shape[0]) // 2)
    x = g.shape[1] + gg
    x0 = x
    for c, wd in zip('ODRI', widths):
        for j, line in enumerate(DOT[c]):
            for i, on in enumerate(line):
                px, py = x + i * cell, top + j * cell
                if on == '#':
                    stamp(out, paint(dot, FG), px, py)
                elif not small:
                    out[py + d // 2, px + d // 2] = FG
        x += wd + gap_cells
    if small:
        return out
    # segunda linha do letreiro: o nome em katakana, ponto de 2 px
    names = ('go', 'do', 'ri')
    cw = [len(K7[n][0]) * 3 - 1 for n in names]
    space = 8
    total = sum(cw) + space * 2
    x = x0 + (wl - total) // 2
    y0 = lh + 5
    for n, wd in zip(names, cw):
        for j, line in enumerate(K7[n]):
            for i, on in enumerate(line):
                if on == '#':
                    out[y0 + j * 3:y0 + j * 3 + 2, x + i * 3:x + i * 3 + 2] = VERM
        x += wd + space
    return out


# ---------------------------------------------------------------- T4 janela
def blocky(ch, H, w):
    """Letra gotica de cantos em degrau (45 graus), traco w."""
    W = w if ch == 'I' else round(H * .66)
    c = max(2, round(w * .7))
    m = np.zeros((H, W), np.uint8)

    def poly(pts, v=1):
        cv2.fillPoly(m, [np.array(pts, np.int32)], v)

    def octa(x0, y0, x1, y1, cl, cr, v=1):
        poly([(x0 + cl, y0), (x1 - cr, y0), (x1, y0 + cr), (x1, y1 - cr), (x1 - cr, y1),
              (x0 + cl, y1), (x0, y1 - cl), (x0, y0 + cl)], v)

    R, Bt = W - 1, H - 1
    if ch == 'I':
        m[:] = 1
    elif ch == 'O':
        octa(0, 0, R, Bt, c, c)
        octa(w, w, R - w, Bt - w, 2, 2, 0)
    elif ch == 'D':
        octa(0, 0, R, Bt, 0, c + 2)
        octa(w, w, R - w, Bt - w, 0, 3, 0)
    else:
        mid = round(H * .60)
        octa(0, 0, R, mid, 0, c)
        octa(w, w, R - w, mid - w, 0, 2, 0)
        m[:, :w] = 1
        x = round(W * .34)
        poly([(x, mid - w // 2), (x + w, mid - w // 2), (R, Bt), (R - w, Bt)])
    return m > 0


def janela(small):
    g = gmark(small)
    H, w = (26, 5) if small else (37, 7)
    ls = [paint(blocky(c, H, w), FG) for c in 'ODRI']
    wordm = row(ls, 2 if small else 5)
    if small:
        inner = row([paint(g), wordm], 3)
        out = np.zeros((40, inner.shape[1] + 8), np.uint8)
        out[0] = out[-1] = FG
        out[:, 0] = out[:, -1] = FG
        stamp(out, inner, 4, 2)
        return out
    pad, gg = 8, 9
    W = pad + g.shape[1] + gg + wordm.shape[1] + pad + 2
    Ht = 70
    out = np.zeros((Ht, W), np.uint8)
    top = 5
    for k in (0, 2):  # moldura dupla
        out[top + k, k:W - k] = FG
        out[Ht - 1 - k, k:W - k] = FG
        out[top + k:Ht - k, k] = FG
        out[top + k:Ht - k, W - 1 - k] = FG
    title = word(11, 3)
    tx = pad + g.shape[1] + gg + (wordm.shape[1] - title.shape[1]) // 2
    out[0:top + 4, tx - 5:tx + title.shape[1] + 5] = 0
    stamp(out, paint(title, FG), tx, 0)
    gy = top + 5
    stamp(out, paint(g), pad, gy)
    x0 = pad + g.shape[1] + gg
    stamp(out, wordm, x0, gy + 6)
    n, sp = 5, 3
    bw = (wordm.shape[1] - sp * (n - 1)) // n
    used = bw * n + sp * (n - 1)
    bx = x0 + (wordm.shape[1] - used) // 2
    for i in range(n):  # menu de funcoes
        x = bx + i * (bw + sp)
        out[gy + 48:gy + 55, x:x + bw] = FG
        out[gy + 49:gy + 54, x + 1:x + bw - 1] = 0
    return out


# ---------------------------------------------------------------- T5 neon
def cut(m, x0, x1, y0, y1):
    m = m.copy()
    m[max(0, y0):y1, max(0, x0):x1] = False
    return m


def neon(small):
    g = gmark(small)
    H, w = (27, 5) if small else (41, 7)
    ls = []
    k = np.ones((3, 3), np.uint8)
    for ch in 'ODRI':
        m = letter(ch, H, w)
        W = m.shape[1]
        if not small:
            core = cv2.erode(np.pad(m.astype(np.uint8), 1), k, iterations=2)[1:-1, 1:-1] > 0
            m = m & ~core
        s = 1 if small else 3
        t = w + 1
        if ch == 'O':
            m = cut(m, W // 2 - s // 2, W // 2 - s // 2 + s, H - t, H)
        elif ch == 'D':
            y = 3 if small else 9
            m = cut(m, 0, t, y, y + s)
        elif ch == 'R':
            y = round(H * .62)
            m = cut(m, t, W, y, y + s)
        else:
            if not small:  # corte so de um lado: inteiro, o I nao vira '!'
                m = cut(m, 0, W // 2, 9, 9 + s)
        ls.append(paint(m, FG))
    wordm = row(ls, 2 if small else 5)
    sign_and = row([paint(g), wordm], 2 if small else 7)
    if small:
        return sign_and
    kn = [kana(n, 17) for n in ('go', 'do', 'ri')]
    pw, ph = 25, 63
    plate = np.full((ph, pw), VERM, np.uint8)
    plate[0, 0] = plate[0, -1] = plate[-1, 0] = plate[-1, -1] = 0
    y = 3
    for gl in kn:
        x = (pw - gl.shape[1]) // 2
        plate[y:y + gl.shape[0], x:x + gl.shape[1]][gl] = 0
        y += gl.shape[0] + 3
    out = np.zeros((ph + 4, pw + 7 + sign_and.shape[1]), np.uint8)
    stamp(out, plate, 0, 4)
    for hx in (5, pw - 7):  # ganchos da placa
        out[0:4, hx:hx + 2] = FG
    out[0:1, 0:pw] = FG
    stamp(out, sign_and, pw + 7, 4 + (ph - sign_and.shape[0]) // 2)
    return out


CONCEPTS = [
    ('T1-painel', 'T1. Painel de estação', painel), ('T2-chuva', 'T2. Chuva de ゴドリ', chuva),
    ('T3-led', 'T3. Letreiro de LED', led), ('T4-janela', 'T4. Janela PC-98', janela),
    ('T5-neon', 'T5. Placa e neon', neon),
]


def label_font(path, size, *a, **k):
    """A fonte das pranchas nao tem katakana: usa uma com japones."""
    return _truetype('YuGothM.ttc', 23)


_truetype = B.ImageFont.truetype


def build(concepts, folder):
    B.HERE = folder
    B.ImageFont.truetype = label_font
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
