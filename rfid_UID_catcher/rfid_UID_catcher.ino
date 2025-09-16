#include <SPI.h>
#include <MFRC522.h>

#define RST_PIN 9
#define SS_PIN 10

MFRC522 rfid(SS_PIN, RST_PIN);

void setup() {
  Serial.begin(115200);
  SPI.begin();
  rfid.PCD_Init();
  delay(1000);
  Serial.println("RC522 RFID Okuyucu Hazır");
}

void loop() {
  // Yeni kart bekleniyor
  if (!rfid.PICC_IsNewCardPresent() || !rfid.PICC_ReadCardSerial()) return;

  Serial.println("\n=== RFID Frame Detayları ===");

  // Frame başlangıcı
  Serial.print("[Start Bit] ");
  Serial.println("1");

  // Komut baytı (Anti-Collision → 0x93)
  Serial.print("[Command] ");
  Serial.println("0x93");

  // UID verisi
  Serial.print("[UID - 4 Byte] ");
  for (byte i = 0; i < rfid.uid.size; i++) {
    Serial.print("0x");
    if (rfid.uid.uidByte[i] < 0x10) Serial.print("0");
    Serial.print(rfid.uid.uidByte[i], HEX);
    Serial.print(" ");
  }
  Serial.println();

  // UID'yi bit bit göster
  Serial.println("[UID - Bit Düzeyi]");
  for (byte i = 0; i < rfid.uid.size; i++) {
    byte currentByte = rfid.uid.uidByte[i];
    Serial.print("Byte ");
    Serial.print(i);
    Serial.print(": ");
    for (int b = 7; b >= 0; b--) {
      Serial.print(bitRead(currentByte, b));
    }
    Serial.println();
  }

  // BCC (XOR ile kontrol)
  byte bcc = 0;
  for (byte i = 0; i < rfid.uid.size; i++) {
    bcc ^= rfid.uid.uidByte[i];
  }
  Serial.print("[BCC - XOR]: 0x");
  Serial.println(bcc, HEX);

  // CRC (RFID çerçevesinde normalde kart tarafından hesaplanır)
  // Not: RC522 bunu donanımsal olarak işler, burada sadece simule edilebilir
  Serial.println("[CRC_A] (Atlanıyor - donanımsal hesaplanır)");

  // Kart işlemi bitti, iletişimi kapat
  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();

  delay(1000);
}
