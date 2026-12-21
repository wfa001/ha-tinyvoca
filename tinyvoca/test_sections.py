"""Tests for segmented Wyoming output, without model weights."""
import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from wyoming.audio import AudioChunk
from wyoming.tts import Synthesize, SynthesizeVoice

from server import Handler, sections


class SectionsTest(unittest.TestCase):
    def test_preserve_text(self):
        for size in (1, 399, 400, 401, 799, 800, 801, 1499, 1500):
            for source in ("Hallo Welt! ", "x", "Es ist schön, ", "Wort ohne Punkt "):
                text = (source * size)[:size].strip()
                parts = list(sections(text))
                self.assertEqual("".join(text.split()), "".join("".join(parts).split()))
                self.assertTrue(all(0 < len(s) <= 400 for s in parts))
                if len(text) <= 400:
                    self.assertEqual(parts, [text])

    def test_boundaries(self):
        first = "Der Himmel ist klar."
        second = "Dr. Sommer erwartet z. B. 12,5 Grad am 21. Dezember, " + "Wind " * 90
        self.assertEqual(next(sections(first + " " + second)), first)
        self.assertEqual(next(sections("Hallo, " + "Welt " * 90)), "Hallo,")
        self.assertEqual(next(sections("Hallo\n" + "Welt " * 90)), "Hallo")
        self.assertEqual(next(sections("a" * 400 + " Ende")), "a" * 400)


class StreamTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        engine = SimpleNamespace(default="f01", voices=["f01", "m10"],
                                 model=SimpleNamespace(sample_rate=24000),
                                 lock=asyncio.Lock(), render=Mock(return_value=b"ab" * 2500))
        self.handler = Handler(engine, None, None)
        self.handler.write_event = AsyncMock()

    async def speak(self, text, voice="m10"):
        event = Synthesize(text, SynthesizeVoice(name=voice)).event()
        await self.handler.handle_event(event)
        return [c.args[0] for c in self.handler.write_event.call_args_list]

    async def test_stream(self):
        text = "Home Assistant. " * 93 + "Alles bereit"
        self.assertEqual(len(text), 1500)
        events = await self.speak(text)
        parts = list(sections(text.replace("Home Assistant", "Houm Assistent")))
        self.assertEqual([c.args for c in self.handler.engine.render.call_args_list],
                         [(part, "m10") for part in parts])
        self.assertEqual(events[0].type, "audio-start")
        self.assertEqual(events[-1].type, "audio-stop")
        chunks = events[1:-1]
        self.assertTrue(all(c.type == "audio-chunk" for c in chunks))
        audio = b"".join(AudioChunk.from_event(c).audio for c in chunks)
        self.assertEqual(audio, bytes(7200).join([b"ab" * 2500] * len(parts)))

    async def test_invalid(self):
        for text, voice in [(" ", "m10"), ("x" * 1501, "m10"), ("Hallo", "unknown")]:
            self.handler.write_event.reset_mock()
            self.assertEqual([e.type for e in await self.speak(text, voice)], ["error"])
        self.handler.engine.render.assert_not_called()

    async def test_failure_after_first_section(self):
        self.handler.engine.render.side_effect = [b"ab", ValueError()]
        with self.assertLogs(level="ERROR"):
            events = await self.speak("Hallo Welt. " * 50)
        self.assertEqual([e.type for e in events], ["audio-start", "audio-chunk", "error"])


if __name__ == "__main__":
    unittest.main()
