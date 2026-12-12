"""Đo latency: chạy observer thật của Pipecat với đồng hồ giả, rồi tổng hợp từ file JSONL."""

from __future__ import annotations

import asyncio

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    ClientConnectedFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.latency import build_latency_observer, percentile, summarize, tuning_params
from voice_agent.prompts import build_system_prompt
from voice_agent.tools import make_knowledge_handler
from voice_agent.transcript import TranscriptLogger, read_transcript


async def _push(observer, *frames):
    node = FrameProcessor()
    for frame in frames:
        await observer.on_push_frame(
            FramePushed(
                source=node,
                destination=node,
                frame=frame,
                direction=FrameDirection.DOWNSTREAM,
                timestamp=0,
            )
        )


async def test_observer_measures_from_real_silence(tmp_path):
    log = TranscriptLogger("s1", log_dir=tmp_path)
    observer = build_latency_observer(log)
    observer._now = lambda: 101.5
    await _push(
        observer,
        VADUserStartedSpeakingFrame(),
        # VAD chốt ở t=100.2 sau 0.2s im lặng → người dùng ngừng nói ở t=100.0.
        VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=100.2),
        BotStartedSpeakingFrame(),
    )
    await asyncio.sleep(0.05)
    (row,) = read_transcript(log.path)
    assert row["role"] == "latency"
    assert row["seconds"] == pytest.approx(1.5)
    assert sum(row["stages"].values()) == pytest.approx(1.5, abs=0.01)


async def test_greeting_is_not_counted_as_a_turn(tmp_path):
    log = TranscriptLogger("s2", log_dir=tmp_path)
    observer = build_latency_observer(log)
    await observer.on_pipeline_started()
    await _push(observer, ClientConnectedFrame(), BotStartedSpeakingFrame())
    await asyncio.sleep(0.05)
    assert not log.path.exists()


def test_percentile_nearest_rank():
    assert percentile([], 0.9) == 0.0
    assert percentile([3.0], 0.9) == 3.0
    assert percentile([float(i) for i in range(1, 11)], 0.9) == 9.0


def test_summarize_and_cli(tmp_path, capsys):
    log = TranscriptLogger("s3", log_dir=tmp_path)
    log.write_event("config", params={"vad_stop": 0.6})
    log.write("assistant", "Xin chào", greeting=True)
    log.write_event("latency", seconds=1.0, stages={"llm_inference": 1.0})
    log.write("assistant", "Trả lời", interrupted=True)
    log.write_event("latency", seconds=2.0, stages={"llm_inference": 1.5, "transcription": 0.5})
    summary = summarize(log.path)
    assert summary.mean == 1.5 and summary.p90 == 2.0 and summary.interrupted == 1
    assert sum(summary.stages.values()) == pytest.approx(summary.mean)
    assert main(["latency", str(log.path)]) == 0
    out = capsys.readouterr().out
    assert "vad_stop=0.6" in out and "TB=1.50s" in out


def test_cli_latency_fails_without_data(tmp_path):
    log = TranscriptLogger("s4", log_dir=tmp_path)
    log.write("user", "alo")
    assert main(["latency", str(log.path)]) == 1
    assert main(["latency", str(tmp_path / "khong-co.jsonl")]) == 1


def test_tuning_params_never_contain_key(base_env):
    rendered = str(tuning_params(load_config(base_env)))
    assert base_env["OPENAI_API_KEY"] not in rendered and "sk-" not in rendered


async def test_search_result_reaches_callback(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    seen, returned = [], []

    class Params:
        arguments = {"query": "giá vàng"}

        @staticmethod
        async def result_callback(result):
            returned.append(result)

    await make_knowledge_handler(KnowledgeBase.from_file(cfg.knowledge_path), cfg, seen.append)(
        Params()
    )
    assert seen == returned and seen[0]["found"] is False


def test_prompt_refuses_when_hits_are_unrelated(base_env):
    assert "không trả lời đúng câu hỏi" in build_system_prompt(load_config(base_env))
