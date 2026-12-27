"""Passo 6: gráficos, feitos SÓ a partir dos CSVs públicos de dados/ (não precisa dos microdados).
Usa pngplot.py (Python puro, sem matplotlib). Saída em graficos/.
Uso: python3 -I 06_graficos.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import AREAS, ANOS, DADOS, GRAFICOS, ler_csv  # noqa: E402
import pngplot as pp  # noqa: E402

GRAFICOS.mkdir(parents=True, exist_ok=True)
COR = {'LC': (31, 119, 180), 'CH': (214, 39, 40), 'CN': (44, 160, 44), 'MT': (148, 103, 189)}
NOME = {'LC': 'LINGUAGENS', 'CH': 'HUMANAS', 'CN': 'NATUREZA', 'MT': 'MATEMATICA'}
CANO = [(31, 119, 180), (255, 127, 14), (44, 160, 44), (214, 39, 40), (148, 103, 189), (140, 86, 75), (227, 119, 194), (90, 90, 90)]
claro = lambda c, f: tuple(int(255 - (255 - x) * f) for x in c)
fl = lambda v: float(v) if v not in ('', None) else None

faixa = {(r['area'], int(r['acertos'])): r for r in ler_csv(DADOS / 'faixa_por_casa.csv')}
notas = {(r['area'], int(r['acertos']), r['ano']): r for r in ler_csv(DADOS / 'notas_por_acerto_ano.csv')}
erro = {(r['area'], r['acertos'], r['ano']): r for r in ler_csv(DADOS / 'erro_p8_dentro_amostra.csv')}
efeito = {(r['area'], r['ano']): r for r in ler_csv(DADOS / 'efeito_do_ano.csv')}
loyo = {(r['area'], r['ano_fora']): r for r in ler_csv(DADOS / 'loyo_e_cobertura.csv')}
p8 = {a: [float(faixa[(a, k)]['nota_p8']) for k in range(46)] for a in AREAS}


def quatro(titulo, xr, yr, xl, yl, desenhar, nome):
    cv = pp.Canvas(1400, 1000)
    for i, a in enumerate(AREAS):
        p = pp.Panel(cv, (i % 2) * 700, (i // 2) * 500, 700, 500, xr, yr, f'{NOME[a]}: {titulo}', xl, yl)
        desenhar(p, a, i)
    cv.save(GRAFICOS / nome)


# 01. nota por número de acertos, com as faixas
def g01(p, a, i):
    for k in range(46):
        r = faixa[(a, k)]
        if r.get('faixa80_min'):
            p.bar(k, fl(r['faixa80_min']), fl(r['faixa80_max']), claro(COR[a], .3))
            p.bar(k, fl(r['faixa50_min']), fl(r['faixa50_max']), claro(COR[a], .65))
    p.series(range(46), p8[a], (0, 0, 0), 2, label='TABELA (MEDIANA)')
    p.legend('METADE DOS ALUNOS (Q1-Q3)', claro(COR[a], .65)); p.legend('8 EM 10 (P10-P90)', claro(COR[a], .3))
    for k in range(46):
        if faixa[(a, k)]['tipo'] != 'mediana_direta':
            p.point(k, p8[a][k], (230, 0, 0), 4)
    p.legend('CASA DE BORDA (T1 OU REPETE)', (230, 0, 0))
quatro('NOTA POR ACERTOS', (0, 45), (200, 1000), 'ACERTOS', 'NOTA', g01, '01_nota_por_acerto_com_faixas.png')

# 02. quanto vale cada acerto a mais
cv = pp.Canvas(1100, 650)
p = pp.Panel(cv, 0, 0, 1100, 650, (1, 45), (-5, 35), 'QUANTO VALE O PROXIMO ACERTO (TABELA)', 'ACERTOS', 'PONTOS A MAIS')
p.series((1, 45), (0, 0), (0, 0, 0), 1)
for a in AREAS:
    p.series(range(1, 46), [p8[a][k] - p8[a][k - 1] for k in range(1, 46)], COR[a], 2, label=NOME[a])
cv.save(GRAFICOS / '02_quanto_vale_cada_acerto.png')


# 03. mediana de cada ano contra a tabela
def g03(p, a, i):
    for j, y in enumerate(ANOS):
        p.series(range(46), [fl(notas[(a, k, str(y))].get('mediana')) for k in range(46)], CANO[j], 1,
                 label=str(y) if i == 0 else None)
    p.series(range(46), p8[a], (0, 0, 0), 3, label='TABELA' if i == 0 else None)
quatro('MEDIANA POR ANO', (0, 45), (200, 1000), 'ACERTOS', 'NOTA', g03, '03_mediana_por_ano.png')

# 04. efeito do ano: nota oficial - tabela, por área e ano
cv = pp.Canvas(1100, 650)
p = pp.Panel(cv, 0, 0, 1100, 650, (2017.5, 2025.5), (-70, 70), 'EFEITO DO ANO: NOTA OFICIAL MENOS TABELA (MEDIA)', 'ANO DA PROVA', 'PONTOS')
p.series((2017.5, 2025.5), (0, 0), (0, 0, 0), 1)
for a in AREAS:
    p.series(ANOS, [fl(efeito[(a, str(y))]['vies_oficial_menos_p8']) for y in ANOS], COR[a], 2, dots=True, label=NOME[a])
p.series(ANOS, [fl(efeito[('todas', str(y))]['vies_oficial_menos_p8']) for y in ANOS], (0, 0, 0), 3, dots=True, label='TODAS')
cv.save(GRAFICOS / '04_efeito_do_ano_por_area.png')


# 05. erro por casa (dentro da amostra)
def g05(p, a, i):
    ks = [k for k in range(46) if fl(erro.get((a, str(k), 'total'), {}).get('mae'))]
    p.series(ks, [fl(erro[(a, str(k), 'total')]['mae']) for k in ks], COR[a], 2, label='ERRO MEDIO')
    p.series(ks, [fl(erro[(a, str(k), 'total')]['p90_abs']) for k in ks], claro(COR[a], .5), 2, label='9 EM 10 ERRAM MENOS QUE')
quatro('ERRO POR CASA', (0, 45), (0, 110), 'ACERTOS', 'PONTOS', g05, '05_erro_por_casa.png')


# 06. viés de cada ano em cada casa
def g06(p, a, i):
    p.series((0, 45), (0, 0), (0, 0, 0), 1)
    for j, y in enumerate(ANOS):
        ks = [k for k in range(46) if fl(erro.get((a, str(k), str(y)), {}).get('vies')) is not None]
        p.series(ks, [fl(erro[(a, str(k), str(y))]['vies']) for k in ks], CANO[j], 2, label=str(y) if i == 0 else None)
quatro('OFICIAL MENOS TABELA POR ANO', (-0.5, 45.5), (-120, 120), 'ACERTOS', 'PONTOS', g06, '06_vies_por_ano_e_casa.png')

# 07. cobertura das faixas fora da amostra
cv = pp.Canvas(1400, 500)
for i, (col, nm, meta) in enumerate((('cobertura_q1q3', 'Q1-Q3', .5), ('cobertura_p10p90', 'P10-P90', .8))):
    p = pp.Panel(cv, i * 700, 0, 700, 500, (2017.5, 2025.5), (0, 1), f'FAIXA {nm}: QUANTOS FICARAM DENTRO', 'ANO DEIXADO DE FORA', 'FRACAO')
    p.series((2017.5, 2025.5), (meta, meta), (0, 0, 0), 1, dash=4)
    for a in AREAS:
        p.series(ANOS, [fl(loyo[(a, str(y))][col]) for y in ANOS], COR[a], 2, dots=True, label=a)
cv.save(GRAFICOS / '07_cobertura_faixas_fora_da_amostra.png')

# 08. distribuição de acertos em 2025
cv = pp.Canvas(1100, 650)
p = pp.Panel(cv, 0, 0, 1100, 650, (0, 45), (0, 10), 'ENEM 2025: QUANTOS ALUNOS EM CADA NUMERO DE ACERTOS', 'ACERTOS', '% DOS ALUNOS')
for a in AREAS:
    ns = [fl(notas[(a, k, '2025')]['n']) for k in range(46)]
    tot = sum(n for n in ns if n)
    p.series(range(46), [100 * n / tot if n is not None else None for n in ns], COR[a], 2, label=NOME[a])
cv.save(GRAFICOS / '08_distribuicao_acertos_2025.png')
print('graficos:', sorted(x.name for x in GRAFICOS.glob('*.png')))
