#!/usr/bin/env python3
"""
Notícias de agora, direto dos feeds RSS de grandes veículos (g1, Folha, Estadão, CNN Brasil, Agência Brasil,
Metrópoles, InfoMoney, Poder360, UOL, BBC Brasil). Agrupa as matérias parecidas e mostra QUANTOS VEÍCULOS
deram cada notícia, o que serve para confirmar fatos em 2 fontes.

Uso:
  python3 noticias.py [--horas 12] [--escopo brasil|mundo|bahia|todas] [--busca "dólar,chuva"] [--min-veiculos 2] [--top 25] [--json]

Para ler o texto de uma matéria (e confirmar os detalhes), use:  python3 ler.py URL
Cite como fonte SOMENTE os veículos que aparecem no grupo da notícia.
"""
import argparse, datetime as dt, json, re, sys, unicodedata, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

FEEDS = [  # (veículo, escopo, url)
    ("g1", "brasil", "https://g1.globo.com/rss/g1/"),
    ("g1", "brasil", "https://g1.globo.com/rss/g1/politica/"),
    ("g1", "brasil", "https://g1.globo.com/rss/g1/economia/"),
    ("g1", "mundo", "https://g1.globo.com/rss/g1/mundo/"),
    ("Agência Brasil", "brasil", "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml"),
    ("CNN Brasil", "brasil", "https://www.cnnbrasil.com.br/feed/"),
    ("Metrópoles", "brasil", "https://www.metropoles.com/feed"),
    ("InfoMoney", "brasil", "https://www.infomoney.com.br/feed/"),
    ("Folha", "brasil", "https://feeds.folha.uol.com.br/emcimadahora/rss091.xml"),
    ("Estadão", "brasil", "https://www.estadao.com.br/arc/outboundfeeds/rss/?outputType=xml"),
    ("Poder360", "brasil", "https://www.poder360.com.br/feed/"),
    ("UOL", "brasil", "https://rss.uol.com.br/feed/noticias.xml"),
    ("BBC Brasil", "mundo", "https://feeds.bbci.co.uk/portuguese/rss.xml"),
    # Salvador e Bahia (só entram com --escopo bahia, para não inundar as listas nacionais)
    ("g1 Bahia", "bahia", "https://g1.globo.com/rss/g1/bahia/"),
    ("Correio", "bahia", "https://www.correio24horas.com.br/rss"),
    ("A Tarde", "bahia", "https://atarde.com.br/rss/"),
    ("Aratu On", "bahia", "https://www.aratuon.com.br/rss"),
]
# Salvador e Bahia: os feeds próprios do g1 Bahia e do Correio estão parados; a busca de notícias do Bing devolve a matéria original de vários veículos
BING_BAHIA = ["Salvador Bahia", "Prefeitura de Salvador", "Governo da Bahia", "Bahia polícia Salvador", "Salvador trânsito chuva", "Salvador cultura eventos", "EC Bahia Vitória futebol"]
MESES = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
PARADAS = set("para como mais sobre apos pelo pela pelos pelas entre contra depois ainda esta este esses essas desde quando sera serao tem foi sao que dos das nos nas uma uns umas com sem por seu sua seus suas ele ela eles elas isso essa esse mesmo hoje ontem diz dizem faz fazem pode podem vai vao ser ter nao sim ano anos dia dias novo nova novos novas".split())


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def palavras(titulo):
    return {w for w in re.findall(r"[a-z0-9]{4,}", sem_acento(titulo)) if w not in PARADAS}


def data_de(txt):
    m = re.search(r"(\d{1,2}) ([A-Za-z]{3})\w* (\d{4}) (\d{2}):(\d{2}):(\d{2})\s*([+-]\d{4}|GMT|UTC|Z)?", txt or "")
    if not m or m.group(2).lower() not in MESES:
        return None
    d, mes, a, h, mi, s, tz = m.groups()
    off = 0
    if tz and tz[0] in "+-":
        off = (int(tz[1:3]) * 60 + int(tz[3:5])) * (1 if tz[0] == "+" else -1)
    return dt.datetime(int(a), MESES[mes.lower()], int(d), int(h), int(mi), int(s)) - dt.timedelta(minutes=off)  # UTC ingênuo


def baixar(feed):
    veiculo, escopo, url = feed
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SeresHU/1.0)"})
        corpo = urllib.request.urlopen(req, timeout=25).read()
        raiz = ET.fromstring(corpo)
    except Exception as e:  # um feed fora do ar não derruba o resto
        print(f"[aviso] {veiculo} ({url}): {str(e)[:60]}", file=sys.stderr)
        return []
    itens = []
    for it in raiz.iter("item"):
        t = (it.findtext("title") or "").strip()
        l = (it.findtext("link") or "").strip()
        if "/*http" in l:   # a Folha manda o link com um redirecionador na frente
            l = l.split("/*", 1)[1]
        d = data_de(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date") or "")
        desc = re.sub(r"<[^>]+>", " ", it.findtext("description") or "")
        desc = re.sub(r"\s+", " ", desc).strip()[:220]
        if t and l and d:
            itens.append({"veiculo": veiculo, "escopo": escopo, "titulo": t, "link": l, "data": d, "resumo": desc})
    return itens


def baixar_bing(consulta):
    """Notícias do Bing para uma busca: título, veículo, data e o link ORIGINAL da matéria."""
    import html as _h, urllib.parse
    url = "https://www.bing.com/news/search?q=" + urllib.parse.quote(consulta) + "&format=rss&setlang=pt-BR&cc=BR"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SeresHU/1.0)"})
        b = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"[aviso] Bing ({consulta}): {str(e)[:60]}", file=sys.stderr)
        return []
    itens = []
    for it in re.findall(r"<item>(.*?)</item>", b, re.S):
        g = lambda tag: (re.search(rf"<{tag}>(.*?)</{tag}>", it, re.S) or [None, ""])[1]
        titulo, link = _h.unescape(g("title")).strip(), _h.unescape(g("link")).strip()
        link = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get("url", [link])[0]
        veic = _h.unescape(g("News:Source")).strip() or "?"
        d = data_de(g("pubDate"))
        desc = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", _h.unescape(g("description")))).strip()[:220]
        if titulo and link and d:
            itens.append({"veiculo": veic, "escopo": "bahia", "titulo": titulo, "link": link, "data": d, "resumo": desc})
    return itens


def agrupar(itens):
    pai = list(range(len(itens)))
    def raiz(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]; i = pai[i]
        return i
    ws = [palavras(i["titulo"]) for i in itens]
    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            if itens[i]["veiculo"] == itens[j]["veiculo"]:
                continue
            comuns = ws[i] & ws[j]
            if len(comuns) >= 3 and len(comuns) / max(1, min(len(ws[i]), len(ws[j]))) >= 0.5:
                pai[raiz(i)] = raiz(j)
    grupos = {}
    for i, it in enumerate(itens):
        grupos.setdefault(raiz(i), []).append(it)
    return list(grupos.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=float, default=12)
    ap.add_argument("--escopo", default="todas", choices=["brasil", "mundo", "bahia", "todas"])
    ap.add_argument("--busca", default="")
    ap.add_argument("--min-veiculos", type=int, default=1)
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    with ThreadPoolExecutor(8) as ex:
        todos = [i for lista in ex.map(baixar, FEEDS) for i in lista]
        if a.escopo == "bahia":
            todos += [i for lista in ex.map(baixar_bing, BING_BAHIA) for i in lista]
    agora = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    corte = agora - dt.timedelta(hours=a.horas)
    itens = [i for i in todos if i["data"] >= corte and ((a.escopo == "todas" and i["escopo"] != "bahia") or i["escopo"] == a.escopo)]
    vistos, unicos = set(), []
    for i in itens:  # tira duplicatas do mesmo link (a mesma matéria em seções diferentes)
        if i["link"] not in vistos:
            vistos.add(i["link"]); unicos.append(i)
    termos = [sem_acento(t.strip()) for t in a.busca.split(",") if t.strip()]
    if termos:
        unicos = [i for i in unicos if any(t in sem_acento(i["titulo"] + " " + i["resumo"]) for t in termos)]
    grupos = agrupar(unicos)
    saida = []
    for g in grupos:
        veics = sorted({i["veiculo"] for i in g})
        if len(veics) < a.min_veiculos:
            continue
        g.sort(key=lambda i: i["data"])
        saida.append({"veiculos": veics, "n_veiculos": len(veics), "mais_recente_utc": max(i["data"] for i in g).strftime("%Y-%m-%d %H:%M"),
                      "titulo": g[0]["titulo"], "resumo": next((i["resumo"] for i in g if i["resumo"]), ""),
                      "matérias": [{"veiculo": i["veiculo"], "titulo": i["titulo"], "link": i["link"], "utc": i["data"].strftime("%d/%m %H:%M")} for i in g]})
    saida.sort(key=lambda x: (-x["n_veiculos"], x["mais_recente_utc"]), reverse=False)
    saida.sort(key=lambda x: (x["n_veiculos"], x["mais_recente_utc"]), reverse=True)
    saida = saida[: a.top]
    if a.json:
        print(json.dumps(saida, ensure_ascii=False, indent=1)); return
    print(f"{len(unicos)} matérias nas últimas {a.horas:g} h (horários em UTC; Brasília = UTC-3). Grupos por notícia:\n")
    for n, x in enumerate(saida, 1):
        print(f"{n}. [{x['n_veiculos']} veículo(s): {', '.join(x['veiculos'])}] {x['titulo']}")
        if x["resumo"]:
            print(f"   {x['resumo']}")
        for m in x["matérias"][:4]:
            print(f"   - {m['veiculo']} · {m['utc']} · {m['link']}")
        print()


if __name__ == "__main__":
    main()
