import os
import time
import hashlib
import statistics
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KEY = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")
CHUNK = 65536

def rozgrzej(x):
    return x * x

def szyfrujPorcje(zad):
    porc, bstrt = zad
    licz = NONCE + bstrt.to_bytes(8, "big")
    ciph = Cipher(algorithms.AES(KEY), modes.CTR(licz))
    enc = ciph.encryptor()
    return enc.update(porc) + enc.finalize()

def szyfrujSek(dane):
    licz = NONCE + (0).to_bytes(8, "big")
    ciph = Cipher(algorithms.AES(KEY), modes.CTR(licz))
    enc = ciph.encryptor()
    return enc.update(dane) + enc.finalize()

def szyfrujWPuli(pool, dane, rporc):
    zad = []
    for off in range(0, len(dane), rporc):
        zad.append((dane[off:off + rporc], off // 16))
    wyn = list(pool.map(szyfrujPorcje, zad))
    return b"".join(wyn)

if __name__ == "__main__":
    with open("pliki-dla-studentow/dane.bin", "rb") as f:
        dplik = f.read()

    with ProcessPoolExecutor(max_workers=4) as pool:
        wplik = szyfrujWPuli(pool, dplik, CHUNK)

    wsek = szyfrujSek(dplik)
    sha = hashlib.sha256(wplik).hexdigest()

    bloki = set()
    for i in range(0, len(wplik), 16):
        bloki.add(wplik[i:i + 16])

    print("identyczne:", wplik == wsek)
    print("sha256 (16):", sha[:16])
    print("sha256:", sha)
    print("rozne bloki:", len(bloki))

    r8m = 8 * 1024 * 1024
    bufor = os.urandom(r8m)
    wzor = szyfrujSek(bufor)

    csek = []
    for _ in range(3):
        t0 = time.perf_counter()
        wyn = szyfrujSek(bufor)
        t1 = time.perf_counter()
        csek.append(t1 - t0)

    meds = statistics.median(csek)
    przs = (r8m / 1048576) / meds

    print("rdzenie:", os.cpu_count())
    print("porcja:", CHUNK)
    print(f"sekwencyjnie: {meds:.5f} s | {przs:.2f} MiB/s | zgodne: {wyn == wzor}")

    for n in [1, 4]:
        cprz = []
        with ProcessPoolExecutor(max_workers=n) as pool:
            list(pool.map(rozgrzej, range(n)))
            for _ in range(3):
                t0 = time.perf_counter()
                wynp = szyfrujWPuli(pool, bufor, CHUNK)
                t1 = time.perf_counter()
                cprz.append(t1 - t0)

        medp = statistics.median(cprz)
        przp = (r8m / 1048576) / medp

        ccal = []
        for _ in range(3):
            t0 = time.perf_counter()
            with ProcessPoolExecutor(max_workers=n) as pool:
                list(pool.map(rozgrzej, range(n)))
                wync = szyfrujWPuli(pool, bufor, CHUNK)
            t1 = time.perf_counter()
            ccal.append(t1 - t0)

        medc = statistics.median(ccal)
        przc = (r8m / 1048576) / medc

        print(f"pula {n} przetwarzanie: {medp:.5f} s | {przp:.2f} MiB/s | zgodne: {wynp == wzor}")
        print(f"pula {n} calosc: {medc:.5f} s | {przc:.2f} MiB/s | zgodne: {wync == wzor}")