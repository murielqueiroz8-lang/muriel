#!/usr/bin/env python3
"""
Narração para o video-motion (voz neural pt-BR "faber", do projeto Piper, rodando offline).

Uso:
  python3 narrar.py sintetizar entrada.json saida_dir   -> gera um .wav por trecho e imprime as durações (JSON)
  python3 narrar.py misturar   linha_do_tempo.json saida.wav  -> junta os trechos num único áudio

entrada.json:  [{"id": "c0", "texto": "..."}, ...]
linha_do_tempo.json: {"total": 51.2, "trechos": [{"arquivo": "...wav", "inicio": 1.5}, ...]}

O modelo é baixado sozinho na primeira vez (67 MB, GitHub k2-fsa/sherpa-onnx) para ~/.cache/seres-voz.
"""
import json, os, re, subprocess, sys, tarfile, urllib.request, wave

VOZ = os.environ.get("VOZ_MODELO", "faber")   # faber (padrão), cadu, jeff (Piper) ou dora, alex, santa (Kokoro, mais natural)
KOKORO = {"dora": 41, "alex": 42, "santa": 43}      # vozes pt-BR do Kokoro: dora (feminina), alex e santa (masculinas)
if VOZ not in ("faber", "cadu", "jeff") + tuple(KOKORO):
    VOZ = "faber"
USA_KOKORO = VOZ in KOKORO
NOME_MODELO = "kokoro-multi-lang-v1_0" if USA_KOKORO else f"vits-piper-pt_BR-{VOZ}-medium"
URL_MODELO = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{NOME_MODELO}.tar.bz2"
CACHE = os.path.expanduser(os.environ.get("VOZ_CACHE", "~/.cache/seres-voz"))
PASTA = os.path.join(CACHE, NOME_MODELO)
VELOCIDADE = float(os.environ.get("VOZ_VELOCIDADE", "1.0" if USA_KOKORO else "1.05"))
SR_SAIDA = 22050
# acabamento da voz sintética: tira o grave que estala, comprime de leve (volume parelho) e dá um pouco de presença
FILTRO = os.environ.get("VOZ_FILTRO", "highpass=f=80,acompressor=threshold=0.14:ratio=2.5:attack=8:release=120:makeup=1.6,equalizer=f=3200:t=q:w=1.2:g=1.5,alimiter=limit=0.95")

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def garantir_modelo():
    if os.path.exists(os.path.join(PASTA, "model.onnx" if USA_KOKORO else f"pt_BR-{VOZ}-medium.onnx")):
        return
    os.makedirs(CACHE, exist_ok=True)
    tar = os.path.join(CACHE, "modelo.tar.bz2")
    print("baixando a voz (67 MB)…", file=sys.stderr)
    urllib.request.urlretrieve(URL_MODELO, tar)
    with tarfile.open(tar, "r:bz2") as t:
        t.extractall(CACHE, filter="data") if sys.version_info >= (3, 12) else t.extractall(CACHE)
    os.remove(tar)


VERSAO = "1.12.40"   # a 2.x não encontra o fonemizador das vozes Piper


def garantir_runtime():
    try:
        import sherpa_onnx
        ok = sherpa_onnx.__version__ == VERSAO
    except ImportError:
        ok = False
    try:
        import numpy  # noqa
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "numpy"], check=True)
    if not ok:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", f"sherpa-onnx=={VERSAO}"], check=True)


UN = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze", "quatorze",
      "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
DEZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
CEN = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]
ORD = ["", "primeiro", "segundo", "terceiro", "quarto", "quinto", "sexto", "sétimo", "oitavo", "nono"]
ORD_DEZ = ["", "décimo", "vigésimo", "trigésimo", "quadragésimo", "quinquagésimo", "sexagésimo", "septuagésimo", "octogésimo", "nonagésimo"]


def _ate999(n, fem=False):
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    partes = []
    if c:
        w = CEN[c]
        partes.append(w[:-2] + "as" if fem and c >= 2 else w)
    if r:
        if r < 20:
            w = UN[r]
            if fem and r == 1: w = "uma"
            if fem and r == 2: w = "duas"
        else:
            w = DEZ[r // 10]
            if r % 10:
                u = UN[r % 10]
                if fem and r % 10 == 1: u = "uma"
                if fem and r % 10 == 2: u = "duas"
                w += " e " + u
        partes.append(w)
    return " e ".join(partes)


def extenso(n, fem=False):
    """Número inteiro por extenso em português do Brasil (até trilhões)."""
    n = int(n)
    if n == 0:
        return "zero"
    grupos = []
    for nome_s, nome_p, base in (("trilhão", "trilhões", 10**12), ("bilhão", "bilhões", 10**9), ("milhão", "milhões", 10**6), ("mil", "mil", 1000)):
        q, n = divmod(n, base)
        if q:
            if nome_s == "mil":
                grupos.append(("mil" if q == 1 else _ate999(q, fem) + " mil", q))
            else:
                grupos.append((("um " + nome_s) if q == 1 else extenso(q) + " " + nome_p, q))
    if n:
        grupos.append((_ate999(n, fem), n))
    texto = grupos[0][0]
    for k in range(1, len(grupos)):
        v = grupos[k][1]
        ultimo = k == len(grupos) - 1
        texto += (" e " if ultimo and (v < 100 or v % 100 == 0) else " ") + grupos[k][0]
    return texto


def ordinal(n, fem=False):
    n = int(n)
    if n <= 0 or n > 99:
        return extenso(n)
    d, u = divmod(n, 10)
    palavras = ([ORD_DEZ[d]] if d else []) + ([ORD[u]] if u else [])
    if fem:
        palavras = [w[:-1] + "a" if w.endswith("o") else w for w in palavras]
    return " ".join(palavras)


def decimal(inteiro, frac):
    f = frac
    resto = extenso(int(f)) if not f.startswith("0") else " ".join(extenso(int(ch)) for ch in f)
    return f"{extenso(int(inteiro))} vírgula {resto}"


SIGLAS_PALAVRA = {"PIB": "pib", "ONU": "onu", "FIFA": "fifa", "NASA": "nasa", "ANVISA": "anvisa", "ANEEL": "aneel", "ANATEL": "anatel",
                  "PSOL": "psol", "OPEP": "opep", "SUS": "sus", "MEC": "mec", "UNESCO": "unesco", "COP": "cop", "PIX": "pics", "ENEM": "enem",
                  "SAMU": "samu", "CADÚNICO": "cadúnico", "FGTS": "F G T S", "BNDES": "bêndes", "NATO": "otan", "OTAN": "otan", "UE": "U E"}
FEMININOS = {"hora", "vez", "semana", "mulher", "morte", "vítima", "cidade", "empresa", "escola", "família", "unidade", "pessoa", "criança", "vaga", "página", "rodada", "equipe", "operação", "casa", "dose", "mulheres", "mortes", "vítimas", "cidades", "empresas", "escolas", "famílias", "unidades", "crianças", "vagas", "rodadas", "equipes", "operações", "casas", "doses", "vezes", "semanas", "horas", "milhares"}
MASC_AS = {"dias", "temas", "sistemas", "programas", "problemas", "dramas", "mapas", "planetas"}
GRANDEZAS = {"milhão": "milhão", "milhões": "milhões", "bilhão": "bilhão", "bilhões": "bilhões", "trilhão": "trilhão", "trilhões": "trilhões", "mil": "mil"}
MESES_G = {m: m for m in MESES}


# "ê" e "á" soltos o sintetizador lê como "e circunflexo"/"a agudo"; por isso o E vai como fonema do espeak ([[e]]) e as outras vogais sem acento
LETRAS = {"A": "a", "B": "bê", "C": "cê", "D": "dê", "E": "[[e]]", "F": "éfe", "G": "gê", "H": "agá", "I": "i", "J": "jota", "K": "cá",
          "L": "éle", "M": "ême", "N": "ene", "O": "ó", "P": "pê", "Q": "quê", "R": "érre", "S": "ésse", "T": "tê", "U": "u", "V": "vê",
          "W": "dáblio", "X": "xis", "Y": "ípsilon", "Z": "zê", "Ç": "cê", "Á": "a", "É": "[[e]]", "Í": "i", "Ó": "ó", "Ú": "u", "Ã": "a",
          "Õ": "ó", "Â": "a", "Ê": "[[e]]", "Ô": "ó"}


def _carregar_pronuncias():
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "marcas", "seres-hu", "pronuncias.json")
    try:
        d = json.load(open(arq, encoding="utf-8"))
    except Exception:
        return []
    itens = [(k, v) for k, v in d.items() if not k.startswith("_") and k.lower() != str(v).lower()]
    return sorted(itens, key=lambda kv: -len(kv[0]))   # as chaves mais longas primeiro


PRONUNCIAS = _carregar_pronuncias()


def _num_br(txt):
    """'1.234,5' -> (inteiro, frac|None)."""
    txt = txt.replace(".", "")
    if "," in txt:
        a, b = txt.split(",", 1)
        return a, b
    return txt, None


def _fala_num(a, b, fem=False):
    return decimal(a, b) if b else extenso(a, fem)


def limpar(texto):
    """Deixa o texto fácil de falar: sem emojis/asteriscos; números, moedas, datas, horas, ordinais e siglas por extenso."""
    t = str(texto)
    t = re.sub(r"\*", "", t)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"[\U0001F000-\U0001FAFF☀-➿⬀-⯿️‍]", "", t)
    if re.search(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ]", t) and not re.search(r"[a-záéíóúâêôãõç]", t) and len(t.split()) >= 3:
        t = t.lower().capitalize()   # texto todo em maiúsculas (gritado): não soletrar
    # dias da semana com o dia do mês: "quarta-feira (2)" -> "quarta-feira, dia 2"
    t = re.sub(r"(segunda|terça|quarta|quinta|sexta)(-feira)?\s*\((\d{1,2})\)", r"\1\2, dia \3", t, flags=re.I)
    t = re.sub(r"(sábado|domingo)\s*\((\d{1,2})\)", r"\1, dia \2", t, flags=re.I)
    # dinheiro
    def dinheiro(m):
        moeda_s, moeda_p = ("real", "reais") if m.group(1) == "R$" else (("dólar", "dólares") if m.group(1) == "US$" else ("euro", "euros"))
        a, b = _num_br(m.group(2)); g = (m.group(3) or "").lower()
        if g:
            return f"{_fala_num(a, b)} {GRANDEZAS[g]} de {moeda_p}"
        if b and len(b) == 2:
            cent = int(b); ai = int(a)
            s = f"{extenso(ai)} {moeda_s if ai == 1 else moeda_p}"
            return s + (f" e {extenso(cent)} {'centavo' if cent == 1 else 'centavos'}" if cent else "")
        if b:
            return f"{_fala_num(a, b)} {moeda_p}"
        return f"{extenso(a)} {moeda_s if int(a) == 1 else moeda_p}"
    t = re.sub(r"(R\$|US\$|€)\s*([\d.]+(?:,\d+)?)(?:\s+(milhões|milhão|bilhões|bilhão|trilhões|trilhão|mil)\b)?", dinheiro, t)
    # datas
    def data(m):
        d, mes, a = int(m.group(1)), int(m.group(2)), m.group(3)
        if not 1 <= mes <= 12 or not 1 <= d <= 31:
            return m.group(0)
        dia = "primeiro" if d == 1 else extenso(d)
        return f"{dia} de {MESES[mes - 1]}" + (f" de {extenso(a)}" if a else "")
    t = re.sub(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{4}))?\b", data, t)
    # horas
    def hora(m):
        h, mi = int(m.group(1)), m.group(2)
        s = f"{extenso(h, fem=True)} {'hora' if h == 1 else 'horas'}"
        return s + (f" e {extenso(int(mi))}" if mi and int(mi) else "")
    t = re.sub(r"\b(\d{1,2})[hH](\d{2})?(?![A-Za-zÀ-ú])", hora, t)
    # porcentagem
    t = re.sub(r"(\d[\d.]*(?:,\d+)?)\s*%", lambda m: f"{_fala_num(*_num_br(m.group(1)))} por cento", t)
    # ordinais
    t = re.sub(r"\b(\d{1,2})\s*º", lambda m: ordinal(m.group(1)), t)
    t = re.sub(r"\b(\d{1,2})\s*ª", lambda m: ordinal(m.group(1), fem=True), t)
    t = re.sub(r"\bnº\s*", "número ", t, flags=re.I)
    # unidades comuns
    for pat, rep in ((r"\bkm/h\b", "quilômetros por hora"), (r"(?<=\d)\s*km\b", " quilômetros"), (r"(?<=\d)\s*°\s*C\b", " graus Celsius"),
                     (r"(?<=\d)\s*GW\b", " gigawatts"), (r"(?<=\d)\s*MW\b", " megawatts"), (r"(?<=\d)\s*kg\b", " quilos"), (r"(?<=\d)\s*°", " graus")):
        t = re.sub(pat, rep, t)
    # números com decimais e milhares, seguidos ou não de milhão/bilhão
    def numero(m):
        a, b = _num_br(m.group(1))
        prox = (m.group(2) or "").lower()
        fem = bool(prox) and (prox in FEMININOS or (prox.endswith("as") and prox not in MASC_AS))
        return _fala_num(a, b, fem and not b)
    t = re.sub(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(?![\w])(?:\s+([A-Za-zÀ-ú]+))?", lambda m: numero(m) + (" " + m.group(2) if m.group(2) else ""), t)
    # siglas: soletra as que não são palavra
    def sigla(m):
        w = m.group(0)
        if w in SIGLAS_PALAVRA:
            return SIGLAS_PALAVRA[w]
        return " ".join(LETRAS.get(c, c.lower()) for c in w)   # IBGE -> "i bê gê ê" (o "E" solto seria lido como a palavra "e")
    for chave, fala in PRONUNCIAS:
        t = re.sub(r"(?<![\w])" + re.escape(chave) + r"(?![\w])", fala, t, flags=re.I)
    t = re.sub(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,6}\b", sigla, t)
    t = re.sub(r"\bG(7|8|20)\b", lambda m: "gê " + extenso(m.group(1)), t)
    t = re.sub(r"\bg1\b", "gê um", t, flags=re.I)
    t = t.replace("&", " e ").replace("·", ", ").replace("→", ", ").replace("—", ", ").replace("–", ", ")
    t = re.sub(r"\s*/\s*", " e ", t)
    t = re.sub(r"\bvs\.?\b", "contra", t, flags=re.I)
    t = re.sub(r"\bPix\b", "Pics", t)
    t = t.replace("[[", "\x01").replace("]]", "\x02")   # preserva os fonemas [[ ]]
    t = re.sub(r"[()\[\]\"“”]", "", t)
    t = t.replace("\x01", "[[").replace("\x02", "]]")
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip(" ,;")
    return t


def sintetizar(entrada, saida):
    garantir_runtime(); garantir_modelo()
    import numpy as np, sherpa_onnx
    if USA_KOKORO:
        cfg = sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(
                kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
                    model=os.path.join(PASTA, "model.onnx"), voices=os.path.join(PASTA, "voices.bin"),
                    tokens=os.path.join(PASTA, "tokens.txt"), data_dir=os.path.join(PASTA, "espeak-ng-data"),
                    dict_dir=os.path.join(PASTA, "dict"), lexicon=os.path.join(PASTA, "lexicon-us-en.txt"), lang="pt-br"),
                num_threads=2, provider="cpu"),
            max_num_sentences=1)
    else:
        cfg = sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(
                vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                    model=os.path.join(PASTA, f"pt_BR-{VOZ}-medium.onnx"),
                    tokens=os.path.join(PASTA, "tokens.txt"),
                    data_dir=os.path.join(PASTA, "espeak-ng-data"),
                    noise_scale=0.7, noise_scale_w=0.9),   # um pouco mais de variação na entonação do que o padrão (0,667 / 0,8)
                num_threads=2, provider="cpu"),
            max_num_sentences=1)
    tts = sherpa_onnx.OfflineTts(cfg)
    os.makedirs(saida, exist_ok=True)
    itens = json.load(open(entrada, encoding="utf-8"))
    res = {}
    sr = None
    for it in itens:
        txt = limpar(it["texto"])
        if not txt:
            continue
        pedacos = []   # (frase, pausa depois, em segundos)
        for fr in re.split(r"(?<=[.!?;:])\s+", txt):
            fr = fr.strip()
            if not fr:
                continue
            fim = fr[-1]
            pausa = 0.30 if fim in ".!?" else 0.22 if fim in ";:" else 0.0
            pal = fr.split()
            if len(pal) > 22 and "," in fr:   # frase longa: divide na vírgula mais perto do meio
                virgulas = [m.start() for m in re.finditer(",", fr)]
                k = min(virgulas, key=lambda x: abs(x - len(fr) / 2))
                pedacos.append((fr[:k].strip(), 0.12)); pedacos.append((fr[k + 1:].strip(), pausa))
            else:
                pedacos.append((fr, pausa))
        partes = []
        for k, (fr, pausa) in enumerate(pedacos):
            if not re.search(r"[A-Za-zÀ-ú0-9]", fr):
                continue
            a = tts.generate(fr, sid=KOKORO.get(VOZ, 0), speed=VELOCIDADE)
            sr = a.sample_rate
            x = np.array(a.samples, dtype=np.float32)
            f = min(len(x) // 4, int(0.012 * sr))   # fade curto nas pontas: sem estalo entre as frases
            if f > 0:
                x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
            partes.append(x)
            if k < len(pedacos) - 1 and pausa:
                partes.append(np.zeros(int(pausa * sr), dtype=np.float32))
        if not partes:
            continue
        x = np.concatenate(partes + [np.zeros(int(0.12 * sr), dtype=np.float32)])   # respiro no fim
        if sr != SR_SAIDA:   # o resto do pipeline trabalha em 22,05 kHz
            x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR_SAIDA / sr)), np.arange(len(x)), x).astype(np.float32)
        arq = os.path.join(saida, it["id"] + ".wav")
        with wave.open(arq, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_SAIDA)
            w.writeframes((np.clip(x, -1, 1) * 32000).astype(np.int16).tobytes())
        if FILTRO:
            tmp = arq + ".tmp.wav"
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", arq, "-af", FILTRO, "-ar", str(SR_SAIDA), "-ac", "1", tmp])
            if r.returncode == 0 and os.path.exists(tmp):
                os.replace(tmp, arq)
        res[it["id"]] = {"arquivo": arq, "duracao": len(x) / SR_SAIDA, "texto": txt}
    print(json.dumps(res, ensure_ascii=False))


def misturar(linha, saida):
    import numpy as np
    d = json.load(open(linha, encoding="utf-8"))
    sr = 22050
    n = int((d["total"] + 0.5) * sr)
    y = np.zeros(n, dtype=np.float32)
    for tr in d["trechos"]:
        with wave.open(tr["arquivo"], "rb") as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            assert w.getframerate() == sr, "taxa inesperada"
        i = int(tr["inicio"] * sr)
        y[i:i + len(x)] += x[: max(0, n - i)]
    pico = float(np.max(np.abs(y))) or 1.0
    y = np.tanh(y * (0.95 / pico) * 1.1)   # voz com volume constante, perto do teto
    with wave.open(saida, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32000).astype(np.int16).tobytes())


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("sintetizar", "misturar"):
        sys.exit(__doc__)
    (sintetizar if sys.argv[1] == "sintetizar" else misturar)(sys.argv[2], sys.argv[3])
