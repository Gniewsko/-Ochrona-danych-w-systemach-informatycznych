# Raport Laboratorium 9 CA, TLS i mTLS

## Zadanie 1 Lokalny urzad certyfikacji

Polecenia OpenSSL (bez hasel) oraz pliki rozszerzen serwer.ext i klient.ext wrzucilem do repozytorium, opis jest w README.md

Wynik weryfikacji i dane z certyfikatu serwera:
- weryfikacja verify: serwer.crt: OK
- issuer: CN=Lab9 CA Gniewsko
- subject: CN=localhost
- SAN: DNS:localhost
- EKU: TLS Web Server Authentication (serverAuth)

Wyjasnienie znaczenia CA:FALSE:
Flaga CA:FALSE oznacza zwykly certyfikat koncowy, dzieki czemu kluczem prywatnym serwera nie da sie podpisywac kolejnych certyfikatow w imieniu CA

Konsola i logi z zadania 1:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslserver serwer.crt
serwer.crt: OK

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose run --rm narzedzia x509 -in serwer.crt -noout -text
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            0a:12:6f:45:cc:f5:08:6c:b4:77:1d:c0:69:96:31:bd:c0:bc:52:e0
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: CN=Lab9 CA Gniewsko
        Validity
            Not Before: Dec  2 11:57:31 2026 GMT
            Not After : Jan  1 11:57:31 2027 GMT
        Subject: CN=localhost
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                ASN1 OID: prime256v1
                NIST CURVE: P-256
        X509v3 extensions:
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Extended Key Usage:
                TLS Web Server Authentication
            X509v3 Subject Alternative Name:
                DNS:localhost
```

## Zadanie 2 HTTPS w Apache

W tls.conf ustawilem nasluch na 8443, wlaczylem SSLEngine, podalem certyfikat i klucz serwera z /pki, ograniczylem protokoly do TLS 1.2 i 1.3 i dodalem logowanie w formacie tls

Wyniki trzech prob curl:
- `--cacert /pki/ca.crt https://localhost:8443/`: kod HTTP 200, kod wyjscia 0 (wszystko dziala)
- `https://localhost:8443/`: kod HTTP 000, kod wyjscia 60 (unable to get local issuer certificate - klient nie zna mojego CA)
- `--cacert /pki/ca.crt https://127.0.0.1:8443/`: kod HTTP 000, kod wyjscia 60 (no alternative certificate subject name matches target IPv4 address '127.0.0.1' - w SAN jest tylko nazwa localhost, brakuje IP)

Wersja TLS i weryfikacja z openssl s_client:
- wynegocjowana wersja: TLSv1.3
- wynik weryfikacji: Verification: OK (Verified peername: localhost)

Wpis z logu serwera:
```text
web-1  | ::1 [02/Dec/2026:12:00:57 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE
```

Wyjasnienie weryfikacji po stronie klienta:
Oprocz samego podpisu zaufanego CA klient sprawdza jeszcze date waznosci certyfikatu, czy ma on odpowiednie przeznaczenie (serverAuth) oraz czy adres z URL zgadza sie z wpisem w polu SAN

Konsola i logi z zadania 2:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:8443/; echo "exit=$?"'
200nexit=0

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" https://localhost:8443/; echo "exit=$?"'
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
000nexit=60

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://127.0.0.1:8443/; echo "exit=$?"'
curl: (60) SSL: no alternative certificate subject name matches target IPv4 address '127.0.0.1'
000nexit=60

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"
Connecting to ::1
Can't use SSL_get_servername
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=localhost
Hash used: SHA256
Signature type: ecdsa_secp256r1_sha256
Verification: OK
Verified peername: localhost
Negotiated TLS1.3 group: X25519MLKEM768
DONE
```

## Zadanie 3 Wzajemne uwierzytelnienie mTLS

Wystawilem certyfikat klienta klient.crt (CN=student-Gniewsko, clientAuth, verify zwrocilo klient.crt: OK), a w tls.conf dopisalem drugi VirtualHost na port 9443 z DocumentRoot /usr/local/apache2/htdocs-mtls i wymuszeniem certyfikatu klienta podpisanego przez moje CA (SSLVerifyClient require)

Wyniki trzech prob do `https://localhost:9443/`:
- bez certyfikatu klienta: kod HTTP 000, kod wyjscia 56 (tlsv13 alert certificate required - serwer odrzucil polaczenie przez brak certyfikatu)
- z `--cert /pki/klient.crt --key /pki/klient.key`: kod HTTP 200, kod wyjscia 0 (poprawne polaczenie mTLS)
- z `--cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key`: kod HTTP 000, kod wyjscia 56 (tlsv1 alert unknown ca - certyfikat podpisany przez obce CA)

Wpisy z logu serwera (udane uwierzytelnienie i odrzucenia):
```text
web-1  | [Wed Dec 02 12:11:53.164550 2026] [ssl:info] [pid 11:tid 63] SSL Library Error: error:0A0000C7:SSL routines::peer did not return a certificate -- No CAs known to server for verification?
web-1  | ::1 [02/Dec/2026:12:12:00 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="student-Gniewsko" weryfikacja=SUCCESS
web-1  | [Wed Dec 02 12:12:06.947305 2026] [ssl:info] [pid 11:tid 79] [client ::1:50798] AH02276: Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne) / serial: 73DE64320ABDCEA8E25AC55B22D42E1E51399E6B / notbefore: Nov  2 17:55:34 2026 GMT / notafter: Oct 30 17:55:34 2036 GMT]
```

Wyjasnienie roznicy miedzy uwierzytelnieniem a autoryzacja:
Poprawny certyfikat potwierdza tylko tozsamosc klienta (uwierzytelnienie), ale sam w sobie nie daje jeszcze uprawnien do konkretnych plikow czy zasobow, bo o tym decyduja osobne reguly autoryzacji na serwerze

Konsola i logi z zadania 3:
```text
PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslclient klient.crt
klient.crt: OK

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:9443/; echo "exit=$?"'
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A00045C:SSL routines::tlsv13 alert certificate required, errno 0
000nexit=56

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/klient.crt --key /pki/klient.key https://localhost:9443/; echo "exit=$?"'
200nexit=0

PS C:\Users\Gniewko\Desktop\Priad\tle\-Ochrona-danych-w-systemach-informatycznych\Lab9\pliki-dla-studentow> docker compose exec web sh -c 'curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key https://localhost:9443/; echo "exit=$?"'
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A000418:SSL routines::tlsv1 alert unknown ca, errno 0
000nexit=56
```