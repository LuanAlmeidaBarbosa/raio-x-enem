# Scripts: como refazer as contas a partir dos microdados do INEP

## O que precisa

- **Python 3.10 ou mais novo**, sem nenhum pacote extra: não usa numpy, pandas nem matplotlib;
- **Linux com `bash` 4.4 ou mais novo**, **`curl`** e **`sha256sum`** (e **`openssl`**, só para o passo 0);
- **cerca de 8 GB de disco**: 5 GB de zips, mais 2,1 GB temporários em 2025;
- **tempo** (medido numa máquina de 4 núcleos):
  - cerca de 1h30 de download, a mais ou menos 1 MB/s;
  - cerca de 3 min de coleta por ano;
  - mais cerca de 1h30 em 2025, para descompactar o Deflate64 em Python puro;
  - menos de 2 min para os passos 3 a 6.

Recomendação: rode com `python3 -I` (modo isolado) e com `nice`, como em `rodar_tudo.sh`.

## Tudo de uma vez

```bash
bash scripts/rodar_tudo.sh                  # todos os anos, 2018 a 2025
bash scripts/rodar_tudo.sh 2023 2024 2025   # só alguns anos (os passos 3 a 6 precisam dos 8)
```

**Pasta de trabalho:** `trabalho/`, na raiz do repositório. Ela fica fora do Git (ver `.gitignore`). Para usar outra pasta, defina a variável `ENEM_TRABALHO`. Ali ficam:
- os zips do INEP (`trabalho/inep/<ano>/`);
- os histogramas de trabalho (`trabalho/histogramas/`), que **não** são publicados;
- o CSV temporário de 2025 (`trabalho/extraido/`), que é apagado no fim.

## Passo a passo

| Passo | Script | Lê | Escreve |
|---|---|---|---|
| 0 | `00_cadeia_tls_inep.py` | certificado do servidor do INEP | `trabalho/cadeia_inep.pem` |
| 1 | `01_baixar.sh` | `dados/fontes_inep.csv` | `trabalho/inep/<ano>/microdados_enem_<ano>.zip` |
| 2 | `02_coletar.py ANO ZIP` | o zip e `dados/entrada/cadernos_2018_2025.json` | `trabalho/histogramas/hist_<ano>.json` e `auditoria_<ano>.json` |
| 3 | `03_analisar.py` | histogramas, `dados/tabela_p8.csv` e `dados/fontes_inep.csv` | `dados/conferencia.json`, `populacao_por_ano.csv`, `notas_por_acerto_ano.csv`, `erro_p8_dentro_amostra.csv`, `efeito_do_ano.csv` e `loyo_e_cobertura.csv` |
| 4 | `04_faixa.py` | histogramas e `dados/tabela_p8.csv` | `dados/faixa_por_casa.csv` |
| 5 | `05_histogramas_publicos.py` | histogramas | `dados/histogramas_10pts_2018_2025.csv` |
| 6 | `06_graficos.py` | só os CSVs de `dados/` | `graficos/*.png` |

**O passo 0 só é preciso se o download falhar por certificado.** Em 19/11/2026, o servidor do INEP não enviava o certificado intermediário. Nesse caso, rode:

```bash
mkdir -p trabalho
python3 -I scripts/00_cadeia_tls_inep.py trabalho/cadeia_inep.pem
CACERT=trabalho/cadeia_inep.pem bash scripts/rodar_tudo.sh
```

A verificação TLS do download continua ligada. O passo 0 precisa do comando `openssl` e só aceita o certificado intermediário se ele foi assinado por uma CA que o sistema já aceita. Depois do download, o `01_baixar.sh` confere o SHA-256 e **para** se o arquivo for diferente. Para usar mesmo assim um arquivo republicado pelo INEP, rode com `ACEITAR_OUTRO_HASH=1`.

**Os passos 2 e 3 conferem os hashes** de cada arquivo contra `dados/fontes_inep.csv` e avisam se o INEP tiver republicado um ano. Depois do passo 3, abra `dados/conferencia.json` e confira:
- `hashes_conferem`: tudo `true`;
- `tabela_reconstruida.casas_iguais`: 184.

**Só os gráficos:** o passo 6 não precisa dos microdados. Ele roda direto sobre os CSVs publicados:

```bash
python3 -I scripts/06_graficos.py
```

## Arquivos de apoio

- `comum.py`: caminhos, regra de quantil (aritmética inteira) e regra de supressão (n < 30);
- `inflate64.py`: descompactador Deflate64 em Python puro, usado automaticamente pelo passo 2 quando o membro do zip usa o método 9 (caso de 2025). Também roda sozinho: `python3 -I scripts/inflate64.py ZIP MEMBRO SAIDA`;
- `pngplot.py`: plotador PNG mínimo em Python puro, usado no passo 6.

## Reprodutibilidade

- **Sem sorteio:** todas as contas são exatas sobre contagens, então não há semente.
- **Teste do coletor:** o `02_coletar.py` deste repositório gerou, para 2021, um histograma **idêntico byte a byte** ao da rodada original.
- **Conferência da tabela:** o passo 3 refaz a tabela inteira e a compara com `dados/tabela_p8.csv`.
- **O que não é refeito aqui:**
  - a classificação dos cadernos (`dados/entrada/cadernos_2018_2025.json`);
  - a lista de anos elegíveis de cada casa (`dados/tabela_p8.csv`).

  As duas vêm do coletor original e entram como dados (ver `METODOLOGIA.md`, seções 2 e 4).
