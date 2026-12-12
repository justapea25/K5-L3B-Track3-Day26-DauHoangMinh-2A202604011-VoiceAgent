from __future__ import annotations

import asyncio

import pytest
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.frames.frames import (
    LLMContextFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.services.llm_service import FunctionCallFromLLM, LLMService
from pipecat.tests.utils import run_test

from voice_agent.config import load_config
from voice_agent.grounding import RequireSearch, tool_choice_for
from voice_agent.knowledge import KnowledgeBase
from voice_agent.services import build_llm
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler

from .conftest import ROOT


@pytest.fixture
def cfg(base_env):
    return load_config({**base_env, "KNOWLEDGE_PATH": str(ROOT / "knowledge" / "faq.md")})


@pytest.fixture
def kb(cfg):
    return KnowledgeBase.from_file(cfg.knowledge_path)


def user(text):
    return {"role": "user", "content": text}


@pytest.mark.parametrize(
    "text",
    [
        "Căn cước của em bị gãy đôi rồi.",
        "Có người gọi điện bảo chuyển tiền để làm thẻ căn cước.",
        "Mấy tuổi thì phải đổi thẻ?",
    ],
)
def test_matching_utterance_must_search(kb, cfg, text):
    assert tool_choice_for(kb, cfg, [user(text)]) == "required"


@pytest.mark.parametrize("text", ["Cảm ơn nhé.", "Cái đó bao nhiêu?", "Giá vàng hôm nay?", ""])
def test_other_utterances_are_left_to_the_llm(kb, cfg, text):
    assert tool_choice_for(kb, cfg, [user(text)]) == "auto"


def test_not_forced_again_after_tool_result(kb, cfg):
    messages = [user("Mấy tuổi thì phải đổi thẻ?"), {"role": "tool", "content": "{}"}]
    assert tool_choice_for(kb, cfg, messages) == "auto"
    assert tool_choice_for(kb, cfg, []) == "auto"


async def test_processor_sets_choice_that_reaches_openai(kb, cfg):
    context = LLMContext(
        messages=[user("Căn cước của em bị gãy đôi rồi.")],
        tools=ToolsSchema(standard_tools=[knowledge_tool_schema()]),
    )
    await run_test(
        RequireSearch(kb, cfg),
        frames_to_send=[LLMContextFrame(context)],
        expected_down_frames=[LLMContextFrame],
    )
    assert context.tool_choice == "required"
    adapter = build_llm(cfg, "x").get_llm_adapter()
    params = await adapter.get_llm_invocation_params(context, convert_developer_to_user=False)
    assert params["tool_choice"] == "required"


class ObedientLLM(LLMService):
    """Gọi tool mỗi khi bị ép ``required``, ngược lại thì trả lời. Không dùng mạng."""

    def __init__(self):
        super().__init__()
        self.choices = []

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if not isinstance(frame, LLMContextFrame):
            await self.push_frame(frame, direction)
            return
        self.choices.append(frame.context.tool_choice)
        if len(self.choices) > 5:
            return
        await self.push_frame(LLMFullResponseStartFrame())
        if frame.context.tool_choice == "required":
            call = FunctionCallFromLLM(
                function_name=SEARCH_KNOWLEDGE,
                tool_call_id=str(len(self.choices)),
                arguments={"query": "thẻ bị gãy"},
                context=frame.context,
            )
            await self.run_function_calls([call])
        else:
            await self.push_frame(LLMTextFrame("Bạn làm thủ tục cấp lại."))
        await self.push_frame(LLMFullResponseEndFrame())


async def test_llm_answers_after_one_search_in_real_pipeline(kb, cfg):
    """Hồi quy: yêu cầu sau khi có kết quả tool không đi qua RequireSearch, từng gây lặp vô hạn."""
    context = LLMContext(messages=[user("Căn cước của em bị gãy đôi rồi.")])
    _, assistant = LLMContextAggregatorPair(context)
    llm = ObedientLLM()
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))

    from pipecat.tests.utils import SleepFrame

    await run_test(
        Pipeline([RequireSearch(kb, cfg), llm, assistant]),
        frames_to_send=[LLMContextFrame(context), SleepFrame(sleep=0.5)],
    )
    await asyncio.sleep(0)
    assert llm.choices == ["required", "auto"]
