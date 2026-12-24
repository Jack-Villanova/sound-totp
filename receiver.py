import time
import hashlib
import hmac
import struct
import base64
import numpy as np
import sounddevice as sd
from transmitter import return_NOTE_DURATION

print("Sound TOTP (Sound Time-Based One Time Password)")
time_step = 15
length = 18 # number of digits typically 6 
bit_mask = 0x7FFFFFFFFFFFFFFF

SAMPLE_RATE = 44100
TONE_DURATION = 0.3  # Seconds per digit
GAP_DURATION = 0   # Silence gap to prevent echo bleed

FREQ_MAP = {
    '0': 587.33,   # D5
    '1': 659.25,   # E5
    '2': 783.99,   # G5
    '3': 880.00,   # A5
    '4': 1046.50,  # C6
    '5': 1174.66,  # D6
    '6': 1318.51,  # E6
    '7': 1567.98,  # G6
    '8': 1760.00,  # A6
    '9': 2093.00,  # C7
}

def generate_TOTP_RFC4226(secret: str):
    print("hello world")
  
    # 1. Decode the Base32 secret key (pad if necessary)
    secret = secret.upper().replace(" ", "")
    missing_padding = len(secret) % 8
    if missing_padding:
        secret += "=" * (8 - missing_padding)
    key = base64.b32decode(secret)
   
    # 2. Calculate the current time counter (8-byte big-endian unsigned int)
    stopwatch = int(time.time()) // time_step
    stopwatch_bytes = struct.pack(">Q", stopwatch)

    # 3. Generate HMAC-SHA512 hash
    hmac_hash = hmac.new(key, stopwatch_bytes, hashlib.sha512).digest()
    print(f"HMAC HASH {hmac_hash}")

    # 4. Dynamic truncation (RFC 4226)
    offset = hmac_hash[-1] & 0x0F
    binary = struct.unpack(">Q", hmac_hash[offset : offset + 8])[0] & 0x7FFFFFFFFFFFFFFF # 63 bit mask

    # 5. Mod 10 to the power of length to get the exact number of digits
    otp = binary % (10**length)
    return str(otp).zfill(length) # leading zeros (Ex. 00xxxx) get dropped and must be added back in to hit the length


def verify_totp(
    token: str, secret: str, window: int = 1) -> bool:
    # Check current, previous, and next time windows to account for clock drift
    current_time = int(time.time())
    for offset in range(-window, window + 1):
        test_counter = (current_time // time_step) + offset
        # Temporarily calculate for the shifted counter
        secret_clean = secret.upper().replace(" ", "")
        secret_clean += "=" * ((8 - len(secret_clean) % 8) % 8)
        key = base64.b32decode(secret_clean)

        hmac_hash = hmac.new(key, struct.pack(">Q", test_counter), hashlib.sha512).digest()

        dyn_offset = hmac_hash[-1] & 0x0F
        binary = (struct.unpack(">Q", hmac_hash[dyn_offset : dyn_offset + 8])[0] & 0x7FFFFFFFFFFFFFFF)
        expected_token = str(binary % (10**length)).zfill(length)

        # Use compare_digest to prevent timing attacks
        if hmac.compare_digest(token, expected_token):
            return True
    return False

CHUNK_SIZE = 4096        # Larger window (~93ms) for sharper pitch accuracy on musical notes
AMPLITUDE_THRESH = 15    # Adjust based on mic volume (print peak_amp to tune)
EXPECTED_DIGITS = length # Stop automatically after receiving 6 TOTP digits
SILENCE_TIMEOUT = 1.5    # Or stop if silence lasts 1.5s after receiving at least 1 digit

MIN_VALID_FREQ = min(FREQ_MAP.values()) - 30
MAX_VALID_FREQ = max(FREQ_MAP.values()) + 30

from typing import Optional

def match_frequency(detected_freq, tolerance=25.0):
    best_symbol = None
    smallest_diff = float("inf")

    for symbol, target_freq in FREQ_MAP.items():
        diff = abs(detected_freq - float(target_freq))
        if diff <= tolerance and diff < smallest_diff:
            smallest_diff = diff
            best_symbol = symbol

    return best_symbol

def _flush_symbol(
    symbol: str, start_time: float, end_time: float, decoded_digits: list
) -> None:
    """Calculates how many slots `symbol` was held and appends them."""
    elapsed = end_time - start_time
    count = max(1, round(elapsed / return_NOTE_DURATION()))
    decoded_digits.extend([symbol] * count)
    print(
        f" -> Flushed {symbol} x{count} (held {elapsed:.3f}s)",
        flush=True,
    )


def listen_for_code():
    decoded_digits = []
    active_symbol = None
    active_start_time = None
    last_sound_time = None

    fft_window = np.hanning(CHUNK_SIZE)

    print("Listening for musical code...", flush=True)
    with sd.InputStream(
        samplerate=SAMPLE_RATE, channels=1, blocksize=CHUNK_SIZE
    ) as stream:
        while True:
            data, _ = stream.read(CHUNK_SIZE)
            samples = data[:, 0]

            windowed_samples = samples * fft_window
            fft_spectrum = np.abs(np.fft.rfft(windowed_samples))
            freqs = np.fft.rfftfreq(len(windowed_samples), 1.0 / SAMPLE_RATE)

            valid_band = (freqs >= MIN_VALID_FREQ) & (freqs <= MAX_VALID_FREQ)
            filtered_spectrum = np.where(valid_band, fft_spectrum, 0)

            peak_idx = np.argmax(filtered_spectrum)
            peak_amp = filtered_spectrum[peak_idx]
            peak_freq = freqs[peak_idx]
            now = time.time()

            # 1. Silence detected: flush whatever note just finished
            if peak_amp < AMPLITUDE_THRESH:
                if active_symbol is not None and active_start_time is not None:
                    _flush_symbol(
                        active_symbol, active_start_time, now, decoded_digits
                    )
                    active_symbol = None
                    active_start_time = None

                if len(decoded_digits) >= EXPECTED_DIGITS:
                    code = "".join(decoded_digits[:EXPECTED_DIGITS])
                    print(f"\n[Complete] Decoded Code: {code}", flush=True)
                    print(
                        f"Verification from Receiver: {verify_totp(code, secret)}",
                        flush=True,
                    )
                    break

                if (
                    decoded_digits
                    and last_sound_time
                    and (now - last_sound_time > SILENCE_TIMEOUT)
                ):
                    print(
                        f"\n[Timeout] Partial Code: {''.join(decoded_digits)}",
                        flush=True,
                    )
                    break
                continue

            last_sound_time = now
            symbol = match_frequency(peak_freq)
            if not symbol:
                continue

            # 2. First note of transmission
            if active_symbol is None:
                active_symbol = symbol
                active_start_time = now

            # 3. Frequency changed -> flush old note's timer and start new timer
            elif symbol != active_symbol:
                if active_symbol is not None and active_start_time is not None:
                    _flush_symbol(
                        active_symbol, active_start_time, now, decoded_digits
                    )
                active_symbol = symbol
                active_start_time = now

                if len(decoded_digits) >= EXPECTED_DIGITS:
                    code = "".join(decoded_digits[:EXPECTED_DIGITS])
                    print(f"\n[Complete] Decoded Code: {code}", flush=True)
                    print(
                        f"Verification from Receiver: {verify_totp(code, secret)}",
                        flush=True,
                    )
                    break

                    

if __name__ == "__main__":
    # Standard 16-character Base32 secret
    secret = "JBSWY3DPEHPK3PXP"

    code = generate_TOTP_RFC4226(secret)
    remaining = 30 - (int(time.time()) % 30)

    print(f"Current TOTP: {code} (expires in {remaining}s)")
    listen_for_code()
    print(f"Verification: {verify_totp(code, secret)}")
