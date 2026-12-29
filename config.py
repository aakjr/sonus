# ==========================================
# SONUS CONFIGURATION
# ==========================================

# Audio
SAMPLE_RATE = 48000
CHANNELS = 1
AMPLITUDE = 0.2


# ==========================================
# MODULATION
# ==========================================

BITS_PER_SYMBOL = 4
SYMBOL_COUNT = 2 ** BITS_PER_SYMBOL

if not 1 <= BITS_PER_SYMBOL <= 8:
    raise ValueError("BITS_PER_SYMBOL must be between 1 and 8")


# ==========================================
# FREQUENCY GENERATION
# ==========================================

START_FREQUENCY = 19700
FREQUENCY_SPACING = 10

if START_FREQUENCY <= 0 or FREQUENCY_SPACING <= 0:
    raise ValueError("Frequencies and spacing must be positive")

FREQUENCIES = [
    START_FREQUENCY + i * FREQUENCY_SPACING
    for i in range(SYMBOL_COUNT)
]

DATA_MIN_FREQUENCY = FREQUENCIES[0]
DATA_MAX_FREQUENCY = FREQUENCIES[-1]


# ==========================================
# CONTROL FREQUENCIES
# ==========================================

MARKER_GAP = 50

PREAMBLE_FREQ = DATA_MIN_FREQUENCY - MARKER_GAP
END_FREQ = DATA_MIN_FREQUENCY - MARKER_GAP * 2

if PREAMBLE_FREQ <= 0 or END_FREQ <= 0:
    raise ValueError("Control frequencies must be positive")

if PREAMBLE_FREQ in FREQUENCIES or END_FREQ in FREQUENCIES:
    raise ValueError("Control frequencies overlap with data frequencies")

if PREAMBLE_FREQ == END_FREQ:
    raise ValueError("Control frequencies must be distinct")


# ==========================================
# PROTOCOL
# ==========================================

PREAMBLE_DURATION = 0.5
END_DURATION = 0.25
GUARD_DURATION = 0.1

SYNC_BYTES = bytes.fromhex("D3917A5C")

SYMBOL_DURATION = 0.05


# ==========================================
# RECEIVER
# ==========================================

MIN_TONE_CONFIDENCE = 0.25

# Audio processing block duration
BLOCK_DURATION = 0.01


# ==========================================
# VALIDATION
# ==========================================

if END_FREQ >= SAMPLE_RATE / 2:
    raise ValueError("Control frequency exceeds the Nyquist limit")

if DATA_MAX_FREQUENCY >= SAMPLE_RATE / 2:
    raise ValueError("Data frequency exceeds the Nyquist limit")

if SYMBOL_DURATION <= 0:
    raise ValueError("SYMBOL_DURATION must be positive")

if PREAMBLE_DURATION <= 0 or END_DURATION <= 0:
    raise ValueError("Marker durations must be positive")

if GUARD_DURATION < 0:
    raise ValueError("GUARD_DURATION cannot be negative")

if not 0 < AMPLITUDE <= 1:
    raise ValueError("AMPLITUDE must be between 0 and 1")

if not 0 < MIN_TONE_CONFIDENCE <= 1:
    raise ValueError("MIN_TONE_CONFIDENCE must be between 0 and 1")