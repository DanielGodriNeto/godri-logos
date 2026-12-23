# -*- coding: utf-8 -*-
"""v12, tema GRAVURA (G1 a G5). Uso: python -B gerador.py
Os koi sao os de ../../rodada-11, ampliados e recortados de novo na grade (um pixel so).
Exportacao e prancha vem de ../abas/gerador.py. Indices: 0 vazio, 1 vermelho, 2 neutro."""
import importlib.util, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location('abas', os.path.join(HERE, '..', 'abas', 'gerador.py'))
abas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(abas)

import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

FG, VERM, WORD = abas.FG, abas.VERM, abas.WORD
K3 = np.ones((3, 3), np.uint8)
CROSS = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))


def big_koi(ch, k=1.45):
    """Letra de koi ampliada; a borda e recalculada pixel a pixel."""
    m = abas.koiletter(False, ch).astype(np.float32)
    size = (round(m.shape[1] * k), round(m.shape[0] * k))
    return cv2.resize(m, size, interpolation=cv2.INTER_CUBIC) > .5


def small_koi():
    return [abas.koiletter(True, c) for c in WORD]


def word(masks, H, gap, side):
    """Poe as letras numa linha, centradas na altura H. Devolve uma mascara por letra."""
    W = sum(m.shape[1] for m in masks) + gap * (len(masks) - 1) + 2 * side
    layers, x = [], side
    for m in masks:
        full = np.zeros((H, W), bool)
        y = (H - m.shape[0]) // 2
        full[y:y + m.shape[0], x:x + m.shape[1]] = m
        layers.append(full)
        x += m.shape[1] + gap
    return layers


def erode(m, n=1, k=CROSS):
    p = np.pad(m.astype(np.uint8), n)
    return cv2.erode(p, k, iterations=n)[n:-n, n:-n] > 0


def grow(m, n=1):
    return cv2.dilate(m.astype(np.uint8), K3, iterations=n) > 0


def holes(m, limit):
    """Buracos internos de ate `limit` px (olhos e manchas), sem o miolo das letras."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    out = np.zeros(m.shape, bool)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area <= limit and x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0]:
            out |= lab == i
    return out


def depth(m):
    return cv2.distanceTransform(np.pad(m.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]


def linoleo(small):
    """Bloco vermelho de borda talhada, koi vazado e sulcos de goiva em volta do peixe."""
    if small:
        layers = word(small_koi(), 40, 3, 8)
    else:
        layers = word([big_koi(c) for c in WORD], 106, 7, 17)
    letters = np.logical_or.reduce(layers)
    H, W = letters.shape
    block = np.ones((H, W), bool)
    rng = np.random.default_rng(7)
    for edge, n in ((0, W), (1, W), (2, H), (3, H)):
        i = 0
        while i < n:
            run, bite = int(rng.integers(3, 9)), int(rng.integers(0, 2 if small else 3))
            sl = slice(i, i + run)
            if bite:
                if edge == 0:
                    block[:bite, sl] = False
                elif edge == 1:
                    block[H - bite:, sl] = False
                elif edge == 2:
                    block[sl, :bite] = False
                else:
                    block[sl, W - bite:] = False
            i += run
    out = np.where(block, VERM, 0).astype(np.uint8)
    out[letters] = 0
    yy, xx = np.mgrid[:H, :W]
    if small:  # tres talhos em cada margem
        for y in (8, 19, 30):
            for k in range(4):
                out[y - k // 2, 2 + k] = 0
                out[y - k // 2, W - 3 - k] = 0
        return out
    dist = np.stack([cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
                     for m in layers])  # distancia ate cada letra
    near, d = dist.argmin(0), dist.min(0)
    spots = holes(letters, 260)
    for i, m in enumerate(layers):  # um anel de talhos curvos acompanha o peixe
        cy, cx = [v.mean() for v in np.nonzero(m)]
        turn = (np.arctan2(yy - cy, xx - cx) + np.pi) * (m.sum(1) > 0).sum() / 2
        phase = turn % 15
        width = np.where((phase < 2) | (phase > 8), 1.0, 2.0)  # ponta fina
        ring = (near == i) & (d >= 4) & (d < 4 + width) & (phase < 10)
        out[ring & ~spots & erode(block, 3)] = 0
    far = (d >= 10) & erode(block, 4) & ~spots  # fundo aberto: goivadas paralelas
    u, v = (xx + yy) % 8, (xx - yy) % 22
    out[far & (v < 13) & ((u == 0) | ((u == 1) & (v > 2) & (v < 10)))] = 0
    cut = (block & (out == 0) & ~letters).astype(np.uint8)  # sobras de talho viram ruido
    _, ids, stats, _ = cv2.connectedComponentsWithStats(cut)
    out[np.isin(ids, np.nonzero(stats[:, cv2.CC_STAT_AREA] < 6)[0]) & (cut > 0)] = VERM
    return out


def shifted(m, d):
    out = np.zeros(m.shape, bool)
    out[:-d, :-d] = m[d:, d:]
    return out


def hachura(small):
    """Contorno de 1 px e traco diagonal em tres densidades: a sombra cai embaixo a direita."""
    if small:
        layers = word(small_koi(), 40, 4, 1)
    else:
        layers = word([big_koi(c) for c in WORD], 100, 6, 2)
    body = np.logical_or.reduce(layers)
    H, W = body.shape
    yy, xx = np.mgrid[:H, :W]
    out = np.zeros((H, W), np.uint8)
    rim = body & ~erode(body)
    if small:
        dark = body & ~shifted(body, 3)
        out[body & ((xx + yy) % 3 != 0)] = VERM
        out[rim | dark] = VERM
        return out
    dark = body & ~shifted(body, 4)
    mid = body & ~shifted(body, 8) & ~dark
    light = body & ~dark & ~mid
    t = (xx + yy) % 4
    out[(dark & (t < 3)) | (mid & (t < 2)) | (light & (t < 1))] = VERM
    out[rim] = VERM
    return out


def escamas(H, W):
    """Escamas em meia-lua, fileiras desencontradas: arco claro de 1 px sobre vermelho."""
    arc = np.array([(0, 0), (0, 2), (1, 4), (3, 6), (4, 7), (8, 7), (9, 6), (11, 4), (12, 2), (12, 0)])
    out = np.ones((H, W), np.uint8)
    for r, y in enumerate(range(-7, H, 7)):
        for x in range(-12 + 6 * (r % 2), W, 12):
            cv2.polylines(out, [(arc + (x, y)).astype(np.int32)], False, 0, 1, cv2.LINE_8)
    return out > 0


def mestre(small):
    """Carpa de mestre em duas tintas: contorno neutro, folga e escama vermelha por dentro."""
    if small:
        layers = word(small_koi(), 40, 4, 1)
    else:
        layers = word([big_koi(c) for c in WORD], 100, 6, 2)
    body = np.logical_or.reduce(layers)
    eyes = holes(body, 3 if small else 9)
    body = (body | holes(body, 60 if small else 260)) & ~eyes  # a escama toma o lugar da mancha
    out = np.zeros(body.shape, np.uint8)
    if small:
        out[body] = FG
        out[erode(body)] = VERM
        return out
    out[erode(body, 2) & escamas(*body.shape)] = VERM
    out[body & ~erode(body)] = FG
    return out


KANA = (('#####.#.#', '....#....', '....#....', '....#....', '....#....', '....#....', '#####....'),
        ('.#...#.#', '.#......', '.#......', '.###....', '.#..#...', '.#......', '.#......'),
        ('#...#', '#...#', '#...#', '#...#', '....#', '...#.', '.##..'))


def seal(k):
    """Selo vertical com gotori (katakana) em negativo, glifos com traco de k px."""
    glyphs = []
    for rows in KANA:
        g = np.array([[c == '#' for c in r] for r in rows])
        cols = np.where(g.any(0))[0]
        glyphs.append(np.kron(g[:, cols[0]:cols[-1] + 1], np.ones((k, k), bool)))
    pad, sp = (2, 2) if k == 1 else (4, 4)
    w = 9 * k + 2 * pad
    h = 21 * k + 2 * sp + 2 * pad
    out = np.full((h, w), VERM, np.uint8)
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        out[y, x] = 0
    if k > 1:  # filete vazado junto a borda, como num carimbo gravado
        out[2:h - 2, 2] = out[2:h - 2, w - 3] = 0
        out[2, 2:w - 2] = out[h - 3, 2:w - 2] = 0
    y = pad
    for g in glyphs:
        x = (w - g.shape[1]) // 2
        out[y:y + g.shape[0], x:x + g.shape[1]][g] = 0
        y += g.shape[0] + sp
    return out


def selo(small):
    """Nome em koi neutro de traco fino e, no canto, o selo pequeno com o nome em japones."""
    if small:
        layers = word(small_koi(), 40, 3, 1)
    else:
        layers = word([big_koi(c, 1.3) for c in WORD], 92, 6, 2)
    body = np.logical_or.reduce(layers)
    H, W = body.shape
    s = seal(1 if small else 2)
    gap = 5 if small else 11
    out = np.zeros((H, W + gap + s.shape[1] + 1), np.uint8)
    rim = body if small else body & ~erode(body, 2)
    out[:, :W][rim] = FG
    bottom = int(np.where(layers[-1].any(1))[0][-1]) + 1
    bottom = max(bottom, s.shape[0])
    out[bottom - s.shape[0]:bottom, W + gap:W + gap + s.shape[1]] = s
    return out


def gyotaku(small):
    """Impressao de peixe: corpo quase cheio, falhas de pincel seco ao longo do corpo."""
    if small:
        layers = word(small_koi(), 40, 4, 1)
    else:
        layers = word([big_koi(c) for c in WORD], 100, 6, 2)
    H, W = layers[0].shape
    yy, xx = np.mgrid[:H, :W]
    out = np.zeros((H, W), np.uint8)
    for i, m in enumerate(layers):
        eyes = holes(m, 3 if small else 9)
        ink = (m | holes(m, 60 if small else 140)) & ~eyes
        d = depth(ink)
        rng = np.random.default_rng(31 + i)
        out[ink] = VERM
        if small:
            ys, xs = np.where(d >= 3)
            for j in rng.choice(len(ys), 2, replace=False) if len(ys) > 2 else []:
                out[ys[j], xs[j]:xs[j] + 2] = 0
            continue
        low = cv2.resize(rng.random((H // 9 + 2, W // 9 + 2)).astype(np.float32), (W, H),
                         interpolation=cv2.INTER_CUBIC)  # onde o papel pegou pouca tinta
        grain = rng.random((H, W))
        out[ink & (d >= 2) & (grain < np.clip((low - .5) * 1.6, 0, .55))] = 0
        out[ink & ~erode(ink) & (grain < .3)] = 0  # beirada comida
        halo = grow(m, 2) & ~grow(m, 1) & ~holes(m, 4000)  # respingo solto, sem tocar o peixe
        out[halo & (grain > .93)] = VERM
        n, _, _, mid = cv2.connectedComponentsWithStats(eyes.astype(np.uint8))
        for c in mid[1:n]:  # olhos vem aos pares; sao retocados a mao depois da impressao
            if any(6 <= np.hypot(*(c - o)) <= 11 for o in mid[1:n]):
                x, y = np.round(c).astype(int)
                cv2.circle(out, (int(x), int(y)), 3, 0, -1)
                out[y - 1:y + 1, x - 1:x + 1] = FG
    return out


CONCEPTS = [('g1-linoleo', 'G1. Linóleo', linoleo), ('g2-hachura', 'G2. Hachura', hachura),
            ('g3-carpa-de-mestre', 'G3. Carpa de mestre', mestre), ('g4-selo', 'G4. Selo', selo),
            ('g5-gyotaku', 'G5. Gyotaku', gyotaku)]


def sheet_row(title, big, small):
    """Mesmo formato das pranchas, com o logo grande a 2x (a gravura usa mais pixels)."""
    font = ImageFont.truetype('bahnschrift.ttf', 24)
    r = Image.new('RGB', (1960, 300), '#777777')
    dr = ImageDraw.Draw(r)
    for x0, theme in ((0, 'escuro'), (980, 'claro')):
        bg, fg = abas.THEMES[theme]
        dr.rectangle([x0, 0, x0 + 979, 297], fill=bg)
        dr.text((x0 + 20, 8), title, font=font, fill=fg)
        z = abas.scale(abas.rgba(big, theme), 2)
        assert z.width <= 960 and z.height <= 222, (title, z.size)
        r.paste(z, (x0 + (980 - z.width) // 2, 34 + (220 - z.height) // 2), z)
        mini = abas.rgba(small, theme)
        r.paste(mini, (x0 + 965 - mini.width, 255), mini)
    return r


if __name__ == '__main__':
    abas.HERE, abas.sheet_row = HERE, sheet_row
    abas.build(CONCEPTS)
