# RFID Frame Analysis with RC522 and Arduino

Reads the UID of a MIFARE Classic card with an RC522 module and prints the anti-collision frame on the serial port, byte by byte and bit by bit. A Python script for an RTL-SDR that looks for 13.56 MHz bursts is included as an experiment.

## What it does

- Detects ISO/IEC 14443A cards
- Prints the UID as bytes and as bits
- Computes the BCC (the XOR of the UID bytes)
- Shows the parts of the frame one after the other
- `tools/nfc_detect.py` watches 13.56 MHz with an RTL-SDR and prints a rough bit and hex dump of the bursts it finds

## Hardware

| Part | Qty | Note |
|---|---|---|
| Arduino Uno or Nano | 1 | Any ATmega328 board |
| RC522 RFID module | 1 | MFRC522 chip, runs at 3.3 V |
| MIFARE Classic 1K card | 1 | Or another 13.56 MHz card |
| RTL-SDR dongle | 1 | Only for the Python script |

## Wiring

| Arduino pin | Goes to |
|---|---|
| D10 | RC522 SDA (SS) |
| D13 | RC522 SCK |
| D11 | RC522 MOSI |
| D12 | RC522 MISO |
| D9 | RC522 RST |
| 3.3V and GND | RC522 power. Do not use 5 V |

![Wiring](docs/wiring.png)

## Libraries

- [MFRC522](https://github.com/miguelbalboa/rfid) for the sketch
- `numpy` and `pyrtlsdr` for the Python script

## Build and upload

1. Install MFRC522 with the Arduino Library Manager.
2. Open `firmware/rfid_uid_catcher/rfid_uid_catcher.ino`, pick your board and port, and upload.

The serial monitor runs at 115200 baud.

For the script:

    pip install numpy pyrtlsdr
    python3 tools/nfc_detect.py

## Usage

Hold a card to the reader. The serial port shows the frame. The labels are printed in Turkish.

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

The parts of the frame:

- **Command byte `0x93`** The anti-collision command
- **UID** The identifier of the card, 4, 7 or 10 bytes
- **BCC** The XOR of the UID bytes
- **CRC_A** The checksum, computed inside the MFRC522 and not visible to the sketch

## Notes

- The MFRC522 can also write. This project does not, on purpose. Writing to a MIFARE Classic card is permanent, and wrong access bits or keys can lock a card for good. Try such things only with blank cards.
- The Python script is a rough experiment. It finds bursts by their strength and does not decode the protocol.

## Responsible use

This is an educational project. Capture, read or replay only signals, cards and devices that are yours or that you have permission to test. Radio rules differ from country to country, and following them is up to you.

## License

MIT. See [LICENSE](LICENSE).

## Contact

Schematrix, independent electronics design studio.

- Email: theindustriesofengineering@gmail.com
- Instagram: https://www.instagram.com/schematrix.io/
- YouTube: https://www.youtube.com/@schematrix
- TikTok: https://www.tiktok.com/@schematrix
- Patreon: https://www.patreon.com/c/schematrix
- Buy Me a Coffee: https://buymeacoffee.com/schematrix

Issues and pull requests are welcome.
