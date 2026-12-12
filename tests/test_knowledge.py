from __future__ import annotations

import pytest

from voice_agent.config import load_config
from voice_agent.knowledge import (
    KnowledgeBase,
    KnowledgeBaseError,
    canonical_query,
    normalize,
    parse_markdown,
)
from voice_agent.tools import search_knowledge

from .conftest import ROOT

KB_TEXT = """# Tiêu đề bị bỏ qua
Đoạn mở đầu bị bỏ qua.

## Giờ mở cửa thư viện?
Thư viện mở cửa từ 8 giờ đến 21 giờ các ngày trong tuần.

## Làm thẻ thư viện ở đâu?
Làm thẻ tại quầy lễ tân tầng 1, mang theo thẻ sinh viên.
"""


def test_normalize_strips_vietnamese_diacritics():
    assert normalize("Độ TRỄ là gì?") == "do tre la gi"


def test_parse_markdown_entries():
    entries = parse_markdown(KB_TEXT)
    assert [e.question for e in entries] == ["Giờ mở cửa thư viện?", "Làm thẻ thư viện ở đâu?"]
    assert entries[0].answer.startswith("Thư viện mở cửa")


def test_question_without_answer_is_rejected():
    with pytest.raises(KnowledgeBaseError, match="không có câu trả lời"):
        parse_markdown("## Câu hỏi?\n\n## Câu khác?\nCó trả lời.")


def test_search_matches_without_diacritics():
    kb = KnowledgeBase(parse_markdown(KB_TEXT))
    hits = kb.search("gio mo cua thu vien")
    assert hits[0].entry.question == "Giờ mở cửa thư viện?"
    assert 0 < hits[0].score <= 1


def test_out_of_scope_question_not_found(base_env):
    kb = KnowledgeBase(parse_markdown(KB_TEXT))
    cfg = load_config(base_env)
    result = search_knowledge(kb, cfg, "giá vàng hôm nay")
    assert result["found"] is False and result["results"] == []


def test_empty_query_not_found(base_env):
    kb = KnowledgeBase(parse_markdown(KB_TEXT))
    assert search_knowledge(kb, load_config(base_env), "   ")["found"] is False


def test_project_knowledge_base_is_valid():
    """Knowledge base của học viên phải parse được — chạy cả trên CI."""
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    assert len(kb) >= 5
    questions = [e.question for e in kb.entries]
    assert len(questions) == len(set(questions)), "Có câu hỏi bị trùng heading"


@pytest.mark.parametrize(
    "query",
    ["địa điểm làm căn cước công dân", "làm căn cước công dân ở đâu", "làm CCCD ở đâu"],
)
def test_where_to_apply_found_whatever_the_card_is_called(query):
    """Hồi quy: LLM viết lại câu hỏi thành "căn cước công dân" làm tìm nhầm mục."""
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    top = [h.entry.question for h in kb.search(query, top_k=3, min_score=0.2)]
    assert any(q.startswith("Địa điểm làm căn cước") for q in top), top


def test_alias_only_replaces_whole_words():
    assert canonical_query("Đổi CCCD") == "doi can cuoc"
    assert canonical_query("xcccdx") == "xcccdx"


def test_zero_dong_spoken_as_words():
    """Hồi quy: "0 đồng" bị STT viết thành "không đồng"."""
    kb = KnowledgeBase.from_file(ROOT / "knowledge" / "faq.md")
    top = [h.entry.question for h in kb.search("cấp lại thẻ căn cước không đồng", 3, 0.2)]
    assert any("0 đồng" in q for q in top), top
