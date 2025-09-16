# RFID Kart Frame Analizi (RC522 + Arduino)

Bu proje, RC522 RFID okuyucu modülü (MFRC522 entegresi) kullanılarak MIFARE Classic kartlardan UID verisinin okunması, alınan verinin terminalde hem bayt hem de bit düzeyinde analiz edilmesi amacıyla geliştirilmiştir.

## Donanım Gereksinimleri

- RC522 RFID okuyucu (MFRC522 entegresi)
- MIFARE Classic 1K RFID kart (herhangi bir 13.56mhz kart)
- ATmega328 tabanlı Arduino (Uno, Nano, vb.)
- USB – UART bağlantısı
- Bilgisayar (Windows, Linux, macOS)

## Yazılım Gereksinimleri

- Arduino IDE
- Serial terminal programı (PuTTY, minicom, miniterm veya arduino seri port vs.)
- [MFRC522 Arduino Kütüphanesi]

## Özellikler

- ISO/IEC 14443A uyumlu kart algılama
- Kart UID’sinin bayt ve bit düzeyinde gösterimi
- BCC (Block Check Character) hesaplama (XOR ile)
- CRC_A notu (donanımsal olarak RC522 tarafından hesaplanır)
- RFID frame yapısının adım adım terminalde gösterimi

## Örnek Seri Port Çıktısı

=== RFID Frame Detayları ===
[Start Bit] 1
[Command] 0x93
[UID - 4 Byte] 0x04 0xA7 0x22 0x5F
[UID - Bit Düzeyi]
Byte 0: 00000100
Byte 1: 10100111
Byte 2: 00100010
Byte 3: 01011111
[BCC - XOR]: 0xFC
[CRC_A] (Atlanıyor - donanımsal hesaplanır)


## RFID Frame Yapısı

Aşağıdaki bileşenler RC522 tarafından okunan RFID frame’in parçalarıdır:

- **Komut Baytı (`0x93`)**: Anti-collision komutu
- **UID (4–7–10 bayt)**: Kartın benzersiz tanımlayıcı numarası
- **BCC**: UID baytlarının XOR toplamı
- **CRC_A**: Donanımsal hata kontrol kodu (görünmez, MFRC522 tarafından hesaplanır)

## Kod Dosyası

Tüm kaynak kod `.ino` klasöründe yer almaktadır:


## Yazma Özelliği Hakkında

MFRC522 sadece okuma değil, **yazma** da yapabilir.  
MIFARE Classic kartlardaki belirli bloklara veri yazılabilir, ancak:

- Yazma işlemi kalıcıdır.
- Yanlış yazım durumunda kart tamamen kilitlenebilir.
- Erişim anahtarları ve kontrol bitleri yanlış yapılandırılırsa kart kullanılamaz hâle gelir.

Bu nedenle yalnızca test amaçlı **boş veya klon kartlar** kullanılması önerilir.

## Yasal Uyarı

Bu proje yalnızca teknik test ve eğitim amaçlıdır.

Başkalarına ait RFID kartlara izinsiz erişim, veri okuma, yazma, kopyalama veya değiştirme gibi işlemler, yürürlükteki yasa ve yönetmeliklere göre suç teşkil edebilir.

Lütfen tüm uygulamaları yalnızca size ait olan kartlarla, boş proximity kartları işleyerek, etik ve yasal sınırlar içinde gerçekleştiriniz.  
Yasal sorumluluk tümüyle kullanıcıya aittir.

## Teşekkür & Lisans


Email: theindustriesofengineering@gmail.com  
Instagram: https://www.instagram.com/schematrix.io/  
YouTube: https://www.youtube.com/@schematrix  
TikTok: https://www.tiktok.com/@schematrix  
Patreon: https://www.patreon.com/c/schematrix  
Buy Me a Coffee: https://buymeacoffee.com/schematrix  

Feel free to open issues or contribute to this repository!

