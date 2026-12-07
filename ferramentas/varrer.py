"""Procura marcas Deskcomm que sobraram nas capturas finais (1440x900)."""
import cv2, os, sys, json
from multiprocessing import Pool
PASTA = sys.argv[1]
TPLS = {n: cv2.resize(cv2.imread(f'tpl_{n}.png', 0), None, fx=2/3, fy=2/3, interpolation=cv2.INTER_AREA)
        for n in ['marca_claro', 'marca_escuro', 'icone', 'wordmark', 'd']}
def um(f):
    g = cv2.imread(os.path.join(PASTA, f), 0)
    hits = []
    for n, t in TPLS.items():
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > 0.8: hits.append((n, round(float(mx), 3), loc))
    return f, hits
if __name__ == '__main__':
    with Pool(7) as p:
        res = {f: h for f, h in p.map(um, sorted(os.listdir(PASTA)), chunksize=20) if h}
    json.dump(res, open('residuos.json', 'w'), indent=1)
    print(len(res))
    for f, h in res.items(): print(f, h)
