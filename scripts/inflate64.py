"""Extrai um membro Deflate64 (método 9) de um zip, em Python puro, em fluxo.
Deflate64 = Deflate com janela de 64 KiB, código de comprimento 285 = 3 + 16 bits
extras, e códigos de distância 30/31 (base 32769/49153, 14 bits extras).
Uso: python3 -I inflate64.py ARQUIVO.zip MEMBRO SAIDA.csv  (imprime SHA-256)"""
import hashlib, struct, sys, zipfile

LBASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 3]
LEXT = [0] * 8 + [1] * 4 + [2] * 4 + [3] * 4 + [4] * 4 + [5] * 4 + [16]
DBASE = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073,
         4097, 6145, 8193, 12289, 16385, 24577, 32769, 49153]
DEXT = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14]
CLORD = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15]


def table(lengths):
    """Tabela indexada pelos próximos maxb bits (LSB primeiro) -> (símbolo<<4)|comprimento."""
    maxb = max(lengths) or 1
    cnt = [0] * 16
    for l in lengths: cnt[l] += 1
    cnt[0] = 0; code = 0; nxt = [0] * 16
    for b in range(1, 16):
        code = (code + cnt[b - 1]) << 1; nxt[b] = code
    t = [0] * (1 << maxb)
    for s, l in enumerate(lengths):
        if not l: continue
        c = nxt[l]; nxt[l] += 1
        r = int(format(c, f'0{l}b')[::-1], 2)
        v = (s << 4) | l
        for i in range(r, 1 << maxb, 1 << l): t[i] = v
    return t, maxb


FIXED_L = table([8] * 144 + [9] * 112 + [7] * 24 + [8] * 8)
FIXED_D = table([5] * 32)


class Bits:
    def __init__(s, f):
        s.f = f; s.buf = 0; s.n = 0; s.fim = False
    def need(s, k):
        while s.n < k:
            d = s.f.read(1 << 16)
            if not d:
                if s.fim: raise ValueError('arquivo Deflate64 cortado ou corrompido')
                s.fim = True; s.n += 64  # zeros no fim, uma vez só (para olhar adiante)
                continue
            s.buf |= int.from_bytes(d, 'little') << s.n; s.n += 8 * len(d)
    def get(s, k):
        if s.n < k: s.need(k)
        v = s.buf & ((1 << k) - 1); s.buf >>= k; s.n -= k; return v
    def sym(s, t):
        tab, mb = t
        if s.n < mb: s.need(mb)
        v = tab[s.buf & ((1 << mb) - 1)]; l = v & 15
        s.buf >>= l; s.n -= l; return v >> 4


def inflate64(src, out):
    bits = Bits(src); win = bytearray(); h = hashlib.sha256(); total = 0
    final = 0
    while not final:
        final = bits.get(1); typ = bits.get(2)
        if typ == 0:
            bits.get(bits.n & 7)  # alinhar ao byte
            ln = bits.get(16); bits.get(16)
            win += bytes(bits.get(8) for _ in range(ln))
        else:
            if typ == 1: lt, dt = FIXED_L, FIXED_D
            elif typ == 2:
                hl, hd, hc = bits.get(5) + 257, bits.get(5) + 1, bits.get(4) + 4
                cl = [0] * 19
                for i in range(hc): cl[CLORD[i]] = bits.get(3)
                ct = table(cl); ls = []
                while len(ls) < hl + hd:
                    x = bits.sym(ct)
                    if x < 16: ls.append(x)
                    elif x == 16: ls += [ls[-1]] * (3 + bits.get(2))
                    elif x == 17: ls += [0] * (3 + bits.get(3))
                    else: ls += [0] * (11 + bits.get(7))
                lt, dt = table(ls[:hl]), table(ls[hl:])
            else:
                raise ValueError('bloco inválido')
            sym = bits.sym; get = bits.get; app = win.append
            while True:
                x = sym(lt)
                if x < 256: app(x); continue
                if x == 256: break
                x -= 257; ln = LBASE[x] + (get(LEXT[x]) if LEXT[x] else 0)
                d = dt and sym(dt); dist = DBASE[d] + (get(DEXT[d]) if DEXT[d] else 0)
                st = len(win) - dist
                if dist >= ln: win += win[st:st + ln]
                else:
                    for i in range(ln): app(win[st + i])
        if len(win) > (1 << 22):
            cut = len(win) - 65536
            chunk = bytes(win[:cut]); out.write(chunk); h.update(chunk); total += len(chunk); del win[:cut]
    out.write(win); h.update(win); total += len(win)
    return h.hexdigest(), total


def extrair(zp, member, dest):
    """Extrai MEMBRO (Deflate64) de ZP para DEST. Devolve (sha256, bytes, tamanho_esperado)."""
    z = zipfile.ZipFile(zp); info = z.getinfo(member)
    with open(zp, 'rb') as f:
        f.seek(info.header_offset); hdr = f.read(30)
        n, m = struct.unpack('<HH', hdr[26:30]); f.seek(info.header_offset + 30 + n + m)
        class Lim:
            left = info.compress_size
            def read(self, k):
                d = f.read(min(k, self.left)); self.left -= len(d); return d
        with open(dest, 'wb') as out:
            sha, total = inflate64(Lim(), out)
    if total != info.file_size:
        raise SystemExit(f'tamanho extraido {total} != esperado {info.file_size}')
    return sha, total, info.file_size


if __name__ == '__main__':
    sha, total, esperado = extrair(*sys.argv[1:4])
    print(sha, total, 'esperado', esperado, flush=True)
