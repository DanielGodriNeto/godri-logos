# -*- coding: utf-8 -*-
"""GODRI em koi, v9: o motor do icone original (koi-g/v2), mesma grade de pixel. Rodar: python -B build_v9.py"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GODRI = os.path.join(os.environ.get('GODRI_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godri'),
                     'assets', 'icons', 'koi-g')
sys.path[:0] = [os.path.join(GODRI, 'v2')]
import engine as E, scenes as SC
from directions import A

S, OX = 128, 30                      # tela de trabalho; o (0,0) do icone 64x64 fica em (OX,OX)
C64 = SC.cfg_for(64)                 # regras de detalhe do icone 64, qualquer que seja a tela
CFG = dict(C64, pec_min=0, pel_min=0, ridge_min=0, eye_min=0, trans_min=0, nostril_min=999)
for k in ('outline_w', 'rays', 'hi_w', 'sh_w', 'eye'):
    CFG[k] = (lambda f: lambda _s: f(64))(C64[k])
GOLD, KOI = A['fish']                # especificacoes originais
BIG, TAIL, PEC = KOI['W'] * 64, KOI['tail']['L'] * 64, KOI['pec'] * 64
A['kinds']['ogon']['patch'] = A['kinds']['kohaku']['patch']   # dourado dos letreiros tem manchas


def paint(spec):
    cv = SC.Canvas(S)
    F = E.build_fish(E.Ctx(S), S, CFG, spec)
    SC.paint_fish(cv, F, CFG, A['kinds'][spec['kind']], 1, spec['kind'])
    a = np.zeros((S, S, 4), np.uint8)
    for y in range(S):
        for x in range(S):
            if cv.px[y][x]:
                a[y, x] = E.rgb(cv.px[y][x]) + (255,)
    return a


def original(i, dx=0, dy=0):
    """Peixe do icone, pixel por pixel, apenas transladado por inteiros."""
    sp = dict(A['fish'][i])
    path = sp['path'](64) if callable(sp['path']) else sp['path']
    k = 64 / S
    sp.update(path=[((x * 64 + OX + dx) / S, (y * 64 + OX + dy) / S) for x, y in path],
              W=sp['W'] * k, pec=sp['pec'] * k, tail=dict(sp['tail'], L=sp['tail']['L'] * k))
    return paint(sp)


def prof(length):
    """Perfil do kohaku do G em pixels: cabeca e cauda com o mesmo tamanho em qualquer comprimento."""
    return [(0, 0), (1 / length, .52), (4.2 / length, .80), (min(11 / length, .18), .95),
            (.30, 1.0), (.48, .89), (.68, .66), (.86, .43), (1, .35)]


# manchas do kohaku em px a partir da cabeca: (s, lado, meio_comp, meia_larg_rel, ang, tremor)
SPOTS = [(8, 0, 4.6, .85, 0, .2), (23, .12, 5.6, .72, .2, .22), (37, -.18, 4.4, .62, -.3, .25)]


def fish(kind, ctrl, w=BIG, tail=TAIL, pec=PEC, patches=None, seed=2, sp=None, mirror=False):
    """Koi derivado do original: caminho em px do icone, cabeca primeiro; so o comprimento muda."""
    path = E.catmull([((x + OX) / S, (y + OX) / S) for x, y in ctrl], 60)
    pts, length = E.resample(path, 420)
    length *= S

    def heading(i):
        return E.unit((pts[i][0] - pts[i - 2][0], pts[i][1] - pts[i - 2][1]))

    a, b = heading(420 - int(420 * min(.5, tail / length))), heading(420)
    bend = max(-.4, min(.4, .5 * math.asin(max(-1, min(1, a[0] * b[1] - a[1] * b[0])))))  # cauda segue a curva
    base = GOLD if kind == 'ogon' else KOI
    if patches is None:
        patches = [(s / length, v, h / length, rv, ang, j) for s, v, h, rv, ang, j in SPOTS]
    if mirror:
        patches = [(t, -v, rt, rv, -ang, j) for t, v, rt, rv, ang, j in patches]
    eye_t = max(base.get('eye_t', .105) if kind == 'kohaku' else .12, 5.5 / length)
    return paint(dict(kind=kind, path=path, W=w / S, pec=pec / S, pec_t=base['pec_t'], seed=seed,
                      prof=prof(length), pec_ang=base.get('pec_ang', 42), eye_t=eye_t,
                      tail=dict(L=tail / S, sp=sp or base['tail']['sp'], bend=bend), patches=patches))


# ------------------------------------------------------------ letras (quadro do G: de y=3 a 60 no icone)
STEM = [(10, 7), (11, 18), (9.5, 34), (10, 49)]
SHIFT_GOLD = -4                      # unica mudanca no G: o peixe pequeno sobe 4 px inteiro


def ring(a0, a1, n=10):
    """Meio O: pontos de controle numa elipse (graus, anti-horario)."""
    return [(25 + 18 * math.cos(a), 32 - 17.6 * math.sin(a))
            for a in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]


def letters():
    return {
        'G': [original(0, 0, SHIFT_GOLD), original(1)],
        'O': [fish('kohaku', ring(65, 173), seed=2), fish('kohaku', ring(245, 353), seed=5)],
        'D': [fish('kohaku', STEM, seed=7),
              fish('kohaku', [(25, 10.5), (36, 11), (44, 22), (45, 34), (39, 45), (30, 50)], seed=4, mirror=True)],
        'R': [fish('kohaku', STEM, seed=7),
              fish('kohaku', [(28, 15), (40, 14), (51, 20), (53, 25), (54, 27)], seed=9, sp=1.0),
              fish('ogon', [(24, 34), (35.8, 41.5), (45.8, 45.7), (52, 49)], w=6.0, tail=10.5, pec=6.5,
                   seed=8, sp=1.0, patches=[(.3, .1, .16, .7, .2, .22), (.66, -.2, .11, .6, -.3, .25)])],
        'I': [fish('ogon', STEM, pec=8, seed=11)],
    }


def op(a):
    return a[..., 3] > 0


def union(layers):
    out = np.zeros((S, S, 4), np.uint8)
    for a in layers:
        out[op(a)] = a[op(a)]
    return out


def gap(a, b):
    """Pixels vazios entre duas camadas (contornos incluidos)."""
    return int(ndimage.distance_transform_cdt(~op(b), 'chessboard')[op(a)].min()) - 1


# ------------------------------------------------------------ cores e composicao
SUMI, WASHI, INK = (14, 17, 22), (244, 239, 227), (31, 35, 40)
SPACE, PAD = 11, 12                  # entre letras (bem maior que a folga interna de 2-3) e margem
EIGHT = np.ones((3, 3), int)
# escuro: cores chapadas, branco e dourado perto do claro (o luar pontilhado do icone escuro saiu)
DARK = {
    (18, 48, 47): (10, 24, 46),                                                       # contorno
    (251, 246, 234): (246, 244, 238), (233, 225, 207): (228, 221, 206), (169, 178, 176): (156, 168, 180),
    (247, 210, 107): (247, 210, 107), (230, 181, 71): (230, 181, 71), (184, 132, 47): (184, 132, 47),
    (238, 106, 69): (234, 102, 68), (216, 69, 43): (212, 68, 44), (165, 46, 34): (160, 44, 36),
}


def night(a):
    out = a.copy()
    for y, x in zip(*np.nonzero(op(a))):
        out[y, x, :3] = DARK[tuple(int(v) for v in a[y, x, :3])]
    return out


def compose(L, dark=False):
    """RGBA na grade do icone: letras lado a lado, todas na mesma linha (y do icone preservado)."""
    tiles, tops, bots = [], [], []
    for layers in L.values():
        u = union(layers)
        ys, xs = np.nonzero(op(u))
        if dark:
            u = night(u)
        tiles.append(u[:, xs.min():xs.max() + 1])
        tops.append(ys.min())
        bots.append(ys.max())
    y0, y1 = min(tops), max(bots) + 1
    w = sum(t.shape[1] for t in tiles) + SPACE * (len(tiles) - 1) + 2 * PAD
    out = np.zeros((y1 - y0 + 2 * PAD, w, 4), np.uint8)
    x = PAD
    for t in tiles:
        out[PAD:PAD + y1 - y0, x:x + t.shape[1]] = t[y0:y1]
        x += t.shape[1] + SPACE
    return out


def up(a, k, bg=None):
    im = Image.fromarray(a, 'RGBA')
    if bg:
        base = Image.new('RGBA', im.size, bg + (255,))
        base.alpha_composite(im)
        im = base
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def svg(a, path):
    h, w = a.shape[:2]
    by_color = {}
    for y in range(h):
        x = 0
        while x < w:
            if not a[y, x, 3]:
                x += 1
                continue
            c, e = tuple(a[y, x, :3]), x + 1
            while e < w and a[y, e, 3] and tuple(a[y, e, :3]) == c:
                e += 1
            by_color.setdefault('#%02x%02x%02x' % c, []).append(f'M{x} {y}h{e - x}v1h-{e - x}z')
            x = e
    body = ''.join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by_color.items())
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 8}" height="{h * 8}" '
                f'shape-rendering="crispEdges" role="img" aria-label="GODRI">{body}</svg>\n')


def small(a, height, bg):
    """Reducao real para `height` px de altura (sem a margem), como o logo apareceria pequeno."""
    im = Image.fromarray(a[PAD:-PAD, PAD:-PAD], 'RGBA')
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    base = Image.new('RGBA', (im.width + 16, height + 16), bg + (255,))
    base.alpha_composite(im, (8, 8))
    return base


def font(size):
    try:
        return ImageFont.truetype('bahnschrift.ttf', size)
    except OSError:
        return ImageFont.load_default()


def sheet(rows, width, path):
    """rows: (rotulo, imagem, cor de fundo)."""
    h = sum(im.height + 52 for _, im, _ in rows)
    out = Image.new('RGBA', (width, h), WASHI + (255,))
    d, y = ImageDraw.Draw(out), 0
    for label, im, bg in rows:
        d.rectangle([0, y, width, y + im.height + 52], fill=bg)
        d.text((20, y + 14), label, font=font(24), fill=INK if sum(bg) > 380 else WASHI)
        out.alpha_composite(im, ((width - im.width) // 2, y + 46))
        y += im.height + 52
    out.save(path)


def strip(images, bg, gap_px=60):
    w = sum(i.width for i in images) + gap_px * (len(images) - 1)
    out = Image.new('RGBA', (w, max(i.height for i in images)), bg + (255,))
    x = 0
    for i in images:
        out.alpha_composite(i, (x, (out.height - i.height) // 2))
        x += i.width + gap_px
    return out


def tests(L):
    def parts(mask):
        return ndimage.label(mask, EIGHT)[1]

    report = []
    for name, layers in L.items():
        u = union(layers)
        for i, a in enumerate(layers):
            assert parts(op(a)) == 1, f'{name}{i}: pixel solto'
            assert (u[op(a)] == a[op(a)]).all(), f'{name}{i}: peixe diferente da camada'
            ys, xs = np.nonzero(op(a))
            assert 0 < xs.min() and xs.max() < S - 1 and 0 < ys.min() and ys.max() < S - 1, f'{name}{i}: cortado'
        gaps = []
        for i in range(len(layers)):
            for j in range(i + 1, len(layers)):
                assert not (op(layers[i]) & op(layers[j])).any(), f'{name}: intersecao {i}-{j}'
                gaps.append(gap(layers[i], layers[j]))
                assert 2 <= gaps[-1] <= 3, f'{name}: folga {gaps[-1]} entre {i}-{j}'
        assert parts(op(u)) == len(layers), f'{name}: peixes se tocam'
        ys = np.nonzero(op(u))[0]
        top, bot = ys.min() - OX, ys.max() - OX
        assert (top, bot) == (3, 60), f'{name}: desalinhada {top}..{bot}'
        report.append(f'{name}: {len(layers)} peixe(s), folgas {gaps}, y {top}..{bot}')
    assert parts(op(compose(L))) == sum(map(len, L.values()))

    icon = np.array(Image.open(os.path.join(GODRI, 'v3', 'icon_64_base_noThird.png')).convert('RGBA'))
    for i, (dy, name) in enumerate(((SHIFT_GOLD, 'dourado'), (0, 'kohaku'))):
        ref = original(i)
        assert (np.roll(ref, dy, axis=0) == L['G'][i]).all(), f'G {name}: nao e so translacao'
        crop = ref[OX:OX + 64, OX:OX + 64]
        m = op(crop)
        same = (crop[m][:, :3] == icon[m][:, :3]).all(axis=1).mean()
        report.append(f'G {name} x icone original: {100 * same:.1f}% dos pixels iguais')
    before = [original(0), original(1)]
    report.append(f'G original: folga {gap(*before)} px, pixels de contorno sobrepostos '
                  f'{int((op(before[0]) & op(before[1])).sum())}; v9: folga {gap(*L["G"])} px')
    return report


def main():
    L = letters()
    print('\n'.join(tests(L)))
    light, dark = compose(L), compose(L, dark=True)
    k = 8
    svg(light, os.path.join(HERE, 'godri.svg'))
    up(light, k).save(os.path.join(HERE, 'godri-transparente.png'))
    up(light, k, WASHI).save(os.path.join(HERE, 'godri-claro.png'))
    up(dark, k, SUMI).save(os.path.join(HERE, 'godri-escuro.png'))

    width = light.shape[1] * 6 + 80
    sil = light.copy()
    sil[op(sil), :3] = 0
    sheet([('v9 claro', up(light, 6, WASHI), WASHI),
           ('v9 escuro', up(dark, 6, SUMI), SUMI),
           ('40 px de altura', strip([small(light, 40, WASHI), small(dark, 40, SUMI)], WASHI), WASHI),
           ('silhueta: grande e a 40 px', strip([up(sil, 2, WASHI), small(sil, 40, WASHI)], WASHI), WASHI)],
          width, os.path.join(HERE, 'prancha.png'))

    icon = Image.open(os.path.join(GODRI, 'v2', 'A_best_512.png')).convert('RGBA')
    v3 = Image.open(os.path.join(HERE, '..', 'rodada-03', '02-cor-washi-grande.png')).convert('RGBA')
    if v3.width > width - 40:
        v3 = v3.resize((width - 40, round(v3.height * (width - 40) / v3.width)), Image.NEAREST)
    sheet([('original (icone)', icon, WASHI), ('v3, versao 2', v3, WASHI), ('v9', up(light, 6, WASHI), WASHI)],
          width, os.path.join(HERE, 'comparacao.png'))
    print('tamanho na grade:', light.shape[1], 'x', light.shape[0])


if __name__ == '__main__':
    main()
