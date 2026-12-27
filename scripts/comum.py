"""Funções comuns do estudo (Python 3 puro, sem pacotes externos).

Quantil = CDF invertida com aritmética inteira: o menor valor v tal que pelo menos
ceil(q * n) participantes têm nota <= v (alvo mínimo 1). É a mesma regra do
estimador B usado no Raio-X. Os quantis são dados como frações (num, den) para
não depender de arredondamento de ponto flutuante.
"""
import csv, json, math, os
from collections import defaultdict
from pathlib import Path

AREAS = ('LC', 'CH', 'CN', 'MT')
ANOS = tuple(range(2018, 2026))
MIN_N = 30  # regra de publicação: contagens de 1 a 29 ficam vazias

Q10, Q25, Q50, Q75, Q90, Q95 = (1, 10), (1, 4), (1, 2), (3, 4), (9, 10), (19, 20)

RAIZ = Path(__file__).resolve().parents[1]
DADOS = RAIZ / 'dados'
GRAFICOS = RAIZ / 'graficos'
TRABALHO = Path(os.environ.get('ENEM_TRABALHO', RAIZ / 'trabalho'))
HIST = TRABALHO / 'histogramas'


def carregar_histogramas(pasta=HIST, anos=ANOS):
    """(area, acertos, ano) -> {nota*10: n}. Lê os histogramas gerados por 02_coletar.py."""
    hist = {}
    for y in anos:
        d = json.loads((Path(pasta) / f'hist_{y}.json').read_text())['hist']
        for a in AREAS:
            for k in range(46):
                hist[(a, k, y)] = {int(b): n for b, n in d[a][k].items()}
    return hist


def somar(hs):
    out = defaultdict(int)
    for h in hs:
        for b, n in h.items():
            out[b] += n
    return out


def quantis(h, qs):
    """h: {valor_inteiro: n}. qs: lista de frações (num, den). Devolve valores inteiros."""
    itens = sorted(h.items()); n = sum(v for _, v in itens)
    if n == 0:
        return [None] * len(qs)
    res = []
    for num, den in qs:
        alvo = max(1, (num * n + den - 1) // den); c = 0
        for b, v in itens:
            c += v
            if c >= alvo:
                res.append(b); break
    return res


def resumo_erro(eh):
    """eh: {erro*10 com sinal: n}. Devolve viés, MAE, RMSE e quantis (em pontos)."""
    n = sum(eh.values())
    if n == 0:
        return None
    vies = sum(b * v for b, v in eh.items()) / n / 10
    ab = defaultdict(int)
    for b, v in eh.items():
        ab[abs(b)] += v
    mae = sum(b * v for b, v in ab.items()) / n / 10
    rmse = math.sqrt(sum(b * b * v for b, v in eh.items()) / n) / 10
    med, p90, p95 = (x / 10 for x in quantis(ab, (Q50, Q90, Q95)))
    p10s, q1, q3, p90s = (x / 10 for x in quantis(eh, (Q10, Q25, Q75, Q90)))
    return dict(n=n, vies=round(vies, 2), mae=round(mae, 2), rmse=round(rmse, 2), mediana_abs=med,
                p90_abs=p90, p95_abs=p95, q1_erro=q1, q3_erro=q3, p10_erro=p10s, p90_erro=p90s)


def ler_csv(caminho):
    with open(caminho, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def gravar_csv(caminho, linhas, colunas):
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, colunas, extrasaction='ignore', lineterminator='\n')
        w.writeheader(); w.writerows(linhas)


def tabela_p8():
    """(area, acertos) -> dict com nota_p8, tipo e anos_elegiveis (lista de int)."""
    t = {}
    for r in ler_csv(DADOS / 'tabela_p8.csv'):
        r['acertos'] = int(r['acertos']); r['nota_p8'] = float(r['nota_p8'])
        r['anos_elegiveis'] = [int(y) for y in r['anos_elegiveis'].split('|') if y]
        t[(r['area'], r['acertos'])] = r
    return t
