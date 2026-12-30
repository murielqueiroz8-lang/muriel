#!/usr/bin/env python3
"""
Fotos com LICENÇA LIVRE para os vídeos (só com crédito na tela). Nunca use foto de site de notícia sem licença.

  python3 imagem.py buscar "palácio do planalto" [--n 6]
      Busca no Wikimedia Commons e lista candidatas JÁ FILTRADAS: só domínio público, CC0, CC BY e CC BY-SA
      (descarta NC, ND, "fair use" e licença desconhecida) e só imagens grandes (>= 1000 px de largura).

  python3 imagem.py baixar "palácio do planalto" --indice 1 --saida videos/x/foto.jpg
      Baixa a candidata escolhida e imprime em JSON o texto do crédito para a cena: "creditoImagem".

  python3 imagem.py agenciabrasil URL_DA_MATERIA --saida videos/x/foto.jpg
      Pega a foto principal de uma matéria da Agência Brasil. Só baixa se a página declarar Creative Commons
      e tiver o crédito do fotógrafo; senão sai com erro (use outra foto).

Na cena "manchete": {"imagem": "foto.jpg", "creditoImagem": "Foto: Autor / CC BY 2.0 / Wikimedia Commons"}.
Se não achar foto boa, NÃO use foto: o vídeo continua só com o card e o emoji.
"""
import argparse, html, json, os, re, sys, urllib.parse, urllib.request

UA = "Mozilla/5.0 (compatible; SeresHU/1.0; imagens com licenca livre)"
API = "https://commons.wikimedia.org/w/api.php"


def get(url, binario=False, timeout=30, tentativas=5):
    """Baixa com espera entre as tentativas (o Wikimedia responde 429 quando há muitos pedidos do mesmo endereço)."""
    import time, urllib.error
    for k in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9"})
            d = urllib.request.urlopen(req, timeout=timeout).read()
            return d if binario else d.decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == tentativas - 1:
                raise
            time.sleep(min(30, float(e.headers.get("Retry-After") or 0) or 4 * (k + 1)))


def limpo(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t or ""))).strip()


def licenca_ok(nome):
    n = (nome or "").lower()
    if not n or any(x in n for x in ("nc", "nd", "fair use", "gfdl", "non-free", "all rights", "copyright")) and "public" not in n:
        return False
    return any(n.startswith(p) for p in ("cc by", "cc0", "public domain", "pd", "cc-by", "cc-zero"))


def buscar(termo, n=6):
    q = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6", "gsrsearch": termo + " filetype:bitmap",
         "gsrlimit": "30", "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": "1200"}
    dados = json.loads(get(API + "?" + urllib.parse.urlencode(q)))
    cands = []
    for p in (dados.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata", {})
        lic = limpo(m.get("LicenseShortName", {}).get("value", ""))
        if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 1000 or not licenca_ok(lic):
            continue
        if limpo(m.get("Restrictions", {}).get("value", "")):
            continue   # há restrição extra (ex.: direitos de personalidade/marca): não use
        autor = limpo(m.get("Artist", {}).get("value", "")) or "autor não informado"
        cands.append({"titulo": p["title"].replace("File:", ""), "licenca": lic, "autor": autor[:80], "largura": ii.get("width"),
                      "altura": ii.get("height"), "url": ii.get("thumburl") or ii.get("url"),
                      "pagina": ii.get("descriptionurl"), "ordem": p.get("index", 99)})
    cands.sort(key=lambda c: c["ordem"])
    return cands[:n]


def credito(c):
    return f"Foto: {c['autor']} / {c['licenca']} / Wikimedia Commons"


def salvar(url, saida):
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    open(saida, "wb").write(get(url, binario=True, timeout=60))


def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("buscar"); b.add_argument("termo"); b.add_argument("--n", type=int, default=6)
    d = sp.add_parser("baixar"); d.add_argument("termo"); d.add_argument("--indice", type=int, default=1); d.add_argument("--saida", required=True)
    g = sp.add_parser("agenciabrasil"); g.add_argument("url"); g.add_argument("--saida", required=True)
    a = ap.parse_args()

    if a.cmd == "buscar":
        c = buscar(a.termo, a.n)
        if not c:
            print("Nenhuma foto livre adequada encontrada. Não use foto neste vídeo."); sys.exit(3)
        for i, x in enumerate(c, 1):
            print(f"{i}. {x['titulo']} | {x['licenca']} | {x['autor']} | {x['largura']}x{x['altura']}\n   {x['pagina']}")
    elif a.cmd == "baixar":
        c = buscar(a.termo, max(a.indice, 6))
        if len(c) < a.indice:
            print("Nenhuma foto livre adequada encontrada. Não use foto neste vídeo.", file=sys.stderr); sys.exit(3)
        x = c[a.indice - 1]; salvar(x["url"], a.saida)
        print(json.dumps({"arquivo": a.saida, "creditoImagem": credito(x), "licenca": x["licenca"], "autor": x["autor"], "pagina": x["pagina"]}, ensure_ascii=False))
    else:
        pg = get(a.url)
        if "creativecommons.org/licenses" not in pg:
            print("A página não declara Creative Commons: não use a foto.", file=sys.stderr); sys.exit(4)
        img = re.search(r'property="og:image"\s+content="([^"]+)"', pg) or re.search(r'content="([^"]+)"\s+property="og:image"', pg)
        cred = None
        for m in re.finditer(r"(?:Foto|Fotos|Imagem)\s*:\s*([^<\n]{3,80}?)(?:/\s*Agência Brasil)", pg):
            cred = limpo(m.group(1)); break
        if not img or not cred:
            print("Não achei a imagem principal ou o crédito do fotógrafo: não use a foto.", file=sys.stderr); sys.exit(5)
        salvar(html.unescape(img.group(1)), a.saida)
        lic = re.search(r"creativecommons\.org/licenses/([a-z\-]+)/([\d.]+)", pg)
        lic_txt = f"CC {lic.group(1).upper()} {lic.group(2)}" if lic else "Creative Commons"
        print(json.dumps({"arquivo": a.saida, "creditoImagem": f"Foto: {cred} / Agência Brasil / {lic_txt}", "licenca": lic_txt, "autor": cred, "pagina": a.url}, ensure_ascii=False))


if __name__ == "__main__":
    main()
