#!/usr/bin/env python3
"""Lê o texto de uma matéria para confirmar os fatos. Uso: python3 ler.py URL [limite_de_caracteres]"""
import re, sys, urllib.request
from html.parser import HTMLParser


class Texto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0; self.partes = []; self.titulo = ""; self._t = False; self._p = False; self.datas = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript", "svg", "nav", "footer", "header", "form", "aside"):
            self.skip += 1
        elif tag == "title":
            self._t = True
        elif tag == "p":
            self._p = True; self.partes.append("")
        elif tag == "meta" and (a.get("property") in ("article:published_time", "og:updated_time") or a.get("name") in ("date", "pubdate")):
            self.datas.append(a.get("content", ""))

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg", "nav", "footer", "header", "form", "aside"):
            self.skip = max(0, self.skip - 1)
        elif tag == "title":
            self._t = False
        elif tag == "p":
            self._p = False

    def handle_data(self, d):
        if self._t:
            self.titulo += d
        elif self._p and not self.skip and self.partes:
            self.partes[-1] += d


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    url = sys.argv[1]; lim = int(sys.argv[2]) if len(sys.argv) > 2 else 3500
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SeresHU/1.0)", "Accept-Language": "pt-BR,pt;q=0.9"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    p = Texto(); p.feed(html)
    paras = [re.sub(r"\s+", " ", x).strip() for x in p.partes]
    paras = [x for x in paras if len(x) > 40]
    print("TÍTULO:", re.sub(r"\s+", " ", p.titulo).strip())
    if p.datas:
        print("DATA:", p.datas[0])
    print()
    print("\n".join(paras)[:lim])


if __name__ == "__main__":
    main()
