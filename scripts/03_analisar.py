"""Passo 3: análises a partir dos histogramas agregados (área x acertos x nota*10 x ano).

Sem sorteio: tudo é contagem exata sobre os histogramas, então não há semente.
Entradas: trabalho/histogramas/ (passo 2), dados/tabela_p8.csv, dados/fontes_inep.csv.
Saídas em dados/:
  conferencia.json                 hashes, reconstrução das 184 casas da tabela, avisos
  populacao_por_ano.csv            quantos entraram e por que os outros saíram
  notas_por_acerto_ano.csv         n, P10, Q1, mediana, Q3, P90 e média por casa e ano
  erro_p8_dentro_amostra.csv       erro (nota oficial - tabela) por casa e ano
  efeito_do_ano.csv                viés por área e ano (nota oficial - tabela)
  loyo_e_cobertura.csv             erro fora da amostra (um ano de fora) e cobertura das faixas
Regra de publicação: contagens de 1 a 29 ficam vazias (coluna suprimida = 1).
Uso: python3 -I 03_analisar.py
"""
import json, statistics, sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import (AREAS, ANOS, MIN_N, DADOS, HIST, Q10, Q25, Q50, Q75, Q90, carregar_histogramas,  # noqa: E402
                   somar, quantis, resumo_erro, ler_csv, gravar_csv, tabela_p8)

hist = carregar_histogramas()
p8 = tabela_p8()
fontes = {int(r['ano']): r for r in ler_csv(DADOS / 'fontes_inep.csv')}
conf = {'anos': list(ANOS), 'regra_publicacao': f'contagens de 1 a {MIN_N - 1} ficam vazias'}


def supr(n):
    return 0 < n < MIN_N


# ---------- 0. fonte e população ----------
pop_rows, hashes = [], []
MOTIVOS = ('presente_com_nota', 'caderno_nao_mapeado', 'resposta_invalida', 'gabarito_invalido',
           'resposta_toda_em_branco', 'fora_da_populacao_canonica', 'incluido')
for y in ANOS:
    au = json.loads((HIST / f'auditoria_{y}.json').read_text()); f = fontes[y]
    hashes.append({'ano': y, 'resultados_ok': au['results_sha256'] == f['resultados_sha256'],
                   'itens_ok': au['items_sha256'] == f['itens_sha256'], 'linhas_ok': au['rows'] == int(f['linhas_resultados'])})
    for a in AREAS:
        c = au['counts'][a]
        pop_rows.append({'ano': y, 'area': a, **{m: c.get(m, 0) for m in MOTIVOS}})
        n_hist = sum(sum(hist[(a, k, y)].values()) for k in range(46))
        assert n_hist == c['incluido'], (y, a)
conf['hashes_conferem'] = hashes
gravar_csv(DADOS / 'populacao_por_ano.csv', pop_rows, ['ano', 'area', *MOTIVOS])

# ---------- 1. reconstrução da tabela (método B + bordas) ----------
direta = {}
for (a, k), c in p8.items():
    if c['tipo'] == 'mediana_direta':
        h = somar(hist[(a, k, y)] for y in c['anos_elegiveis'])
        direta[(a, k)] = Fraction(quantis(h, (Q50,))[0], 10)


def borda(curva, h, tipo):
    """Regra das bordas da tabela: 'repete_vizinha' (hold) ou 'extrapolada_T1'."""
    lo, hi = min(curva), max(curva)
    b = lo if h < lo else hi
    if tipo == 'repete_vizinha':
        return float(curva[b]), None
    inc = [curva[k + 1] - curva[k] for k in range(lo, hi) if k in curva and k + 1 in curva and curva[k + 1] > curva[k]]
    janela = inc[:3] if h < lo else inc[-3:]
    passo = round(float(statistics.median(janela)), 2)
    bruto = float(curva[b]) + (h - b) * passo
    return round(min(1000, max(0, bruto)), 1), passo


reconstruida, divergentes = {}, []
for (a, k), c in p8.items():
    if c['tipo'] == 'mediana_direta':
        v = float(direta[(a, k)]); passo = None
    else:
        curva = {kk: v for (aa, kk), v in direta.items() if aa == a}
        v, passo = borda(curva, k, c['tipo'])
    reconstruida[(a, k)] = v
    if abs(v - c['nota_p8']) > 1e-9:
        divergentes.append({'casa': f'{a}/{k}', 'reconstruida': v, 'tabela': c['nota_p8']})
conf['tabela_reconstruida'] = {'casas_iguais': 184 - len(divergentes), 'casas_total': 184, 'divergentes': divergentes,
                               'por_tipo': {t: sum(1 for c in p8.values() if c['tipo'] == t)
                                            for t in ('mediana_direta', 'repete_vizinha', 'extrapolada_T1')}}
# como a regra T1 teria preenchido as duas casas que hoje repetem a vizinha
conf['t1_nas_casas_repetidas'] = {}
for (a, k), c in p8.items():
    if c['tipo'] == 'repete_vizinha':
        curva = {kk: v for (aa, kk), v in direta.items() if aa == a}
        conf['t1_nas_casas_repetidas'][f'{a}/{k}'] = {'tabela': c['nota_p8'], 't1_daria': borda(curva, k, 'extrapolada_T1')[0]}

# ---------- 2. notas oficiais por número de acertos ----------
# Supressão complementar: se numa casa só UM ano tem de 1 a 29 participantes e o total dos
# anos é publicado, esse ano poderia ser achado por subtração. Nesses casos o n do total
# também fica vazio (suprimida = 2); os quantis do total continuam (não revelam a contagem).
complementar = set()
for a in AREAS:
    for k in range(46):
        ns = [sum(hist[(a, k, y)].values()) for y in ANOS]
        if sum(1 for n in ns if supr(n)) == 1 and sum(ns) >= MIN_N:
            complementar.add((a, k))
conf['supressao_complementar_no_total'] = sorted(f'{a}/{k}' for a, k in complementar)
# aviso: área x ano com exatamente uma casa suprimida (o n dela sai da população da área)
conf['area_ano_com_uma_unica_casa_suprimida'] = [
    f'{a}/{y}' for a in AREAS for y in ANOS
    if sum(1 for k in range(46) if supr(sum(hist[(a, k, y)].values()))) == 1]

rows_a = []
for a in AREAS:
    for k in range(46):
        for y in list(ANOS) + ['total']:
            h = somar(hist[(a, k, yy)] for yy in ANOS) if y == 'total' else hist[(a, k, y)]
            n = sum(h.values())
            marca = 1 if supr(n) else (2 if y == 'total' and (a, k) in complementar else 0)
            r = {'area': a, 'acertos': k, 'ano': y, 'suprimida': marca, 'n': '' if marca else n}
            if n >= MIN_N:
                p10, q1, md, q3, p90 = (x / 10 for x in quantis(h, (Q10, Q25, Q50, Q75, Q90)))
                r.update(p10=p10, q1=q1, mediana=md, q3=q3, p90=p90,
                         media=round(sum(b * v for b, v in h.items()) / n / 10, 1))
            rows_a.append(r)
gravar_csv(DADOS / 'notas_por_acerto_ano.csv', rows_a,
           ['area', 'acertos', 'ano', 'suprimida', 'n', 'p10', 'q1', 'mediana', 'q3', 'p90', 'media'])

# ---------- 3. erro da tabela dentro da amostra ----------
def hist_erro(trios):
    eh = defaultdict(int)
    for a, k, y in trios:
        e = round(p8[(a, k)]['nota_p8'] * 10)
        for b, n in hist[(a, k, y)].items():
            eh[b - e] += n
    return eh


COLS_ERRO = ['n', 'vies', 'mae', 'rmse', 'mediana_abs', 'p90_abs', 'p95_abs', 'q1_erro', 'q3_erro', 'p10_erro', 'p90_erro']
rows_b = []
for a in AREAS:
    for k in range(46):
        for y in list(ANOS) + ['total']:
            ys = ANOS if y == 'total' else [y]
            s = resumo_erro(hist_erro([(a, k, yy) for yy in ys]))
            if s is None:
                continue
            marca = 1 if supr(s['n']) else (2 if y == 'total' and (a, k) in complementar else 0)
            r = {'area': a, 'acertos': k, 'ano': y, 'nota_p8': p8[(a, k)]['nota_p8'], 'tipo': p8[(a, k)]['tipo'],
                 'suprimida': marca}
            if marca != 1:
                r.update(s)
            if marca:
                r['n'] = ''
            rows_b.append(r)
efeito = []
for a in AREAS + ('todas',):
    aa = AREAS if a == 'todas' else (a,)
    for y in list(ANOS) + ['total']:
        ys = ANOS if y == 'total' else [y]
        s = resumo_erro(hist_erro([(x, k, yy) for x in aa for k in range(46) for yy in ys]))
        rows_b.append({'area': a, 'acertos': 'todas', 'ano': y, 'suprimida': 0, **s})
        efeito.append({'area': a, 'ano': y, 'n': s['n'], 'vies_oficial_menos_p8': s['vies'], 'erro_medio': s['mae'],
                       'mediana_erro_abs': s['mediana_abs'], 'p90_erro_abs': s['p90_abs'], 'q1_erro': s['q1_erro'],
                       'q3_erro': s['q3_erro']})
gravar_csv(DADOS / 'erro_p8_dentro_amostra.csv', rows_b, ['area', 'acertos', 'ano', 'nota_p8', 'tipo', 'suprimida', *COLS_ERRO])
gravar_csv(DADOS / 'efeito_do_ano.csv', efeito, list(efeito[0]))

# ---------- 4. fora da amostra: um ano de fora (LOYO) e cobertura das faixas ----------
# Estimador B simplificado: para o ano y, a casa usa a mediana somada dos outros 7 anos,
# só se esses anos somam pelo menos 200 participantes. As faixas Q1-Q3 e P10-P90 também
# vêm só dos outros anos; a cobertura é a fração dos participantes do ano y dentro delas.
loyo = defaultdict(lambda: defaultdict(int)); cob = defaultdict(lambda: [0, 0, 0])
for a in AREAS:
    for k in range(46):
        for y in ANOS:
            hy = hist[(a, k, y)]
            if not hy:
                continue
            outros = somar(hist[(a, k, z)] for z in ANOS if z != y)
            if sum(outros.values()) < 200:
                continue
            p10, q1, md, q3, p90 = quantis(outros, (Q10, Q25, Q50, Q75, Q90))
            for b, n in hy.items():
                loyo[(a, y)][b - md] += n; loyo[(a, 'total')][b - md] += n
                c = cob[(a, y)]; c[0] += n
                if q1 <= b <= q3: c[1] += n
                if p10 <= b <= p90: c[2] += n
rows_l = []
for a in AREAS:
    for y in list(ANOS) + ['total']:
        s = resumo_erro(loyo[(a, y)])
        cv = [sum(cob[(a, z)][i] for z in ANOS) for i in range(3)] if y == 'total' else cob[(a, y)]
        rows_l.append({'area': a, 'ano_fora': y, **s, 'cobertura_q1q3': round(cv[1] / cv[0], 4),
                       'cobertura_p10p90': round(cv[2] / cv[0], 4)})
gravar_csv(DADOS / 'loyo_e_cobertura.csv', rows_l, ['area', 'ano_fora', *COLS_ERRO, 'cobertura_q1q3', 'cobertura_p10p90'])

(DADOS / 'conferencia.json').write_text(json.dumps(conf, ensure_ascii=False, indent=1) + '\n')
print(json.dumps({k: conf[k] for k in ('hashes_conferem', 'tabela_reconstruida', 't1_nas_casas_repetidas')}, ensure_ascii=False))
