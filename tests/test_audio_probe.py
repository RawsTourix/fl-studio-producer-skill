"""Protocol smoke test; run with Python MCP SDK installed: python tests/test_audio_probe.py."""
import asyncio
import base64
import io
import math
from pathlib import Path
import struct
import sys
import wave

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROBE = Path(__file__).resolve().parents[1] / ".agents/skills/fl-studio-producer/scripts/audio_probe.py"


def energy(samples, frequency, rate):
    re = sum(x * math.cos(2 * math.pi * frequency * i / rate) for i, x in enumerate(samples))
    im = sum(x * math.sin(2 * math.pi * frequency * i / rate) for i, x in enumerate(samples))
    return re * re + im * im


async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(PROBE)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert {t.name for t in tools.tools} == {"probe_audio", "reveal_last_probe"}
            for _ in range(3):
                result = await session.call_tool("probe_audio", {})
                assert not result.isError
                audio = next(c for c in result.content if c.type == "audio")
                assert audio.mimeType == "audio/wav"
                data = base64.b64decode(audio.data, validate=True)
                revealed = await session.call_tool("reveal_last_probe", {})
                expected = revealed.content[0].text.split()
                with wave.open(io.BytesIO(data)) as wav:
                    assert wav.getframerate() == 24000 and wav.getnchannels() == 1
                    assert wav.getsampwidth() == 2 and wav.getnframes() == len(expected) * 9120
                    frames = struct.unpack("<" + "h" * wav.getnframes(), wav.readframes(wav.getnframes()))
                for i, tone in enumerate(expected):
                    pulse = frames[i * 9120 : i * 9120 + 5280]
                    assert ("low" if energy(pulse, 330, 24000) > energy(pulse, 990, 24000) else "high") == tone
            print("PASS: three MCP audio responses decoded and matched their expected random sequences")


if __name__ == "__main__":
    asyncio.run(main())
