# Raio-X do ENEM: quanto vale cada acerto, e com que margem de erro

**Raio-X do ENEM — Passando a Guarda do ENEM (PGEeX)** · <https://www.passandoaguardadoenem.com.br/raio-x>

> **Estudo independente.** Este projeto não tem vínculo, parceria, autorização nem chancela do INEP ou do MEC. "INEP" e "ENEM" aparecem só para identificar a fonte dos dados e o assunto do estudo. As notas daqui são estimativas; a nota oficial é só a do INEP.

## O que é o Raio-X

O Raio-X do ENEM é uma calculadora gratuita. O estudante informa quantas questões acertou em cada área (Linguagens, Humanas, Natureza e Matemática, de 0 a 45) e a nota da redação, e recebe uma **estimativa** da nota.

A estimativa vem de uma tabela de 184 notas (4 áreas × 46 possibilidades de acerto). Em 178 delas, a nota é a **mediana das notas oficiais** de quem teve aquele número de acertos no ENEM regular, nos anos de 2018 a 2025 com gente suficiente naquela casa. As outras 6, nas pontas, são preenchidas por regra (ver `METODOLOGIA.md`, seção 5). Os dados são os microdados públicos do INEP.

Este repositório mostra como a tabela foi feita, quanto ela erra e onde ela erra mais. Qualquer pessoa pode refazer as contas a partir dos arquivos do INEP e de duas listas que já estão aqui: a classificação dos cadernos e os anos usados em cada casa da tabela.

## A pergunta

**Quanto vale cada acerto no ENEM, e com que margem de erro?**

O ENEM usa a TRI (Teoria de Resposta ao Item). Na TRI, a nota depende de **quais** questões a pessoa acertou, e não só de **quantas**. Por isso, duas pessoas com o mesmo número de acertos podem tirar notas diferentes. A tabela dá a nota mais típica, e a margem de erro mostra o tamanho dessa diferença.

## Resultados principais

Os números abaixo vêm de 96,3 milhões de notas por área (cerca de 24 milhões de provas por área em 8 anos).

**1. Um acerto não vale sempre o mesmo.**
- Com os mesmos 20 acertos, Matemática dá **671,7** e Linguagens dá **536,6**: 135 pontos de diferença.
- Em Matemática, o acerto que mais vale é o **13º** (+25,9 pontos). Entre 9 e 16 acertos, cada acerto vale mais de 17 pontos. É exatamente onde está o estudante típico: em 2025, metade dos participantes fez 12 acertos ou menos em Matemática.
- No meio da prova (cerca de 28 acertos), um acerto vale de 6 a 10 pontos, conforme a área.
- Gráficos: `graficos/01_nota_por_acerto_com_faixas.png` e `graficos/02_quanto_vale_cada_acerto.png`.

**2. O erro médio é de 22 a 37 pontos, conforme a área.**

Teste justo: para cada ano, a tabela foi refeita **sem** aquele ano e comparada com as notas reais daquele ano (é parecido com a situação de quem faz uma prova nova).

| Área | Erro médio | Metade erra menos que | 1 em cada 10 erra mais que |
|---|---|---|---|
| Linguagens (LC) | 21,5 | 17,8 | 44,5 |
| Humanas (CH) | 32,2 | 24,5 | 72,8 |
| Natureza (CN) | 27,6 | 22,8 | 58,0 |
| Matemática (MT) | 36,8 | 29,8 | 78,6 |

Valores em pontos da escala do ENEM. O pior trecho é **Matemática com 8 a 15 acertos**: lá, mesmo comparando a tabela com os anos que a formaram, o erro médio é de 37 a 45 pontos, e 1 em cada 10 estudantes fica mais de 76 a 93 pontos longe da tabela (`graficos/05_erro_por_casa.png`).

**3. Um número só passa uma precisão que a tabela não tem.** Exemplo: com 12 acertos em Matemática, a tabela dá **522**. Mas metade dos estudantes com 12 acertos tirou entre **480 e 559**, e 8 em cada 10 tiraram entre **441 e 589**. Quando as faixas das quatro áreas foram testadas num ano que ficou de fora, a faixa ampla acertou **de 71% a 78%** dos estudantes, conforme a área, e não 80%. Em ano fora do padrão, acertou muito menos: em Humanas, só 8% em 2018 e 24% em 2023. Por isso, a forma honesta de mostrar a faixa é "na maioria dos anos, a maior parte dos estudantes ficou aqui".

**4. O ano da prova pesa.** Com os mesmos acertos, a nota oficial de 2018 ficou, em média, **33 pontos acima** da tabela. Já em 2023, 2024 e 2025 ela ficou **de 12 a 17 pontos abaixo**. A explicação mais provável é a dificuldade: na TRI, o mesmo número de acertos numa prova mais difícil tende a virar nota maior, e a dificuldade muda de ano para ano e de área para área. Este estudo não mediu a dificuldade das provas. Em 2022, por exemplo, Natureza ficou 24 pontos acima da tabela, e Linguagens, 12 abaixo. Não dá para saber de antemão como será a próxima prova (ver `METODOLOGIA.md`, seção 7).

**5. As pontas da tabela são as partes mais frágeis.** Poucas pessoas gabaritam. Para quem acerta as 45 questões de Linguagens ou de Humanas, a nota real ficou **acima** da tabela (LC: 794,5 contra 774,0; CH: 823,0 contra 809,2).

## O que este estudo não é

- Não é a nota oficial. Só o INEP calcula a nota oficial.
- Não usa o padrão de respostas (quais questões a pessoa acertou), só o total de acertos.
- Só conta questão válida: a anulada fica de fora. Em vários anos, ninguém aparece com 45 acertos. Em Matemática, só 2024 tem notas com 45.
- Não vale para a reaplicação, a prova digital, as provas adaptadas nem o ENEM PPL.
- Não diz nada sobre aprovação no SISU, no ProUni ou no FIES.
- **Não contém linha, código nem característica pessoal de participante.** Só há contagens e estatísticas agregadas por área, número de acertos, ano e faixa de nota. Contagens de 1 a 29 ficam vazias por cuidado, mas algumas podem ser deduzidas por subtração (ver `METODOLOGIA.md`, seção 9). Nenhum dado de quem usa o site do Raio-X entra aqui.

## Como reproduzir

Precisa de Linux com `bash` 4.4 ou mais novo, Python 3.10 ou mais novo (sem nenhum pacote extra), `curl`, `sha256sum`, cerca de 8 GB de disco e algumas horas.

```bash
bash scripts/rodar_tudo.sh            # baixa 2018–2025 do INEP, confere os hashes e refaz as contas
```

Com os mesmos arquivos do INEP (mesmos hashes), as tabelas calculadas e os gráficos devem sair iguais aos deste repositório. Para refazer só os gráficos a partir dos CSVs (sem baixar nada): `python3 -I scripts/06_graficos.py`. O passo a passo está em `scripts/README.md`, e o método, em `METODOLOGIA.md`.

## O que tem aqui

| Pasta ou arquivo | Conteúdo |
|---|---|
| `METODOLOGIA.md` | fonte, filtros, método, erro, faixas, efeito do ano e limites |
| `dados/` | tabelas agregadas (CSV) e o dicionário de colunas em `dados/LEIAME.md` |
| `graficos/` | os 8 gráficos do estudo |
| `scripts/` | o código que refaz as contas a partir dos microdados do INEP |
| `LICENSE`, `LICENSE-DADOS.md` | licenças: código MIT; dados, gráficos e textos CC BY 4.0 |
| `CITATION.cff` | como citar |

## Como citar

> BARBOSA, Luan Almeida (PGEeX — Passando a Guarda do ENEM). *Raio-X do ENEM: quanto vale cada acerto, e com que margem de erro. Metodologia e dados agregados, ENEM 2018–2025*. Versão 1.0.0, 2026. Dados originais: INEP, Microdados do Enem 2018 a 2025.

O arquivo `CITATION.cff` tem os mesmos dados em formato que o GitHub entende. Quem usar os dados deve citar também o **INEP** como fonte original (ver `LICENSE-DADOS.md`).

## Licença

Código sob a licença **MIT** (`LICENSE`). Dados agregados, gráficos e textos sob **CC BY 4.0** (`LICENSE-DADOS.md`), com crédito também ao INEP como fonte original. As licenças cobrem só o que é deste estudo: não alcançam os arquivos originais do INEP nem os nomes e marcas.

---

## English summary

**Raio-X do ENEM** is a free calculator from *Passando a Guarda do ENEM (PGEeX)* that estimates a score in the ENEM (Brazil's national upper-secondary exam, used for university admission) from the number of correct answers in each of the four subject areas. Of its 184 values, 178 are the median official score of test-takers with that number of correct answers in the regular ENEM, using the 2018–2025 exams with enough test-takers at that number of correct answers (INEP public microdata, 96.3 million subject scores). The other 6, at the ends of the scale, are filled in by a rule.

This repository documents the method and asks: **how much is each correct answer worth, and how large is the error?** Main findings:
- the value of one more correct answer depends on the area and on the position on the curve (up to +25.9 points in Mathematics);
- in a leave-one-year-out test, the mean absolute error is 21.5 to 36.8 points per area, and 1 in 10 test-takers is off by more than 44 to 79 points;
- the 10th to 90th percentile band covers 71% to 78% of test-takers in a held-out year, depending on the area, not 80%, and far fewer in atypical years (8% in Humanities in 2018);
- the exam year matters: on average, official scores were 33 points above the table in 2018 and 12 to 17 points below it in 2023–2025.

The calculations can be rebuilt with `scripts/rodar_tudo.sh` (Linux, Python standard library, `bash`, `curl` and `sha256sum`) from INEP's public files plus two input lists included here: the booklet classification and the years used for each value. The repository holds only aggregate counts and statistics, with no participant rows, codes or personal characteristics. Counts of 1 to 29 are left blank as a precaution, although some can be derived by subtraction. Licences: MIT for code; CC BY 4.0 for aggregated data, charts and text, crediting INEP as the original source. This is an independent study, not affiliated with, authorised or endorsed by INEP or Brazil's Ministry of Education.
