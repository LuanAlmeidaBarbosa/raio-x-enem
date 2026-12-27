"""Passo 2: conta os acertos de cada participante e grava SÓ histogramas agregados.

Para um ano do ENEM, lê o CSV de resultados de dentro do zip oficial do INEP, em
fluxo, linha a linha, calculando o SHA-256 enquanto lê (não extrai o arquivo).
Exceção: se o CSV vier comprimido em Deflate64 (caso do zip de 2025), ele é
extraído para uma pasta temporária com inflate64.py e apagado no fim.

Regras de elegibilidade (as mesmas do coletor original do Raio-X; ver METODOLOGIA.md):
  * só cadernos da aplicação regular e da modalidade padrão
    (dados/entrada/cadernos_2018_2025.json, montado dos dicionários oficiais do INEP);
  * TP_PRESENCA_<area> == '1' e NU_NOTA_<area> numérica entre 0 e 1000;
  * caderno com 45 posições contíguas no ITENS_PROVA_<ano>.csv e pelo menos 40 itens
    válidos (não abandonados, com parâmetros a, b e c finitos, a > 0 e 0 <= c < 1);
  * LC separada por língua (TP_LINGUA 0 = inglês, 1 = espanhol; 50 -> 45 caracteres);
  * gabarito da linha confere com o gabarito do caderno nos itens válidos;
  * resposta com 45 caracteres em 'ABCDE*._-' e não toda em branco;
  * acertos contados só nos itens válidos;
  * nota guardada com 0,1 ponto de precisão (round(nota*10)).

Saída (em trabalho/histogramas/, que NÃO é publicada):
  hist_<ano>.json       contagem por área x acertos x nota*10
  auditoria_<ano>.json  hashes da fonte e contagem de cada motivo de exclusão

Uso: python3 -I 02_coletar.py ANO caminho/microdados_enem_ANO.zip
"""
import argparse, csv, hashlib, io, json, math, sys, time, zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import DADOS, HIST, TRABALHO, ler_csv  # noqa: E402
import inflate64  # noqa: E402

AREAS = ('LC', 'CH', 'CN', 'MT')
OKCH = set('ABCDE*._-'); BLANK = set('.*_-')


class HashReader(io.RawIOBase):
    def __init__(self, f):
        self.f = f; self.h = hashlib.sha256(); self.n = 0
    def readable(self): return True
    def readinto(self, b):
        data = self.f.read(len(b)); k = len(data); b[:k] = data
        self.h.update(data); self.n += k; return k


def num(s):
    try:
        x = float(s)
    except (TypeError, ValueError):
        return math.nan
    return x


def load_booklets(text):
    rows = list(csv.DictReader(io.StringIO(text), delimiter=';'))
    groups = defaultdict(list)
    for r in rows:
        if r.get('CO_PROVA', '') == '' or r.get('SG_AREA', '') == '':
            continue
        groups[(r['SG_AREA'], int(num(r['CO_PROVA'])))].append(r)
    book = {}
    for (area, code), group in groups.items():
        if area not in AREAS:
            continue
        for lang in ((0, 1) if area == 'LC' else (None,)):
            if area == 'LC':
                part = [r for r in group if r.get('TP_LINGUA', '') == '' or num(r['TP_LINGUA']) == lang]
            else:
                part = list(group)
            part.sort(key=lambda r: num(r['CO_POSICAO']))
            pos = [int(num(r['CO_POSICAO'])) for r in part]
            if len(part) != 45 or len(set(pos)) != 45 or pos != list(range(pos[0], pos[0] + 45)):
                continue
            keys = ''.join((r['TX_GABARITO'] or '?').upper() for r in part)
            mask = []
            for r, k in zip(part, keys):
                a, b, c = num(r['NU_PARAM_A']), num(r['NU_PARAM_B']), num(r['NU_PARAM_C'])
                ok = num(r.get('IN_ITEM_ABAN', '')) == 0 and all(math.isfinite(v) for v in (a, b, c))
                ok = ok and k in 'ABCDE' and a > 0 and 0 <= c < 1
                mask.append(ok)
            if len(keys) != 45 or sum(mask) < 40:
                continue
            book[(area, str(code), lang)] = (keys, [j for j in range(45) if mask[j]])
    return book


def lc_cut(s, lang):
    return s[(0 if lang == 0 else 5):(5 if lang == 0 else 10)] + s[10:]


def main(year, zpath, context_path, outdir, tempdir):
    t0 = time.time(); year = int(year)
    ctx = json.loads(Path(context_path).read_text())[str(year)]
    canon = {a: {k.split(':')[1] for k, md in ctx.items() if k.startswith(a + ':')
                 and md['application'] == 'regular' and md['modality'] == 'standard'} for a in AREAS}
    z = zipfile.ZipFile(zpath)
    names = z.namelist()
    base = {n.rsplit('/', 1)[-1].upper(): n for n in names}
    items_name = base.get(f'ITENS_PROVA_{year}.CSV')
    res_name = base.get(f'RESULTADOS_{year}.CSV') or base.get(f'MICRODADOS_ENEM_{year}.CSV')
    if not items_name or not res_name:
        raise SystemExit(f'{year}: arquivos não achados no zip: {names}')
    items_bytes = z.read(items_name)
    items_sha = hashlib.sha256(items_bytes).hexdigest()
    book = load_booklets(items_bytes.decode('latin1'))
    hist = {a: [defaultdict(int) for _ in range(46)] for a in AREAS}
    cnt = {a: defaultdict(int) for a in AREAS}
    extraido = None
    if z.getinfo(res_name).compress_type == 9:
        # Deflate64 (método 9) não é suportado pelo zipfile: extrai em Python puro e apaga no fim
        extraido = Path(tempdir) / f'RESULTADOS_{year}.csv'; extraido.parent.mkdir(parents=True, exist_ok=True)
        print(f'{year}: membro em Deflate64, extraindo para {extraido} (demora)', flush=True)
        inflate64.extrair(str(zpath), res_name, str(extraido))
    raw = open(extraido, 'rb') if extraido else z.open(res_name); hr = HashReader(raw)
    rd = csv.reader(io.TextIOWrapper(io.BufferedReader(hr, 1 << 20), encoding='latin1', newline=''), delimiter=';')
    head = next(rd); ix = {c: i for i, c in enumerate(head)}
    il = ix['TP_LINGUA']
    cols = {a: tuple(ix[f'{c}_{a}'] for c in ('TP_PRESENCA', 'CO_PROVA', 'NU_NOTA', 'TX_RESPOSTAS', 'TX_GABARITO')) for a in AREAS}
    rows = 0
    for row in rd:
        rows += 1
        for a in AREAS:
            ip, ic, inn, ir, ig = cols[a]
            if row[ip] != '1':
                continue
            x = num(row[inn].replace(',', '.'))
            if not (0 <= x <= 1000):
                continue
            c = cnt[a]; c['presente_com_nota'] += 1
            code = row[ic]
            if a == 'LC':
                tl = row[il]; lang = int(tl) if tl in ('0', '1') else -1
            else:
                lang = None
            b = book.get((a, code, lang))
            if b is None:
                c['caderno_nao_mapeado'] += 1; continue
            keys, mpos = b
            r = row[ir].strip().upper(); k = row[ig].strip().upper()
            if a == 'LC' and lang in (0, 1):
                if len(r) == 50: r = lc_cut(r, lang)
                if len(k) == 50: k = lc_cut(k, lang)
            rok = len(r) == 45 and set(r) <= OKCH
            kok = len(k) == 45 and all(k[j] == keys[j] for j in mpos)
            if not rok:
                c['resposta_invalida'] += 1; continue
            if not kok:
                c['gabarito_invalido'] += 1; continue
            if set(r) <= BLANK:
                c['resposta_toda_em_branco'] += 1; continue
            if code not in canon[a]:
                c['fora_da_populacao_canonica'] += 1; continue
            h = 0
            for j in mpos:
                if r[j] == keys[j]: h += 1
            hist[a][h][min(10000, max(0, round(x * 10)))] += 1
            c['incluido'] += 1
        if rows % 1000000 == 0:
            print(f'{year}: {rows:,} linhas, {time.time()-t0:.0f}s', flush=True)
    while hr.read(1 << 20):  # garante que o hash cobre o arquivo inteiro
        pass
    res_sha = hr.h.hexdigest(); raw.close()
    if extraido:
        extraido.unlink(missing_ok=True)
    fonte = {int(r['ano']): r for r in ler_csv(DADOS / 'fontes_inep.csv')}.get(year, {})
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    (out / f'hist_{year}.json').write_text(json.dumps(
        {'year': year, 'bin': 'nota*10', 'hist': {a: [{str(k): v for k, v in sorted(d.items())} for d in hist[a]] for a in AREAS}},
        separators=(',', ':')))
    audit = {'year': year, 'zip': Path(zpath).name, 'results_member': res_name, 'items_member': items_name,
             'results_sha256': res_sha, 'items_sha256': items_sha,
             'confere_com_fontes_inep_csv': res_sha == fonte.get('resultados_sha256') and items_sha == fonte.get('itens_sha256'),
             'rows': rows,
             'booklets_mapped': len(book), 'counts': {a: dict(cnt[a]) for a in AREAS},
             'population_by_area': {a: cnt[a]['incluido'] for a in AREAS},
             'seconds': round(time.time() - t0, 1)}
    if not audit['confere_com_fontes_inep_csv']:
        print(f'ATENÇÃO {year}: o SHA-256 não confere com dados/fontes_inep.csv; o INEP pode ter trocado o arquivo.', flush=True)
    (out / f'auditoria_{year}.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2))
    print(json.dumps(audit['population_by_area']), audit['seconds'], 's', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('ano', type=int)
    ap.add_argument('zip', type=Path)
    ap.add_argument('--cadernos', type=Path, default=DADOS / 'entrada' / 'cadernos_2018_2025.json')
    ap.add_argument('--saida', type=Path, default=HIST)
    ap.add_argument('--temp', type=Path, default=TRABALHO / 'extraido')
    a = ap.parse_args()
    main(a.ano, a.zip, a.cadernos, a.saida, a.temp)
