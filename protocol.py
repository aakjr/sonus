from config import BITS_PER_SYMBOL, SYMBOL_COUNT


SYMBOL_MASK = SYMBOL_COUNT - 1


def bytes_to_symbols(data):
    symbols = []

    bit_buffer = 0
    available_bits = 0

    for byte in data:
        bit_buffer = (bit_buffer << 8) | byte
        available_bits += 8

        while available_bits >= BITS_PER_SYMBOL:
            shift = available_bits - BITS_PER_SYMBOL

            symbol = (bit_buffer >> shift) & SYMBOL_MASK
            symbols.append(symbol)

            bit_buffer &= (1 << shift) - 1
            available_bits = shift

    # Pad the final symbol with zero bits if necessary.
    if available_bits:
        symbol = bit_buffer << (BITS_PER_SYMBOL - available_bits)
        symbols.append(symbol & SYMBOL_MASK)

    return symbols


def symbols_to_bytes(symbols):
    data = bytearray()

    bit_buffer = 0
    available_bits = 0

    for symbol in symbols:
        if not isinstance(symbol, int):
            raise ValueError("Invalid symbol type")

        if not 0 <= symbol < SYMBOL_COUNT:
            raise ValueError("Symbol outside modulation range")

        bit_buffer = (bit_buffer << BITS_PER_SYMBOL) | symbol
        available_bits += BITS_PER_SYMBOL

        while available_bits >= 8:
            shift = available_bits - 8

            byte = (bit_buffer >> shift) & 0xFF
            data.append(byte)

            bit_buffer &= (1 << shift) - 1
            available_bits = shift

    return bytes(data)


def text_to_symbols(message):
    data = message.encode("utf-8")

    if len(data) > 65535:
        raise ValueError("Message too long")

    length = len(data).to_bytes(2, "big")
    payload = length + data

    return bytes_to_symbols(payload)


def symbols_to_text(symbols):
    data = symbols_to_bytes(symbols)

    if len(data) < 2:
        raise ValueError("Missing message length")

    length = int.from_bytes(data[:2], "big")
    expected_length = length + 2

    if len(data) < expected_length:
        raise ValueError("Incomplete message")

    if len(data) > expected_length:
        raise ValueError("Unexpected extra data")

    return data[2:].decode("utf-8")


# Generate synchronization symbols using the active modulation.
from config import SYNC_BYTES

SYNC_SYMBOLS = bytes_to_symbols(SYNC_BYTES)