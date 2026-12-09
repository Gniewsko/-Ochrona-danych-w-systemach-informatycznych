import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
CHUNK = 65536

def szyfrujPorcje(porc):
    ciph = Cipher(algorithms.AES(KEY), modes.ECB())
    enc = ciph.encryptor()
    return enc.update(porc) + enc.finalize()

def szyfrujSek(dane):
    ciph = Cipher(algorithms.AES(KEY), modes.ECB())
    enc = ciph.encryptor()
    return enc.update(dane) + enc.finalize()

if __name__ == "__main__":
    with open("pliki-dla-studentow/dane.bin", "rb") as f:
        dane = f.read()

    porc = []
    for i in range(0, len(dane), CHUNK):
        porc.append(dane[i:i + CHUNK])

    with ProcessPoolExecutor(max_workers=4) as pool:
        wyn = list(pool.map(szyfrujPorcje, porc))
    szyf = b"".join(wyn)

    sek = szyfrujSek(dane)
    print("identyczne:", szyf == sek)

    sha = hashlib.sha256(szyf).hexdigest()
    bloki = set()
    for i in range(0, len(szyf), 16):
        bloki.add(szyf[i:i + 16])

    print("sha256 (16):", sha[:16])
    print("sha256:", sha)
    print("rozne bloki:", len(bloki))