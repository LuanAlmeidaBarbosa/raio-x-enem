# Dados: dicionário de colunas

Todos os arquivos são agregados. Não há nenhuma linha de participante.

**Formato:** CSV em UTF-8, separador vírgula e ponto decimal. Notas e erros estão em pontos da escala do ENEM.

**Áreas:** `LC` Linguagens e Códigos (inglês e espanhol juntos) · `CH` Ciências Humanas · `CN` Ciências da Natureza · `MT` Matemática.

**Fonte original:** INEP, Microdados do ENEM 2018–2025 (ver `fontes_inep.csv`). Licença destes agregados: CC BY 4.0, citando também o INEP (ver `../LICENSE-DADOS.md`).

## Regra de supressão (vale para todos os arquivos)

| `suprimida` | Significado |
|---|---|
| `0` | publicado |
| `1` | contagem de 1 a 29: `n` e estatísticas ficam vazios |
| `2` | supressão complementar: o `n` fica vazio para dificultar achar uma casa suprimida por subtração (as estatísticas, quando existem, continuam). Não impede todos os casos: ver a seção 9 da metodologia |

`n = 0` quer dizer que ninguém teve aquela combinação. Detalhes e o resíduo conhecido estão em `../METODOLOGIA.md`, seção 9.

## Quantis

Os quantis seguem uma regra única: o menor valor *v* tal que pelo menos ⌈q·n⌉ notas são ≤ *v*. É a mesma regra da tabela.

- `p10`, `q1`, `mediana`, `q3` e `p90` correspondem a q = 0,10; 0,25; 0,50; 0,75 e 0,90.
- Os quantis do **erro absoluto** (`mediana_abs`, `p90_abs`, `p95_abs`) são calculados sobre |erro|.

---

## `fontes_inep.csv`: de onde vieram os dados

Uma linha por ano.

| Coluna | Descrição |
|---|---|
| `ano` | edição do ENEM |
| `url` | endereço do zip no INEP |
| `data_acesso` | data do download (AAAA-MM-DD) |
| `zip_bytes`, `zip_sha256` | tamanho e SHA-256 do zip |
| `membro_resultados` | caminho, dentro do zip, do CSV com respostas, gabaritos e notas |
| `resultados_sha256`, `resultados_bytes` | SHA-256 e tamanho desse CSV descompactado |
| `resultados_data_no_zip` | data gravada no zip para esse CSV |
| `resultados_compressao` | `deflate` ou `deflate64` (2025) |
| `membro_itens`, `itens_sha256` | o arquivo de itens (`ITENS_PROVA_<ano>.csv`) e seu SHA-256 |
| `linhas_resultados` | linhas de dados do CSV de resultados (sem o cabeçalho) |

## `populacao_por_ano.csv`: quem entrou e por que os outros saíram

Uma linha por ano × área. Os filtros são aplicados nesta ordem: cada nota é contada só no **primeiro** motivo que a exclui (ver `../METODOLOGIA.md`, seção 2).

| Coluna | Descrição |
|---|---|
| `ano`, `area` | edição e área |
| `presente_com_nota` | presença = 1 e nota entre 0 e 1000 |
| `caderno_nao_mapeado` | caderno que não está no arquivo de itens, sem 45 posições seguidas ou com menos de 40 itens válidos; ou língua inválida em LC |
| `resposta_invalida` | resposta sem 45 caracteres válidos |
| `gabarito_invalido` | gabarito da linha diferente do gabarito oficial do caderno |
| `resposta_toda_em_branco` | nenhuma alternativa marcada |
| `fora_da_populacao_canonica` | caderno de reaplicação, segunda oportunidade (2021), prova adaptada, prova digital, rótulo "BAM2" (2025) ou PPL |
| `incluido` | notas que entram em todas as análises |

## `tabela_p8.csv`: a tabela do Raio-X (184 casas)

Esta é a tabela em uso no Raio-X, versão `adjudicated-B-T1-2018-2025-p8-v1.0`. É **entrada** do script `03_analisar.py`, que a refaz e confere.

| Coluna | Descrição |
|---|---|
| `area`, `acertos` | a casa (0 a 45 acertos) |
| `nota_p8` | nota estimada |
| `tipo` | `mediana_direta` (178 casas), `repete_vizinha` (2) ou `extrapolada_T1` (4) |
| `anos_elegiveis` | anos usados na mediana, separados por `\|` (vazio nas casas de ponta) |
| `casa_de_borda` | nas casas de ponta, a casa com dado usada como base |
| `passo_t1` | nas casas T1, os pontos somados por acerto a partir da borda |

## `notas_por_acerto_ano.csv`: notas oficiais por número de acertos

Uma linha por área × acertos × ano, mais `ano = total` (todos os anos juntos).

| Coluna | Descrição |
|---|---|
| `area`, `acertos`, `ano` | a casa e o ano |
| `suprimida` | 0, 1 ou 2 (ver acima) |
| `n` | número de notas |
| `p10`, `q1`, `mediana`, `q3`, `p90` | quantis da nota oficial |
| `media` | média da nota oficial |

## `erro_p8_dentro_amostra.csv`: erro da tabela contra a nota oficial

Erro = nota oficial − `nota_p8`, por participante. Positivo quer dizer que a nota real ficou acima da tabela. A comparação é "dentro da amostra": a tabela foi feita com os mesmos anos.

Linhas:
- área × acertos × ano;
- área × acertos × `total`;
- área × `todas` × ano;
- `todas` × `todas` × ano.

| Coluna | Descrição |
|---|---|
| `area`, `acertos`, `ano` | recorte (`todas` = todas as casas ou áreas; `total` = todos os anos) |
| `nota_p8`, `tipo` | valor e tipo da casa (só nas linhas por casa) |
| `suprimida` | 0, 1 ou 2 |
| `n` | número de notas |
| `vies` | média do erro com sinal |
| `mae` | média do erro absoluto |
| `rmse` | raiz da média do erro ao quadrado |
| `mediana_abs`, `p90_abs`, `p95_abs` | quantis do erro absoluto |
| `q1_erro`, `q3_erro`, `p10_erro`, `p90_erro` | quantis do erro com sinal |

## `efeito_do_ano.csv`: o efeito do ano, por área

É um resumo de `erro_p8_dentro_amostra.csv` nas linhas `acertos = todas`. Uma linha por área (e `todas`) × ano (e `total`).

| Coluna | Descrição |
|---|---|
| `area`, `ano`, `n` | recorte e número de notas |
| `vies_oficial_menos_p8` | média de (nota oficial − tabela) |
| `erro_medio` | média do erro absoluto |
| `mediana_erro_abs`, `p90_erro_abs` | quantis do erro absoluto |
| `q1_erro`, `q3_erro` | quartis do erro com sinal |

## `loyo_e_cobertura.csv`: fora da amostra, com um ano de fora

Para cada ano, a tabela é refeita com os outros 7 anos (mediana somada, só nas casas em que esses anos somam pelo menos 200 notas) e comparada com o ano de fora. Uma linha por área × `ano_fora`, mais `total`.

| Coluna | Descrição |
|---|---|
| `area`, `ano_fora` | área e ano deixado de fora |
| `n` ... `p90_erro` | iguais às de `erro_p8_dentro_amostra.csv` |
| `cobertura_q1q3` | fração das notas do ano de fora dentro da faixa Q1–Q3 dos outros anos (meta: 0,5) |
| `cobertura_p10p90` | fração dentro da faixa P10–P90 dos outros anos (meta: 0,8) |

## `faixa_por_casa.csv`: faixa honesta por casa (184 casas)

| Coluna | Descrição |
|---|---|
| `area`, `acertos`, `nota_p8`, `tipo` | a casa |
| `base_anos` | `anos_da_tabela` (os mesmos anos da mediana) ou `todos_os_anos` (casas de ponta) |
| `anos` | anos usados, separados por `\|` |
| `suprimida`, `n` | ver acima |
| `mediana_microdados` | mediana das notas reais na base (igual a `nota_p8` nas casas de mediana direta) |
| `faixa50_min`, `faixa50_max` | faixa provável: Q1 a Q3 |
| `faixa80_min`, `faixa80_max` | faixa ampla: P10 a P90 |
| `abaixo50`, `acima50`, `abaixo80`, `acima80` | distância da tabela até cada limite (negativo = o limite fica do outro lado da tabela, como nas casas de ponta em que a tabela está fora da faixa) |
| `mediana_anual_min`, `mediana_anual_max` | menor e maior mediana de um ano só (anos com pelo menos 30 notas) |

## `histogramas_10pts_2018_2025.csv`: distribuição das notas, em faixas de 10 pontos

Uma linha por ano × área × acertos × faixa de nota com pelo menos uma nota. As linhas com `n = 0` não aparecem.

| Coluna | Descrição |
|---|---|
| `ano`, `area`, `acertos` | o recorte |
| `nota_de`, `nota_ate` | a faixa de nota, [de, até) |
| `suprimida` | 0, 1 ou 2 (2 = a menor faixa restante da linha, quando só uma tinha sido suprimida) |
| `n` | número de notas |

Os histogramas de trabalho, com 0,1 ponto de precisão, **não** são publicados, porque neles metade das células tem de 1 a 29 notas. Na versão de 10 pontos, só 0,056% das notas ficam em faixas suprimidas.

## `conferencia.json`: conferências automáticas

Gerado por `03_analisar.py`. Contém:
- `hashes_conferem`: os hashes de cada ano batem com `fontes_inep.csv`;
- `tabela_reconstruida`: as 184 casas refeitas contra a tabela (`casas_iguais` deve ser 184);
- `t1_nas_casas_repetidas`: quanto a regra T1 daria nas 2 casas que repetem a vizinha;
- `supressao_complementar_no_total`: as casas com supressão complementar;
- `area_ano_com_uma_unica_casa_suprimida`: os 15 casos em que basta uma subtração (parte do resíduo descrito na seção 9 da metodologia).

## `entrada/`

- `cadernos_2018_2025.json`: para cada ano e cada caderno (`ÁREA:CO_PROVA`), o rótulo oficial, a aplicação (`regular`, `reapplication`, ...) e a modalidade (`standard`, `ledor`, `libras`, ...). Foi montado a partir dos dicionários do INEP e é usado pelo passo 2.
- `cadernos_proveniencia.json`: SHA-256 dos dicionários usados e a regra de classificação. Os hashes conferem com os arquivos `Dicionário_Microdados_Enem_<ano>.xlsx` dos zips listados em `fontes_inep.csv`.
