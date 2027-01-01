"""Synthetic offline evidence; not an aviation or RF protocol."""
import io
import math
import secrets
import struct
import wave


def pcap(payload):
    packets = [b"GS-LAB|HEARTBEAT", b"GS-LAB|FRAME|" + payload, b"GS-LAB|END"]
    out = bytearray(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 147))
    for i, p in enumerate(packets):
        out.extend(struct.pack("<IIII", 1795962180 + i, 0, len(p), len(p)))
        out.extend(p)
    return bytes(out)


def recorder(rng=None):
    source = rng if rng is not None else secrets.SystemRandom()
    codes = source.sample(range(100, 999), 4)
    rows = [(i, 12500 + 500 * i, c) for i, c in enumerate(codes, 1)]
    source.shuffle(rows)
    return b"GSR1" + b"".join(struct.pack("<IHH", *r) for r in rows), str(codes[-1])


def radio(rng=None):
    if rng is not None:
        symbols = [rng.randrange(4) for _ in range(4)]
    else:
        symbols = [secrets.randbelow(4) for _ in range(4)]
    samples = bytearray()
    for s in symbols:
        for i in range(2000):
            samples.extend(struct.pack("<h", int(9000 * math.sin(2 * math.pi * (500 + s * 250) * i / 8000))))
        samples.extend(b"\x00\x00" * 1000)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(samples)
    return buf.getvalue(), "".join(map(str, symbols))
