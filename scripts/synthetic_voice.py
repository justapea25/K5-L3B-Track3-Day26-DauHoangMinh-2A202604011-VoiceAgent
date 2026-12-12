"""Hỏi bot bằng giọng máy (macOS `say`, giọng Linh) qua WebRTC, như một trình duyệt thật.

Dùng để so sánh cấu hình với đúng cùng một đoạn âm thanh. KHÔNG thay cho đánh giá bằng giọng người:
giọng máy rõ, không có tiếng ồn nên lỗi STT sẽ ít hơn thực tế.

    voice-agent run                                   # cửa sổ 1
    python scripts/synthetic_voice.py cau_hoi.txt     # cửa sổ 2, mỗi dòng một câu

Trong câu hỏi có thể chèn lệnh của `say`, vd "Con tôi [[slnc 700]] 3 tuổi" để ngập ngừng 0.7 giây.
Dòng bắt đầu bằng ">" được nói chen vào khi bot đang trả lời câu trước.
"#wait 30" là im lặng 30 giây.
"""

from __future__ import annotations

import argparse
import asyncio
import fractions
import json
import subprocess
import tempfile
import time
import wave
from pathlib import Path

import httpx
from aiortc import MediaStreamTrack, RTCPeerConnection, RTCSessionDescription
from aiortc.contrib.media import MediaBlackhole
from av import AudioFrame

RATE = 48000
SAMPLES = RATE // 50  # 20 ms


def synthesize(text: str, voice: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "q.wav"
        subprocess.run(
            ["say", "-v", voice, "-o", str(path), f"--data-format=LEI16@{RATE}", text], check=True
        )
        with wave.open(str(path)) as wav:
            return wav.readframes(wav.getnframes())


class Microphone(MediaStreamTrack):
    """Phát im lặng liên tục, chen âm thanh câu hỏi vào khi có."""

    kind = "audio"

    def __init__(self):
        super().__init__()
        self._pcm = b""
        self._pts = 0
        self._start: float | None = None

    def say(self, pcm: bytes) -> float:
        self._pcm += pcm
        return len(pcm) / 2 / RATE

    async def recv(self) -> AudioFrame:
        self._start = self._start or time.monotonic()
        await asyncio.sleep(max(0.0, self._start + self._pts / RATE - time.monotonic()))
        size = SAMPLES * 2
        chunk, self._pcm = self._pcm[:size], self._pcm[size:]
        frame = AudioFrame(format="s16", layout="mono", samples=SAMPLES)
        frame.planes[0].update(chunk.ljust(size, b"\0"))
        frame.sample_rate = RATE
        frame.time_base = fractions.Fraction(1, RATE)
        frame.pts = self._pts
        self._pts += SAMPLES
        return frame


class BotState:
    def __init__(self):
        self.speaking = False
        self.changed = time.monotonic()
        self.starts = 0

    def on_message(self, raw) -> None:
        kind = json.loads(raw).get("type")
        if kind in ("bot-started-speaking", "bot-stopped-speaking"):
            self.speaking = kind == "bot-started-speaking"
            self.starts += self.speaking
            self.changed = time.monotonic()
        elif kind == "error":
            print("  LỖI:", str(raw)[:300])

    async def wait_reply(self, since: int, timeout: float, quiet: float) -> bool:
        """Chờ bot nói ít nhất một lần sau mốc ``since`` rồi im hẳn ``quiet`` giây."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            idle = not self.speaking and time.monotonic() - self.changed > quiet
            if self.starts > since and idle:
                return True
            await asyncio.sleep(0.05)
        return False


async def ask_all(args: argparse.Namespace) -> None:
    questions = [q.strip() for q in args.questions.read_text("utf-8").splitlines() if q.strip()]
    audio = [
        b"" if q.startswith("#wait") else synthesize(q.lstrip("> "), args.voice) for q in questions
    ]
    mic, bot, pc = Microphone(), BotState(), RTCPeerConnection()
    speaker = MediaBlackhole()
    channel = pc.createDataChannel("chat", ordered=True)

    @channel.on("open")
    def on_open():
        about = {"library": "synthetic-voice"}
        ready = {"version": "1.0.0", "about": about}
        message = {"label": "rtvi-ai", "type": "client-ready", "id": "1", "data": ready}
        channel.send(json.dumps(message))

    channel.on("message", bot.on_message)
    pc.on("track", speaker.addTrack)
    pc.addTransceiver(mic, "sendrecv")
    pc.addTransceiver("video", "recvonly")
    await pc.setLocalDescription(await pc.createOffer())
    offer = {"sdp": pc.localDescription.sdp, "type": pc.localDescription.type}
    async with httpx.AsyncClient(timeout=30) as http:
        answer = (await http.post(f"{args.url}/api/offer", json=offer)).raise_for_status().json()
    await pc.setRemoteDescription(RTCSessionDescription(answer["sdp"], answer["type"]))
    await speaker.start()

    if not await bot.wait_reply(0, 30, 1.0):
        print("Không nghe thấy câu chào")
    for i, (question, pcm) in enumerate(zip(questions, audio, strict=True)):
        since = bot.starts
        if question.startswith("#wait"):
            await asyncio.sleep(float(question.split()[1]))
            print(f"  im lặng: bot tự nói {bot.starts - since} lần", flush=True)
            continue
        await asyncio.sleep(mic.say(pcm))
        if i + 1 < len(questions) and questions[i + 1].startswith(">"):
            while bot.starts == since:
                await asyncio.sleep(0.05)
            await asyncio.sleep(args.barge_in_after)
            print(f"  … {question} (sẽ chen ngang)", flush=True)
            continue
        replied = await bot.wait_reply(since, args.timeout, args.quiet)
        print(f"  {'✓' if replied else '✗ không trả lời'} {question}", flush=True)
    await pc.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("questions", type=Path, help="file text, mỗi dòng một câu")
    parser.add_argument("--url", default="http://localhost:7860")
    parser.add_argument("--voice", default="Linh")
    parser.add_argument("--timeout", type=float, default=45)
    parser.add_argument("--quiet", type=float, default=2.5, help="bot im bao lâu thì hỏi tiếp")
    parser.add_argument("--barge-in-after", type=float, default=2.0, help="giây bot đã nói")
    asyncio.run(ask_all(parser.parse_args()))
