# -*- coding: utf-8 -*-
"""GODRI em koi (v8). Primeiro a letra (traco unico de T px), depois cada traco vira um koi inteiro.
Cada peixe e uma forma propria em coordenadas (s ao longo da espinha, v de lado). O encaixe e desenhado:
o focinho redondo de um entra na forquilha em V da cauda do vizinho, com GAP pixels de folga.
Rodar: python -B build_v8.py   (falha com assert se um teste nao passar)"""
import math, os, sys
import numpy as np, cv2
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
H, T = 80, 16              # altura da letra e espessura do traco, em pixels da grade
R = T / 2
GAP = 2                    # folga interna
TIP = 0.0                  # quanto as pontas da cauda passam do focinho vizinho
SPACE = 13                 # entre letras
K = 6                      # ampliacao dos PNG
LN, LP = 10.0, 1.9         # focinho: comprimento e expoente (meia superelipse)
LT, PED = 15.0, .58        # cauda: comprimento e largura do pedunculo (fracao de T)
M = 10                     # margem de trabalho por letra
OL, OL_DARK = (18, 47, 48), (78, 112, 108)
WH = ((251, 246, 234), (233, 225, 207), (169, 178, 176))
RD = ((238, 106, 69), (216, 69, 43), (165, 46, 34))
GD = ((247, 210, 107), (230, 181, 71), (184, 132, 47))


# ------------------------------------------------------------------ espinhas
def line(a, b):
    n = max(2, int(math.dist(a, b) * 8))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def sell(cx, cy, rx, ry, a0, a1, p=2.0):
    """Superelipse; graus no sentido matematico (90 = topo)."""
    out = []
    n = int(abs(a1 - a0) * 4)
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = math.cos(a), math.sin(a)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / p), c), cy - ry * math.copysign(abs(s) ** (2 / p), s)))
    return out


def bez(p0, p1, p2, p3):
    out = []
    for i in range(241):
        t = i / 240; u = 1 - t
        out.append(tuple(u**3 * p0[j] + 3*u*u*t * p1[j] + 3*u*t*t * p2[j] + t**3 * p3[j] for j in (0, 1)))
    return out


def resample(pts, step=.2):
    p = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    keep = np.r_[True, np.diff(d) > 1e-9]
    p, d = p[keep], d[keep]
    s = np.arange(0, d[-1] + step / 2, step)
    return np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], s


def cut(pts, s0, s1):
    p, s = resample(pts)
    return [tuple(q) for q in p[(s >= s0 - 1e-6) & (s <= s1 + 1e-6)]]


def length(pts):
    return float(resample(pts)[1][-1])


# ------------------------------------------------------------------ peixe
class Fish:
    def __init__(self, name, kind, path, tail='free', fins=(1, 1), patches=(), pec_at=12.0, eye_s=7.0, lt=LT,
                 sh=1.04, vfree=4.0, pel=(0, 0), flare=1.04):
        """tail: 'free' ou o peixe vizinho cujo focinho entra nela. sh: ombro. vfree: fundo do V da cauda."""
        self.name, self.kind, self.path = name, kind, path
        self.tail, self.fins, self.patches = tail, fins, patches
        self.pec_at, self.eye_s, self.lt = pec_at, eye_s, lt
        self.sh, self.vfree, self.pel, self.flare = sh, vfree, pel, flare

    def coords(self, W, Hc):
        """para cada pixel: s ao longo da espinha e v lateral (com sinal)."""
        p, s = resample(self.path)
        self.L = float(s[-1])
        ext = np.arange(.2, T, .2)
        t0 = (p[0] - p[6]) / np.linalg.norm(p[0] - p[6])
        t1 = (p[-1] - p[-7]) / np.linalg.norm(p[-1] - p[-7])
        p = np.r_[p[0] + t0 * ext[::-1, None], p, p[-1] + t1 * ext[:, None]]
        s = np.r_[-ext[::-1], s, self.L + ext]
        tg = np.gradient(p, axis=0)
        tg /= np.linalg.norm(tg, axis=1)[:, None]
        yy, xx = np.mgrid[0:Hc, 0:W]
        q = np.c_[xx.ravel() + .5 - M, yy.ravel() + .5 - M]
        idx = cKDTree(p).query(q)[1]
        d = q - p[idx]
        v = tg[idx, 0] * d[:, 1] - tg[idx, 1] * d[:, 0]
        along = (d * tg[idx]).sum(1)
        v = np.where(np.abs(along) > .6, np.hypot(d[:, 0], d[:, 1]) * np.sign(v + 1e-9), v)
        sh = (Hc, W)
        self.s, self.v = s[idx].reshape(sh), v.reshape(sh)
        self.nx, self.ny = (-tg[idx, 1]).reshape(sh), tg[idx, 0].reshape(sh)   # normal do lado v>0
        self.X, self.Y = q[:, 0].reshape(sh), q[:, 1].reshape(sh)

    def half(self, s):
        """meia largura: focinho, pescoco, ombro largo, afina ate o pedunculo, leque."""
        L, lt = self.L, self.lt
        xs = [LN, 12, 19, 28, L - lt - 8, L - lt + 1, L - lt + 4, L - 4]
        ys = [.94, .93, self.sh, self.sh, .86, PED, .76, self.flare]
        w = R * np.interp(s, xs, ys)
        u = np.clip((LN - s) / LN, 0, 1)
        return np.where(s < LN, .94 * R * np.clip(1 - u ** LP, 0, 1) ** (1 / LP), w)

    def fin_out(self, s, a, size):
        """nadadeira em pa, varrida para tras: quanto sai do corpo."""
        return np.interp(s, [a, a + 3, a + 8, a + 10, a + 12], [0, size * .6, size, size * .85, 0], left=0, right=0)

    def shape(self):
        s, av = self.s, np.abs(self.v)
        w = self.half(s)
        body = (s >= 0) & (s <= self.L) & (av <= w)
        fin = np.zeros_like(body)
        for side, on, onp in zip((1, -1), self.fins, self.pel):
            for flag, a, size in ((on, self.pec_at, 4.6), (onp, self.L * .57, 2.8)):
                if flag:
                    out = self.fin_out(s, a, size)
                    fin |= (out > .5) & (self.v * side > 0) & (av > w) & (av <= w + out)
        op = cv2.morphologyEx((body | fin).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        fin &= op                                        # sem espinho de 1 px
        self.body, self.fin = body, fin
        return body | fin

    def fork(self, m, other):
        """forquilha: tudo a mais de GAP px do focinho (real ou virtual) que ela abraca."""
        k = 3
        if other is None:                           # cauda solta: V cheio, como na v3
            m = m & ~(self.s > self.L - self.vfree * (1 - np.abs(self.v) / (R * 1.2)))
            other = np.zeros_like(m)
            other[0, 0] = True
        near = cv2.distanceTransform((~other).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE) < GAP + .9
        m = m & ~(near & (self.s > self.L - self.lt))
        op = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8)) > 0
        return m & (op | (self.s <= self.L - self.lt + 3))


def components(m):
    n, lab = cv2.connectedComponents(m.astype(np.uint8), connectivity=4)
    return n - 1, lab


def build_mask(f):
    other = None if f.tail == 'free' else f.tail.mask
    m = f.fork(f.shape(), other)
    n, lab = components(m)                          # a forma desenhada e uma peca so
    if n > 1:
        big = np.bincount(lab.ravel())[1:].argmax() + 1
        assert (m & (lab != big)).sum() <= 6, (f.name, 'forma partida', np.bincount(lab.ravel())[1:])
        m = lab == big
    f.mask = m & f.body | (m & f.fin)


# ------------------------------------------------------------------ letras (tela local, x=0 e a borda esquerda)
def ring_fishes(cx, cy, rx, ry, p, j0, j1):
    """O: dois koi em roda. j = angulo do focinho; a cauda passa 6 px do focinho seguinte e o abraca."""
    def seg(a, b):   # horario na tela (angulo decrescente)
        while b >= a:
            b -= 360
        full = sell(cx, cy, rx, ry, a, b - 40, p)
        return cut(full, 0, length(sell(cx, cy, rx, ry, a, b, p)) + TIP)
    return seg(j0, j1), seg(j1, j0)


def fit(build, cy, ry, top, bot):
    """ajusta centro e raio vertical ate o corpo (sem nadadeiras) ocupar as linhas [top, bot]."""
    for it in range(14):
        fishes = build(cy, ry)
        u = np.logical_or.reduce([f.mask & f.body for f in fishes])
        ys = np.nonzero(u.any(1))[0] - M
        et, eb = int(ys.min()) - top, int(ys.max()) - bot
        if not et and not eb:
            break
        k = .5 if it < 7 else .25
        cy -= (et + eb) * k
        ry += (et - eb) * k
    return fishes


def done(fishes, ch):
    W, Hc = 74 + 2 * M, H + 2 * M
    for f in fishes:
        f.coords(W, Hc)
        f.shape()
        f.mask = f.body | f.fin
    if ch == 'O':                       # focinhos primeiro (s pequeno), depois as forquilhas
        heads = [f.mask & (f.s < 2 * LN) for f in fishes]
        for f, h in zip(fishes, heads[::-1]):
            f.mask = f.fork(f.shape(), h)
    else:
        for f in sorted(fishes, key=lambda f: f.tail != 'free'):
            build_mask(f)
    return fishes


def first(lo, hi, ok, step=.25):
    """menor valor da grade [lo, hi] em que ok() passa (ok e monotona)."""
    xs = np.arange(lo, hi + step / 2, step)
    i, j = 0, len(xs) - 1
    while i < j:
        k = (i + j) // 2
        if ok(xs[k]):
            j = k
        else:
            i = k + 1
    return float(xs[i])


def one(f):
    f.coords(74 + 2 * M, H + 2 * M)
    build_mask(f)
    return f


def letter_G():
    cx, rx = 33, 25
    nose, top = 305, 48

    def build(cy, ry):
        arc = Fish('G-arco', 'k', sell(cx, cy, rx, ry, nose, top, 2.15), fins=(1, 0), pec_at=13, flare=.98,
                   patches=[(10.5, 0, 3.0, .45), (31, .2, 8, 1.05), (58, -.35, 8, .95), (84, .3, 7.5, .95), (106, -.2, 5.5, .8)])
        yb = 44.0
        a = math.radians(-30)
        c, s = math.cos(a), -math.sin(a)
        end = (cx + rx * c ** (2 / 2.15), cy + ry * s ** (2 / 2.15))
        b1, b2 = bez((28, yb), (36, yb), (44, yb), (48, yb)), bez((48, yb), (57, yb), (60.5, yb + 5), end)
        spur = b1[:-1] + b2 + sell(cx, cy, rx, ry, -30, -75, 2.15)[1:]
        spur = cut(spur, 0, length(b1) + length(b2) + length(sell(cx, cy, rx, ry, -30, -(360 - nose), 2.15)) + TIP)
        gold = Fish('G-barra', 'g', spur, tail=arc, fins=(1, 1), pec_at=11, eye_s=6.5, sh=1.04,
                    patches=[(6, 0, 3.0, .45), (22, -.2, 6, .8)])
        return done([arc, gold], 'G')
    return fit(build, H / 2, H / 2 - R + 1, -1, H)


def letter_O():
    cx, rx = 33, 25

    def build(cy, ry):
        pa, pb = ring_fishes(cx, cy, rx, ry, 2.15, 62, 242)
        a = Fish('O-alto', 'k', pa, patches=[(10.5, 0, 3.0, .45), (27, .25, 8, 1.05), (49, -.35, 7.5, .95), (68, .2, 4.5, .8)])
        b = Fish('O-baixo', 'k', pb, patches=[(10.5, 0, 3.0, .45), (30, -.3, 9, 1.0), (54, .35, 7.5, .95), (70, -.1, 4, .75)])
        a.tail, b.tail = b, a
        return done([a, b], 'O')
    return fit(build, H / 2, H / 2 - R + 1, -1, H)


def stem(name, kind, fins, pel, patches, pec_at=15.0):
    """haste: koi de cabeca para cima, ombro largo, ondulacao leve."""
    path = [(R + 1.3 * math.sin(2 * math.pi * y / H), y) for y in np.linspace(0, H, 401)]
    return Fish(name, kind, path, fins=fins, pel=pel, patches=patches, pec_at=pec_at, sh=1.12, lt=15.0, vfree=5.0, flare=1.12)


def bowl_fit(name, stemf, xc, rx, yt, yb, p, patches):
    """barriga presa na haste: cauda (em cima) e cabeca (embaixo) calibradas para a folga de GAP px."""
    def build(x0t, x0b, yt, yb):
        cy, ry = (yt + yb) / 2, (yb - yt) / 2
        path = line((x0b, yb), (xc, yb))[:-1] + sell(xc, cy, rx, ry, 270, 450, p)[:-1] + line((xc, yt), (x0t, yt))
        return one(Fish(name, 'k', path, patches=patches, fins=(0, 1), pec_at=11, sh=1.0, lt=12.0, vfree=3.0, flare=1.06))

    def side_gap(f, upper):
        half = (np.arange(f.mask.shape[0])[:, None] - M < (yt + yb) / 2) == upper
        return gap_px(stemf.mask, f.mask & half)
    x0t = x0b = 19.0
    for _ in range(2):
        x0t = first(14, 25, lambda x: side_gap(build(x, x0b, yt, yb), True) >= GAP - .01)
        x0b = first(14, 25, lambda x: side_gap(build(x0t, x, yt, yb), False) >= GAP - .01)
    return build(x0t, x0b, yt, yb)


def bowl_align(name, stemf, xc, rx, p, patches, top, bot):
    yt, yb = top + R, bot - R + 1
    for _ in range(10):
        f = bowl_fit(name, stemf, xc, rx, yt, yb, p, patches)
        ys = np.nonzero((f.mask & f.body).any(1))[0] - M
        et, eb = int(ys.min()) - top, int(ys.max()) - bot
        if not et and not eb:
            break
        yt -= et * .5
        yb -= eb * .5
    return f


def letter_D():
    s = one(stem('D-haste', 'g', (1, 0), (1, 0), [(10.5, 0, 3.0, .45), (30, -.35, 7, .9), (49, .4, 6, .85)]))
    bowl = bowl_align('D-barriga', s, 32, 18, 2.3,
                      [(10.5, 0, 3.0, .45), (32, .25, 9, 1.05), (60, -.3, 9, 1.0), (84, .2, 6, .9)], 0, H - 1)
    return [s, bowl]


def letter_R():
    s = one(stem('R-haste', 'k', (1, 0), (1, 0), [(10.5, 0, 3.0, .45), (29, -.3, 7, .95), (50, .35, 6.5, .9)]))
    bowl = bowl_align('R-barriga', s, 33, 14, 2.1, [(10.5, 0, 3.0, .45), (24, .25, 7, 1.0), (45, -.3, 7, 1.0)], 0, 43)
    right = int(np.nonzero(bowl.mask.any(0))[0].max()) - M

    def build(x, y, ang, ln):
        d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
        n0 = np.array([x, y])
        return one(Fish('R-perna', 'g', line(tuple(n0), tuple(n0 + d * ln)), fins=(0, 0), eye_s=6.5, sh=1.03,
                        lt=13.0, vfree=5.0, patches=[(10.5, 0, 3.0, .45), (23, .3, 6, .9)], pec_at=11))

    def rows(f):
        return np.nonzero(f.mask.any(1))[0] - M, np.nonzero(f.mask.any(0))[0] - M

    def place(ang):
        x, y, ln = 24.0, 52.0, 34.0
        for _ in range(3):
            ln = first(24, 56, lambda q: rows(build(x, y, ang, q))[0].max() >= H - 1)
            y = first(46, 60, lambda q: gap_px(bowl.mask, build(x, q, ang, ln).mask) >= GAP - .01)
            x = first(19, 34, lambda q: gap_px(s.mask, build(q, y, ang, ln).mask) >= GAP - .01)
        ln = first(24, 56, lambda q: rows(build(x, y, ang, q))[0].max() >= H - 1)
        f = build(x, y, ang, ln)
        ys, xs = rows(f)
        ok = ys.max() == H - 1 and gap_px(bowl.mask, f.mask) <= 3.0 and gap_px(s.mask, f.mask) <= 3.0
        return f, (not ok, abs(int(xs.max()) - (right + 3)))
    best = min((place(a) for a in (30, 32, 34, 36, 38, 40, 42)), key=lambda t: t[1])
    return [s, bowl, best[0]]


def letter_I():
    return [one(stem('I', 'g', (1, 1), (1, 1), [(10.5, 0, 3.0, .45), (28, .3, 7, .95), (49, -.4, 6.5, .9)]))]


def make_letter(ch):
    fishes = {'G': letter_G, 'O': letter_O, 'D': letter_D, 'R': letter_R, 'I': letter_I}[ch]()
    for f in fishes:
        n, lab = components(f.mask)
        if n > 1:
            sizes = np.bincount(lab.ravel())[1:]
            assert f.mask.sum() - sizes.max() <= 6, (f.name, 'forma partida', sizes)
            f.mask = lab == sizes.argmax() + 1
    return fishes


# ------------------------------------------------------------------ pintura
def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def paint(f):
    m, s, v = f.mask, f.s, f.v
    w = f.half(s)
    pal = WH if f.kind == 'k' else GD
    img = np.zeros(m.shape + (3,), np.uint8)
    light = (f.nx * np.sign(v) * -.6 + f.ny * np.sign(v) * -.8)        # luz de cima e da esquerda
    sh = (np.abs(v) > w - 3.6) & (light < -.15)
    hi = (np.abs(v) > w - 2.7) & (light > .35)
    patch = np.zeros_like(m)
    for k, (ps, pv, ls, lv) in enumerate(f.patches):
        du, dv = (s - ps) / ls, (v / R - pv) / lv
        ang = np.arctan2(dv, du)
        wob = 1 + .17 * np.sin(3 * ang + k * 2.1) + .11 * np.sin(5 * ang + k)
        patch |= du * du + dv * dv < wob * wob
    end = f.L - f.lt
    # escamas: pequenos arcos desencontrados no lombo
    col = np.floor((v + 30) / 4.0)
    local = np.mod(v + 30, 4.0) - 2.0
    phase = np.mod(s - local ** 2 * .45 + col * 2.5, 5.0)
    scale = (phase < 1.0) & (s > 17) & (s < end - 1) & (np.abs(v) < w - 2.6)
    for sel, pl in ((m & ~patch, pal), (m & patch, RD)):
        img[sel] = pl[1]
        img[sel & scale] = mix(pl[1], pl[2], .45)
        img[sel & sh] = pl[2]
        img[sel & hi] = pl[0]
    # dorsal: barbatana baixa e estreita, ondulando sobre a espinha
    a, b = max(21.0, f.L * .30), end - 4
    if b > a + 6:
        t = np.clip((s - a) / (b - a), 0, 1)
        wd = 1.7 * np.sin(np.pi * t) ** .6
        dors = m & (s > a) & (s < b) & (np.abs(v) <= wd)
        for sel, pl in ((dors & ~patch, pal), (dors & patch, RD)):
            img[sel] = mix(pl[1], pl[2], .75)
            img[sel & (v * np.sign(f.ny + .01) < -.3)] = pl[0]
    # cauda: leque com raios
    tail = m & (s > end + 2)
    tc, ray = (WH[1], WH[2]) if f.kind == 'k' else (GD[0], GD[2])
    img[tail] = tc
    t = np.clip((s - (end + 2)) / (f.lt - 2), 0, 1)
    for off in (-.66, -.22, .22, .66):
        img[tail & (np.abs(v - off * w * (.45 + .55 * t)) <= .55) & (s > end + 4)] = ray
    img[m & (np.abs(s - (end + 2)) <= .6) & (np.abs(v) < w * .8)] = pal[2]
    # peitorais e pelvicas: membrana clara, raios e raiz marcada
    for on, onp, side in zip(f.fins, f.pel, (1, -1)):
        for flag, a0, size in ((on, f.pec_at, 4.6), (onp, f.L * .57, 2.8)):
            sv = v * side
            zone = m & (sv > 0) & (s >= a0) & (s <= a0 + 12)
            if flag:
                blade = zone & (sv > w - 1.6)
                img[blade] = tc
                for k0 in (1.0, 4.0):
                    img[blade & (np.abs(sv - (w - 1.0 + (s - a0 - k0) * .7)) <= .5) & (s > a0 + k0)] = ray
                img[zone & (np.abs(sv - (w - 1.9)) <= .55) & (s >= a0 + 1) & (s <= a0 + 10)] = pal[2]
            elif size > 3:          # sem sair do contorno: nadadeira deitada sobre o corpo
                img[zone & (np.abs(sv - (w - 1.5 - (s - a0) * .45)) <= .55) & (s <= a0 + 9)] = pal[2]
    # contorno interno de 1 px (nao invade a folga)
    inner = cv2.erode(m.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8), borderValue=0) > 0
    img[m & ~inner] = OL
    face(f, img, inner, pal)
    out = np.dstack([img, m.astype(np.uint8) * 255])
    out[~m] = 0
    return out


def face(f, img, inner, pal):
    """olhos 2x2, boca e barbilhoes, simetricos ao eixo do peixe."""
    p, s = resample(f.path)

    def at(ss, vv):
        i = int(np.searchsorted(s, ss))
        a, b = p[max(i - 5, 0)], p[min(i + 5, len(p) - 1)]
        t = (b - a) / np.linalg.norm(b - a)
        return p[i] + np.array([-t[1], t[0]]) * vv + M

    def put(pt, c):
        x, y = int(math.floor(pt[0])), int(math.floor(pt[1]))
        if inner[y, x]:
            img[y, x] = c

    dk = (96, 52, 40)
    for side in (1, -1):
        e = at(f.eye_s, side * 4.6)
        x0, y0 = int(round(e[0])) - 1, int(round(e[1])) - 1
        for dx in (0, 1):
            for dy in (0, 1):
                put((x0 + dx, y0 + dy), OL)
        for ss, vv in ((2.4, 1.6), (2.4, 2.6), (3.2, 3.4), (4.2, 4.2), (5.2, 4.6)):   # barbilhao
            put(at(ss, side * vv), dk)
        put(at(12.5 - abs(side) * 1.0, side * 5.6), pal[2])             # opercula
        for k in range(5):
            put(at(10.0 + k * .7, side * (5.8 - k * .9)), pal[2])
    put(at(1.8, -.5), dk)
    put(at(1.8, .5), dk)


# ------------------------------------------------------------------ montagem, testes, saida
def gap_px(a, b):
    d = cv2.distanceTransform((~a).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    return float(d[b].min()) - 1


def assemble():
    letters = [(c, make_letter(c)) for c in 'GODRI']
    placed, x = [], 0
    for ch, fishes in letters:
        u = np.logical_or.reduce([f.mask for f in fishes])
        xs = np.nonzero(u.any(0))[0]
        placed.append((ch, fishes, x - int(xs.min())))
        x += int(xs.max() - xs.min() + 1) + SPACE
    ys = np.nonzero(np.logical_or.reduce([f.mask.any(1) for _, fs in letters for f in fs]))[0]
    y0, y1 = int(ys.min()), int(ys.max())
    P = 2
    size = (y1 - y0 + 1 + 2 * P, x - SPACE + 2 * P)
    full = []
    for ch, fishes, dx in placed:
        for f in fishes:
            yy, xx = np.nonzero(f.mask)
            assert yy.min() > 0 and yy.max() < f.mask.shape[0] - 1 and xx.min() > 0 and xx.max() < f.mask.shape[1] - 1, (f.name, 'na borda')
            layer = paint(f)
            c = np.zeros(size + (4,), np.uint8)
            c[yy - y0 + P, xx + dx + P] = layer[yy, xx]
            full.append((ch, f.name, c))
    return full, size


def tests(full, final):
    print('--- testes')
    ms = [c[:, :, 3] > 0 for _, _, c in full]
    over = max(int((a & b).sum()) for i, a in enumerate(ms) for b in ms[i + 1:])
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            if (ms[i] & ms[j]).any(): print('cruza', full[i][1], full[j][1], int((ms[i] & ms[j]).sum()))
    print('intersecao maxima entre camadas:', over, 'px'); assert over == 0
    bad, btw = [], []
    for i in range(len(full)):
        for j in range(i + 1, len(full)):
            g = gap_px(ms[i], ms[j])
            if full[i][0] != full[j][0]:
                btw.append(g)
            elif g < 6:
                print(f'folga {full[i][1]} x {full[j][1]}: {g:.2f} px')
                if not GAP - .01 <= g <= 3.01:
                    bad.append((full[i][1], full[j][1], g))
    print(f'menor folga entre letras: {min(btw):.2f} px (minimo {4 * GAP})')
    assert not bad, bad
    assert min(btw) >= 4 * GAP
    for (ch, name, c), m in zip(full, ms):
        assert (final[m] == c[m]).all(), (name, 'peixe alterado')
        assert components(m)[0] == 1, (name, 'em pedacos')
    assert sum(int(m.sum()) for m in ms) == int((final[:, :, 3] > 0).sum())
    lab = components(final[:, :, 3] > 0)[1]
    assert not np.isin(np.bincount(lab.ravel())[1:], range(1, 8)).any(), 'pixel solto'
    print(f'{len(ms)} peixes: inteiros, 1 peca cada, identicos a propria camada, sem pixel solto')


def silhouette(final):
    a = final[:, :, 3] > 0
    g = Image.fromarray(np.where(a, 0, 255).astype(np.uint8)).convert('RGB')
    big = g.resize((g.width * 5, g.height * 5), Image.NEAREST)
    ink = g.crop((2, 2, g.width - 2, g.height - 2))
    smalls = [ink.resize((round(ink.width * h / ink.height), h), Image.LANCZOS) for h in (40, 48)]
    c = Image.new('RGB', (big.width + 40, big.height + 108), 'white')
    c.paste(big, (20, 10))
    x = 30
    for im in smalls:
        c.paste(im, (x, big.height + 30)); x += im.width + 60
    c.save(os.path.join(HERE, 'silhueta.png'))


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


def main():
    full, size = assemble()
    final = np.zeros(size + (4,), np.uint8)
    for _, _, c in full:
        final[c[:, :, 3] > 0] = c[c[:, :, 3] > 0]
    silhouette(final)
    tests(full, final)
    img = Image.fromarray(final, 'RGBA')
    big = img.resize((img.width * K, img.height * K), Image.NEAREST)
    big.save(os.path.join(HERE, 'godri-transparente.png'))
    open(os.path.join(HERE, 'godri.svg'), 'w', encoding='utf-8').write(svg(img))
    dark = final.copy()
    op = (final[:, :, 3] > 0).astype(np.uint8)
    rim = (cv2.dilate(1 - op, np.ones((3, 3), np.uint8)) > 0) & (op > 0)
    dark[rim & (final[:, :, :3] == OL).all(2), :3] = OL_DARK       # no escuro o contorno vira filete agua
    mg = 9 * K
    boards = []
    for tema, bg, art in (('claro', '#f4efe3', final), ('escuro', '#0e1116', dark)):
        im = Image.fromarray(art, 'RGBA').resize(big.size, Image.NEAREST)
        c = Image.new('RGB', (big.width + 2 * mg, big.height + 2 * mg), bg)
        c.paste(im, (mg, mg), im)
        c.save(os.path.join(HERE, f'godri-{tema}.png'))
        boards.append(c)
    pr = Image.new('RGB', (boards[0].width, boards[0].height * 2))
    for i, c in enumerate(boards):
        pr.paste(c, (0, i * c.height))
    pr.save(os.path.join(HERE, 'prancha.png'))
    print('ok grade', img.size)


if __name__ == '__main__':
    main()
