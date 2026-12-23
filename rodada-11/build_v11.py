# -*- coding: utf-8 -*-
"""v11: dez conceitos a partir da 4D e da 5E. Uso: python -B build_v11.py"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from motor import HERE, N3, height
import base4d as A
import base5e as B

RED = (216, 69, 43)
THEMES = {'escuro': ((14, 17, 22), (232, 227, 216)), 'claro': ((244, 239, 227), (31, 35, 40))}
CONCEPTS = [
    ('lago', 'Gota no lago', A.lago), ('cursor', 'Cursor koi', A.cursor), ('sol', 'Sol nascente', A.sol),
    ('terminal', 'Terminal', A.terminal), ('reflexo', 'Reflexo', A.reflexo), ('escamas', 'Escamas', A.escamas),
    ('abas', 'Abas', B.abas), ('um-peixe', 'Um peixe por letra', B.um_peixe), ('gravura', 'Gravura', B.linha),
    ('linha-dagua', "Linha d'água", B.agua),
]


def rgba(mark, theme):
    """Matriz de indices (0 vazio, 1 vermelho, 2 neutro) para RGBA no tema."""
    pal = np.array([(0, 0, 0, 0), RED + (255,), THEMES[theme][1] + (255,)], np.uint8)
    return Image.fromarray(pal[mark], 'RGBA')


def scale(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def on_bg(img, theme, pad, k):
    out = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad), THEMES[theme][0] + (255,))
    out.alpha_composite(img, (pad, pad))
    return scale(out, k).convert('RGB')


def export(stem, big, small):
    path = os.path.join(HERE, stem)
    for theme in THEMES:
        on_bg(rgba(big, theme), theme, 8, 6).save(f'{path}-{theme}.png')
        on_bg(rgba(small, theme), theme, 0, 1).save(f'{path}-40px-{theme}.png')
    scale(rgba(big, 'claro'), 6).save(f'{path}-transparente.png')
    with open(f'{path}.svg', 'w', encoding='utf-8', newline='\n') as f:
        f.write(N3['pix_svg'](rgba(big, 'claro')))


def pad40(mark):
    assert mark.shape[0] <= 40, mark.shape
    top = (40 - mark.shape[0]) // 2
    return np.pad(mark, ((top, 40 - mark.shape[0] - top), (2, 2)))


def sheet_row(n, name, big, small):
    """Faixa no formato da v3: escuro a esquerda, claro a direita, mini no canto."""
    font = ImageFont.truetype('bahnschrift.ttf', 24)
    r = Image.new('RGB', (1960, 300), '#777777')
    dr = ImageDraw.Draw(r)
    for x0, theme in ((0, 'escuro'), (980, 'claro')):
        bg, fg = THEMES[theme]
        dr.rectangle([x0, 0, x0 + 979, 297], fill=bg)
        dr.text((x0 + 20, 8), f'{n}. {name}', font=font, fill=fg)
        z = scale(rgba(big, theme), 3)
        assert z.width <= 960 and z.height <= 210, (name, z.size)
        r.paste(z, (x0 + (980 - z.width) // 2, 36 + (210 - z.height) // 2), z)
        mini = rgba(small, theme)
        r.paste(mini, (x0 + 955 - mini.width, 252), mini)
    return r


def main():
    rows = []
    for n, (stem, name, make) in enumerate(CONCEPTS, 1):
        big, small = make(False), pad40(make(True))
        export(f'{n:02d}-{stem}', big, small)
        rows.append(sheet_row(n, name, big, small))
    for i in (0, 1):
        sheet = Image.new('RGB', (1960, 1500), '#777777')
        for j, r in enumerate(rows[i * 5:i * 5 + 5]):
            sheet.paste(r, (0, 300 * j))
        sheet.save(os.path.join(HERE, f'todas-{i + 1}.png'))
    print('ok', len(rows), 'conceitos; G', height(False), height(True))


if __name__ == '__main__':
    main()
