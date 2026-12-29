import numpy as np
import sounddevice as sd

from config import (
    SAMPLE_RATE,
    CHANNELS,
    FREQUENCIES,
    PREAMBLE_FREQ,
    PREAMBLE_DURATION,
    GUARD_DURATION,
    END_FREQ,
    END_DURATION,
    SYMBOL_DURATION,
    AMPLITUDE,
    SYMBOL_COUNT,
)

from protocol import SYNC_SYMBOLS


def generate_tone(frequency, duration):
    count = int(SAMPLE_RATE * duration)
    t = np.arange(count) / SAMPLE_RATE

    return (
        AMPLITUDE * np.sin(2 * np.pi * frequency * t)
    ).astype(np.float32)


def generate_signal(symbols):
    samples_per_symbol = int(SAMPLE_RATE * SYMBOL_DURATION)

    if not symbols:
        return np.array([], dtype=np.float32)

    signal = []
    phase = 0.0

    for symbol in symbols:
        if not 0 <= symbol < SYMBOL_COUNT:
            raise ValueError(f"Invalid symbol: {symbol}")

        frequency = FREQUENCIES[symbol]

        increment = 2 * np.pi * frequency / SAMPLE_RATE

        phases = (
            phase + increment * np.arange(samples_per_symbol)
        )

        signal.append(AMPLITUDE * np.sin(phases))

        phase = (phases[-1] + increment) % (2 * np.pi)

    return np.concatenate(signal).astype(np.float32)


def transmit(symbols):
    signal = np.concatenate([
        generate_tone(PREAMBLE_FREQ, PREAMBLE_DURATION),

        np.zeros(
            int(SAMPLE_RATE * GUARD_DURATION),
            dtype=np.float32,
        ),

        generate_signal(SYNC_SYMBOLS),
        generate_signal(symbols),

        generate_tone(END_FREQ, END_DURATION),
    ])

    print(f"Transmitting {len(symbols)} symbols...")
    print(f"Modulation: {SYMBOL_COUNT}-FSK")
    print(f"Payload duration: {len(symbols) * SYMBOL_DURATION:.2f}s")

    position = 0
    block_size = 1024

    def callback(outdata, frames, time_info, status):
        nonlocal position

        if status:
            print("Audio status:", status)

        end = position + frames
        chunk = signal[position:min(end, len(signal))]

        if len(chunk) < frames:
            chunk = np.pad(chunk, (0, frames - len(chunk)))

        outdata[:, 0] = chunk
        position = end

    with sd.OutputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocksize=block_size,
        callback=callback,
    ):
        sd.sleep(int(len(signal) / SAMPLE_RATE * 1000) + 100)

    print("Transmission complete.")