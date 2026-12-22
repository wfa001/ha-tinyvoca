import asyncio
import wave
from wyoming.event import async_read_event, async_write_event
from wyoming.info import Describe, Info
from wyoming.tts import Synthesize, SynthesizeVoice
from wyoming.audio import AudioChunk, AudioStart
from server import Handler, Engine


async def test():
    import json, resource, tempfile, time
    from pathlib import Path
    from server import settings
    from yaml import safe_load
    config = safe_load(Path("config.yaml").read_text())
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "options.json"
        path.write_text(json.dumps(config["options"]))
        opts = settings(path)
    engine = Engine(opts["voice"], opts["threads"], 4)
    assert set(engine.voices) == set(config["schema"]["voice"][5:-1].split("|"))
    assert len(engine.voices) == 73

    async def handle(reader, writer):
        await Handler(engine, reader, writer).run()

    async with await asyncio.start_server(handle, "127.0.0.1", 0) as srv:
        reader, writer = await asyncio.open_connection(*srv.sockets[0].getsockname())
        await async_write_event(Describe().event(), writer)
        voices = Info.from_event(await async_read_event(reader)).tts[0].voices
        assert voices[0].name == "m10"
        assert len({v.description for v in voices}) == 73
        assert all(v.description == v.name for v in voices)
        print(len(voices), "Stimmen")
        for voice in ["m10", "m10", next(v.name for v in voices if v.name.startswith("f"))]:
            begin = time.monotonic()
            text = "Guten Morgen. Die Warmwasserzirkulation wurde gestartet."
            await async_write_event(Synthesize(text, SynthesizeVoice(name=voice)).event(), writer)
            start = await async_read_event(reader)
            assert start.type == "audio-start", start
            fmt = AudioStart.from_event(start)
            assert (fmt.rate, fmt.width, fmt.channels) == (24000, 2, 1)
            data = bytearray()
            while (event := await async_read_event(reader)).type != "audio-stop":
                assert event.type == "audio-chunk"
                data.extend(AudioChunk.from_event(event).audio)
            assert len(data) > 24000 and any(data)
            with wave.open(f"probe-{voice}.wav", "wb") as out:
                out.setparams((1, 2, 24000, 0, "NONE", ""))
                out.writeframes(data)
            print("Laufzeit", round(time.monotonic()-begin, 3), "s, Audio", voice, round(len(data)/48000, 2), "Sekunden")
        await async_write_event(Synthesize("Test", SynthesizeVoice(name="unbekannt")).event(), writer)
        assert (await async_read_event(reader)).type == "error"
        assert len(engine.cache) == 2
        print("RAM Spitze MiB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
        writer.close()
        await writer.wait_closed()


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(test(), 90))
