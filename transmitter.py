import time
import hashlib
import hmac
import struct
import base64
import numpy as np
import sounddevice as sd
import asyncio

print("Sound TOTP (Sound Time-Based One Time Password)")
time_step = 15
length = 18 # number of digits typically 6 
bit_mask = 0x7FFFFFFFFFFFFFFF

SAMPLE_RATE = 44100
TONE_DURATION = 0.3  # Seconds per digit
GAP_DURATION = 0   # Silence gap to prevent echo bleed
NOTE_DURATION = TONE_DURATION + GAP_DURATION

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

def return_NOTE_DURATION():
    return NOTE_DURATION

async def generate_TOTP_RFC4226(secret: str):
    print("hello world")

    remaining = 30 - (int(time.time()) % 30)
    if (not remaining >= 9):
        print(f"Please wait until a new code is generated. Code cannot be trasmitted under the current time limits: {remaining} seconds remaining . . .")
        await asyncio.sleep(remaining) # wait out the remaining unusable time until the 30 sec window is over, then continue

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

def make_tone(freq, duration, sample_rate=44100):
    # =========================================================================
    # STEP 1: CREATE THE TIME AXIS (t)
    # =========================================================================
    # np.linspace(start, stop, num_points, endpoint=False)
    # - 0: Start at 0 seconds.
    # - duration: End at the length of the note in seconds (e.g., 0.12s).
    # - int(sample_rate * duration): Total number of audio snapshots (samples).
    #   At 44,100 Hz (CD quality), a 0.12s note needs 5,292 individual numbers.
    # - endpoint=False: Prevents duplicating the exact end sample when looping.
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

    # =========================================================================
    # STEP 2: GENERATE THE WAVEFORM (TIMBRE / INSTRUMENT CHARACTER)
    # =========================================================================
    # Inside np.sin(2 * np.pi * freq * t):
    # - 2 * np.pi: One full circle/cycle in radians (6.28318...). Because
    #   np.sin() expects radians rather than degrees, 2*pi equals 1 full wave.
    # - freq: Frequency in Hertz (cycles per second). E.g., 440 means the wave
    #   completes 440 full up-and-down cycles every second.
    # - t: Our array of timestamps. Multiplying (2*pi * freq * t) calculates
    #   the exact angle of the wave at every single microsecond.
    # - np.sin(...): Converts those angles into smooth vertical speaker
    #   positions oscillating between -1.0 (pulled all the way in) and +1.0
    #   (pushed all the way out).

    # --- OPTION A: ADDITIVE SYNTHESIS (Current: Warm Bell / Electric Piano) ---
    # Leading numbers (1.0, 0.35, 0.15) are the VOLUME WEIGHTS of each layer.
    fundamental = 1.0 * (2.0 * ((freq * t) % 1.0) - 1.0)  # Sawtooth wave (1x frequency)
    octave_down = 0.25 * np.sin(
        2 * np.pi * (freq * 0.5) * t
    )  # 1 octave higher (2x freq)
    fifth_below = 0.25 * np.sin(
        2 * np.pi * (freq * .33) * t
    )  # Octave + fifth (3x freq)
    wave = fundamental + octave_down + fifth_below

    # --- OPTION B: ALTERNATIVE WAVEFORMS (Uncomment one to replace `wave`) ---
    # 1. SAWTOOTH WAVE (Buzzy, bright, synth brass/strings):
    #    `(freq * t) % 1.0` creates a ramp from 0.0 to 1.0 every cycle.
    #    Multiplying by 2 and subtracting 1 shifts the range to [-1.0, +1.0].
    # wave = 2.0 * ((freq * t) % 1.0) - 1.0

    # 2. SQUARE WAVE (Hollow, retro 8-bit Nintendo sound):
    #    np.sign() turns all positive sine values into +1.0 and negatives into -1.0.
    # wave = np.sign(np.sin(2 * np.pi * freq * t))

    # 3. TRIANGLE WAVE (Soft, flute-like, mellow):
    #    Uses arcsin(sin(...)) to turn rounded sine curves into straight zig-zags.
    # wave = (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * freq * t))

    # =========================================================================
    # STEP 3: NORMALIZE AMPLITUDE (PREVENT CLIPPING)
    # =========================================================================
    # Adding 1.0 + 0.35 + 0.15 pushes peak values past +1.0 (up to ~1.5).
    # Audio hardware clips anything above 1.0, causing harsh crackling.
    # - np.abs(wave): Flips negative numbers positive to measure pure distance.
    # - np.max(...): Finds the single loudest spike in the entire array.
    # - wave / ...: Scales every sample down proportionally so the loudest
    #   peak is guaranteed to equal exactly 1.0.
    wave = wave / np.max(np.abs(wave))

    # =========================================================================
    # STEP 4: SHAPE THE VOLUME ENVELOPE (ATTACK & DECAY)
    # =========================================================================
    # Without an envelope, the note starts and ends at full volume instantly,
    # causing a speaker "pop". An envelope acts like an automated volume knob.

    # --- ATTACK (Fade-in time) ---
    # - 0.005: Attack time in seconds (5 milliseconds).
    #   * Lower (0.002) = sharper, percussive click/pluck (marimba/guitar).
    #   * Higher (0.05) = slow, airy fade-in (violin/flute/pad).
    # - int(sample_rate * 0.005): Converts 5ms into an exact sample count (~220).
    attack_samples = int(sample_rate * TONE_DURATION)

    # Creates a straight line of volume multipliers going from 1 to .5.
    attack = np.linspace(1, .5, attack_samples)

    # --- DECAY (Fade-out curve) ---
    # - len(t) - attack_samples: Remaining samples left in the note after attack.
    # - np.linspace(0, 1, ...): A progress bar running from 0.0 (start of decay)
    #   to 1.0 (end of the note).
    # - -6.0: The DECAY STEEPNESS (e^-x curve).
    #   * More negative (-10.0) = super short, staccato percussive blip.
    #   * Less negative (-2.0) = long, ringing bell sustain.
    #   * Note: At x = -6.0, np.exp(-6.0) equals ~0.0024 (nearly silent), so
    #     the note naturally fades to zero right as the audio finishes.
    decay = np.exp(-6.0 * np.linspace(0, 1, len(t) - attack_samples))

    # Glues the rising `attack` array and falling `decay` array end-to-end
    # so `envelope` has the exact same length as `wave`.
    envelope = np.concatenate([attack, decay])

    # =========================================================================
    # STEP 5: APPLY VOLUME & FORMAT FOR AUDIO HARDWARE
    # =========================================================================
    # - wave * envelope: Multiplies each wave point by its volume curve point.
    # - * 0.6: Master volume (60%). Leaves headroom so laptop speakers don't rattle.
    # - .astype(np.float32): Converts Python's default 64-bit floats into 32-bit
    #   floats, which is the standard format expected by sound cards & sounddevice.
    return (wave * envelope * 0.6).astype(np.float32)

def transmit_code(code_str):
    sequence = list(code_str)
    audio_chunks = []
    gap = np.zeros(int(SAMPLE_RATE * GAP_DURATION), dtype=np.float32)
    
    for symbol in sequence:
        if symbol in FREQ_MAP:
            audio_chunks.append(make_tone(FREQ_MAP[symbol], TONE_DURATION))
            audio_chunks.append(gap)
            
    signal = np.concatenate(audio_chunks)
    print(f"Transmitting: {code_str}")
    sd.play(signal, SAMPLE_RATE)
    sd.wait()

if __name__ == "__main__":
    # Standard 16-character Base32 secret
    secret = "JBSWY3DPEHPK3PXP"

    code = asyncio.run(generate_TOTP_RFC4226(secret))
    remaining = 30 - (int(time.time()) % 30)

    print(f"Current TOTP: {code} (expires in {remaining}s)")
    transmit_code(code)
