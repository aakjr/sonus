cat > diagnose.py <<'EOF'
import numpy as np
import sounddevice as sd

from config import SAMPLE_RATE, CHANNELS

DURATION = 1
MAX_DISPLAY_FREQUENCY = 16000

print("SONUS AUDIO DIAGNOSTICS")
print("=======================")

print("\nAvailable audio devices:")
print(sd.query_devices())

print("\nRecording microphone for 1 second...")

try:
    audio = sd.rec(
        int(SAMPLE_RATE * DURATION),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
    )
    sd.wait()

except Exception as error:
    print(f"\n[!] Recording failed: {error}")
    raise SystemExit(1)

samples = audio[:, 0].astype(np.float64)
samples -= np.mean(samples)

rms = np.sqrt(np.mean(samples ** 2))

window = np.hanning(len(samples))
spectrum = np.abs(np.fft.rfft(samples * window))
frequencies = np.fft.rfftfreq(
    len(samples),
    1 / SAMPLE_RATE,
)

valid = frequencies <= MAX_DISPLAY_FREQUENCY
indices = np.argsort(spectrum[valid])[-10:][::-1]
valid_frequencies = frequencies[valid]
valid_spectrum = spectrum[valid]

print(f"\nRMS: {rms:.6f}")
print("\nStrongest audible-range frequencies:")

for index in indices:
    print(
        f"{valid_frequencies[index]:8.1f} Hz | "
        f"{valid_spectrum[index]:.4f}"
    )

print("\n[+] Diagnostics complete.")
EOF
