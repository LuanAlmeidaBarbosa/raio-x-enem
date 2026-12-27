# Metodologia

Raio-X do ENEM — Passando a Guarda do ENEM (PGEeX). Versão 1.0.0, com contas de 19/11/2026. Estudo independente, sem vínculo com o INEP ou o MEC.

Marcação usada neste texto: **[M]** medido neste estudo (as comparações com o coletor original não podem ser refeitas só com este repositório, porque ele não é público) · **[E]** estimativa ou escolha de método · **[H]** hipótese ainda não testada aqui.

Sumário: 1. Fonte · 2. Quem entra na conta · 3. Contagem de acertos · 4. A tabela (método B) · 5. As pontas da tabela · 6. O erro · 7. O efeito do ano · 8. A faixa honesta · 9. Privacidade e supressão · 10. Limites

---

## 1. Fonte

Microdados do ENEM de 2018 a 2025, publicados pelo **INEP** (Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira), na página de dados abertos <https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem>.

- **Endereço de cada ano:** `https://download.inep.gov.br/microdados/microdados_enem_<ANO>.zip`.
- **Data de acesso:** 19/11/2026, para todos os anos.
- **Arquivos usados de cada zip:**
  - o de resultados (`MICRODADOS_ENEM_<ANO>.csv` até 2023; `RESULTADOS_<ANO>.csv` em 2024 e 2025);
  - o de itens (`ITENS_PROVA_<ANO>.csv`).
  - A partir de 2024, o INEP separou os dados dos participantes num outro arquivo (`PARTICIPANTES_<ANO>.csv`). Ele **não é usado** aqui.

Hashes SHA-256 de cada zip e de cada arquivo usado [M] (lista completa, com tamanhos e datas gravadas no zip, em `dados/fontes_inep.csv`):

| Ano | SHA-256 do zip | SHA-256 do arquivo de resultados | Linhas |
|---|---|---|---|
| 2018 | `2d582201…b15d114b` | `f42e947a…cea1614a` | 5.513.733 |
| 2019 | `88e66015…92e1b801` | `035490d4…f0bc2184` | 5.095.171 |
| 2020 | `3d462ff8…521af608` | `beaae015…75c5ad76` | 5.783.109 |
| 2021 | `0f571849…bee751ce` | `84c11062…c5ac95d4` | 3.389.832 |
| 2022 | `3cb321eb…dc2d8faf` | `37df472a…257c5d28` | 3.476.105 |
| 2023 | `19512b7e…c5d13a0a` | `c8b1fae0…2315b666` | 3.933.955 |
| 2024 | `69ee52db…64c76fb1` | `6fc3469b…cb97b49d` | 4.332.944 |
| 2025 | `b8d3e72c…3a116071` | `5df5ebed…4796803d` | 4.810.772 |

**Atenção:** o INEP às vezes republica um ano. A página registra, por exemplo, a atualização de 2022 em 08/08/2024 (base de itens) e a de 2025 em 01/09/2026 (arquivo Leia-me). Se o hash do seu download for diferente, os números podem mudar. O script de download avisa e para quando isso acontece; para seguir mesmo assim, use `ACEITAR_OUTRO_HASH=1`.

**Detalhe técnico de 2025:** o arquivo de resultados de 2025 vem comprimido em **Deflate64**, um formato que o Python não abre. Por isso, o repositório inclui um descompactador em Python puro (`scripts/inflate64.py`). O arquivo extraído deu exatamente o SHA-256 esperado [M].

## 2. Quem entra na conta (elegibilidade)

As regras são as mesmas do coletor original do Raio-X. Elas foram reescritas de forma independente em `scripts/02_coletar.py`, e a reescrita dá **exatamente** a mesma população em todos os anos e áreas [M].

Uma nota de área (por exemplo, a Matemática de uma pessoa em 2023) entra na conta quando passa por todos os filtros abaixo, nesta ordem:

1. **Presente e com nota:** `TP_PRESENCA_<área> = 1` e nota entre 0 e 1000.
2. **Caderno reconhecido:** o código do caderno (`CO_PROVA_<área>`) existe no arquivo de itens do ano, com 45 posições seguidas e pelo menos 40 itens válidos. Item válido é o que não foi abandonado e tem parâmetros da TRI a, b e c finitos, com a > 0 e 0 ≤ c < 1. Em Linguagens, o caderno é separado por língua (inglês ou espanhol).
3. **Resposta legível:** 45 caracteres, só com A, B, C, D, E ou marcas de branco e dupla marcação (`*`, `.`, `_`, `-`). Em Linguagens, a resposta de 50 caracteres é cortada para as 5 questões da língua escolhida mais as 40 comuns.
4. **Gabarito confere:** o gabarito na linha da pessoa é igual ao gabarito oficial do caderno, nos itens válidos.
5. **Não está toda em branco.**
6. **Aplicação regular e modalidade padrão:** o caderno está marcado como `application = regular` e `modality = standard` em `dados/entrada/cadernos_2018_2025.json`.
   - Esse arquivo classifica cada caderno a partir dos **dicionários oficiais** do INEP.
   - Os hashes dos dicionários usados estão em `dados/entrada/cadernos_proveniencia.json`, e conferem com os dicionários de dentro dos zips [M].
   - Ficam fora a reaplicação, a segunda oportunidade de 2021, as provas adaptadas (ledor, Libras, ampliada, braile etc.), a prova digital, os cadernos de 2025 com o rótulo "BAM2" no dicionário do INEP e o ENEM PPL.

Quantos ficaram de fora em cada passo, por ano e área: `dados/populacao_por_ano.csv` [M]. Em todos os anos e áreas, pelo menos 94,9% das notas presentes entram na conta. O menor valor é o de CH em 2021. Em 2025, 66.577 notas em LC e em CH e 62.206 em CN e em MT ficaram fora porque o caderno não pôde ser mapeado no arquivo de itens (cerca de 1,9% de cada área). Em 2020, 28.805 notas em LC (1,0%) saíram no mesmo passo, por caderno não mapeado ou língua inválida.

| Ano | LC | CH | CN | MT |
|---|---|---|---|---|
| 2018 | 4.140.365 | 4.136.331 | 3.901.755 | 3.901.600 |
| 2019 | 3.917.198 | 3.914.395 | 3.707.118 | 3.706.977 |
| 2020 | 2.659.760 | 2.657.220 | 2.506.494 | 2.506.292 |
| 2021 | 2.260.632 | 2.258.416 | 2.143.392 | 2.143.340 |
| 2022 | 2.457.198 | 2.454.595 | 2.321.870 | 2.321.852 |
| 2023 | 2.809.114 | 2.805.688 | 2.664.777 | 2.664.688 |
| 2024 | 3.159.036 | 3.154.690 | 2.997.540 | 2.997.400 |
| 2025 | 3.366.675 | 3.360.255 | 3.176.155 | 3.176.077 |
| **Total** | **24.769.978** | **24.741.590** | **23.419.101** | **23.418.226** |

Uma mesma pessoa pode aparecer em mais de um ano. Por isso, as contagens são de **notas por área**, não de pessoas. Os microdados já chegam sem os registros de alguns cadernos feitos por muito poucas pessoas, que o INEP retira para evitar a identificação (ver o Leia-Me de cada ano). Eles não estão em nenhuma contagem daqui.

## 3. Contagem de acertos

- Para cada nota que entrou, o número de acertos é a quantidade de itens **válidos** em que a resposta é igual ao gabarito do caderno. Item anulado não conta.
- A nota é guardada com 0,1 ponto de precisão.
- O resultado de cada ano é um histograma: área × acertos (0 a 45) × nota. Nenhuma linha de participante é guardada.

## 4. A tabela: método B (mediana somada dos participantes)

Cada uma das 184 casas da tabela (4 áreas × 0 a 45 acertos) é calculada assim:

1. Juntam-se os participantes de **todos os anos elegíveis** daquela casa, num único conjunto. Cada pessoa pesa igual, e um ano com mais participantes pesa mais.
2. A nota da casa é a **mediana** desse conjunto. A mediana é a nota do meio: metade tirou essa nota ou menos.
   - Regra exata: o menor valor *v* tal que pelo menos ⌈n/2⌉ participantes têm nota ≤ *v*.

**Anos elegíveis:**
- Um ano só entra numa casa quando tem participantes suficientes naquela casa.
- No coletor original, o critério era ter pelo menos 200 participantes no conjunto de treino e 30 na reserva, numa divisão fixa de 80% e 20% feita por um hash do padrão de respostas.
- Este repositório **não refaz essa divisão**. Ele usa a lista de anos de cada casa como dado de entrada (`dados/tabela_p8.csv`, coluna `anos_elegiveis`). Nas 178 casas de mediana direta, todo ano que entrou tem pelo menos 242 participantes na casa [M]. Dois anos com mais que isso ficaram de fora na lista original: MT/43 em 2025 (601) e CN/2 em 2023 (1.008) [M]. O motivo não pode ser conferido aqui.

**Conferência [M]:** com os histogramas refeitos daqui e essa lista de anos, as **178 casas de mediana direta saem idênticas** à tabela em uso no Raio-X (versão `adjudicated-B-T1-2018-2025-p8-v1.0`), e as 184 casas no total também batem (ver a seção 5). Resultado em `dados/conferencia.json`.

**Valores da tabela [M]:**

| Área | 0 acertos | 10 | 20 | 30 | 40 | 45 | Valor médio de 1 acerto |
|---|---|---|---|---|---|---|---|
| LC | 287,2 | 430,7 | 536,6 | 603,5 | 684,9 | 774,0 (T1) | 10,8 |
| CH | 325,6 | 434,8 | 561,6 | 637,1 | 728,2 | 809,2 (repete) | 10,7 |
| CN | 362,7 (repete) | 449,4 | 593,3 | 682,9 | 783,6 | 847,1 (T1) | 10,8 |
| MT | 359,0 | 473,5 | 671,7 | 771,0 | 894,3 | 961,9 | 13,4 |

## 5. As pontas da tabela

Seis casas não têm nenhum ano elegível, porque quase ninguém tira 0 ou gabarita. Elas são preenchidas por regra [M]:

**Repete a vizinha** (*boundary hold*): a casa recebe a nota da casa mais próxima com dado.
- CH/45 recebe o valor de CH/44 (809,2).
- CN/0 recebe o valor de CN/1 (362,7).

**Extrapolação T1:** usada em LC/45, CN/43, CN/44 e CN/45.
1. Pega-se a última casa com dado (a "borda").
2. Calculam-se os aumentos entre casas vizinhas com dado e ficam só os positivos.
3. O "passo" é a **mediana dos 3 últimos aumentos** (ou dos 3 primeiros, na ponta de baixo), com 2 casas decimais.
4. Nota = borda + distância × passo, limitada entre 0 e 1000 e arredondada a 0,1.

| Casa | Borda | Passo | T1 |
|---|---|---|---|
| LC/45 | LC/44 = 757,2 | 16,8 | 774,0 |
| CN/43 | CN/42 = 806,6 | 13,5 | 820,1 |
| CN/44 | CN/42 | 13,5 | 833,6 |
| CN/45 | CN/42 | 13,5 | 847,1 |

O script `03_analisar.py` refaz as 6 casas e confere com a tabela: **6 de 6 iguais** [M]. Se a regra T1 fosse usada também nas duas casas que repetem a vizinha, daria CH/45 = 830,7 e CN/0 = 357,2 [M].

**O que os dados reais dizem dessas casas** (todos os anos juntos; `dados/faixa_por_casa.csv`) [M]:

| Casa | Tabela | Participantes | Mediana real | Diferença |
|---|---|---|---|---|
| LC/45 | 774,0 (T1) | 108 | 794,5 | real 20,5 acima |
| CH/45 | 809,2 (repete) | 295 | 823,0 | real 13,8 acima (Q1–Q3: 819,7 a 846,9) |
| CN/43 | 820,1 (T1) | 385 | 832,3 | real 12,2 acima |
| CN/44 | 833,6 (T1) | 122 | 853,8 | real 20,2 acima |
| CN/45 | 847,1 (T1) | menos de 30 | não publicada | — |
| CN/0 | 362,7 (repete) | 659 | 339,7 | real 23,0 abaixo |

Ou seja: nas pontas, a regra tende a dar **menos** do que o real para quem gabarita e **mais** do que o real para quem zera Natureza [M]. Ressalva: essas medianas juntam anos diferentes, e o efeito do ano (seção 7) também mexe nelas [E].

## 6. O erro: quanto a nota real se afasta da tabela

**Erro** = nota oficial − nota da tabela, para cada participante. É positivo quando a pessoa tirou mais do que a tabela dizia. Medimos de dois jeitos.

### 6a. Fora da amostra: um ano de fora (LOYO, *leave-one-year-out*)

Para cada um dos 8 anos:
1. Monta-se a tabela **sem** aquele ano: mediana somada dos outros 7 anos, só nas casas em que esses 7 anos somam pelo menos 200 participantes.
2. Compara-se com as notas reais do ano que ficou de fora.

É o teste que mais se parece com o uso real: o estudante de uma prova nova, que não está na tabela.

Simplificação [E]: aqui, um ano entra sempre que a casa tem dado. As travas anuais do coletor original não são aplicadas. Mesmo assim, o erro médio por área bate com o do coletor original até a 2ª casa decimal [M].

| Área | Notas avaliadas | Viés | Erro médio (MAE) | Mediana do erro | P90 do erro | P95 do erro |
|---|---|---|---|---|---|---|
| LC | 24,8 mi | +0,3 | 21,5 | 17,8 | 44,5 | 53,1 |
| CH | 24,7 mi | +2,6 | 32,2 | 24,5 | 72,8 | 90,1 |
| CN | 23,4 mi | −1,0 | 27,6 | 22,8 | 58,0 | 69,4 |
| MT | 23,4 mi | −0,15 | 36,8 | 29,8 | 78,6 | 95,2 |

Fonte: `dados/loyo_e_cobertura.csv`, linhas `total` [M]. Como ler:
- **MAE** é a distância média até a tabela;
- **P90** quer dizer que 9 em cada 10 ficam mais perto que isso;
- **viés** é a média do erro com sinal.

### 6b. Dentro da amostra: a tabela atual contra os anos que a formaram

Compara-se a tabela em uso, montada com os 8 anos, com as notas reais desses mesmos 8 anos. É o cenário **mais otimista**.

| Área | Viés | MAE | Mediana do erro | P90 | P95 | Q1 / Q3 do erro |
|---|---|---|---|---|---|---|
| LC | −0,2 | 19,6 | 15,7 | 41,1 | 49,7 | −15,3 / +16,3 |
| CH | +2,2 | 29,6 | 22,2 | 67,5 | 83,4 | −23,7 / +20,4 |
| CN | −1,0 | 26,6 | 21,8 | 56,1 | 67,4 | −21,9 / +21,7 |
| MT | −0,5 | 35,7 | 28,7 | 76,5 | 93,0 | −27,7 / +29,6 |
| **Todas** | +0,2 | **27,8** | 21,3 | 61,1 | 76,8 | −21,2 / +21,3 |

Fonte: `dados/erro_p8_dentro_amostra.csv`, linhas `acertos = todas` [M].

**O que a comparação mostra [M]:** fora da amostra, o erro é só de 1 a 3 pontos maior. Então o erro **não vem de a tabela ter "decorado" os dados**. Ele vem de duas coisas:
- **pessoas diferentes com o mesmo total.** A TRI pontua quais questões a pessoa acertou: acertar as fáceis vale mais do que acertar as difíceis "no chute". Isso pesa mais em Matemática e Natureza;
- **o ano da prova** (seção 7). Isso pesa mais em Humanas e Linguagens.

**Onde o erro é maior [M]:**
- Matemática com 8 a 15 acertos: MAE de 37 a 45 e P90 de 76 a 93, dentro da amostra. É onde a curva é mais íngreme e onde está a maioria dos participantes.
- O mapa completo está em `graficos/05_erro_por_casa.png`.

## 7. O efeito do ano

Com o mesmo número de acertos, a nota oficial muda de um ano para outro. A tabela única, que junta 2018 a 2025, fica no meio. A tabela abaixo mostra a **média de (nota oficial − tabela)** em cada área e ano, dentro da amostra [M] (`dados/efeito_do_ano.csv`, `graficos/04_efeito_do_ano_por_area.png`):

| Área | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|
| LC | +26,6 | +6,5 | +3,2 | +4,5 | **−12,4** | −19,7 | −19,0 | −3,8 |
| CH | **+64,3** | +1,5 | +1,3 | +0,2 | **−3,1** | **−40,1** | −28,1 | −3,5 |
| CN | +17,0 | −15,1 | −16,7 | −8,7 | **+24,5** | +9,9 | −6,4 | −11,5 |
| MT | +23,1 | +16,8 | −13,9 | +2,6 | **+8,5** | −18,0 | −4,2 | −29,3 |
| **Todas** | **+33,1** | +2,5 | −6,3 | −0,3 | +4,0 | **−17,3** | **−14,6** | **−11,8** |

No teste fora da amostra (seção 6a), os desvios são parecidos e um pouco maiores. Por exemplo, CH 2018 fica em +71,9 e CH 2023 em −45,1 (`dados/loyo_e_cobertura.csv`) [M].

**O que isso significa, em linguagem simples:**
- Na TRI, cada questão tem uma dificuldade. Acertar numa prova **difícil** é sinal de mais conhecimento do que acertar o mesmo número numa prova **fácil**. Por isso, num ano de prova difícil, o mesmo número de acertos vira **nota maior**, e a tabela única **subestima** o estudante. Num ano de prova fácil, acontece o contrário: a tabela **superestima**.
- 2018 foi um ano em que os acertos "renderam" mais: +33 pontos em média e +64 em Humanas. De 2023 a 2025, renderam menos: de 12 a 17 pontos abaixo da tabela, na média das áreas.
- **A dificuldade é de cada área, não do ano inteiro.** Em 2022, Natureza ficou 24,5 pontos **acima** da tabela, Matemática 8,5 acima, Humanas 3,1 abaixo e Linguagens 12,4 abaixo. Um mesmo ENEM pode ter uma prova "difícil" numa área e "fácil" em outra.
- A explicação pela dificuldade é coerente com a TRI. Mas, neste repositório, ela é uma **interpretação** [H]: aqui não medimos a dificuldade de cada prova pelos parâmetros dos itens.

**O que isso NÃO permite dizer:**
- Não dá para saber, antes da nota oficial, se a prova de um ano novo foi "difícil" ou "fácil" em cada área. Os parâmetros dos itens só são publicados pelo INEP junto com os microdados, meses depois.
- Os três anos mais recentes ficaram abaixo da tabela. Isso **não garante** que o próximo também ficará. Com só 8 anos de dados, não há como prever a direção. O que se pode dizer é o **tamanho** típico do efeito: em anos passados, a média de uma área ficou até 64 pontos longe da tabela, e a média das quatro áreas, até 33.
- Por isso, a margem de erro honesta para uma prova nova é a do teste fora da amostra (seção 6a), que já inclui a incerteza do ano.

## 8. A faixa honesta

Mostrar só um número passa uma precisão que a tabela não tem. Por isso, este estudo calcula duas faixas por casa, para ler junto com a nota (`dados/faixa_por_casa.csv`, `graficos/01_nota_por_acerto_com_faixas.png`):

- **Faixa provável:** do 1º quartil (Q1) ao 3º quartil (Q3) das notas oficiais de quem teve aquele número de acertos. Em tese, metade dos participantes fica dentro.
- **Faixa ampla:** do percentil 10 (P10) ao percentil 90 (P90). Em tese, 8 em cada 10 ficam dentro.

Base de anos: nas 178 casas de mediana direta, os mesmos anos da tabela, de modo que a mediana da faixa é exatamente a nota da tabela. Nas 6 casas de ponta, todos os anos.

Exemplos [M]:

| Casa | Tabela | Participantes | Faixa provável (Q1–Q3) | Faixa ampla (P10–P90) |
|---|---|---|---|---|
| LC/20 | 536,6 | 1.141.217 | 522,5 a 550,3 | 510,6 a 565,4 |
| CH/11 | 450,1 | 1.394.075 | 422,7 a 478,0 | 396,6 a 524,1 |
| CN/30 | 682,9 | 62.145 | 672,6 a 693,0 | 663,2 a 702,3 |
| MT/12 | 522,3 | 1.838.280 | 480,2 a 559,3 | 440,9 a 588,8 |
| MT/20 | 671,7 | 418.487 | 655,3 a 691,0 | 639,4 a 712,6 |

A faixa não é simétrica. Em CH/25, por exemplo, ela vai 38 pontos abaixo e 48 acima da tabela [M].

**Teste fora da amostra das faixas [M].** Para cada ano deixado de fora, as faixas foram montadas com os outros 7 anos. Depois, contou-se quantos participantes do ano de fora caíram dentro delas (`dados/loyo_e_cobertura.csv`, `graficos/07_cobertura_faixas_fora_da_amostra.png`):

| Área | Faixa provável (meta 50%) | Faixa ampla (meta 80%) |
|---|---|---|
| LC | 46,1% | 73,6% |
| CH | 47,8% | 70,7% |
| CN | 48,5% | 77,9% |
| MT | 48,5% | 77,6% |

As faixas funcionam, mas cobrem um pouco menos do que prometem. Os anos fora do padrão derrubam a cobertura: em CH, a faixa ampla cobriu só 8% em 2018 e 24% em 2023. Por isso, a forma honesta de comunicar a faixa ampla é **"na maioria dos anos, a maior parte dos estudantes ficou aqui"**, e não "80%".

A faixa descreve o que aconteceu com outras pessoas no passado. **Não é um intervalo de confiança individual** [E].

## 9. Privacidade e supressão

- Os microdados do INEP não trazem nome nem CPF, e o número de inscrição é trocado por uma máscara. O INEP usa dois termos para eles. Nos arquivos Leia-Me de 2018 a 2025, chama os dados de *anonimizados* e diz que, por cautela, retirou variáveis que facilitavam a identificação. No [Relatório de Impacto dos Microdados do Enem](https://download.inep.gov.br/microdados/RIPD_dos_microdados_do_Enem.pdf), de 21/12/2022, chama os dados de *pseudonimizados* e admite um risco residual de reidentificação. Este estudo segue a leitura mais cautelosa. Por isso, este repositório publica **só agregados**: contagens e estatísticas por área × acertos × ano (e, nos histogramas, faixa de 10 pontos de nota). Não há região, escola, idade, sexo nem nenhuma outra característica pessoal.
- **Regra:** toda contagem de 1 a 29 fica vazia, e seus quantis também (coluna `suprimida = 1`).
- **Supressão complementar** (coluna `suprimida = 2`):
  - quando, numa casa, só um ano foi suprimido e o total de todos os anos seria publicado, o `n` do total também fica vazio (6 casas: LC/41, CH/43, CH/44, CN/40, CN/41 e MT/43);
  - nos histogramas, quando só uma faixa de uma linha foi suprimida, a menor faixa restante também fica vazia.
- **Resíduo conhecido:** a supressão é um cuidado, não um segredo.
  - Das 29 contagens anuais suprimidas em `notas_por_acerto_ano.csv`, 19 podem ser achadas por conta, combinando as casas publicadas, os totais e a população de cada área e ano (`populacao_por_ano.csv`). Em 15 delas basta uma subtração, porque só uma casa ficou suprimida naquela área e ano (lista em `dados/conferencia.json`). Em CN de 2019, por exemplo, as duas contagens suprimidas também saem ao comparar `populacao_por_ano.csv` com `loyo_e_cobertura.csv` [M].
  - Nos histogramas, pelo menos 14 faixas suprimidas também podem ser deduzidas do total da linha [M].
  - O que se acha é um número do tipo "quantas notas de Humanas de 2018 tiveram 45 acertos", em todo o Brasil, e a faixa de nota dessas pessoas, sem nenhuma característica pessoal.
  - Esse número já sai, por contagem direta, do arquivo público do INEP. Por isso, os totais ficam exatos, sem arredondar.
  - Ninguém deve usar estes dados para tentar identificar participantes.
- Os histogramas de trabalho, com a nota em 0,1 ponto, **não são publicados**: neles, metade das células tem de 1 a 29 participantes. A versão publicada usa faixas de 10 pontos, e nela só 0,056% das notas ficam em faixas suprimidas [M].
- Nenhum dado de quem usa o site do Raio-X entra neste estudo.

## 10. Limites

1. **Só o total de acertos.** A nota oficial da TRI depende do padrão de respostas. Este estudo não reproduz a nota da TRI item a item. Por isso, o erro dentro de cada casa é, em boa parte, irredutível com esta abordagem.
2. **O erro da seção 6b é otimista,** porque a tabela foi feita com os mesmos anos. Para uma prova nova, vale o da seção 6a.
3. **O LOYO usa uma versão simplificada do método B** (seção 6a). Os anos elegíveis da tabela vêm do coletor original e não são refeitos aqui (seção 4).
4. **A classificação dos cadernos** (`cadernos_2018_2025.json`) foi montada pelo coletor original a partir dos dicionários do INEP. Ela é usada como entrada e não é regerada por script deste repositório. Os hashes dos dicionários conferem.
5. **As pontas** (6 casas) são preenchidas por regra, com poucos participantes reais. CN/45 não tem dado publicável.
6. **Só a aplicação regular e a modalidade padrão.** Não vale para a reaplicação, a prova digital (incluindo a de 2020), as provas adaptadas e o PPL.
7. **Contagens de notas, não de pessoas:** quem fez o ENEM em mais de um ano aparece mais de uma vez.
8. **Oito anos é pouco** para falar de tendência do efeito do ano (seção 7).
9. **Fora do escopo desta versão:** análises por região, perfil socioeconômico, habilidade e item. Ficam para versões futuras, só com dados agregados.
10. **Reprodutibilidade:** tudo é contagem exata, sem sorteio, então não há semente. Os resultados dependem dos arquivos do INEP com os hashes da seção 1.
11. **Nem todo ano chega a 45 acertos.** Só contam itens válidos, e um caderno entra com 40 ou mais (seções 2 e 3). Em MT, só 2024 tem notas com 45 acertos. Em 2025, ninguém passa de 43 em MT nem de 42 em CN [M]. Itens anulados são a causa provável, e podem explicar parte do efeito do ano [H].
