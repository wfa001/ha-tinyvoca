import json
import os
import re
from collections import OrderedDict
import asyncio
import logging
import sys
from functools import partial
from pathlib import Path

import numpy as np
import torch
from wyoming.audio import AudioStart, AudioChunk, AudioStop
from wyoming.error import Error
from wyoming.info import Attribution, Describe, Info, TtsProgram, TtsVoice
from wyoming.server import AsyncEventHandler, AsyncServer
from wyoming.tts import Synthesize

ROOT = Path(__file__).resolve().parent / "model"
SOURCE = "https://huggingface.co/SebastianBodza/Kartoffel-TinyVoca-v" + os.environ.get("MODEL_VERSION", "0.6")


MAX_TEXT = 1500
MAX_SECTION = 400
_SENTENCE = re.compile(r'[.!?…]+[»“”"’)]*(?=\s)|\n+')
_CLAUSE = re.compile(r'[,;:–—](?=\s)')
_ABBREVIATION = re.compile(r'(?i)(?:\b(?:z|b|u|a|d|h|dr|prof|bzw|ca|nr|usw|vgl|ggf|inkl)|\d{1,2})\.$')


def sections(text):
    """Split normalized input without changing the pronunciation of short requests."""
    while len(text) > MAX_SECTION:
        window = text[:MAX_SECTION + 1]
        ends = [m.end() for m in _SENTENCE.finditer(window)
                if m.end() <= MAX_SECTION and window[:m.end()].strip()
                and not _ABBREVIATION.search(window[:m.end()])]
        if not ends:
            ends = [m.end() for m in _CLAUSE.finditer(window)]
        if not ends:
            ends = [m.start() for m in re.finditer(r'\s', window) if m.start()]
        cut = ends[-1] if ends else MAX_SECTION
        yield text[:cut].rstrip()
        text = text[cut:].lstrip()
    if text:
        yield text


class Engine:
    def __init__(self, default, threads=1, cache_mib=0):
        self.cache = OrderedDict()
        self.limit = cache_mib * 1024**2
        self.threads = threads
        torch.set_num_threads(threads)
        cpu = Path("/proc/cpuinfo")
        if cpu.exists() and "avx2" not in cpu.read_text().split():
            torch.backends.mkldnn.enabled = False
        if not (ROOT / "model.safetensors").is_file():
            raise FileNotFoundError("Modell fehlt. Siehe README.md")
        sys.path.insert(0, str(ROOT))
        from kartoffel_tinyvoca_v6 import KartoffelTinyVocaV6
        self.model = KartoffelTinyVocaV6.from_pretrained(str(ROOT), device="cpu", frontend="own")
        self.default = default
        self.voices = list(self.model.voices_list)
        self.voices.remove(default)
        self.voices.insert(0, default)
        self.lock = asyncio.Lock()
        meta = dict(attribution=Attribution(name="SebastianBodza", url=SOURCE),
                    installed=True, version=SOURCE.rsplit("-v", 1)[1], description="Kartoffel TinyVoca Deutsch")
        self.info = Info(tts=[TtsProgram(name="Kartoffel-TinyVoca", voices=[
            TtsVoice(name=v, languages=["de_DE"], **meta) for v in self.voices
        ], **meta)])

    def render(self, text, voice):
        key = (voice, text)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        torch.set_num_threads(self.threads)
        samples = np.asarray(self.model.synthesize(text, voice=voice, emotion="neutral"))
        if samples.ndim != 1 or not samples.size or not np.isfinite(samples).all():
            raise ValueError("Ungültige Audiodaten")
        pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
        if len(pcm) <= self.limit:
            self.cache[key] = pcm
            while sum(map(len, self.cache.values())) > self.limit:
                self.cache.popitem(last=False)
        return pcm


class Handler(AsyncEventHandler):
    def __init__(self, engine, reader, writer):
        super().__init__(reader, writer)
        self.engine = engine

    async def handle_event(self, event):
        e = self.engine
        if Describe.is_type(event.type):
            await self.write_event(e.info.event())
            return True
        if not Synthesize.is_type(event.type):
            return True
        req = Synthesize.from_event(event)
        voice = (req.voice and req.voice.name) or e.default
        text = req.text.strip()
        if voice not in e.voices or not 1 <= len(text) <= MAX_TEXT:
            await self.write_event(Error(text="Stimme oder Textlänge ungültig", code="invalid").event())
            return False
        text = re.sub(r"\bHome\s+Assist[ae]nt\b", "Houm Assistent", text, flags=re.IGNORECASE)
        fmt = dict(rate=e.model.sample_rate, width=2, channels=1)
        for index, part in enumerate(sections(text)):
            try:
                async with e.lock:
                    pcm = await asyncio.to_thread(e.render, part, voice)
            except Exception as exc:
                logging.error("Synthesefehler: %s", type(exc).__name__)
                await self.write_event(Error(text="Sprachausgabe fehlgeschlagen", code="tts").event())
                return False
            if index == 0:
                await self.write_event(AudioStart(**fmt).event())
            else:
                # 150 ms of silence between sections, mono signed 16-bit PCM.
                pause = bytes(fmt["rate"] * 150 // 1000 * fmt["width"])
                await self.write_event(AudioChunk(audio=pause, **fmt).event())
            for pos in range(0, len(pcm), 4800):
                await self.write_event(AudioChunk(audio=pcm[pos:pos+4800], **fmt).event())
        await self.write_event(AudioStop().event())
        return True


def settings(path):
    opts = json.loads(path.read_text())
    threads = opts["threads"]
    cache = opts["cache_mib"]
    level = opts["log_level"]
    if not (1 <= threads <= 2 and 0 <= cache <= 32 and level in ("INFO", "WARNING", "ERROR")):
        raise ValueError("Ungültige Einstellungen")
    return opts


async def main():
    opts = settings(Path("/data/options.json"))
    if os.getuid() == 0:
        os.setgroups([])
        os.setgid(65534)
        os.setuid(65534)
    logging.basicConfig(level=opts["log_level"])
    engine = Engine(opts["voice"], opts["threads"], opts["cache_mib"])
    logging.info("%d Stimmen bereit, Standard %s", len(engine.voices), engine.default)
    await AsyncServer.from_uri("tcp://0.0.0.0:10250").run(partial(Handler, engine))


if __name__ == "__main__":
    asyncio.run(main())
