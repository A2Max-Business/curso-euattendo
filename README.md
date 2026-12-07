# Curso EuAttendo

Curso visual da plataforma EuAttendo (crm.euattendo.com.br): cada tela do sistema com
fotos, setas e um simulador. Site estático, sem build.

- `index.html` — a página inteira (textos, lições, simulador e busca embutidos).
- `curso/capturas/` — 1.308 fotos 1440×900 em WebP.
- `curso/logo-euattendo.png`, `curso/icone-euattendo.png` — marca.
- `vercel.json` — `/curso` redireciona para `/`; cache longo nas fotos.
- `ferramentas/` — scripts que geraram esta versão (não vão para o ar, ver `.vercelignore`).

## Rodar local

```powershell
python -m http.server 4600 --directory .
```

Abra http://127.0.0.1:4600/

## Como esta versão foi gerada

1. Página e fotos do curso publicado do projeto original (licença MIT, ver
   `TERCEIROS-LICENCA.txt`).
2. `ferramentas/trocar_logo.py`: acha o logo no menu lateral de cada foto (correlação,
   aceita faixas de aviso e modais escuros) e põe o logo EuAttendo; também a área de Admin.
3. `ferramentas/varrer.py` + `remendar.py`: procuram marca que sobrou em qualquer ponto da
   foto e remendam (prévias da tela Marca). A varredura final deu zero.
4. `ferramentas/rebrand_html.py`: troca nome, logo, ícone, idioma único e cita
   https://crm.euattendo.com.br onde a lição fala do endereço do sistema.

## Publicar

Projeto Vercel apontando para este repositório, sem build (Framework: Other).
Endereço próprio sugerido: `curso.euattendo.com.br` (CNAME para a Vercel) — pendente de OK.

## Versão para clientes

`ferramentas/rebrand_html.py` tira por padrão o grupo "Admin da plataforma" (telas que só o
dono do servidor acessa). Para gerar com ele: `--com-admin` (as fotos do Admin precisam voltar
para `curso/capturas/`, geradas por `trocar_logo.py` a partir de `ferramentas/fonte/`).
