# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Đậu Hoàng Minh, 2A202604011
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Thủ tục cấp, đổi, cấp lại thẻ căn cước

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <https://drive.google.com/file/d/1mgwoGasaq8erCZeFmXebMe8w_m77CVlX/view?usp=sharing>

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Claude Code (Claude Opus 5.5) | Tìm nguồn và soạn `knowledge/faq.md`; viết `eval/questions.json`; code và test bài nâng cao C (`latency.py`, lệnh `voice-agent latency`); sửa system prompt và tìm kiếm; bước ép tra cứu (`grounding.py`); viết và chạy `scripts/synthetic_voice.py` để đo tuning bằng giọng máy; chấm câu trả lời của bot từ transcript (cả giọng máy và giọng người); soạn `ARCHITECTURE.md` và `docs/EVALUATION.md`. Phần giọng người và video demo do người nộp tự nói và tự quay |

Không dùng AI thì ghi "Không sử dụng".
