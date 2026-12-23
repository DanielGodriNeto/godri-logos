# -*- coding: utf-8 -*-
"""GODRI v10 = v3 versao 2 (GODRI de koi, cores) com os peixes separados nos encontros.
Mesmo motor, letras, posicoes, espessuras, cores e manchas. So o inicio/fim da linha central
de alguns peixes muda (e a cintura do bojo do R sobe); o peixe e redesenhado inteiro. Rodar: python -B build_v10.py"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

# motor e letras da v3, sem rodar a parte que grava arquivos
V3 = os.path.join(HERE, '..', 'rodada-03')
ns = {'__file__': os.path.join(V3, 'build_v3.py'), '__name__': 'v3'}
exec(open(ns['__file__'], encoding='utf-8').read().split('NAMES = {')[0], ns)
E, SC, A, LET, PT, PROF = (ns[k] for k in ('E', 'SC', 'A', 'LET', 'PT', 'PROF'))

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

S = 64
WORD = 'GODRI'
GOLD_UP = 4                 # G: unica mudanca, o peixe dourado sobe 4 px inteiro
SPACE, V3_SPACE, PAD = 12, 3, 12   # entre letras (>= 4x a folga), v3, margem (px da grade)
EIGHT = np.ones((3, 3), int)

# Unicas mudancas nos peixes, por (letra, peixe): px tirados na (cabeca, cauda), inclinacao da
# cauda, inicio/fim deslocado (dx, dy, ex) e subida do fim em px. Valores escolhidos no olho.
EDIT = {
    ('O', 0): dict(cut=(6, 10), bend=.3),
    ('O', 1): dict(cut=(6, 10), bend=.3),
    ('D', 1): dict(cut=(7.5, 10), bend=.15),
    ('R', 1): dict(move=(1, 4, 0)),                  # perna sai mais baixo, da cintura nova
    ('R', 2): dict(cut=(7.5, 7), lift=6),            # cintura do bojo sobe para abrir lugar a perna
}
# peixes que se encontram na v3 (folga final 2 a 3 px)
MEETS = [('O', 0, 1), ('D', 0, 1), ('R', 0, 2), ('R', 1, 2)]


M = 8                       # folga de tela em volta da grade 64 da v3 (multiplo de 4: mesmo dither)
T = S + 2 * M               # tela de trabalho: nenhuma cauda encosta na borda


def arr(cv):
    a = np.zeros((T, T, 4), np.uint8)
    for y in range(T):
        for x in range(T):
            if cv.px[y][x]:
                a[y, x] = E.rgb(cv.px[y][x]) + (255,)
    return a


def pad(a):
    return np.pad(a, ((M, M), (M, M), (0, 0)))


def fish(f, s, num, cut=(0.0, 0.0), bend=0.0):
    """Peixe `num` da v3 na escala f. cut = (px tirados na cabeca, px tirados na cauda)."""
    # espessuras de contorno/brilho/sombra continuam as da grade 64, mesmo na tela folgada
    cfg = {k_: (lambda g: lambda _s: g(S))(v) if callable(v) else v for k_, v in SC.cfg_for(S).items()}
    cv = SC.Canvas(T)
    cv.under = None
    z = lambda p: (.5 + (p[0] - .5) * f, .5 + (p[1] - .5) * f)
    path = [z(p) for p in s['path']]
    patches = PT if s['kind'] == 'kohaku' else []
    prof, eye_t, pec_t = PROF, .11, .22
    if any(cut):
        pts, L0 = E.resample(path, 420)
        head, tail = cut[0] / S, cut[1] / S
        i0, i1 = round(head / L0 * 420), 420 - round(tail / L0 * 420)
        path = pts[i0:i1 + 1]
        L1 = E.resample(path, 420)[1]
        near_head = lambda t: t * L0 / L1            # cabeca do mesmo tamanho
        near_tail = lambda t: 1 - (1 - t) * L0 / L1  # base da cauda do mesmo tamanho
        stay = lambda t: (t * L0 - head) / L1        # fica no mesmo lugar da letra
        # as manchas ficam na mesma posicao relativa do peixe: mesmo desenho, sem se juntarem
        prof = [(near_head(t) if t <= .27 else near_tail(t) if t >= .75 else min(max(stay(t), near_head(.3)), near_tail(.72)), w)
                for t, w in PROF]
        eye_t, pec_t = near_head(eye_t), near_head(pec_t)
    k = S / T                   # mesmos px, deslocados M
    spec = dict(path=[((x * S + M) / T + 1e-9, (y * S + M) / T + 1e-9) for x, y in path], W=s['W'] * f * k, prof=prof,
                tail=dict(L=s['L'] * f * k, sp=1.1, bend=bend), pec=s['pec'] * f * k, pec_t=pec_t,
                seed=s['seed'], eye_t=eye_t, patches=patches)
    F = E.build_fish(E.Ctx(T), T, cfg, spec)
    cv.under = [row[:] for row in cv.px]
    SC.paint_fish(cv, F, cfg, A['kinds'][s['kind']], num, s['kind'])
    return arr(cv)


def scale_of(ch):
    """Mesma escala que a v3 usou: a letra inteira fica com a altura do G."""
    h = ns['gmark'](S).height
    b = ns['letter_at'](S, ch, 1.0).getbbox()
    return h / (b[3] - b[1])


def g_fishes():
    cfg, fs = ns['fishes'](S)
    out = []
    for F in fs:  # [ouro, kohaku]
        cv = SC.Canvas(S)
        SC.paint_fish(cv, F, cfg, A['kinds'][F['spec']['kind']], 1, F['spec']['kind'])
        a = np.zeros((S, S, 4), np.uint8)
        for y in range(S):
            for x in range(S):
                if cv.px[y][x]:
                    a[y, x] = E.rgb(cv.px[y][x]) + (255,)
        out.append(pad(a))
    return out


def op(a):
    return a[..., 3] > 0


def union(layers):
    out = np.zeros_like(layers[0])
    for a in layers:
        out[op(a)] = a[op(a)]
    return out


def gap(a, b):
    """Pixels vazios entre duas camadas (contornos incluidos); -1 = se sobrepoem."""
    return int(ndimage.distance_transform_cdt(~op(b), 'chessboard')[op(a)].min()) - 1


def moved(spec, move):
    """Move o inicio (dx, dy) e o fim (ex) da linha central, em px; o meio interpola."""
    dx, dy, ex = (v / S for v in move)
    n = len(spec['path']) - 1
    return dict(spec, path=[(x + dx * (1 - i / n) + ex * i / n, y + dy * (1 - i / n))
                            for i, (x, y) in enumerate(spec['path'])])


def edge(a):
    o = op(a)
    return o[0].any() or o[-1].any() or o[:, 0].any() or o[:, -1].any()


def raised(spec, lift):
    """Sobe o trecho final da linha central (de 40% em diante) `lift` px, com transicao suave."""
    n = len(spec['path']) - 1
    ramp = [max(0, (i / n - .4) / .6) for i in range(n + 1)]
    return dict(spec, path=[(x, y - lift / S * t * t * (3 - 2 * t)) for (x, y), t in zip(spec['path'], ramp)])


def letters():
    """{letra: [camadas v10]}, {letra: imagem v3}, {letra: mudancas}."""
    new, old, cuts = {}, {}, {}
    gold, koi = g_fishes()
    old['G'] = union([gold, koi])
    new['G'] = [np.roll(gold, -GOLD_UP, axis=0), koi]
    for ch in 'ODRI':
        f = scale_of(ch)
        old[ch] = pad(np.array(ns['letter_at'](S, ch, f)))
        layers, done = [], []
        for i, spec in enumerate(LET[ch]):
            e = EDIT.get((ch, i), {})
            spec = raised(moved(spec, e.get('move', (0, 0, 0))), e.get('lift', 0))
            layers.append(fish(f, spec, i + 1, e.get('cut', (0, 0)), e.get('bend', 0.0)))
            if e:
                done.append((i, e))
        new[ch], cuts[ch] = layers, done
    return new, old, cuts


def crop_x(a):
    xs = np.nonzero(op(a))[1]
    return a[:, xs.min():xs.max() + 1]


def rows_of(a):
    ys = np.nonzero(op(a))[0]
    return ys.min(), ys.max() + 1


def v3_tile(u):
    """v3 centrava o recorte de cada letra na linha; devolve o deslocamento vertical."""
    y0, y1 = rows_of(u)
    return y0, y1 - y0


def compose(tiles, ref, space):
    """Posiciona como a v3: o topo de cada letra vem da v3 (`ref`), nao muda com o recuo."""
    boxes = [v3_tile(u) for u in ref]
    h = max(b[1] for b in boxes)
    w = sum(crop_x(t).shape[1] for t in tiles) + space * (len(tiles) - 1) + 2 * PAD
    out = np.zeros((h + 2 * PAD, w, 4), np.uint8)
    x = PAD
    for t, (y0, bh) in zip(tiles, boxes):
        c = crop_x(t)
        top = PAD + (h - bh) // 2 - y0     # linha da tela 64 -> linha da saida
        ys, xs = np.nonzero(op(c))
        assert 0 <= ys.min() + top and ys.max() + top < out.shape[0]
        out[ys + top, x + xs] = c[ys, xs]
        x += c.shape[1] + space
    return out


# noite: paleta do icone escuro (koi-g/v5_dark/make.py), tons de luar chapados
DARK = {
    (18, 48, 47): (10, 24, 46),
    (251, 246, 234): (212, 222, 240), (233, 225, 207): (196, 208, 230), (169, 178, 176): (108, 122, 156),
    (247, 210, 107): (224, 188, 104), (230, 181, 71): (204, 166, 86), (184, 132, 47): (150, 112, 54),
    (238, 106, 69): (210, 90, 70), (216, 69, 43): (186, 62, 58), (165, 46, 34): (130, 40, 48),
}
SUMI, WASHI, INK = (14, 17, 22), (244, 239, 227), (31, 35, 40)


def night(a):
    out = a.copy()
    for y, x in zip(*np.nonzero(op(a))):
        out[y, x, :3] = DARK[tuple(int(v) for v in a[y, x, :3])]
    return out


def up(a, k, bg=None):
    im = Image.fromarray(a, 'RGBA')
    if bg:
        base = Image.new('RGBA', im.size, bg + (255,))
        base.alpha_composite(im)
        im = base
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def small(a, bg, height=40):
    im = Image.fromarray(a[PAD:-PAD, PAD:-PAD], 'RGBA')
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    base = Image.new('RGBA', (im.width + 16, height + 16), bg + (255,))
    base.alpha_composite(im, (8, 8))
    return base


def silhouette(a):
    out = a.copy()
    out[op(out), :3] = 0
    return out


def svg(a, path):
    h, w = a.shape[:2]
    by_color = {}
    for y in range(h):
        x = 0
        while x < w:
            if not a[y, x, 3]:
                x += 1
                continue
            c, e = tuple(int(v) for v in a[y, x, :3]), x + 1
            while e < w and a[y, e, 3] and tuple(a[y, e, :3]) == c:
                e += 1
            by_color.setdefault('#%02x%02x%02x' % c, []).append(f'M{x} {y}h{e - x}v1h-{e - x}z')
            x = e
    body = ''.join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by_color.items())
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 8}" height="{h * 8}" '
                f'shape-rendering="crispEdges" role="img" aria-label="GODRI">{body}</svg>\n')


def tests(new, old, cuts):
    for ch in WORD:
        layers = new[ch]
        u = union(layers)
        gaps = []
        for i, a in enumerate(layers):
            assert (u[op(a)] == a[op(a)]).all(), f'{ch}{i}: peixe diferente da camada'
            assert not edge(a), f'{ch}{i}: encosta na borda da tela'
            for j in range(i + 1, len(layers)):
                assert not (op(a) & op(layers[j])).any(), f'{ch}: intersecao {i}-{j}'
                g = gap(a, layers[j])
                assert g >= 2, f'{ch}: folga {g} entre {i}-{j}'
                if (ch, i, j) in MEETS:
                    assert g <= 3, f'{ch}: folga {g} entre {i}-{j}'
                gaps.append(f'{i}-{j}={g}')
        o = old[ch]
        both = op(u) | op(o)
        same = (u == o).all(axis=2)[both].mean()
        # quanto da diferenca fica a ate 8 px dos encontros da v3 (onde duas camadas da v3 disputavam)
        print(f'{ch}: folgas {gaps or "-"}; {100 * same:.1f}% dos pixels iguais a v3'
              + (f'; mudancas: {cuts[ch]}' if ch in cuts else ''))
    total_o = [old[c] for c in WORD]
    total_n = [union(new[c]) for c in WORD]
    near(new, old)
    mins = []
    img = compose(total_n, total_o, SPACE)
    x = PAD
    for a, b in zip(total_n, total_n[1:]):
        x += crop_x(a).shape[1]
        left, right = img[:, :x], img[:, x:x + SPACE + crop_x(b).shape[1]]
        full = np.zeros_like(img)
        full[:, :x] = left
        other = np.zeros_like(img)
        other[:, x:x + right.shape[1]] = right
        mins.append(gap(full, other))
        x += SPACE
    print('folga real entre letras (px):', mins)
    assert min(mins) >= 12


def near(new, old, radius=9):
    """Fracao dos pixels diferentes que fica perto de um encontro (ponta recuada ou antiga)."""
    for ch in 'GODR':
        u = union(new[ch])
        diff = (u != old[ch]).any(axis=2)
        if ch == 'G':
            zone = op(np.roll(new[ch][0], GOLD_UP, axis=0)) | op(new[ch][0])
        else:
            f = scale_of(ch)
            v3_layers = [fish(f, s, n + 1) for n, s in enumerate(LET[ch])]
            zone = np.zeros((T, T), bool)
            for _, i, j in (m for m in MEETS if m[0] == ch):
                zone |= ndimage.binary_dilation(op(v3_layers[i]), EIGHT, 2) & ndimage.binary_dilation(op(v3_layers[j]), EIGHT, 2)
            zone = ndimage.binary_dilation(zone, EIGHT, radius)
        print(f'{ch}: {100 * (diff & zone).sum() / max(1, diff.sum()):.0f}% da diferenca fica a ate {radius} px dos encontros')


def font(n):
    return ImageFont.truetype('bahnschrift.ttf', n)


def sheet(rows, path, width):
    h = sum(im.height + 56 for _, im, _ in rows)
    out = Image.new('RGBA', (width, h), WASHI + (255,))
    d, y = ImageDraw.Draw(out), 0
    for label, im, bg in rows:
        d.rectangle([0, y, width, y + im.height + 55], fill=bg)
        d.text((20, y + 14), label, font=font(24), fill=INK if sum(bg) > 380 else WASHI)
        out.alpha_composite(im, ((width - im.width) // 2, y + 46))
        y += im.height + 56
    out.save(path)


def strip(images, bg, gap_px=60):
    out = Image.new('RGBA', (sum(i.width for i in images) + gap_px * (len(images) - 1), max(i.height for i in images)), bg + (255,))
    x = 0
    for i in images:
        out.alpha_composite(i, (x, (out.height - i.height) // 2))
        x += i.width + gap_px
    return out


def main():
    new, old, cuts = letters()
    tests(new, old, cuts)
    ref = [old[c] for c in WORD]
    v3 = compose(ref, ref, V3_SPACE)
    light = compose([union(new[c]) for c in WORD], ref, SPACE)
    dark = night(light)

    # prova de que a base e a v3 de verdade: compara com o PNG entregue
    png = Image.open(os.path.join(V3, '02-cor-washi-grande.png')).convert('RGBA')
    png = np.array(png.resize((png.width // 6, png.height // 6), Image.NEAREST))
    got = v3[PAD:-PAD, PAD:-PAD]
    print('base v3 x PNG v3:', 'identica' if png.shape == got.shape and (png[op(png)] == got[op(png)]).all() and (op(png) == op(got)).all()
          else f'DIFERE {png.shape} {got.shape}')

    svg(light, os.path.join(HERE, 'godri.svg'))
    up(light, 8).save(os.path.join(HERE, 'godri-transparente.png'))
    up(light, 8, WASHI).save(os.path.join(HERE, 'godri-claro.png'))
    up(dark, 8, SUMI).save(os.path.join(HERE, 'godri-escuro.png'))

    sheet([('v3 (claro)', up(v3, 5, WASHI), WASHI), ('v10 (claro)', up(light, 5, WASHI), WASHI),
           ('v3 (escuro)', up(v3, 5, SUMI), SUMI), ('v10 (escuro)', up(dark, 5, SUMI), SUMI),
           ('40 px de altura: v3 | v10 | v10 escuro', strip([small(v3, WASHI), small(light, WASHI), small(dark, SUMI)], WASHI), WASHI),
           ('silhueta: v3 em cima, v10 embaixo', up(silhouette(v3), 3, WASHI), WASHI),
           ('', up(silhouette(light), 3, WASHI), WASHI)],
          os.path.join(HERE, 'prancha.png'), light.shape[1] * 5 + 60)

    # zoom por letra, para conferir (v3 em cima, v10 embaixo)
    zoom = os.environ.get('ZOOM')
    if zoom:
        cols = []
        for c in WORD:
            a, b = (compose([t], [old[c]], 0) for t in (old[c], union(new[c])))
            cols.append((c, strip([up(a, 7, WASHI), up(b, 7, WASHI), up(silhouette(b), 7, WASHI)], (200, 60, 60), 8)))
        for c, im in cols:
            im.save(os.path.join(zoom, f'zoom-{c}.png'))
    print('grade:', light.shape[1], 'x', light.shape[0])


if __name__ == '__main__':
    main()
