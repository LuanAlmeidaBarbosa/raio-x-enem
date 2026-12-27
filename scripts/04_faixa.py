"""Passo 4: faixa honesta por casa (área x acertos), para mostrar junto com a nota.

Para cada uma das 184 casas da tabela:
  * faixa provável = Q1 a Q3 das notas oficiais de quem teve aquele número de acertos;
  * faixa ampla    = P10 a P90.
Base de anos: nas casas de mediana direta, os mesmos anos usados na tabela (assim a
mediana da faixa é igual ao valor da tabela); nas casas de borda (T1 ou repete a
vizinha), todos os anos, porque não há anos elegíveis.
O teste fora da amostra destas faixas (cobertura) está em dados/loyo_e_cobertura.csv.
Casas com 1 a 29 participantes ficam sem faixa.
Uso: python3 -I 04_faixa.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import AREAS, ANOS, MIN_N, DADOS, Q10, Q25, Q50, Q75, Q90, carregar_histogramas, somar, quantis, gravar_csv, tabela_p8  # noqa: E402

hist = carregar_histogramas(); p8 = tabela_p8()
rows = []
for a in AREAS:
    for k in range(46):
        c = p8[(a, k)]
        if c['tipo'] == 'mediana_direta':
            ys, base = c['anos_elegiveis'], 'anos_da_tabela'
        else:
            ys, base = list(ANOS), 'todos_os_anos'
        h = somar(hist[(a, k, y)] for y in ys); n = sum(h.values())
        r = {'area': a, 'acertos': k, 'nota_p8': c['nota_p8'], 'tipo': c['tipo'], 'base_anos': base,
             'anos': '|'.join(map(str, ys)), 'suprimida': int(0 < n < MIN_N), 'n': n if n >= MIN_N or n == 0 else ''}
        if n >= MIN_N:
            p10, q1, md, q3, p90 = (x / 10 for x in quantis(h, (Q10, Q25, Q50, Q75, Q90)))
            meds = [quantis(hist[(a, k, y)], (Q50,))[0] / 10 for y in ys if sum(hist[(a, k, y)].values()) >= MIN_N]
            nota = c['nota_p8']
            r.update(mediana_microdados=md, faixa50_min=q1, faixa50_max=q3, faixa80_min=p10, faixa80_max=p90,
                     abaixo50=round(nota - q1, 1), acima50=round(q3 - nota, 1),
                     abaixo80=round(nota - p10, 1), acima80=round(p90 - nota, 1),
                     mediana_anual_min=min(meds) if meds else '', mediana_anual_max=max(meds) if meds else '')
        rows.append(r)
gravar_csv(DADOS / 'faixa_por_casa.csv', rows,
           ['area', 'acertos', 'nota_p8', 'tipo', 'base_anos', 'anos', 'suprimida', 'n', 'mediana_microdados',
            'faixa50_min', 'faixa50_max', 'faixa80_min', 'faixa80_max', 'abaixo50', 'acima50', 'abaixo80', 'acima80',
            'mediana_anual_min', 'mediana_anual_max'])
print('faixa_por_casa.csv:', len(rows), 'casas,', sum(1 for r in rows if 'faixa50_min' in r), 'com faixa')
