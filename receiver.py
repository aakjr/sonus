import codecs
import queue
from collections import deque
from functools import lru_cache

import numpy as np
import sounddevice as sd

from config import (
    SAMPLE_RATE,
    CHANNELS,
    FREQUENCIES,
    BITS_PER_SYMBOL,
    SYMBOL_COUNT,
    PREAMBLE_FREQ,
    PREAMBLE_DURATION,
    END_FREQ,
    END_DURATION,
    GUARD_DURATION,
    SYNC_BYTES,
    SYMBOL_DURATION,
    MIN_TONE_CONFIDENCE,
)

from protocol import bytes_to_symbols, symbols_to_text


BLOCK_DURATION = 0.01
BLOCK_SIZE = int(SAMPLE_RATE * BLOCK_DURATION)

SYMBOL_SAMPLES = int(SAMPLE_RATE * SYMBOL_DURATION)
END_SAMPLES = int(SAMPLE_RATE * END_DURATION)

PREAMBLE_BLOCKS = max(
    1,
    round(PREAMBLE_DURATION / BLOCK_DURATION),
)

SYNC_SYMBOLS = bytes_to_symbols(SYNC_BYTES)
SYNC_LENGTH = len(SYNC_SYMBOLS) * SYMBOL_SAMPLES

SYNC_SEARCH_DURATION = max(
    3.5,
    GUARD_DURATION + len(SYNC_SYMBOLS) * SYMBOL_DURATION + 0.75,
)

COARSE_STEP = int(SAMPLE_RATE * 0.005)
FINE_STEP = int(SAMPLE_RATE * 0.0005)


@lru_cache(maxsize=300)
def tone_basis(candidate_frequencies, sample_count):
    positions = np.arange(sample_count, dtype=np.float64)

    angles = (
        (2 * np.pi / SAMPLE_RATE)
        * np.asarray(candidate_frequencies, dtype=np.float64)[:, None]
        * positions[None, :]
    )

    return np.cos(angles), np.sin(angles)


def detect_tone(samples, candidates):
    samples = np.asarray(samples, dtype=np.float64)

    if len(samples) == 0:
        return None, 0.0

    samples = samples - np.mean(samples)

    rms = np.sqrt(np.mean(samples ** 2))

    if rms < 0.003:
        return None, 0.0

    candidates = tuple(int(f) for f in candidates)

    cosine, sine = tone_basis(candidates, len(samples))

    in_phase = cosine @ samples
    quadrature = sine @ samples

    powers = (
        2.0 * (in_phase ** 2 + quadrature ** 2)
        / len(samples) ** 2
    )

    strongest = int(np.argmax(powers))

    confidence = powers[strongest] / (rms ** 2)
    confidence = min(float(confidence), 1.0)

    if confidence < MIN_TONE_CONFIDENCE:
        return None, confidence

    return candidates[strongest], confidence


def find_sync(samples):
    if len(samples) < SYNC_LENGTH:
        return None

    def check_sync(offset):
        score = 0.0

        for index, symbol in enumerate(SYNC_SYMBOLS):
            start = offset + index * SYMBOL_SAMPLES
            end = start + SYMBOL_SAMPLES

            expected = FREQUENCIES[symbol]

            detected, confidence = detect_tone(
                samples[start:end],
                [expected],
            )

            if detected is None:
                return None

            score += confidence

        return score

    best_offset = None
    best_score = -1.0

    for offset in range(
        0,
        len(samples) - SYNC_LENGTH + 1,
        COARSE_STEP,
    ):
        score = check_sync(offset)

        if score is not None and score > best_score:
            best_score = score
            best_offset = offset

    if best_offset is None:
        return None

    fine_start = max(0, best_offset - COARSE_STEP)
    fine_end = min(
        len(samples) - SYNC_LENGTH,
        best_offset + COARSE_STEP,
    )

    for offset in range(
        fine_start,
        fine_end + 1,
        FINE_STEP,
    ):
        score = check_sync(offset)

        if score is not None and score > best_score:
            best_score = score
            best_offset = offset

    return best_offset

class Receiver:

    def __init__(self):
        self.audio_queue = queue.Queue()
        self.buffer = np.array([], dtype=np.float32)

        self.recent_blocks = deque(
            maxlen=PREAMBLE_BLOCKS
        )

    def audio_callback(self, indata, frames, time_info, status):
        if status:
            print("Audio status:", status)

        self.audio_queue.put(indata[:, 0].copy())

    def reset(self):
        self.buffer = np.array([], dtype=np.float32)
        self.recent_blocks.clear()

        while True:
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

    def read_exact(self, count, stop_event=None):
        while len(self.buffer) < count:

            if stop_event and stop_event.is_set():
                return None

            try:
                block = self.audio_queue.get(timeout=0.1)
            except queue.Empty:
                continue

            self.buffer = np.concatenate([
                self.buffer,
                block,
            ])

        result = self.buffer[:count]
        self.buffer = self.buffer[count:]

        return result

    def receive_one(self, outgoing_queue=None, stop_event=None):

        while True:

            if stop_event and stop_event.is_set():
                return "stop", None

            # Outgoing messages have priority only when
            # we are NOT already receiving a transmission.
            if outgoing_queue is not None and not outgoing_queue.empty():
                self.recent_blocks.clear()
                return "send", None

            block = self.read_exact(
                BLOCK_SIZE,
                stop_event,
            )

            if block is None:
                return "stop", None

            self.recent_blocks.append(block)

            if len(self.recent_blocks) < PREAMBLE_BLOCKS:
                continue

            history = np.concatenate(self.recent_blocks)

            detected, confidence = detect_tone(
                history,
                [PREAMBLE_FREQ],
            )

            if detected != PREAMBLE_FREQ:
                continue

            print("\n[Preamble detected] Receiving...")

            # Once reception starts, finish it even if
            # outgoing messages arrive during this period.
            extra = self.read_exact(
                int(SAMPLE_RATE * SYNC_SEARCH_DURATION)
            )

            if extra is None:
                return "stop", None

            capture = np.concatenate([
                history,
                extra,
            ])

            offset = find_sync(capture)

            if offset is None:
                print("[Error] Synchronization failed.")
                self.recent_blocks.clear()
                return "error", None

            print(
                f"[Sync] Found at {offset / SAMPLE_RATE:.3f}s"
            )

            pending = capture[
                offset + SYNC_LENGTH:
            ]

            def read_samples(count):
                nonlocal pending

                if len(pending) >= count:
                    result = pending[:count]
                    pending = pending[count:]
                    return result

                chunks = []

                if len(pending):
                    chunks.append(pending)
                    count -= len(pending)
                    pending = np.array([], dtype=np.float32)

                result = self.read_exact(count)

                if result is None:
                    raise RuntimeError("Reception interrupted")

                chunks.append(result)

                return np.concatenate(chunks)

            def read_symbol():
                samples = read_samples(SYMBOL_SAMPLES)

                detected, confidence = detect_tone(
                    samples,
                    FREQUENCIES,
                )

                if detected is None:
                    return None

                return FREQUENCIES.index(detected)

            symbols = []
            header_bits = ""
            failed = False

            # Read enough symbols for the 16-bit length.
            while len(header_bits) < 16:

                symbol = read_symbol()

                if symbol is None:
                    failed = True
                    break

                symbols.append(symbol)

                header_bits += format(
                    symbol,
                    f"0{BITS_PER_SYMBOL}b",
                )

            if failed:
                print("[Error] Invalid message header.")
                self.recent_blocks.clear()
                return "error", None

            message_length = int(header_bits[:16], 2)

            total_bytes = 2 + message_length

            expected_symbols = (
                total_bytes * 8 + BITS_PER_SYMBOL - 1
            ) // BITS_PER_SYMBOL

            if expected_symbols > (
                65537 * 8 + BITS_PER_SYMBOL - 1
            ) // BITS_PER_SYMBOL:
                print("[Error] Invalid message length.")
                self.recent_blocks.clear()
                return "error", None

            print(f"[Header] Message length: {message_length} bytes")
            print("[Receiving] ", end="", flush=True)

            # Any bits after the header are already payload bits.
            payload_bits = header_bits[16:]

            bit_buffer = (
                int(payload_bits, 2)
                if payload_bits else 0
            )

            bit_count = len(payload_bits)
            decoded_bytes = 0

            decoder = codecs.getincrementaldecoder("utf-8")(
                "ignore"
            )

            def emit_bytes():
                nonlocal bit_buffer
                nonlocal bit_count
                nonlocal decoded_bytes

                while (
                    bit_count >= 8
                    and decoded_bytes < message_length
                ):
                    shift = bit_count - 8

                    byte = (bit_buffer >> shift) & 0xFF

                    bit_buffer &= (1 << shift) - 1
                    bit_count = shift

                    decoded_bytes += 1

                    text = decoder.decode(bytes([byte]))

                    if text:
                        print(text, end="", flush=True)

            emit_bytes()

            remaining_symbols = expected_symbols - len(symbols)

            for _ in range(remaining_symbols):

                symbol = read_symbol()

                if symbol is None:
                    failed = True
                    break

                symbols.append(symbol)

                bit_buffer = (
                    (bit_buffer << BITS_PER_SYMBOL) | symbol
                )

                bit_count += BITS_PER_SYMBOL

                emit_bytes()

            if failed:
                print("\n[Error] Invalid payload symbol.")
                self.recent_blocks.clear()
                return "error", None

            if decoded_bytes != message_length:
                print("\n[Error] Incomplete payload.")
                self.recent_blocks.clear()
                return "error", None

            print("\n[Checking] End marker...")

            end_data = read_samples(END_SAMPLES)

            detected, confidence = detect_tone(
                end_data,
                [END_FREQ],
            )

            if detected != END_FREQ:
                print("[Error] End marker not detected.")
                self.recent_blocks.clear()
                return "error", None

            try:
                remaining = decoder.decode(b"", final=True)

                if remaining:
                    print(remaining, end="", flush=True)

                message = symbols_to_text(symbols)

            except (ValueError, UnicodeDecodeError) as error:
                print(f"\n[Error] Decoding failed: {error}")
                self.recent_blocks.clear()
                return "error", None

            print("\n[Received] Message verified.")

            self.recent_blocks.clear()

            return "message", message


def listen():
    receiver = Receiver()

    print(f"Sonus {SYMBOL_COUNT}-FSK receiver started.")
    print("Listening for transmissions...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        blocksize=BLOCK_SIZE,
        dtype="float32",
        callback=receiver.audio_callback,
    ):
        while True:
            status, message = receiver.receive_one()

            if status == "message":
                print(f"\nReceived: {message}")