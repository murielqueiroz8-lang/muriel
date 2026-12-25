#!/usr/bin/env python3
"""
Checagens de fatos recentes, direto dos feeds das agências de checagem (g1 Fato ou Fake, Lupa, Aos Fatos, Projeto Comprova, Boatos.org).
Serve para a série "Fica ligado": achar um boato que circulou e que JÁ FOI checado por uma agência, para desmentir com a informação verdadeira.

Uso:  python3 checagens.py [--horas 72] [--busca "palavra,outra"] [--top 20]
Depois leia a checagem inteira com:  python3 ler.py URL   e confirme a informação verdadeira numa FONTE OFICIAL ou em outra checagem.
"""
import argparse, datetime as dt, sys
from concurrent.futures import ThreadPoolExecutor
import noticias

FEEDS = [
    ("g1 Fato ou Fake", "brasil", "https://g1.globo.com/rss/g1/fato-ou-fake/"),
    ("Lupa", "brasil", "https://lupa.news/feed/"),
    ("Aos Fatos", "brasil", "https://www.aosfatos.org/noticias/feed/"),
    ("Projeto Comprova", "brasil", "https://projetocomprova.com.br/feed/"),
    ("Boatos.org", "brasil", "https://www.boatos.org/feed"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=float, default=72)
    ap.add_argument("--busca", default="")
    ap.add_argument("--top", type=int, default=20)
    a = ap.parse_args()
    with ThreadPoolExecutor(5) as ex:
        itens = [i for lista in ex.map(noticias.baixar, FEEDS) for i in lista]
    corte = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(hours=a.horas)
    itens = [i for i in itens if i["data"] >= corte]
    termos = [noticias.sem_acento(t.strip()) for t in a.busca.split(",") if t.strip()]
    if termos:
        itens = [i for i in itens if any(t in noticias.sem_acento(i["titulo"] + " " + i["resumo"]) for t in termos)]
    itens.sort(key=lambda i: i["data"], reverse=True)
    print(f"{len(itens)} checagens nas últimas {a.horas:g} h (UTC; Brasília = UTC-3):\n")
    for n, i in enumerate(itens[: a.top], 1):
        print(f"{n}. [{i['veiculo']}] {i['titulo']}\n   {i['resumo'][:200]}\n   {i['data'].strftime('%d/%m %H:%M')} UTC · {i['link']}\n")


if __name__ == "__main__":
    main()
