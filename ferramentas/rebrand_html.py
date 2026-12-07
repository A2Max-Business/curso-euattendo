"""Gera public/curso/index.html da EuAttendo a partir da página publicada do curso Deskcomm.
Uso: python rebrand_html.py <curso_deskcomm.html> <saida_index.html>"""
import re, sys, json
src, dst = sys.argv[1:3]
SEM_ADMIN = "--com-admin" not in sys.argv[3:]
s = open(src, encoding='utf-8').read()

def trocar(antigo, novo, n=None):
    global s
    c = s.count(antigo)
    if c == 0 or (n is not None and c != n):
        raise SystemExit(f'esperava {n or ">=1"} ocorrência(s) de {antigo!r}, achei {c}')
    s = s.replace(antigo, novo)

# cabeçalho: um idioma só, endereço da EuAttendo, ícone da marca
s = re.sub(r'<link rel="canonical"[^>]*>\n(<link rel="alternate"[^>]*>\n)+',
           '<link rel="icon" href="/curso/icone-euattendo.png">\n', s, count=1)
s = re.sub(r'\s*<nav class="idiomas-curso".*?</nav>', '', s, count=1, flags=re.S)
# marca no topo do menu do curso
trocar('<span class="marca-d" aria-hidden="true">D</span>\n      <span class="marca-nome">DeskComm</span>',
       '<img class="marca-logo" src="/curso/logo-euattendo.png" alt="EuAttendo" width="146" height="36">', 1)
trocar('.marca-d {', '.marca-logo { display: block; height: 36px; width: auto; }\n.marca-d {', 1)
# endereço: onde a lição explica que a foto mostra o endereço da demonstração
trocar('Na sua instalação, o endereço mostra o seu domínio; na foto aparece o desta demonstração (127.0.0.1).',
       'No EuAttendo, o endereço começa com https://crm.euattendo.com.br; na foto aparece o desta demonstração (127.0.0.1).', 1)
trocar('Na sua instalação, o endereço começa com o seu domínio. Na foto aparece o desta demonstração (127.0.0.1).',
       'No EuAttendo, o endereço começa com https://crm.euattendo.com.br. Na foto aparece o desta demonstração (127.0.0.1).', 1)
# fotos: mesmas medidas, logo trocado, em WebP
n = len(re.findall(r'/curso/capturas/[A-Za-z0-9_.-]+\.jpg', s))
s = re.sub(r'(/curso/capturas/[A-Za-z0-9_.-]+)\.jpg', r'\1.webp', s)
# rodapé: link para o sistema
trocar('document.getElementById("rodape").innerHTML = \'<div class="coluna">',
       'document.getElementById("rodape").innerHTML = \'<div class="coluna"><span>Seu sistema: <a href="https://crm.euattendo.com.br">crm.euattendo.com.br</a>. </span>', 1)
# versão para clientes do SaaS: sem o grupo "Admin da plataforma" (só o dono do servidor acessa)
if SEM_ADMIN:
    m = re.search(r'(<script id="dados" type="application/json">)(.*?)(</script>)', s, re.S)
    d = json.loads(m.group(2))
    adm = {x['id'] for x in d['modulos'] if x['id'].startswith('admin-')}
    d['modulos'] = [x for x in d['modulos'] if x['id'] not in adm]
    d['menu'] = [g for g in d['menu'] if g['grupo'] != 'Admin da plataforma']
    usadas = json.dumps([d['modulos'], d['nichos']], ensure_ascii=False)
    d['capturas'] = {k: v for k, v in d['capturas'].items() if k.split('--')[0] not in adm}
    if any(a in usadas for a in adm):
        raise SystemExit('algum módulo/nicho ainda cita um módulo do Admin')
    novo = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', r'<\/')
    s = s[:m.start(2)] + novo + s[m.end(2):]
    print('sem admin:', len(adm), 'módulos fora; fotos usadas', len(d['capturas']))
# nome do produto em todo o resto (textos, títulos, busca, comentários)
s = s.replace('curso-deskcomm:', 'curso-euattendo:')
s = re.sub(r'Desk ?[Cc]omm', 'EuAttendo', s)
resto = re.findall(r'(?i).{40}desk ?comm.{40}', s)
if resto:
    raise SystemExit('sobrou menção: ' + repr(resto[:5]))
open(dst, 'w', encoding='utf-8', newline='\n').write(s)
print('ok: fotos referenciadas', n)
