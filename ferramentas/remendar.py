"""Remenda as marcas que sobraram (prévias da tela Marca e ícone D) nas capturas finais.
Uso: python remendar.py <pasta_capturas> <residuos.json> <logo_claro> <logo_escuro> <icone>"""
import sys, json, os
from PIL import Image
import numpy as np
pasta, res, lc, le, ic = sys.argv[1:6]
def logo(p, h):
    im = Image.open(p).convert('RGBA'); im = im.crop(im.getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
L_CLARO, L_ESCURO = logo(lc, 26), logo(le, 26)
ICONE = logo(ic, 26)
TAM = {'marca_claro': (115, 23), 'marca_escuro': (115, 23), 'icone': (35, 28)}
for f, hits in json.load(open(res)).items():
    p = os.path.join(pasta, f); im = Image.open(p).convert('RGB'); a = np.asarray(im)
    feito = []
    for n, s, (x, y) in hits:
        if n not in TAM: continue
        w, h = TAM[n]
        if n == 'icone':
            # caixa do ícone: limpa o miolo e põe o ícone EuAttendo
            fundo = tuple(int(v) for v in a[y + h // 2, x + 3])
            x0, y0, x1, y1 = x + 2, y, x + w - 2, y + h
            im.paste(fundo, (x0, y0, x1, y1))
            im.paste(ICONE, (x + (w - ICONE.width) // 2, y + (h - ICONE.height) // 2), ICONE)
        else:
            fundo = tuple(int(v) for v in a[y + h // 2, max(0, x - 6)])
            im.paste(fundo, (x - 4, y - 3, x + w + 4, y + h + 3))
            lg = L_ESCURO if n == 'marca_escuro' else L_CLARO
            cx, cy = x + w // 2, y + h // 2
            im.paste(lg, (cx - lg.width // 2, cy - lg.height // 2), lg)
        feito.append(n)
    if feito:
        im.save(p, 'WEBP', quality=78, method=5); print(f, feito)
