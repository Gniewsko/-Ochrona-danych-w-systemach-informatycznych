import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
IV = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
CHUNK = 65536

def deszyfrujPorcje(zad):
    porc, iv = zad
    ciph = Cipher(algorithms.AES(KEY), modes.CBC(iv))
    dec = ciph.decryptor()
    return dec.update(porc) + dec.finalize()

def usunPadding(dane):
    unpad = padding.PKCS7(128).unpadder()
    return unpad.update(dane) + unpad.finalize()

def deszyfrujSek(szyf):
    ciph = Cipher(algorithms.AES(KEY), modes.CBC(IV))
    dec = ciph.decryptor()
    sur = dec.update(szyf) + dec.finalize()
    return usunPadding(sur)

if __name__ == "__main__":
    with open("pliki-dla-studentow/cbc.bin", "rb") as f:
        szyf = f.read()

    zad = []
    for off in range(0, len(szyf), CHUNK):
        porc = szyf[off:off + CHUNK]
        if off == 0:
            ivp = IV
        else:
            ivp = szyf[off - 16:off]
        zad.append((porc, ivp))

    with ProcessPoolExecutor(max_workers=4) as pool:
        wyn = list(pool.map(deszyfrujPorcje, zad))

    tekst = usunPadding(b"".join(wyn))
    tsek = deszyfrujSek(szyf)
    print("identyczne:", tekst == tsek)

    sha = hashlib.sha256(tekst).hexdigest()
    linie = tekst.decode("utf-8").splitlines()

    print("dlugosc:", len(tekst))
    print("sha256 (16):", sha[:16])
    print("sha256:", sha)
    print("ostatni wiersz:", linie[-1])