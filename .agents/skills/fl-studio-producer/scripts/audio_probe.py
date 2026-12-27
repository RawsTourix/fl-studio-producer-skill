"""Small MCP diagnostic. No external audio, filesystem writes or model calls."""
from __future__ import annotations

import base64
import io
import math
import secrets
import struct
import wave

from mcp.server.fastmcp import FastMCP
from mcp.types import AudioContent, TextContent

mcp = FastMCP("fl-audio-probe")
SAMPLE_RATE = 24000
_LAST: tuple[str, ...] | None = None


def diagnostic_wav(events: tuple[str, ...]) -> bytes:
    if not events or any(event not in ("low", "high") for event in events):
        raise ValueError("Expected non-empty low/high event sequence")
    pulse_samples = int(SAMPLE_RATE * 0.22)
    gap_samples = int(SAMPLE_RATE * 0.16)
    fade_samples = int(SAMPLE_RATE * 0.008)
    frames = bytearray()
    for event in events:
        frequency = 330 if event == "low" else 990
        for i in range(pulse_samples):
            envelope = min(1.0, i / fade_samples, (pulse_samples - 1 - i) / fade_samples)
            sample = int(9000 * envelope * math.sin(2 * math.pi * frequency * i / SAMPLE_RATE))
            frames.extend(struct.pack("<h", sample))
        frames.extend(b"\0\0" * gap_samples)
    out = io.BytesIO()
    with wave.open(out, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(frames)
    return out.getvalue()


@mcp.tool()
def probe_audio() -> list[AudioContent | TextContent]:
    """Return a randomized diagnostic as native audio. Describe it before revealing truth."""
    global _LAST
    _LAST = tuple(secrets.choice(("low", "high")) for _ in range(3 + secrets.randbelow(4)))
    return [
        AudioContent(type="audio", data=base64.b64encode(diagnostic_wav(_LAST)).decode("ascii"), mimeType="audio/wav"),
        TextContent(type="text", text="Describe the pulse count and low/high order using audio alone; reveal only after answering."),
    ]


@mcp.tool()
def reveal_last_probe() -> str:
    """Reveal the expected sequence only after an evaluator records the answer."""
    if _LAST is None:
        return "No challenge in this server process."
    return " ".join(_LAST)


if __name__ == "__main__":
    mcp.run(transport="stdio")
