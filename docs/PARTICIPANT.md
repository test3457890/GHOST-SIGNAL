# Participant guide

## 1. Preparation

Have a modern browser and local analysis tools available before the event. Install them in advance, since the exercise does not require internet access. Use equivalent software if permitted by your organizer.

| Tool | Purpose |
| --- | --- |
| Wireshark | Open the provided PCAP and inspect packet bytes; no live capture |
| Python 3 | Byte and binary analysis |
| Hex editor or viewer | Inspect hexadecimal and binary evidence |
| Text/code editor | Read C source and format notes |
| SHA-256 utility | Verify downloaded evidence |
| CSV viewer | Inspect flight, maintenance and event records |
| Audacity or frequency analyzer | Analyze the provided WAV |
| C compiler (optional) | Compile the educational source for additional inspection |

Python 3.10+ is required to launch the local server, but a participant using an organizer-provided browser session does not need to run the server. Linux (including a prepared Kali or Parrot VM), Windows and macOS are suitable environments for the analysis tools. A specific VM distribution is not required. Tool installation and licensing are the organizer's responsibility.

## 2. Start your investigation

Open the application and read Mission overview. In event mode, sign in using only your team's assigned credential. Go to Evidence register and download `manifest.json` and the evidence files you need. Preserve original files and analyze copies. Do not share credentials or event-specific findings with other teams unless the organizer permits it.

## 3. Evidence inventory

| File | Purpose |
| --- | --- |
| manifest.json | Evidence sizes and SHA-256 digests; the manifest does not hash itself |
| station.hex | Intercepted station record |
| frame.hex | Encrypted flight frame |
| protocol.txt | Fictional protocol format notes |
| telemetry_cipher.c | Recovered educational C source |
| track.csv | Simulated aircraft track |
| events.csv | Ground-station and investigation timeline |
| maintenance.csv | Maintenance records |
| capture.pcap | Three fictional GS-LAB packets |
| capture-format.txt | Packet capture format |
| recorder.bin | Synthetic binary recorder |
| recorder-format.txt | Recorder format |
| radio.wav | Synthetic tone recording |
| radio-format.txt | Audio format |

There are 13 evidence artifacts plus the manifest. The packet capture is classic PCAP with a custom USER0 link type (147). In Wireshark use File > Open and select capture.pcap, then inspect the packet bytes. A standard ADS-B, IP or avionics protocol dissector is not expected. No live interface, SDR, transmission, or external target is needed.

## 4. Verify integrity

Compare each downloaded artifact's SHA-256 value to its manifest entry. For example, run one of these commands from the download directory:

- Windows PowerShell: `Get-FileHash -Algorithm SHA256 capture.pcap`
- Linux: `sha256sum capture.pcap`
- macOS: `shasum -a 256 capture.pcap`

Record mismatches and obtain a fresh copy from the same case before proceeding. Files from a different team or practice restart may legitimately differ.

## 5. Submit your work

Review the eight challenge prompts in Challenge desk. Record your evidence, methods, findings and limitations in Investigation report, then export a text report. Submit the requested findings through the local application. Do not treat the synthetic data as operational aviation records.

This guide intentionally contains no event-specific answers or solution walkthrough. The private staff materials must not be distributed to competitors.
