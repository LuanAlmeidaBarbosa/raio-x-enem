"""Passo 0 (só se o download falhar por certificado): monta a cadeia TLS do download.inep.gov.br.
Em 19/11/2026 o servidor do INEP não enviava o certificado intermediário, e o curl
recusava a conexão. Este script lê a URL AIA (caIssuers) do certificado do servidor,
baixa o intermediário indicado ali e grava um bundle = CAs do sistema + intermediário.
A verificação TLS continua LIGADA (o curl usa esse bundle com --cacert). A conexão de
leitura do certificado não verifica a cadeia, de propósito: ela só serve para achar a
URL. O intermediário só entra no bundle se o openssl confirmar que ele foi assinado por
uma CA que o sistema já aceita. Depois, 01_baixar.sh confere o SHA-256 de cada zip.
Precisa do comando openssl.
Uso: python3 -I 00_cadeia_tls_inep.py trabalho/cadeia_inep.pem"""
import re, socket, ssl, subprocess, sys, tempfile, urllib.request
from pathlib import Path

host = 'download.inep.gov.br'
out = Path(sys.argv[1])
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
with socket.create_connection((host, 443), timeout=20) as s, ctx.wrap_socket(s, server_hostname=host) as t:
    der = t.getpeercert(binary_form=True)
urls = [u.decode() for u in re.findall(rb'http://[\x21-\x7e]+?\.(?:crt|cer|p7c)', der)]
print('AIA:', urls)
cas = ssl.get_default_verify_paths().cafile or '/etc/ssl/certs/ca-certificates.crt'
system = Path(cas).read_text()
pem = []
for u in urls:
    data = urllib.request.urlopen(u, timeout=30).read(1 << 20)
    der = ssl.PEM_cert_to_DER_cert(data.decode()) if data.startswith(b'-----') else data
    cert = ssl.DER_cert_to_PEM_cert(der)  # um certificado só, sem texto extra
    with tempfile.NamedTemporaryFile('w', suffix='.pem') as tmp:
        tmp.write(cert); tmp.flush()
        ok = subprocess.run(['openssl', 'verify', '-CAfile', cas, tmp.name], capture_output=True).returncode == 0
    if not ok:
        raise SystemExit(f'RECUSADO: o certificado de {u} não foi assinado por uma CA do sistema. Nada foi gravado.')
    pem.append(cert)
if not pem:
    raise SystemExit('nenhum certificado intermediário encontrado. Nada foi gravado.')
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(system + '\n' + '\n'.join(pem))
print('bundle:', out)
