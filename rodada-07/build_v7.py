# -*- coding: utf-8 -*-
"""GODRI em koi (v7): cada peixe e desenhado inteiro, num caminho proprio, em camada propria.
Nada e cortado: o vao sai do COMPRIMENTO do caminho (o peixe nasce menor, nunca aparado).
Rodar: python -B build_v7.py  (falha com assert se algum teste nao passar)"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GODRI_DIR = os.environ.get('GODRI_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'godri')
sys.path.insert(0, os.path.join(GODRI_DIR, 'assets', 'icons', 'koi-g', 'v2'))
import engine as E
from directions import RD, WH, GD, PA

H = 66                 # altura das letras, em pixels da grade
GAP = 4                # pixels vazios entre dois peixes (corpo ~17 px: 1/4 a 1/5)
SPACE = 11             # pixels vazios entre letras
K = 6                  # ampliacao inteira dos PNG
S, PAD = 112, 24       # tela de trabalho por peixe e folga em volta da letra

KINDS = dict(k=dict(body=WH, patch=RD, fin=(WH[1], WH[2]), eye=PA['ol'], ol=PA['ol']),
             g=dict(body=GD, fin=(GD[0], GD[1]), eye=PA['ol'], ol=PA['ol']))
CFG = dict(pec_min=0, pel_min=0, ridge_min=0, eye_min=0, nostril_min=999, trans_min=999,
           outline_w=lambda s: 1, rays=lambda s: 3, hi_w=lambda s: 1, sh_w=lambda s: 2, eye=lambda s: 1)
PROF = [(0, 0), (.015, .36), (.07, .68), (.17, .93), (.29, 1.0), (.50, .90), (.74, .70), (1.0, .44)]
TAIL = [(0, None), (.28, .40), (.62, .62), (1.0, .72), (1.04, .50), (.90, .26), (.80, 0)]  # meio-leque cheio


# ---------------------------------------------------------------- caminhos, em pixels
def line(a, b):
    n = max(2, int(math.dist(a, b) * 4))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def arc(cx, cy, rx, ry, a0, a1):
    """Angulos em graus, sentido matematico (90 = topo)."""
    n = 400
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy - ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, p3):
    out = []
    for i in range(201):
        t = i / 200; u = 1 - t
        out.append(tuple(u**3 * p0[j] + 3 * u*u*t * p1[j] + 3 * u*t*t * p2[j] + t**3 * p3[j] for j in (0, 1)))
    return out


class Spine:
    """Caminho cabeca -> cauda, amostrado por comprimento de arco."""
    def __init__(self, *parts):
        pts = [p for part in parts for p in part]
        self.p = [pts[0]] + [b for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-6]
        self.s = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(self.p, self.p[1:])])]
        self.x = np.array([p[0] for p in self.p]); self.y = np.array([p[1] for p in self.p])
        self.len = float(self.s[-1])

    def at(self, s):
        """ponto e tangente; alem das pontas segue reto."""
        q = min(max(s, 0), self.len)
        a, b = max(q - 1.5, 0), min(q + 1.5, self.len)
        T = E.unit((np.interp(b, self.s, self.x) - np.interp(a, self.s, self.x),
                    np.interp(b, self.s, self.y) - np.interp(a, self.s, self.y)))
        return (float(np.interp(q, self.s, self.x)) + T[0] * (s - q), float(np.interp(q, self.s, self.y)) + T[1] * (s - q)), T


class Fish:
    def __init__(self, name, kind, spine, r, tail=14, start=0.0, end=None, patches=(), seed=1, pec=10.0, pel=5.5, pec_at=16.5, spread=1.0, fins=(1.0, 1.0)):
        self.name, self.kind, self.spine, self.r, self.tail = name, kind, spine, r, tail
        self.start, self.end = start, spine.len if end is None else end
        self.patches, self.seed, self.pec, self.pel = patches, seed, pec, pel
        self.pec_at, self.spread, self.fins = pec_at, spread, fins   # fins: (lado +1, lado -1)

    def render(self):
        """Camada RGBA propria (S x S), com o peixe inteiro."""
        cx, sp = E.Ctx(S), self.spine
        u = lambda p: ((p[0] + PAD) / S, (p[1] + PAD) / S)
        Lb = self.end - self.start - self.tail          # corpo: do focinho ao pedunculo
        n = 300
        smp = [sp.at(self.start + Lb * i / n) for i in range(n + 1)]
        pts = [u(p) for p, _ in smp]
        T = [t for _, t in smp]
        N = [(-t[1], t[0]) for t in T]
        wid = [self.r * E.wprof(i / n, PROF) / S for i in range(n + 1)]
        body = cx.discs(pts, wid)

        # cauda: segue a curva do proprio caminho (nunca um leque reto saindo da letra)
        def tpt(uu, v):
            p, t = sp.at(self.start + Lb + uu * self.tail)
            return u((p[0] - t[1] * v * self.tail, p[1] + t[0] * v * self.tail))
        b = self.r * .44 / self.tail
        side = [(a, b if v is None else v) for a, v in TAIL]
        poly = []
        for sign, seq in ((1, side), (-1, side[::-1][1:])):
            for (a0, v0), (a1, v1) in zip(seq, seq[1:]):
                poly += [tpt(a0 + (a1 - a0) * i / 8, sign * (v0 + (v1 - v0) * i / 8) * (1 if a0 < .2 else self.spread)) for i in range(9)]
        F = dict(pts=pts, T=T, N=N, wid=wid, n=n, body=body, tail=cx.poly(poly), pec={}, pel={}, finrays=[],
                 tail_base=pts[-1], tail_dir=T[-1], tail_L=self.tail / S)
        F['tail_pt'] = lambda uu, v: tpt(uu * .92, v * .8)
        for part, at, Lf, ang, wf in (('pec', self.pec_at, self.pec, 50, .30), ('pel', Lb * .66, self.pel, 48, .22)):
            i = min(n, int(at / Lb * n))
            for s in (1, -1):
                if not Lf or not self.fins[0 if s == 1 else 1]:
                    continue
                m = self.fins[0 if s == 1 else 1]           # nadadeira de fora menor: nao estoura a linha
                g, b0, tip = E.fin_geom(pts[i], T[i], N[i], s, wid[i], Lf * m / S, ang, wf, base_in=.75)
                F[part][s] = cx.poly(g)
                if part == 'pec':
                    F['finrays'].append((b0, tip))
        pm = cx.empty()
        if self.kind == 'k':
            for k, (s, v, ls, lv) in enumerate(self.patches):   # s,ls em px ao longo; v,lv em raios
                i = max(0, min(n, int(s / Lb * n)))
                c = (pts[i][0] + N[i][0] * v * wid[i], pts[i][1] + N[i][1] * v * wid[i])
                a = math.atan2(T[i][1], T[i][0])
                pm = E.OR(pm, cx.poly(E.blob(c[0], c[1], ls / S, lv * self.r / S, a, self.seed * 31 + k, jit=.14)))
        F['patch'] = E.AND(pm, body)
        U = E.OR(body, F['tail'])
        for m in list(F['pec'].values()) + list(F['pel'].values()):
            U = E.OR(U, m)
        F['U'] = U
        F['spec'] = dict(tail=dict(L=self.tail / S, sp=1.0), eye_t=7.6 / Lb, patches=[])
        kd = KINDS[self.kind]
        cv = E.Canvas(S)
        E.paint_fish(cv, F, CFG, kd, 1, self.name)
        img = np.zeros((S, S, 4), np.uint8)
        for y in range(S):
            for x in range(S):
                if cv.px[y][x]:
                    img[y, x] = E.rgb(cv.px[y][x]) + (255,)
        return tidy(img)

def tidy(img):
    """acabamento do proprio desenho: tira farpas da area colorida e refaz um contorno de 1 px, fechado."""
    ol = np.array(E.rgb(PA['ol']), np.uint8)
    cross = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.uint8)
    col = ((img[:, :, 3] > 0) & (img[:, :, :3] != ol).any(2)).astype(np.uint8)
    for _ in range(2):
        col[cv2.filter2D(col, -1, cross, borderType=cv2.BORDER_CONSTANT) <= 1] = 0
    ring = cv2.dilate(col, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) - col
    out = np.zeros_like(img)
    out[col == 1] = img[col == 1]
    out[ring == 1] = (*ol, 255)
    return out


# ---------------------------------------------------------------- medidas
def mask(layer):
    return layer[:, :, 3] > 0


def gap_px(a, b):
    """pixels vazios (distancia euclidiana) entre duas camadas."""
    d = cv2.distanceTransform((~a).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    return float(d[b].min()) - 1


def solve(fish, other_masks, attr, lo, hi):
    """Acha o maior peixe (end) ou o mais avancado (start) que respeita o vao. So muda o caminho."""
    grow_is_up = attr == 'end'
    best = None
    vals = np.arange(lo, hi + .001, .25)
    for v in (vals[::-1] if grow_is_up else vals):
        if fish.end - (v if attr == 'start' else fish.start) - fish.tail < 10 and attr == 'start':
            break                                    # peixe curto demais para ter cara
        setattr(fish, attr, float(v))
        m = mask(fish.render())
        if min(gap_px(o, m) for o in other_masks) >= GAP - .65:
            best = float(v)
            break
    if best is None and os.environ.get('DRAFT'):
        print('SEM SOLUCAO', fish.name, attr); best = float(lo)
    assert best is not None, (fish.name, attr, 'sem solucao')
    setattr(fish, attr, best)


# ---------------------------------------------------------------- letras
R = 9.3                 # raio maximo do corpo do O (~19 px = 0,28 da altura, como na v3)
RS = 7.7                # hastes (a v3 tambem afina as hastes)
I_ = 10.0               # recuo do eixo das hastes em relacao a borda da letra
TL = 13                 # comprimento da cauda
PEC = 9.0
RING = (0, 1.0)         # peixes curvos: sem toco por fora (contorno limpo), nadadeira inteira por dentro
TANCHO = [(8, 0, 4.6, .58)]


def ext(*fishes):
    ys = np.nonzero(np.logical_or.reduce([mask(f.render()) for f in fishes]).any(1))[0]
    return int(ys.min()) - PAD, int(ys.max()) - PAD


def stem(name, kind, x, seed, patches=(), sway=1.6, down=False, r=None, **kw):
    """Haste: koi inteiro, ajustado para ir exatamente de 0 a H. down=True: cabeca embaixo."""
    kw.setdefault('pec', PEC)
    y0, y1 = 1.0, H - 1.0                      # pontas do caminho, corrigidas ate o desenho fechar em 0..H
    for _ in range(6):
        ys = [y0, y0 + (y1 - y0) / 3, y0 + 2 * (y1 - y0) / 3, y1]
        pts = [(x, ys[0]), (x + sway, ys[1]), (x - sway, ys[2]), (x, ys[3])]
        if down:
            pts = pts[::-1]
        f = Fish(name, kind, Spine(bez(*pts)), r or RS, tail=TL, patches=patches, seed=seed, pel=0, spread=.9, **kw)
        f.end = f.spine.len - 1.0
        top, base = ext(f)
        if (top, base) == (0, H):
            break
        y0 -= top
        y1 += H - base
    return f


def round_letter(make):
    """O e G passam 1 px acima e 1 abaixo das hastes (overshoot optico)."""
    want = (-1, H + 1)
    cy, ry = H / 2, H / 2 - R
    for _ in range(6):
        fishes = make(cy, ry)
        top, base = ext(*fishes)
        if (top, base) == want:
            break
        cy += ((want[0] - top) + (want[1] - base)) / 2
        ry += ((top - want[0]) + (want[1] - base)) / 2
    return fishes


def letter_G():
    def make(cy, ry):
        cx, rx = 29.0, 29.0 - R
        big = Fish('G-arco', 'k', Spine(arc(cx, cy, rx, ry, 50, 345)), R - 2.2, tail=TL, seed=2, fins=RING, pec=PEC, pel=0,
                   patches=[(9, 0, 3.6, .46), (29, .35, 7, 1.0), (52, -.35, 7.5, 1.0), (75, .3, 6.5, .95), (93, -.1, 4, .8)])
        xr, yb = cx + rx + 1.0, cy + 2.0
        gold = Fish('G-barra', 'g', Spine(line((cx, yb), (xr - 7, yb)), arc(xr - 7, yb + 7, 7, 7, 90, 0),
                                          line((xr, yb + 7), (xr, H + 8))),
                    R - 4.4, tail=10, pec=5.5, pel=0, pec_at=12)
        gold.end = gold.spine.len - 8 - 4.0
        solve(big, [mask(gold.render())], 'end', 60, big.spine.len)
        return [big, gold]
    return round_letter(make)


def letter_O():
    def make(cy, ry):
        cx, rx = 36.0, 36.0 - R
        a = Fish('O-alto', 'k', Spine(arc(cx, cy, rx, ry, 90, 90 + 240)), R, tail=TL, seed=5, fins=RING, pec=PEC, pel=0,
                 patches=[(8, 0, 3.8, .55), (25, .3, 6.5, 1.0), (45, -.35, 7.5, 1.0), (63, .2, 4.5, .85)])
        b = Fish('O-kohaku', 'k', Spine(arc(cx, cy, rx, ry, 270, 270 + 240)), R, tail=TL, seed=6, fins=RING, pec=PEC, pel=0,
                 patches=[(9, 0, 3.6, .46), (28, -.35, 7, .95), (46, .35, 7, .95), (62, -.1, 4, .7)])
        for v in np.arange(a.spine.len, 40, -.25):
            a.end = b.end = float(v)
            if gap_px(mask(a.render()), mask(b.render())) >= GAP - .65:
                return [a, b]
        raise AssertionError('O sem solucao')
    return round_letter(make)


def bowl(x0, xc, ytop, ybot, rx, back=14):
    """Barriga: sai da haste embaixo (cabeca) e volta a haste em cima (cauda)."""
    ry = (ybot - ytop) / 2
    return Spine(line((x0, ybot), (xc, ybot)), arc(xc, ytop + ry, rx, ry, 270, 450), line((xc, ytop), (x0 - back, ytop)))


def line_len(sp):
    """comprimento da reta final (horizontal) do caminho."""
    y = sp.y[-1]; i = len(sp.y) - 1
    while i > 0 and abs(sp.y[i - 1] - y) < 1e-6:
        i -= 1
    return float(sp.s[-1] - sp.s[i])


def fit_bowl(b, others):
    arc_end = b.spine.len - line_len(b.spine)
    b.end = float(arc_end - 7)
    solve(b, others, 'start', 0, 40)
    solve(b, others, 'end', arc_end - 16, b.spine.len)


def letter_D():
    s = stem('D-haste', 'g', I_ - 1.5, 3, down=True, pec_at=18, fins=(0, 1.0))
    y0, y1 = 8.6, H - 8.6
    for _ in range(4):
        b = Fish('D-barriga', 'k', bowl(17, 24, y0, y1, 20), R - 1.3, tail=TL, seed=4, fins=RING, pel=0, pec=PEC - 1,
                 patches=[(9, 0, 3.6, .46), (29, .3, 7.5, 1.0), (50, -.35, 7.5, 1.0), (72, .25, 6, .9)])
        fit_bowl(b, [mask(s.render())])
        top, base = ext(b)
        y0 -= top
        y1 += H - base
    return [s, b]


def letter_R():
    s = stem('R-haste', 'k', I_ - 1.5, 7, patches=[(9, 0, 3.4, .46), (27, -.3, 5.5, .95), (42, .3, 5, .85)], pec_at=19, fins=(1.0, 0), r=RS - .9)
    sm = mask(s.render())
    # barriga primeiro: cauda no topo da haste, cabeca de volta na cintura
    y0 = 7.8
    for _ in range(4):
        b = Fish('R-barriga', 'k', bowl(17, BX, y0, RW, BR), R - 3.1, tail=TL - 1, seed=9, fins=RING, pel=0, pec=7.0,
                 patches=[(6, 0, 3.0, .50), (19, .3, 5.0, 1.0), (34, -.3, 5.0, .95)])
        fit_bowl(b, [sm])
        y0 -= ext(b)[0]
    bm = mask(b.render())
    # perna: cabeca na cintura (junto a haste), descendo ate a linha de base; cauda aberta = pe do R
    a, c1, c2, d = LEG
    y1 = d[1]
    for _ in range(6):
        leg = Fish('R-perna', 'g', Spine(bez(a, c1, c2, (d[0], y1))), LR, tail=TL - 1, seed=8, pec=6.0, pel=0, pec_at=12,
                   fins=(1.0, 0))
        leg.end = leg.spine.len - 1.0
        base = ext(leg)[1]
        if base == H:
            break
        y1 += H - base
    solve(leg, [sm, bm], 'start', 0, 16)
    print('R: perna', leg.end - leg.start, '| barriga', b.end - b.start)
    return [s, b, leg]


RW = 28.0                                            # eixo da cintura do R
BX, BR = 27, 17                                      # barriga: centro e raio horizontal do arco
LR = 5.7                                             # raio da perna
LEG = ((21.4, 44.5), (33, 45.5), (45, 58), (54, 72))     # caminho da perna


def letter_I():
    return [stem('I', 'k', I_, 11, patches=TANCHO, sway=-2.4, pec_at=17, pec=7.0, r=RS - .8)]


# ---------------------------------------------------------------- montagem, testes, saida
def build():
    words = [('G', letter_G()), ('O', letter_O()), ('D', letter_D()), ('R', letter_R()), ('I', letter_I())]
    placed, x = [], 0
    for ch, fishes in words:
        layers = [f.render() for f in fishes]
        u = np.logical_or.reduce([mask(l) for l in layers])
        xs = np.nonzero(u.any(0))[0]
        placed.append((ch, fishes, layers, x - int(xs.min())))
        x += int(xs.max() - xs.min() + 1) + SPACE
    W = x - SPACE
    tops = [np.nonzero(np.logical_or.reduce([mask(l) for l in ls]).any(1))[0] for _, _, ls, _ in placed]
    y0 = min(int(t.min()) for t in tops); y1 = max(int(t.max()) for t in tops)
    M = 2
    size = (y1 - y0 + 1 + 2 * M, W + 2 * M)
    final = np.zeros(size + (4,), np.uint8)
    full = []   # (letra, peixe, camada no tamanho da palavra)
    for ch, fishes, layers, dx in placed:
        for f, l in zip(fishes, layers):
            ys, xs = np.nonzero(mask(l))
            c = np.zeros_like(final)
            c[ys - y0 + M, xs + dx + M] = l[ys, xs]
            assert mask(c).sum() == mask(l).sum(), (f.name, 'saiu da tela')
            assert ys.min() > 0 and ys.max() < S - 1 and xs.min() > 0 and xs.max() < S - 1, (f.name, 'tocou a borda de trabalho')
            full.append((ch, f, c))
    for _, _, c in full:
        final[mask(c)] = c[mask(c)]

    print('--- testes')
    over = max(int((mask(a[2]) & mask(b[2])).sum()) for i, a in enumerate(full) for b in full[i + 1:])
    print(f'intersecao maxima entre camadas: {over} px'); assert over == 0
    for i, a in enumerate(full):
        for b in full[i + 1:]:
            g = gap_px(mask(a[2]), mask(b[2]))
            if a[0] == b[0] and g < GAP + 5:
                print(f'vao {a[1].name} x {b[1].name}: {g:.2f} px')
                assert os.environ.get('DRAFT') or GAP - .7 <= g <= GAP + .35, 'vao fora da faixa'
            elif a[0] != b[0]:
                assert g > GAP + 4, (a[1].name, b[1].name, g, 'letras coladas')
    for ch, f, c in full:
        assert (final[mask(c)] == c[mask(c)]).all(), (f.name, 'peixe alterado')
        n = cv2.connectedComponents(mask(c).astype(np.uint8), connectivity=8)[0] - 1
        assert n == 1, (f.name, 'peixe em pedacos', n)
    assert sum(int(mask(c).sum()) for _, _, c in full) == int(mask(final).sum())
    print(f'{len(full)} peixes: cada um inteiro, 1 componente, identico a propria camada')
    for ch, _, ls, _ in placed:
        t = np.nonzero(np.logical_or.reduce([mask(l) for l in ls]).any(1))[0]
        print(f'letra {ch}: topo {t.min() - y0}, base {t.max() - y0}')
    weight(final, [(ch, ls, dx) for ch, _, ls, dx in placed])
    return Image.fromarray(final, 'RGBA'), full


def weight(final, placed):
    """area preenchida por letra / altura^2, contra a v3 (limite 10%)."""
    a = np.array(Image.open(os.path.join(HERE, '..', 'rodada-03', '02-cor-washi-grande.png')).convert('RGBA'))[::6, ::6, 3] > 0
    h3 = np.ptp(np.nonzero(a.any(1))[0]) + 1
    ref = [a[:, x0:x1].sum() / h3 ** 2 for x0, x1 in ((0, 48), (51, 115), (118, 165), (168, 214), (217, 235))]
    for (ch, ls, _), r in zip(placed, ref):
        u = np.logical_or.reduce([mask(l) for l in ls])
        v = u.sum() / H ** 2
        xs = np.nonzero(u.any(0))[0]
        print(f'peso {ch}: v3 {r:.3f}  v7 {v:.3f}  dif {100 * (v / r - 1):+.1f}%  largura/altura {(np.ptp(xs) + 1) / H:.2f}')


def svg(img):
    a = img.load()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {img.width} {img.height}" width="{img.width * K}" height="{img.height * K}" shape-rendering="crispEdges">']
    for y in range(img.height):
        x = 0
        while x < img.width:
            p = a[x, y]; x1 = x + 1
            while x1 < img.width and a[x1, y] == p:
                x1 += 1
            if p[3]:
                o.append(f'<rect x="{x}" y="{y}" width="{x1 - x}" height="1" fill="#{p[0]:02x}{p[1]:02x}{p[2]:02x}"/>')
            x = x1
    return ''.join(o) + '</svg>'


if __name__ == '__main__':
    img, full = build()
    big = img.resize((img.width * K, img.height * K), Image.NEAREST)
    big.save(os.path.join(HERE, 'godri-transparente.png'))
    open(os.path.join(HERE, 'godri.svg'), 'w', encoding='utf-8').write(svg(img))
    m = 8 * K
    op = (np.array(img)[:, :, 3] > 0).astype(np.uint8)
    rim = (op & cv2.dilate(1 - np.pad(op, 1)[1:-1, 1:-1], np.ones((3, 3), np.uint8))).astype(bool)   # so a borda, nao os olhos
    rim = np.kron(rim, np.ones((K, K), bool))
    boards = []
    for tema, bg in (('claro', '#f4efe3'), ('escuro', '#0e1116')):
        c = Image.new('RGB', (big.width + 2 * m, big.height + 2 * m), bg)
        art = big
        if tema == 'escuro':                     # contorno escuro some no fundo: vira um filete agua
            p = np.array(big)
            p[(p[:, :, :3] == E.rgb(PA['ol'])).all(2) & (p[:, :, 3] > 0) & rim, :3] = (78, 112, 108)
            art = Image.fromarray(p, 'RGBA')
        c.paste(art, (m, m), art)
        c.save(os.path.join(HERE, f'godri-{tema}.png'))
        boards.append(c)
    pr = Image.new('RGB', (boards[0].width, boards[0].height * 2))
    for i, c in enumerate(boards):
        pr.paste(c, (0, i * c.height))
    pr.save(os.path.join(HERE, 'prancha.png'))
    print('ok', img.size)
