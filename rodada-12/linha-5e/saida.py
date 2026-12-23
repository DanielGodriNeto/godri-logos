# -*- coding: utf-8 -*-
"""Exportacao e prancha, no formato das pranchas da rodada 11. Marca = matriz 0 vazio, 1 vermelho, 2 neutro."""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rodada-11'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motor import N3

THEMES = {'escuro': ((14, 17, 22), (232, 227, 216)), 'claro': ((244, 239, 227), (31, 35, 40))}
RED = (216, 69, 43)


def rgba(mark, theme, k=1):
    bg, fg = THEMES[theme]
    pal = np.array([(0, 0, 0, 0), RED + (255,), fg + (255,)], np.uint8)
    im = Image.fromarray(pal[mark], 'RGBA')
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def on_bg(mark, theme, pad, k):
    m = np.pad(mark, pad)
    im = Image.new('RGB', (m.shape[1], m.shape[0]), THEMES[theme][0])
    im.paste(rgba(m, theme), (0, 0), rgba(m, theme))
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def pad40(mark):
    h = mark.shape[0]
    assert h <= 40, h
    top = (40 - h) // 2
    return np.pad(mark, ((top, 40 - h - top), (2, 2)))


def sheet_row(label, big, small):
    im = Image.new('RGB', (1960, 300), '#777777')
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype('bahnschrift.ttf', 24)
    for x0, theme in ((0, 'escuro'), (980, 'claro')):
        bg, fg = THEMES[theme]
        d.rectangle([x0, 0, x0 + 979, 297], fill=bg)
        d.text((x0 + 20, 8), label, font=font, fill=fg)
        z = rgba(big, theme, 3)
        assert z.width <= 960 and z.height <= 210, z.size
        im.paste(z, (x0 + (980 - z.width) // 2, 36 + (210 - z.height) // 2), z)
        mini = rgba(small, theme)
        im.paste(mini, (x0 + 955 - mini.width, 252), mini)
    return im


def export(out, items):
    """items = [(codigo, arquivo, nome, funcao(small) -> marca)]"""
    sheet = Image.new('RGB', (1960, 300 * len(items)), '#777777')
    for n, (code, stem, name, fn) in enumerate(items):
        big, small = fn(False), pad40(fn(True))
        base = os.path.join(out, f'{code.lower()}-{stem}')
        for theme in THEMES:
            on_bg(big, theme, 8, 6).save(f'{base}-{theme}.png')
            on_bg(small, theme, 0, 1).save(f'{base}-40px-{theme}.png')
        rgba(big, 'claro', 6).save(f'{base}-transparente.png')
        with open(f'{base}.svg', 'w', encoding='utf-8') as fh:
            fh.write(N3['pix_svg'](rgba(big, 'claro')))
        sheet.paste(sheet_row(f'{code}. {name}', big, small), (0, 300 * n))
        print(code, name, 'grande', big.shape[::-1], 'mini', small.shape[::-1])
    sheet.save(os.path.join(out, 'prancha.png'))
