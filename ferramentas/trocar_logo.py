"""Troca o logo Deskcomm do menu lateral pelo logo EuAttendo em cada captura.
Uso: python trocar_logo.py <pasta_orig> <pasta_saida> <logo_png> <ref_jpg>
Saída: WebP 1440x900 + relatorio.json (posição/ajuste ou motivo da falha)."""
import sys, os, json
import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view as swv

orig, saida, logo_path, ref_path, icone_path, ref_admin_path = sys.argv[1:7]
PARTE, PARTES = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else (0, 1)
os.makedirs(saida, exist_ok=True)
from PIL import ImageDraw, ImageFont

def compor(base, img, x, y):
    a = np.asarray(img).astype(np.float32); al = a[..., 3:4] / 255
    r = base[y:y + img.height, x:x + img.width]
    base[y:y + img.height, x:x + img.width] = a[..., :3] * al + r * (1 - al)

MODELOS = []
# 1) menu do app: logo Deskcomm no topo do menu lateral
ref = np.asarray(Image.open(ref_path).convert('RGB')).astype(np.float32)
T = ref[16:68, 20:200]
N = ref.copy(); N[12:75, 20:285] = ref[5, 250]
logo = Image.open(logo_path).convert('RGBA'); logo = logo.crop(logo.getbbox())
H = 46; logo = logo.resize((round(logo.width * H / logo.height), H), Image.LANCZOS)
compor(N, logo, 28, 42 - H // 2)
MODELOS.append(dict(nome='menu', T=T, ty=16, tx=(20, 200), N=N, areas=[(20, 285, 12, 75)]))
# 2) área do Admin: ícone D + "DESKCOMMCRM"
ra = np.asarray(Image.open(ref_admin_path).convert('RGB')).astype(np.float32)
Ta = ra[145:192, 20:240]
Na = ra.copy(); fundo = ra[140, 300]
Na[142:197, 20:78] = fundo; Na[142:166, 86:262] = fundo
ic = Image.open(icone_path).convert('RGBA'); ic = ic.crop(ic.getbbox()); ic = ic.resize((44, round(ic.height * 44 / ic.width)), Image.LANCZOS)
compor(Na, ic, 25, 169 - ic.height // 2)
camada = Image.new('RGBA', (200, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(camada)
fonte = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 17)
x = 0
for ch in 'EUATTENDO':
    d.text((x, 0), ch, font=fonte, fill=(92, 92, 92, 255)); x += d.textlength(ch, font=fonte) + 2.2
compor(Na, camada, 90, 143)
MODELOS.append(dict(nome='admin', T=Ta, ty=145, tx=(20, 240), N=Na, areas=[(20, 78, 142, 197), (86, 262, 142, 166)]))
for m in MODELOS:
    g = m['T'].mean(2); m['Tg'] = g
    Td = g[::2, ::2]; m['Td'] = Td; Tdn = Td - Td.mean(); m['Tdn'] = Tdn / np.linalg.norm(Tdn)

def ncc(a, b):
    a = a - a.mean(); b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d else 0.0

rel = {}
for i_, f in enumerate(sorted(os.listdir(orig))):
    if i_ % PARTES != PARTE: continue
    if os.path.exists(os.path.join(saida, f.rsplit('.', 1)[0] + '.webp')) and PARTES > 1 and False: continue
    im = np.asarray(Image.open(os.path.join(orig, f)).convert('RGB')).astype(np.float32)
    g = im.mean(2)
    melhor = None
    for m in MODELOS:
        x0, x1 = m['tx']; h = m['T'].shape[0]
        strip = g[0:620:2, x0:x1:2]
        W = swv(strip, m['Td'].shape)[:, 0]
        Wm = W - W.mean(axis=(1, 2), keepdims=True)
        nrm = np.linalg.norm(Wm.reshape(len(Wm), -1), axis=1); nrm[nrm == 0] = 1
        sc = (Wm.reshape(len(Wm), -1) @ m['Tdn'].ravel()) / nrm
        y0 = 2 * int(sc.argmax())
        for y in range(max(0, y0 - 3), y0 + 4):
            s_ = ncc(g[y:y + h, x0:x1], m['Tg'])
            if melhor is None or s_ > melhor[0]: melhor = (s_, y, m)
    s_, y, m = melhor
    dy = y - m['ty']
    info = {'modelo': m['nome'], 'ncc': round(s_, 4), 'dy': dy, 'trocado': False}
    out = im
    if s_ > float(os.environ.get("LIMIAR", "0.93")):
        x0, x1 = m['tx']; T = m['T']; P = im[y:y + T.shape[0], x0:x1]
        a_c, b_c = [], []
        for c in range(3):
            A = np.vstack([T[..., c].ravel(), np.ones(T[..., c].size)]).T
            (a, b), *_ = np.linalg.lstsq(A, P[..., c].ravel(), rcond=None)
            a_c.append(a); b_c.append(b)
        a_c = np.array(a_c); b_c = np.array(b_c)
        info.update(a=[round(v, 3) for v in a_c], b=[round(v, 1) for v in b_c], trocado=True)
        out = im.copy()
        for (ax0, ax1, ay0, ay1) in m['areas']:
            out[ay0 + dy:ay1 + dy, ax0:ax1] = np.clip(m['N'][ay0:ay1, ax0:ax1] * a_c + b_c, 0, 255)
    rel[f] = info
    img = Image.fromarray(out.astype(np.uint8)).resize((1440, 900), Image.LANCZOS)
    img.save(os.path.join(saida, f.rsplit('.', 1)[0] + '.webp'), 'WEBP', quality=78, method=5)
json.dump(rel, open(os.path.join(saida, '..', f'relatorio-{PARTE}.json'), 'w'), indent=1)
print('trocados', sum(v['trocado'] for v in rel.values()), 'de', len(rel))
