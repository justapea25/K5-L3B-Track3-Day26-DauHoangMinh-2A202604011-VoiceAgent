"""Ép LLM tra cứu khi câu nói của người dùng khớp tài liệu.

Prompt đã yêu cầu gọi tool, nhưng đo thực tế cho thấy với câu kể ("căn cước của em bị gãy đôi rồi")
model nhỏ bỏ qua tool và tự trả lời, có lúc trái tài liệu. Vì vậy quyết định "có cần tra cứu không"
được chuyển sang code: thử tìm bằng chính câu nói, có kết quả thì lượt đó bắt buộc gọi tool.
Câu không khớp gì (cảm ơn, câu mơ hồ, ngoài phạm vi) vẫn để LLM tự quyết.

Pipecat chỉ chuyển ``tool_choice`` cho OpenAI; với Anthropic bước này không có tác dụng.
"""

from __future__ import annotations

from pipecat.frames.frames import Frame, LLMContextFrame
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

from .config import AgentConfig
from .knowledge import KnowledgeBase


def tool_choice_for(kb: KnowledgeBase, cfg: AgentConfig, messages: list) -> str:
    """``required`` nếu đang tới lượt trả lời một câu khớp tài liệu, ngược lại ``auto``.

    ``required`` được gỡ khi tool chạy xong, trong ``tools.make_knowledge_handler``.
    """
    last = messages[-1] if messages else None
    if not isinstance(last, dict) or last.get("role") != "user":
        return "auto"
    content = last.get("content")
    if isinstance(content, list):
        content = " ".join(p.get("text", "") for p in content if isinstance(p, dict))
    hits = kb.search(str(content or ""), top_k=1, min_score=cfg.kb_min_score)
    return "required" if hits else "auto"


class RequireSearch(FrameProcessor):
    """Đặt giữa user aggregator và LLM."""

    def __init__(self, kb: KnowledgeBase, cfg: AgentConfig):
        super().__init__()
        self._kb = kb
        self._cfg = cfg

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame):
            choice = tool_choice_for(self._kb, self._cfg, frame.context.messages)
            frame.context.set_tool_choice(choice)
        await self.push_frame(frame, direction)
