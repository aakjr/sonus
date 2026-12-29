import queue
import threading

import sounddevice as sd

from config import (
    SAMPLE_RATE,
    CHANNELS,
    SYMBOL_COUNT,
)

from protocol import text_to_symbols
from transmitter import transmit
from receiver import Receiver, BLOCK_SIZE


outgoing_queue = queue.Queue()
stop_event = threading.Event()


def input_worker():
    print("Type messages and press Enter to transmit.")
    print("Commands: /help, /quit\n")

    while not stop_event.is_set():

        try:
            message = input("sonus> ")

        except EOFError:
            stop_event.set()
            break

        if message == "/quit":
            stop_event.set()
            break

        if message == "/help":
            print("\nCommands:")
            print("  /help  Show commands")
            print("  /quit  Exit Sonus\n")
            continue

        if not message:
            continue

        try:
            symbols = text_to_symbols(message)

            outgoing_queue.put((message, symbols))

            print("[Queued] Message added to outgoing queue.")

        except (ValueError, UnicodeEncodeError) as error:
            print(f"[Error] {error}")


def run_interactive():

    receiver = Receiver()

    print("=" * 40)
    print("             SONUS")
    print(f"          {SYMBOL_COUNT}-FSK")
    print("=" * 40)
    print("Status: LISTENING\n")

    input_thread = threading.Thread(
        target=input_worker,
        daemon=True,
    )

    input_thread.start()

    while not stop_event.is_set():

        # Keep receiving until a message is queued
        # or an incoming transmission completes.
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            blocksize=BLOCK_SIZE,
            dtype="float32",
            callback=receiver.audio_callback,
        ):

            while not stop_event.is_set():

                status, message = receiver.receive_one(
                    outgoing_queue,
                    stop_event,
                )

                if status == "message":
                    print(f"\n[Incoming] {message}")

                elif status == "error":
                    print("[Reception failed. Returning to listening.]")

                elif status == "send":
                    break

                elif status == "stop":
                    break

        if stop_event.is_set():
            break

        # InputStream is now closed.
        # We can safely transmit.
        while not outgoing_queue.empty():

            try:
                message, symbols = outgoing_queue.get_nowait()
            except queue.Empty:
                break

            print("\n" + "=" * 40)
            print("[Transmitting]")
            print(message)
            print("=" * 40)

            try:
                transmit(symbols)
            except Exception as error:
                print(f"[Transmission error] {error}")

            outgoing_queue.task_done()

        # Discard audio captured during transmission.
        receiver.reset()

        if not stop_event.is_set():
            print("\nStatus: LISTENING")

    print("\nSonus shutting down.")
    stop_event.set()


if __name__ == "__main__":
    try:
        run_interactive()

    except KeyboardInterrupt:
        stop_event.set()
        print("\nSonus interrupted.")