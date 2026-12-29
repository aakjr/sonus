import sys

from config import BITS_PER_SYMBOL, SYMBOL_COUNT

from protocol import text_to_symbols
from transmitter import transmit
from receiver import listen
from interactive import run_interactive


def main():

    if len(sys.argv) < 2:
        run_interactive()
        return

    mode = sys.argv[1]

    if mode == "interactive":
        run_interactive()

    elif mode == "tx":

        if len(sys.argv) < 3:
            print("Please provide a message.")
            return

        message = " ".join(sys.argv[2:])
        symbols = text_to_symbols(message)

        print(f"Modulation: {SYMBOL_COUNT}-FSK")
        print(f"Bits per symbol: {BITS_PER_SYMBOL}")
        print(f"Encoded symbols: {len(symbols)}")

        transmit(symbols)

    elif mode == "rx":
        listen()

    else:
        print("Unknown mode.")


if __name__ == "__main__":
    main()