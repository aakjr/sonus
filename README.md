# Sonus

**Sonus** is an experimental Python-based acoustic communication system that encodes text into audio signals using Frequency-Shift Keying (FSK).

It explores communication between devices using their speakers and microphones, without requiring a conventional network connection.

## Features

- 16-FSK modulation
- Text transmission and reception
- Interactive terminal interface
- Configurable audio parameters
- Audio device diagnostics
- Linux and Android Termux setup scripts
- Lightweight Python implementation

## How it works

Sonus converts data into symbols, with each symbol represented by a distinct audio frequency.

The transmitter generates audio through an output device. The receiver captures audio through a microphone and decodes the frequencies back into data.

## Requirements

- Python 3
- A microphone
- A speaker or audio output device
- Linux or Android with Termux

## Installation

### Linux

Clone the repository:

```bash
git clone https://github.com/aakjr/sonus.git
cd sonus
```

Run the installer:

```bash
chmod +x setup.sh
./setup.sh
```

### Android (Termux)

Install Git:

```bash
pkg install git
```

Clone and install:

```bash
git clone https://github.com/aakjr/sonus.git
cd sonus
bash setup.sh
```

Audio permissions and device support may vary between Android devices.

## Usage

Start Sonus:

```bash
./sonus
```

Start with debug output:

```bash
./sonus --debug
```

Run audio diagnostics on Linux:

```bash
.venv/bin/python diagnose.py
```

On Termux:

```bash
python diagnose.py
```

## Configuration

Communication parameters can be adjusted in `config.py`.

Available settings include:

- Sample rate
- Channel count
- FSK frequency spacing
- Symbol duration
- Signal amplitude
- Receiver confidence threshold
- Control signal durations

The default configuration uses ordinary audible-range frequencies. Actual performance depends on the audio hardware, environment, microphone placement, and background noise.

## Project structure

```text
sonus/
├── config.py
├── diagnose.py
├── interactive.py
├── main.py
├── protocol.py
├── receiver.py
├── transmitter.py
├── sonus
├── requirements.txt
├── setup.sh
├── README.md
├── LICENSE
├── CONTRIBUTING.md
└── scripts/
    ├── setup_linux.sh
    └── setup_termux.sh
```

## Development

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Project status

Sonus is an experimental project under active development. Features, protocol details, and compatibility may change.

## Contributing

Contributions, bug reports, and suggestions are welcome.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## License

Sonus is licensed under the MIT License. See [LICENSE](LICENSE).
