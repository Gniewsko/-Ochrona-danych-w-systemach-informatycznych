# Raport Laboratorium 10 Szyfrowanie rownolegle

## Zadanie 1 ECB rownolegle

W pliku zad1.py podzielilem dane.bin na porcje po 64 KiB (65536 B), zaszyfrowalem je w puli 4 procesow algorytmem AES-256-ECB bez dopelnienia i zlaczylem wyniki. Nastepnie porownalem otrzymany szyfrogram z szyfrowaniem sekwencyjnym

Wyniki:
- Porownanie bajt po bajcie: identyczne (True)
- SHA-256 kryptogramu (16 znakow): `393bf238029cfbf8` (pelny: `393bf238029cfbf8f00589c51daf34d6b1e18fe00a06f93780113394dce39585`)
- Liczba roznych blokow 16 B: 32768 (na 65536 wszystkich blokow)

Wyjasnienie:
Tryb ECB mozna zrownoleglic, poniewaz kazdy blok 16 B jest szyfrowany osobno i nie zalezy od innych blokow, natomiast mniejsza liczba roznych blokow (32768 zamiast 65536) ujawnia, ze w pliku wejsciowym powtarzaly sie identyczne bloki danych, ktore ECB szyfruje dokladnie tak samo

Konsola i logi z zadania 1:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab10> python zad1.py
identyczne: True
sha256 (16): 393bf238029cfbf8
sha256: 393bf238029cfbf8f00589c51daf34d6b1e18fe00a06f93780113394dce39585
rozne bloki: 32768
```

## Zadanie 2 CBC rownolegle deszyfrowanie

W pliku zad2.py podzielilem szyfrogram cbc.bin na porcje po 64 KiB i odszyfrowalem je w puli 4 procesow, przekazujac pierwszej porcji IV z zadania, a kazdej kolejnej ostatnie 16 bajtow poprzedniej porcji szyfrogramu. Po polaczeniu wynikow usunalem dopelnienie PKCS#7 jeden raz na koncu

Wyniki:
- Porownanie z wersja sekwencyjna: identyczne (True)
- Dlugosc tekstu w bajtach: 1359846
- SHA-256 tekstu (16 znakow): `829b2726e1c41c53` (pelny: `829b2726e1c41c53e4c3a27448dc03382db39fd4a443c8a087f85b71807cfd76`)
- Ostatni wiersz tekstu: `Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.`

Wyjasnienie:
Szyfrowania CBC nie da sie zrownoleglic, poniewaz szyfrowanie bloku Ci wymaga wczesniejszego obliczenia poprzedniego bloku szyfrogramu Ci-1, natomiast deszyfrowanie mozna zrownoleglic, bo wszystkie bloki szyfrogramu sa juz dostepne na wejsciu i kazdy blok zalezy tylko od dwoch sasiednich blokow szyfrogramu.

Konsola i logi z zadania 2:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab10> python zad2.py
identyczne: True
dlugosc: 1359846
sha256 (16): 829b2726e1c41c53
sha256: 829b2726e1c41c53e4c3a27448dc03382db39fd4a443c8a087f85b71807cfd76
ostatni wiersz: Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.
```

## Zadanie 3 CTR i uczciwy pomiar

W pliku zad3.py sprawdzilem poprawnosc szyfrowania AES-256-CTR na pliku dane.bin w puli 4 procesow, ustawiajac licznik kazdej porcji na offset // 16. Nastepnie wygenerowalem w pamieci bufor 8 MiB losowych danych i zmierzylem mediane z 3 powtorzen dla wersji sekwencyjnej oraz puli 1 i 4 procesow przy porcji 65536 B (64 KiB)

Wyniki dla dane.bin (krok 1):
- Porownanie z wersja sekwencyjna: identyczne (True)
- SHA-256 kryptogramu (16 znakow): `49a720d2ee1b6680` (pelny: `49a720d2ee1b6680e57d1ee4154b1412994e1e1be11793dc241447c0e698d327`)
- Liczba roznych blokow 16 B: 65536

Parametry srodowiska i pomiaru:
- Jezyk i pula: Python 3, pula procesow (`concurrent.futures.ProcessPoolExecutor`)
- Liczba rdzeni procesora: 4
- Rozmiar porcji: 65536 B (64 KiB)

Tabela czasow dla 8 MiB (mediana z 3 prob):

| Wariant | Mediana czasu [s] | Przepustowosc [MiB/s] | Zgodnosc z sekwencyjnym |
| --- | --- | --- | --- |
| Sekwencyjnie | 0.00419 | 1907.35 | wzorzec |
| Pula 1 proces (przetwarzanie) | 0.06448 | 124.08 | True |
| Pula 1 proces (calosc) | 0.24184 | 33.08 | True |
| Pula 4 procesy (przetwarzanie) | 0.08411 | 95.11 | True |
| Pula 4 procesy (calosc) | 0.40509 | 19.75 | True |

Wyjasnienie:
Rownoleglosc oplaca sie dopiero wtedy, gdy czas samych obliczen na porcjach jest znacznie wiekszy niz narzut na obsluge pracownikow, natomiast w moim pomiarze ograniczylo ja uruchamianie procesow, kopiowanie danych miedzy nimi i laczenie wynikow, ktore trwalo wielokrotnie dluzej niz samo sprzetowo wspomagane szyfrowanie AES

Konsola i logi z zadania 3:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab10> python zad3.py
identyczne: True
sha256 (16): 49a720d2ee1b6680
sha256: 49a720d2ee1b6680e57d1ee4154b1412994e1e1be11793dc241447c0e698d327
rozne bloki: 65536
rdzenie: 4
porcja: 65536
sekwencyjnie: 0.00419 s | 1907.35 MiB/s | zgodne: True
pula 1 przetwarzanie: 0.06448 s | 124.08 MiB/s | zgodne: True
pula 1 calosc: 0.24184 s | 33.08 MiB/s | zgodne: True
pula 4 przetwarzanie: 0.08411 s | 95.11 MiB/s | zgodne: True
pula 4 calosc: 0.40509 s | 19.75 MiB/s | zgodne: True
```