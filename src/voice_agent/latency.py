"""Đo latency từng lượt và tổng hợp từ transcript (bài nâng cao C).

``UserBotLatencyObserver`` của Pipecat đo từ lúc người dùng thật sự ngừng nói (đã trừ ngược
``VAD_STOP_SECS``) đến lúc bot phát tiếng đầu tiên, và tách thời gian đó theo từng công đoạn.
Ở đây chỉ ghi số đo vào transcript JSONL; phần tổng hợp là Python thuần nên test được offline.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from .config import AgentConfig
from .transcript import TranscriptLogger, read_transcript


def tuning_params(cfg: AgentConfig) -> dict[str, object]:
    """Tham số cần để biết phiên này chạy cấu hình nào. Không chứa API key."""
    return {
        "llm": f"{cfg.llm_provider}:{cfg.model_for('llm') or 'default'}",
        "stt": f"{cfg.stt_provider}:{cfg.model_for('stt') or 'default'}",
        "tts": f"{cfg.tts_provider}:{cfg.model_for('tts') or 'default'}",
        "voice": cfg.tts_voice,
        "speed": cfg.tts_speed,
        "temperature": cfg.llm_temperature,
        "max_tokens": cfg.llm_max_tokens,
        "top_k": cfg.kb_top_k,
        "min_score": cfg.kb_min_score,
        "vad_stop": cfg.vad_stop_secs,
        "vad_confidence": cfg.vad_confidence,
        "interruptions": cfg.allow_interruptions,
    }


def build_latency_observer(transcript: TranscriptLogger):
    from pipecat.observers.user_bot_latency_observer import MeasuredFrom, UserBotLatencyObserver

    observer = UserBotLatencyObserver()

    @observer.event_handler("on_latency_breakdown")
    async def on_latency_breakdown(_observer, breakdown):
        # Câu chào được tính từ lúc client kết nối, không phải một lượt hỏi đáp.
        if breakdown.measured_from != MeasuredFrom.USER_SILENCE:
            return
        stages: dict[str, float] = {}
        for part in breakdown.contributions:
            stages[part.key] = stages.get(part.key, 0.0) + part.duration_secs
        transcript.write_event(
            "latency",
            seconds=round(breakdown.total_secs, 3),
            stages={key: round(secs, 3) for key, secs in stages.items()},
        )

    return observer


@dataclass(frozen=True)
class LatencySummary:
    session: str
    config: dict[str, object] = field(default_factory=dict)
    latencies: tuple[float, ...] = ()
    stages: dict[str, float] = field(default_factory=dict)
    interrupted: int = 0

    @property
    def mean(self) -> float:
        return sum(self.latencies) / len(self.latencies) if self.latencies else 0.0

    @property
    def p90(self) -> float:
        return percentile(self.latencies, 0.9)


def percentile(values: Iterable[float], q: float) -> float:
    """Phân vị theo nearest-rank: luôn trả về một giá trị đã đo thật, không nội suy."""
    ordered = sorted(values)
    if not ordered:
        return 0.0
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]


def summarize(path: Path) -> LatencySummary:
    rows = read_transcript(Path(path))
    turns = [r for r in rows if r["role"] == "latency"]
    totals: dict[str, float] = {}
    for turn in turns:
        for key, secs in turn.get("stages", {}).items():
            totals[key] = totals.get(key, 0.0) + secs
    return LatencySummary(
        session=rows[0]["session"] if rows else Path(path).stem,
        config=next((r["params"] for r in rows if r["role"] == "config"), {}),
        latencies=tuple(t["seconds"] for t in turns),
        # Chia cho mọi lượt: tổng các công đoạn bằng đúng latency trung bình.
        stages={key: secs / len(turns) for key, secs in totals.items()},
        interrupted=sum(r["role"] == "assistant" and bool(r.get("interrupted")) for r in rows),
    )
