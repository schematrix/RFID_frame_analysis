#!/usr/bin/env python3
# Basit 13.56 MHz NFC/RC522 "frame" tespit ve kaba bit/hex dökümü.
# Terminalde çalıştır:  python nfc_sniff_13m56.py

import time
import numpy as np
from rtlsdr import RtlSdr

# ---- parametreler ----
FC        = 13.56e6      # merkez frekans (Hz)
SR        = 1.0e6        # örnekleme (Hz) -> 106 kbps için ~9-10 örn/simge iyi
GAIN      = 25           # dB (çok yüksekse taşma yapar; 15-35 arası dene)
CHUNK     = 16384        # okuma bloğu (örnek)
MA_N      = 16           # envelope için hareketli ortalama pencere uzunluğu
TH_K      = 3.0          # eşik = ortalama + TH_K*std (gürültüye göre ayarla)
MIN_GAP   = 0.002        # burst arası minimum boşluk (s) (2 ms)
MIN_LEN   = 200e-6       # minimum burst süresi (s) (200 µs) - çok kısalar çöp
SYM_RATE  = 106e3        # varsayılan sembol hızı (ISO14443-A)
SHOW_HEX  = True

def envelope_mag(iq: np.ndarray, ma_n: int) -> np.ndarray:
    # zarf: |IQ| -> hareketli ortalama ile pürüzsüzle
    env = np.abs(iq)
    if ma_n > 1:
        # yastık kenarları için 'valid' değil 'same' kullan, basitçe düzle
        kernel = np.ones(ma_n) / ma_n
        env = np.convolve(env, kernel, mode='same')
    return env

def detect_bursts(env: np.ndarray, sr: float, state):
    """
    env: envelope
    state: dict with running baseline stats
    döner: [(start_idx, end_idx), ...] local indexlerle
    """
    # basit adaptif eşik
    mu  = np.mean(env)
    sig = np.std(env) + 1e-12
    th  = mu + TH_K * sig

    # ardışık eşik üstü segmentleri bul
    above = env > th
    bursts = []
    i = 0
    n = len(env)
    while i < n:
        if above[i]:
            s = i
            while i < n and above[i]:
                i += 1
            e = i
            dur = (e - s) / sr
            if dur >= MIN_LEN:
                # yakındaki patlamaları birleştir (gap kısa ise)
                if bursts and (s - bursts[-1][1]) / sr < MIN_GAP:
                    bursts[-1] = (bursts[-1][0], e)
                else:
                    bursts.append((s, e))
        else:
            i += 1
    state['th'] = th
    state['mu'] = mu
    state['sig'] = sig
    return bursts

def slice_bits(env_seg: np.ndarray, sr: float, sym_rate: float):
    """
    çok kaba örnekleyici: sabit sembol hızıyla env'yi normalize edip
    her sembolde 'yüksek mi düşük mü' diye 1/0 üretir.
    """
    sym_samps = max(2, int(round(sr / sym_rate)))  # ~9-10 iyi
    # yeniden örnekleme: her sym_samps'ta bir örnek al
    L = len(env_seg)
    k = L // sym_samps
    if k < 8:
        return []  # çok kısa
    samples = env_seg[:k*sym_samps].reshape(k, sym_samps).mean(axis=1)
    # dinamik eşik: medyan
    thr = np.median(samples)
    bits = (samples > thr).astype(np.uint8).tolist()
    # bitleri biraz sadeleştir (run-length kısa gürültüleri temizle)
    # 3'ten kısa salınımları komşuya yapıştır
    cleaned = []
    run_v = bits[0]
    run_c = 0
    tmp = []
    for b in bits:
        if b == run_v:
            run_c += 1
        else:
            tmp.append((run_v, run_c))
            run_v, run_c = b, 1
    tmp.append((run_v, run_c))
    # kısa koşuları birleştir
    merged = []
    for v, c in tmp:
        if merged and c <= 2:
            mv, mc = merged[-1]
            merged[-1] = (mv, mc + c)  # komşuyla birleştir
        else:
            merged.append((v, c))
    # tekrar örnekle
    for v, c in merged:
        cleaned += [v]*c
    return cleaned

def bits_to_hex(bits):
    if not bits:
        return ""
    # uzunluğu 4'e yuvarla
    r = len(bits) % 8
    if r:
        bits = bits + [0]*(8 - r)
    by = []
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i+j]
        by.append(byte)
    return ' '.join(f"{b:02X}" for b in by)

def main():
    print("RTL-SDR ayarlanıyor...")
    sdr = RtlSdr()
    sdr.sample_rate = SR
    sdr.center_freq = FC
    sdr.gain = GAIN

    print(f"Dinleme başladı: {FC/1e6:.5f} MHz, sr={SR/1e6:.2f} Msps, gain={sdr.gain} dB")
    print("İpucu: RC522 antenini SDR antenine 1–2 cm yaklaştır, kartı okut. Ctrl+C ile çıkış.")

    state = {}
    t0 = time.time()
    try:
        carry = np.empty(0, dtype=np.complex64)
        while True:
            iq = sdr.read_samples(CHUNK).astype(np.complex64)
            iq = np.concatenate([carry, iq])
            # envelope
            env = envelope_mag(iq, MA_N)
            # burst tespiti
            bursts = detect_bursts(env, SR, state)

            # her burst için bit/hex dene
            for (s, e) in bursts:
                seg = env[s:e]
                bits = slice_bits(seg, SR, SYM_RATE)
                ts = time.strftime("%H:%M:%S")
                if bits:
                    hx = bits_to_hex(bits) if SHOW_HEX else ""
                    print(f"\n[{ts}] FRAME  len_bits={len(bits)}  mu={state['mu']:.3e} th={state['th']:.3e}  -> {hx}")
                else:
                    print(f"\n[{ts}] FRAME  (kısa/zayıf)  mu={state['mu']:.3e} th={state['th']:.3e}")

            # blok sınırında kesilen patlamaları kaçırmamak için biraz taşı
            # son 10 ms'lik kısmı taşı (SR * 0.01)
            keep = int(SR * 0.01)
            if keep > len(iq):
                keep = len(iq)
            carry = iq[-keep:]

            # canlı durum satırı
            if int(time.time() - t0) % 1 == 0:
                msg = f"\rP~{10*np.log10(np.mean(np.abs(iq)**2)+1e-20):6.1f} dB  μ={state.get('mu',0):.2e} σ={state.get('sig',0):.2e} TH={state.get('th',0):.2e}"
                print(msg, end="")
    except KeyboardInterrupt:
        print("\nÇıkılıyor...")
    finally:
        sdr.close()

if __name__ == "__main__":
    main()

