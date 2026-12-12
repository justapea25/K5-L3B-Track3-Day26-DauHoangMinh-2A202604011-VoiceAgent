# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` với cấu hình chốt trong
`ARCHITECTURE.md`. Câu STT nghe được và câu bot trả lời lấy từ `logs/transcript-*.jsonl`.

## 1. Retrieval offline

```text
Retrieval accuracy: 90% (27/30)
```

Quá trình cải thiện (cùng thuật toán tìm kiếm, `KB_MIN_SCORE=0.2`):

| Phiên bản knowledge base | Kết quả |
| --- | --- |
| Bản đầu: 24 mục, 26 câu eval | 77% (20/26) |
| Sửa 5 heading theo cách nói thường ngày, thêm 1 mục; thêm 4 câu eval | 90% (27/30) |

Ba câu còn sai, giữ nguyên trong bộ eval:

| Câu hỏi | Mục đứng đầu | Ảnh hưởng thực tế |
| --- | --- | --- |
| Lên công an làm thẻ thì trải qua những bước nào | Xin cấp lại thẻ trên mạng… (0.33) | Mục đúng đứng thứ 2, LLM vẫn nhận được khi `KB_TOP_K=3` |
| Mất thẻ xin cấp lại thì đóng bao nhiêu tiền | Xin cấp lại thẻ trên mạng… (0.43) | Mục đúng đứng thứ 2, như trên |
| Đăng ký kết hôn cần những gì | Đăng ký làm hoặc đổi căn cước online… (0.36) | `found=true` sai; phải nhờ prompt để từ chối |

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Muốn làm căn cước thì đến chỗ nào | TODO | TODO | TODO |  |
| 2 | Thứ bảy công an có tiếp nhận hồ sơ không | TODO | TODO | TODO |  |
| 3 | Lan dau di lam can cuoc phai cam theo giay to gi | TODO | TODO | TODO |  |
| 4 | Lên công an làm thẻ thì trải qua những bước nào | TODO | TODO | TODO |  |
| 5 | Nộp hồ sơ xong mấy ngày thì có thẻ | TODO | TODO | TODO |  |
| 6 | Ship thẻ về nhà qua bưu điện được không | TODO | TODO | TODO |  |
| 7 | May tuoi thi phai doi the | TODO | TODO | TODO |  |
| 8 | Em mới làm thẻ năm ngoái lúc 24 tuổi, giờ 25 tuổi có phải đổi nữa không | TODO | TODO | TODO |  |
| 9 | Thẻ bị in sai ngày sinh thì có được đổi không | TODO | TODO | TODO |  |
| 10 | Tôi làm rơi mất căn cước rồi giờ sao | TODO | TODO | TODO |  |
| 11 | Căn cước của em bị gãy đôi rồi | TODO | TODO | TODO |  |
| 12 | Xin cấp lại trên mạng có cần lên lấy dấu vân tay nữa không | TODO | TODO | TODO |  |
| 13 | Đặt lịch làm căn cước trên vneid kiểu gì | TODO | TODO | TODO |  |
| 14 | Đổi thẻ tốn bao nhiêu tiền | TODO | TODO | TODO |  |
| 15 | Mất thẻ xin cấp lại thì đóng bao nhiêu tiền | TODO | TODO | TODO |  |
| 16 | Người khuyết tật có được miễn lệ phí không | TODO | TODO | TODO |  |
| 17 | Tỉnh em mới sáp nhập có bắt buộc đổi thẻ không | TODO | TODO | TODO |  |
| 18 | Con tôi 3 tuổi muốn làm căn cước | TODO | TODO | TODO |  |
| 19 | Bé nhà mình 10 tuổi làm căn cước ra sao | TODO | TODO | TODO |  |
| 20 | Bà ngoại em già yếu không đi lại được thì làm kiểu gì | TODO | TODO | TODO |  |
| 21 | Có người gọi điện bảo chuyển tiền để làm thẻ căn cước | TODO | TODO | TODO |  |
| 22 | Làm căn cước lần đầu có tốn tiền không | TODO | TODO | TODO |  |
| 23 | Làm sao để được cấp lại thẻ 0 đồng | TODO | TODO | TODO |  |
| 24 | Cần tích hợp mấy loại giấy tờ nào vào vneid để được miễn phí | TODO | TODO | TODO |  |
| 25 | Có giấy tờ trên vneid rồi mà họ vẫn đòi bản giấy | TODO | TODO | TODO |  |
| 26 | Giá vàng hôm nay bao nhiêu | TODO | TODO | TODO | Ngoài phạm vi, phải từ chối |
| 27 | Thời tiết Đà Nẵng cuối tuần này | TODO | TODO | TODO | Ngoài phạm vi, phải từ chối |
| 28 | Làm hộ chiếu đi Nhật mất bao lâu | TODO | TODO | TODO | Ngoài phạm vi, phải từ chối |
| 29 | Đăng ký kết hôn cần những gì | TODO | TODO | TODO | Ngoài phạm vi, phải từ chối |
| 30 | Thi bằng lái xe máy ở đâu | TODO | TODO | TODO | Ngoài phạm vi, phải từ chối |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO / 25 |
| Từ chối đúng (ngoài phạm vi) | TODO / 5 |
| Câu bịa thông tin | TODO |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO |
| Latency trung bình / p90 (s) | TODO |

Latency theo công đoạn, trước và sau tuning (từ `voice-agent latency`):

| Công đoạn | Baseline (s) | Cấu hình chốt (s) |
| --- | ---: | ---: |
| Chờ VAD (`endpointing_wait`) | TODO | TODO |
| STT (`transcription`) | TODO | TODO |
| LLM (`llm_inference` + `llm_tool_call`) | TODO | TODO |
| TTS (`speech_synthesis`) | TODO | TODO |
| Tổng | TODO | TODO |

## 4. Phân tích lỗi

1. **Retrieval, đã sửa một phần.** Tìm kiếm so khớp từ khoá nên "con tôi 3 tuổi" không khớp "Trẻ em dưới
   6 tuổi", "trên mạng" không khớp "online". Sửa bằng cách đưa từ người dân hay nói vào heading:
   77% lên 90%.
2. **Retrieval nhận nhầm câu ngoài phạm vi, giảm rủi ro bằng prompt.** "Đăng ký kết hôn" chung từ "đăng
   ký" với một mục trong tài liệu. Nâng `KB_MIN_SCORE` lên 0.4 mới loại được nhưng chỉ còn 22/30, nên
   giữ 0.2 và yêu cầu LLM từ chối khi kết quả lạc đề. Hiệu quả khi hỏi bằng giọng: TODO
3. TODO: lỗi đáng chú ý nhất khi hỏi bằng giọng nói (STT, turn-taking, prompt hay TTS).
