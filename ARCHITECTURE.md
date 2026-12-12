# Voice Agent Architecture Record

Ghi quyết định kiểm chứng được (số liệu, file, lệnh), không ghi API key.
`voice-agent submission-check` fail nếu còn chữ `TODO`.

## 1. System overview

**Domain:** thủ tục cấp, đổi, cấp lại thẻ căn cước.
**Người dùng:** người dân cần hỏi nhanh trước khi đi làm thẻ, kể cả người ngại đọc văn bản dài.
**Phạm vi:** nơi làm, giờ tiếp nhận, giấy tờ, các bước, thời hạn, tuổi đổi thẻ, mất/hỏng thẻ, lệ phí
và diện miễn, làm trên VNeID, trẻ em, sáp nhập địa giới, cảnh báo lừa đảo.
**Ngoài phạm vi:** hộ chiếu, cư trú, hộ tịch, bằng lái, tra cứu hồ sơ cá nhân → từ chối.

```mermaid
flowchart LR
    U(["Người dùng"]) -->|WebRTC| VAD["Silero VAD + smart-turn"]
    VAD --> STT["OpenAI STT"]
    STT --> GATE["RequireSearch<br/>khớp tài liệu thì bắt buộc tra cứu"]
    GATE --> LLM["OpenAI LLM"]
    LLM <-->|search_knowledge| KB[("knowledge/faq.md<br/>25 mục")]
    LLM --> TTS["OpenAI Realtime TTS"]
    TTS -->|WebRTC| U
    STT & LLM & KB -.-> LOG[("logs/transcript-*.jsonl")]
    OBS["UserBotLatencyObserver"] -.->|latency từng lượt| LOG
```

Mỗi file transcript là một phiên, gồm các dòng: `config` (tham số của phiên), `user`, `tool` (query,
found, điểm từng mục), `latency` (tổng và từng công đoạn), `assistant` (kèm cờ `interrupted`).
Nhờ vậy một câu trả lời sai truy được về STT, retrieval hay LLM.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Chỉ cần một API key cho cả pipeline; có khai báo tiếng Việt |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` | `gpt-4.1` nhanh hơn 0.4–0.7s trong lần đo nhỏ này nhưng tự thêm chi tiết ngoài tài liệu (mục 4, #3 và #6) |
| TTS | OpenAI `gpt-realtime-2.1-mini` | `marin`, `TTS_SPEED=1.0` | Dùng chung API key với STT và LLM. Nghe thử: giọng nghe được, nhưng tông giọng đôi lúc chập chờn, không đều giữa các câu |
| VAD / turn-taking | Silero + smart-turn | `VAD_STOP_SECS=1.0`, `VAD_CONFIDENCE=0.7` | Cấu hình duy nhất nghe đúng câu nói ngập ngừng (mục 4, #5) |
| Knowledge base | 25 mục; nguồn ghi ở đầu `knowledge/faq.md` | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Top 1 làm mất mục đúng khi nó đứng thứ hai (#2). Ngưỡng 0.2 và 0.25 cùng đạt 27/30, các ngưỡng khác thấp hơn (bảng dưới) |

Chọn `KB_MIN_SCORE` bằng `KB_MIN_SCORE=<x> voice-agent eval` (offline, 30 câu):

| `KB_MIN_SCORE` | 0.15 | 0.2 | 0.25 | 0.3 | 0.35 | 0.4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Đúng / 30 | 25 | 27 | 27 | 25 | 23 | 22 |

## 3. Grounding và an toàn

- **Bắt buộc tra cứu:** system prompt (`src/voice_agent/prompts.py`) yêu cầu gọi `search_knowledge` trước
  mọi câu trả lời kiến thức và chỉ dùng thông tin tool trả về. Chào hỏi, cảm ơn thì không cần.
- **Ép tra cứu bằng code:** với câu kể như "căn cước của em bị gãy đôi rồi", `gpt-4.1-mini` hay bỏ qua tool
  và tự trả lời, có lúc trái tài liệu. `src/voice_agent/grounding.py` thử tìm bằng chính câu nói; có kết quả
  thì đặt `tool_choice=required` cho lượt đó, và `tools.py` gỡ cờ khi tool chạy xong. Câu không khớp gì (cảm
  ơn, câu mơ hồ) vẫn để LLM tự quyết. Giới hạn: Pipecat không chuyển `tool_choice` cho Anthropic.
- **`found=false`:** bot nói câu từ chối cố định rồi gợi ý chủ đề khác. Tool trả `results` rỗng nên
  không có dữ liệu để suy diễn.
- **`found=true` nhưng lạc đề:** retrieval so khớp từ khoá nên "đăng ký kết hôn cần những gì" vẫn khớp
  mục "Đăng ký làm hoặc đổi căn cước online…" (0.36). Vì vậy prompt được thêm điều kiện: kết quả nói về
  chuyện khác thì cũng phải từ chối.
- **Thông tin có hạn:** lệ phí trong KB ghi rõ ngày hết hiệu lực để bot không nói như mức vĩnh viễn.
- **Dữ liệu cá nhân:** persona cấm hỏi hay nhắc lại số căn cước. Log chỉ có chữ, không có audio và API key.
  Nếu người dùng tự đọc số căn cước thì số đó vẫn nằm trong transcript; `logs/` không được commit.

## 4. Thí nghiệm tuning

Latency đo tự động bằng `UserBotLatencyObserver`: từ lúc người dùng thật sự ngừng nói (đã trừ ngược
`VAD_STOP_SECS`) đến lúc bot phát tiếng đầu tiên. Không tính câu chào. Đọc bằng
`voice-agent latency logs/transcript-<session>.jsonl`.

Mỗi cấu hình hỏi cùng 6 câu, mỗi lần chỉ đổi một tham số:

1. Muốn làm căn cước thì đến chỗ nào?
2. Lên công an làm thẻ thì trải qua những bước nào?
3. Mất thẻ xin cấp lại thì đóng bao nhiêu tiền?
4. Con tôi… ờ… 3 tuổi… muốn làm căn cước. *(cố tình ngập ngừng)*
5. Bao nhiêu tuổi phải đổi thẻ?
6. Đăng ký kết hôn cần những gì? *(phải từ chối)*

**Cách đo:** `scripts/synthetic_voice.py` phát cùng một bộ âm thanh (giọng máy Linh của macOS, file
`eval/tuning_questions.txt`) vào bot qua WebRTC, ngày 12/12/2026. Latency và câu trả lời lấy từ phiên chạy
thật với API OpenAI. Mỗi cấu hình chạy một phiên 6 câu, nên chênh lệch vài phần mười giây có thể chỉ là
dao động mạng. Cột "Đúng" chấm bằng cách đối chiếu câu trả lời với `knowledge/faq.md`.

Vòng 1, bản đầu của knowledge base và prompt:

| # | Thay đổi so với baseline | Latency TB (s) | p90 (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example` của đề, `VAD_STOP_SECS=0.2`) | 5.62 | 6.55 | 0 | 4/6 | Câu 1 trả lời sai là phải đặt lịch trước; câu 4 STT chép thành chữ Nhật |
| 1 | `VAD_STOP_SECS=0.6` | 5.85 | 7.24 | 0 | 4/6 | Cùng hai lỗi; 0.6s vẫn ngắn hơn quãng ngừng trong câu 4 |
| 2 | `KB_TOP_K=1` | 5.15 | 6.30 | 0 | 3/6 | Thêm lỗi ở câu 2: mục đúng không đứng đầu nên bot từ chối oan |
| 3 | `LLM_MODEL=gpt-4.1` | 4.89 | 5.76 | 0 | 4/6 | Câu 1 bịa "nơi cư trú", "lưu động tại trường học" |

Không tham số nào sửa được câu 1, vì lỗi nằm ở retrieval: LLM đổi "đến chỗ nào" thành "địa điểm làm căn
cước công dân", không khớp heading. Cách sửa: thêm "địa điểm" vào heading, coi "căn cước công dân" và "CCCD"
là "căn cước" khi tìm kiếm, yêu cầu LLM giữ nguyên từ ngữ người dùng khi gọi tool, cấm tự thêm chi tiết.

Vòng 2, sau khi sửa:

| # | Thay đổi so với baseline | Latency TB (s) | p90 (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 4 | Chỉ có bản sửa | 5.42 | 6.45 | 0 | 5/6 | Câu 1 đã đúng; câu 4 vẫn hỏng ở STT |
| 5 | Bản sửa + `VAD_STOP_SECS=1.0` **(chốt)** | 5.82 | 6.71 | 0 | 6/6 | Câu 4 nghe được "Con tôi ở ba tuổi muốn làm căn cước" |
| 6 | Bản sửa + `LLM_MODEL=gpt-4.1` | 5.03 | 6.38 | 0 | 4/6 | Câu 1 nói "thị trấn" trong khi tài liệu ghi "đặc khu"; câu 4 hỏng |

"Cắt lời" là bot nói chen khi người dùng chưa nói xong: không xảy ra lần nào vì smart-turn vẫn chờ. Ngập
ngừng gây hại theo cách khác: mỗi quãng im lặng dài hơn `VAD_STOP_SECS` cắt âm thanh thành một đoạn riêng
gửi cho STT, và các đoạn chỉ có một hai tiếng ("Con tôi", "ờ") bị nhận dạng sai sang ngôn ngữ khác.

Giả thuyết ban đầu đúng với #2 ở câu 2 nhưng sai ở câu 3 (LLM viết lại câu hỏi nên vẫn tìm đúng), và sai với
#3: `gpt-4.1` không chậm hơn.

Các số trên đo trước khi thêm bước ép tra cứu ở mục 3. Sau khi thêm, 10 câu kiểm tra lại bằng giọng máy có trung bình 6.90s, và
41 lượt giọng người có trung bình 5.73s.

**Kết luận:** chốt #5 (`VAD_STOP_SECS=1.0`, `gpt-4.1-mini`, `KB_TOP_K=3`). Đánh đổi khoảng 0.4s so với #4 để
không hỏng câu hỏi khi người dùng ngập ngừng, điều hay gặp khi hỏi thủ tục. Latency gần 6 giây vẫn chậm
so với hội thoại tự nhiên. Phần lớn nằm ở LLM (1.6s, gọi hai lần vì có tool) và STT (1.1s, không
streaming). Hướng giảm tiếp theo là STT streaming như Deepgram, chưa thử vì cần thêm API key.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | Retrieval offline: 4/5 câu trả `found=false`. Giọng máy và giọng người: đều từ chối đúng 5/5 câu |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | Giọng máy: "Cái đó bao nhiêu?" ban đầu bị đoán bừa, sau khi sửa prompt thì bot hỏi lại. Giọng người: đúng |
| Người dùng ngắt lời | Bot dừng nói, nghe câu mới; transcript ghi `interrupted=true` | Giọng máy: chen ngang sau 2 giây, bot dừng và trả lời đúng câu mới. Giọng người: đúng cả hai lần |
| Provider lỗi 401 | Lỗi được báo về client, phiên không sập nhưng bot im lặng | Đã thử ngày 12/12/2026 với key giả: STT và TTS báo 401, TTS tự kết nối lại, client nhận được thông báo lỗi |
| Provider lỗi 429 (hết hạn mức) | Lỗi được báo về client, phiên không sập nhưng bot im lặng | Gặp thật ngày 12/12/2026: cả STT, LLM và TTS báo 429. `voice-agent check --online` vẫn báo key hợp lệ, vì liệt kê model không tính vào hạn mức |
| Provider timeout | Như trên | Chưa tái hiện |
| Người dùng im lặng lâu | Bot chờ, không tự nói | Giọng máy: im lặng 30 giây, bot không tự nói. Giọng người: đúng |

## 6. Reproducibility

- Python 3.12 · `pipecat-ai` 1.18.0 · macOS · server chạy local.
- Phiên giọng người (mục 2 của `docs/EVALUATION.md`): MacBook Pro M1, wifi trường, loa ngoài, phòng yên tĩnh.
- Phiên giọng máy (mục 4): cùng máy, âm thanh đưa thẳng vào WebRTC, không qua loa và mic. Không ghi lại mạng
  của từng phiên, nên chênh lệch latency nhỏ giữa các cấu hình không đáng tin.
- Chạy: `cp .env.example .env`, điền `OPENAI_API_KEY`, rồi `voice-agent run`.
- Kiểm tra offline: `ruff check . && pytest -q && voice-agent eval`.

## 7. Bài nâng cao C — đo latency tự động

| File | Vai trò |
| --- | --- |
| `src/voice_agent/latency.py` | Gắn observer, ghi dòng `latency` và `config`; tính trung bình, p90, từng công đoạn |
| `src/voice_agent/bot.py` | Đăng ký observer, ghi kết quả tool vào transcript |
| `src/voice_agent/cli.py` | Lệnh `voice-agent latency <file...>` |
| `tests/test_latency.py` | Chạy observer thật với đồng hồ giả; kiểm tra câu chào không bị tính là một lượt |

Dùng observer có sẵn của Pipecat thay vì tự trừ hai mốc `UserStoppedSpeakingFrame` và
`BotStartedSpeakingFrame`, vì mốc đầu chỉ phát ra sau khi VAD và smart-turn chờ xong. Tính từ đó sẽ bỏ
sót đúng phần mà `VAD_STOP_SECS` gây ra. p90 theo nearest-rank nên luôn là một giá trị đã đo thật.
