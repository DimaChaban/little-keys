#!/usr/bin/env python3
"""Publisher for Little Keys. The private key must never be committed."""
import argparse, hashlib, os, struct
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def init(private, public):
    if private.exists() or public.exists():
        raise SystemExit("Refusing to overwrite an existing signing key.")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    with os.fdopen(os.open(private, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
        f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    n = key.public_key().public_numbers()
    public.write_bytes(struct.pack("<6I",0x31415352,2048,3,256,0,0)+n.e.to_bytes(3,"big")+n.n.to_bytes(256,"big"))

def publish(private, version, exe, out):
    if not 200 < version <= 999999999:
        raise SystemExit("Version must increase above 200.")
    data = exe.read_bytes()
    if not 1024 < len(data) <= 96*1024*1024 or data[:2] != b"MZ":
        raise SystemExit("Expected Windows executable up to 96 MiB.")
    offset = struct.unpack_from("<I",data,60)[0]
    if data[offset:offset+6] != b"PE\0\0L\x01" or data[offset+24:offset+26] != b"\x0b\x01":
        raise SystemExit("Expected PE32 x86 executable.")
    key = serialization.load_pem_private_key(private.read_bytes(),password=None)
    if not isinstance(key,rsa.RSAPrivateKey) or key.key_size != 2048:
        raise SystemExit("Expected RSA-2048 signing key.")
    msg = f"{version:09d} {hashlib.sha256(data).hexdigest()}".encode("ascii")
    signature = key.sign(msg,padding.PKCS1v15(),hashes.SHA256())
    out.mkdir(parents=True,exist_ok=True)
    target=out/f"game-{version:09d}.exe"
    if target.exists() or (out/"latest.txt").exists():
        raise SystemExit("Use a fresh output directory.")
    target.write_bytes(data)
    (out/"latest.txt").write_bytes(msg+b" "+signature.hex().encode()+b"\n")

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("init")
    a.add_argument("private",type=Path); a.add_argument("public",type=Path)
    a=sub.add_parser("publish")
    a.add_argument("private",type=Path); a.add_argument("version",type=int)
    a.add_argument("exe",type=Path); a.add_argument("out",type=Path)
    args=p.parse_args()
    if args.cmd=="init": init(args.private,args.public)
    else: publish(args.private,args.version,args.exe,args.out)
