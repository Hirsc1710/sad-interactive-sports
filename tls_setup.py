"""Local TLS only. The CA private key is never written to disk."""
import ipaddress, socket, os, ssl, datetime
from pathlib import Path
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

ROOT=Path(__file__).parent
CERTS=ROOT/'local-certificates'
def local_ip():
    if os.environ.get('SAD_IP'): return str(ipaddress.IPv4Address(os.environ['SAD_IP']))
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1',80)); return s.getsockname()[0]
    except OSError:
        return socket.gethostbyname(socket.gethostname())

def prepare(ip):
    CERTS.mkdir(exist_ok=True)
    ca_file=CERTS/'SAD-Lokal.cer'; leaf=CERTS/'server.pem'; keyfile=CERTS/'server-key.pem'; ipfile=CERTS/'ip.txt'
    now=datetime.datetime.now(datetime.timezone.utc)
    if all(p.exists() for p in (ca_file,leaf,keyfile,ipfile)):
        try:
            old=x509.load_pem_x509_certificate(leaf.read_bytes())
            if ipfile.read_text().strip()==ip and old.not_valid_after_utc>now+datetime.timedelta(days=7):
                ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(leaf,keyfile);return ctx
        except Exception: pass
    rootkey=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    subject=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'SAD Lokale Sportwand '+socket.gethostname()[:35])])
    root=(x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(rootkey.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=365)).add_extension(x509.BasicConstraints(ca=True,path_length=0),critical=True).add_extension(x509.KeyUsage(digital_signature=True,content_commitment=False,key_encipherment=False,data_encipherment=False,key_agreement=False,key_cert_sign=True,crl_sign=True,encipher_only=None,decipher_only=None),critical=True).add_extension(x509.SubjectKeyIdentifier.from_public_key(rootkey.public_key()),critical=False).sign(rootkey,hashes.SHA256()))
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,ip)])
    cert=(x509.CertificateBuilder().subject_name(name).issuer_name(subject).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=180)).add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True).add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.IPv4Address(ip)),x509.IPAddress(ipaddress.IPv4Address('127.0.0.1')),x509.DNSName('localhost')]),critical=False).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),critical=False).add_extension(x509.KeyUsage(digital_signature=True,content_commitment=False,key_encipherment=True,data_encipherment=False,key_agreement=False,key_cert_sign=False,crl_sign=False,encipher_only=None,decipher_only=None),critical=True).add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(rootkey.public_key()),critical=False).sign(rootkey,hashes.SHA256()))
    ca_file.write_bytes(root.public_bytes(serialization.Encoding.DER));leaf.write_bytes(cert.public_bytes(serialization.Encoding.PEM));keyfile.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));ipfile.write_text(ip)
    try: os.chmod(keyfile,0o600)
    except OSError: pass
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.load_cert_chain(leaf,keyfile);return ctx
