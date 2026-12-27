"""Passo 5: versão publicável dos histogramas, em faixas de 10 pontos, com supressão.

Os histogramas de trabalho (nota com 0,1 ponto de precisão) NÃO são publicados: neles,
metade das células tem de 1 a 29 participantes. Aqui a nota é agrupada em faixas de
10 pontos ([0,10), [10,20), ...) por ano x área x acertos, e:
  * supressão primária: faixa com 1 a 29 participantes fica vazia (suprimida = 1);
  * supressão complementar: se numa linha (ano x área x acertos) só uma faixa foi
    suprimida, a menor faixa restante também fica vazia (suprimida = 2), para dificultar
    achar a faixa suprimida subtraindo do total da linha. Não impede todos os casos:
    ver METODOLOGIA.md, seção 9.
Saída: dados/histogramas_10pts_2018_2025.csv
Uso: python3 -I 05_histogramas_publicos.py
"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import AREAS, ANOS, MIN_N, DADOS, carregar_histogramas, gravar_csv  # noqa: E402

LARGURA = 10  # pontos
hist = carregar_histogramas()
rows, total, suprimidos = [], 0, 0
for y in ANOS:
    for a in AREAS:
        for k in range(46):
            agg = defaultdict(int)
            for b, n in hist[(a, k, y)].items():
                agg[b // (LARGURA * 10)] += n
            if not agg:
                continue
            marca = {f: (1 if n < MIN_N else 0) for f, n in agg.items()}
            if sum(marca.values()) == 1 and len(agg) > 1:
                resto = min((n, f) for f, n in agg.items() if not marca[f])
                marca[resto[1]] = 2
            for f in sorted(agg):
                n = agg[f]; total += n
                if marca[f]:
                    suprimidos += n
                rows.append({'ano': y, 'area': a, 'acertos': k, 'nota_de': f * LARGURA, 'nota_ate': f * LARGURA + LARGURA,
                             'suprimida': marca[f], 'n': '' if marca[f] else n})
gravar_csv(DADOS / 'histogramas_10pts_2018_2025.csv', rows, ['ano', 'area', 'acertos', 'nota_de', 'nota_ate', 'suprimida', 'n'])
print(f'{len(rows)} linhas; {sum(1 for r in rows if r["suprimida"])} faixas suprimidas; '
      f'{100 * suprimidos / total:.3f}% das notas-área ficam em faixas suprimidas')
