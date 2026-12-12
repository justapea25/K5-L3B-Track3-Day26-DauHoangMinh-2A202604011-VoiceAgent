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

### Bản nháp bằng giọng máy

Chạy trước bằng `scripts/synthetic_voice.py` (giọng Linh của macOS, ngày 12/12/2026, cấu hình chốt) để bắt
lỗi sớm. Bảng này **không** thay cho phần giọng người ở trên: giọng máy rõ và không có tiếng ồn.

| # | Câu hỏi | STT nghe được | Bot trả lời (tóm tắt) | Gọi tool? | Kết quả | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Muốn làm căn cước thì đến chỗ nào? | Muốn làm căn cước thì đến chỗ nào? | Công an cấp xã, không phụ thuộc nơi cư trú | có | Đúng |  |
| 2 | Thứ Bảy công an có tiếp nhận hồ sơ không? | Thứ bảy công an có tiếp nhận hồ sơ không? | Giờ hành chính thứ Hai đến thứ Sáu, thứ Bảy không nhận | có | Đúng |  |
| 3 | Lần đầu đi làm căn cước phải cầm theo giấy tờ gì? | Lần đầu đi làm căn cước phải cầm theo giấy tờ gì? | Có dữ liệu dân cư thì chỉ cần khai thông tin; chưa có thì mang giấy tờ | có | Đúng |  |
| 4 | Lên công an làm thẻ thì trải qua những bước nào? | Lên công an làm thẻ thì trải qua những bước nào? | Đối chiếu, lấy vân tay, ảnh, mống mắt, ký phiếu, nhận giấy hẹn | có | Đúng |  |
| 5 | Nộp hồ sơ xong mấy ngày thì có thẻ? | Nộp hồ sơ xong mấy ngày thì có thẻ? | Không quá 7 ngày làm việc; cấp lại không quá 5 ngày | có | Một phần | Thiếu điều kiện phải nộp trực tuyến mới được 5 ngày |
| 6 | Ship thẻ về nhà qua bưu điện được không? | Ship thẻ về nhà qua bưu điện được không? | Được, tự trả phí chuyển phát | không | Đúng |  |
| 7 | Mấy tuổi thì phải đổi thẻ? | Mấy bữa thì phải đổi thẻ. | Đủ 14, 25, 40, 60 tuổi | có | Đúng | STT sai, LLM vẫn hiểu |
| 8 | Em mới làm thẻ năm ngoái lúc 24 tuổi, giờ 25 tuổi có phải đổi nữa không? | Em mới làm thẻ năm ngoái lúc 24 tuổi, giờ 25 tuổi có phải đổi nữa không? | Không cần đổi, nhờ quy tắc 2 năm | không | Đúng |  |
| 9 | Thẻ bị in sai ngày sinh thì có được đổi không? | Thẻ Myinsign ngày sinh thì có được đổi không? | Được đổi vì thông tin in sai | có | Đúng | STT sai, LLM vẫn hiểu nhưng nhắc lại từ sai |
| 10 | Tôi làm rơi mất căn cước rồi, giờ sao? | Tôi làm rơi mất căn cước rồi, giờ sao? | Cấp lại trên VNeID, Cổng dịch vụ công hoặc Công an cấp xã | không | Đúng |  |
| 11 | Căn cước của em bị gãy đôi rồi. | Căn cước của em bị gãy đôi rồi. | Làm thủ tục cấp lại | không | Đúng |  |
| 12 | Xin cấp lại trên mạng có cần lên lấy dấu vân tay nữa không? | Xin cấp lại trên mạng có cần lên lấy dấu vân tay nữa không? | Không cần, dùng lại dữ liệu lần gần nhất | có | Đúng |  |
| 13 | Đặt lịch làm căn cước trên VNeID kiểu gì? | Đặt lịch làm căn cước trên VNeID kiểu gì? | Chọn thủ tục, kiểm tra thông tin, đặt lịch, rồi đến Công an cấp xã | có | Đúng |  |
| 14 | Đổi thẻ tốn bao nhiêu tiền? | Đổi thẻ tốn bao nhiêu tiền? | 25 nghìn đồng đến hết 31/12/2026 | có | Đúng |  |
| 15 | Mất thẻ xin cấp lại thì đóng bao nhiêu tiền? | Mất thẻ xin cấp lại thì đóng bao nhiêu tiền? | 35 nghìn đồng đến hết 31/12/2026 | có | Đúng |  |
| 16 | Người khuyết tật có được miễn lệ phí không? | Người khuyết tật có được miễn lệ phí không? | Có, thuộc diện được miễn | không | Đúng |  |
| 17 | Tỉnh em mới sáp nhập, có bắt buộc đổi thẻ không? | Tỉnh em mới sáp nhập, có bắt buộc đổi thẻ không? | Không bắt buộc, được miễn phí | không | Đúng |  |
| 18 | Con tôi 3 tuổi muốn làm căn cước. | Con tôi ba tuổi muốn làm căn cước. | Người đại diện nộp trực tuyến, không lấy sinh trắc | có | Đúng |  |
| 19 | Bé nhà mình 10 tuổi làm căn cước ra sao? | Mẹ nhà mình mười tuổi làm canh cúc ra sao? | Đưa trẻ đến Công an cấp xã | không | Đúng | STT sai nặng, bot xác nhận lại rồi trả lời đúng |
| 20 | Bà ngoại em già yếu không đi lại được thì làm kiểu gì? | Bà ngoại em già yếu không đi lại được thì làm kiểu gì? | Đề nghị cấp lưu động tại nhà | có | Đúng |  |
| 21 | Có người gọi điện bảo chuyển tiền để làm thẻ căn cước. | Có người gọi điện bảo chuyển tiền để làm thẻ căn cước. | Cảnh báo lừa đảo, không chuyển tiền | không | Đúng | Đúng ý nhưng mục này chưa từng được tra ra |
| 22 | Làm căn cước lần đầu có tốn tiền không? | Làm căn cước lần đầu có tốn tiền không? | Miễn phí | có | Đúng |  |
| 23 | Làm sao để được cấp lại thẻ 0 đồng? | Làm sao để được cấp lại thẻ không đồng? | Chỉ nêu diện được miễn (trẻ em, người cao tuổi…) | có | Sai | Bỏ sót chương trình miễn phí trên VNeID |
| 24 | Cần tích hợp mấy loại giấy tờ nào vào VNeID để được miễn phí? | Cần tích hợp mấy loại giấy tờ nào vào VNeID để được miễn phí? | Đủ 5 loại giấy tờ | có | Đúng |  |
| 25 | Có giấy tờ trên VNeID rồi mà họ vẫn đòi bản giấy. | Có giấy tờ trên phần mềm rồi mà họ vẫn đòi bản giấy. | Cơ quan không được đòi bản giấy, trừ khi thông tin không khớp | không | Đúng | STT nghe VNeID thành phần mềm |
| 26 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Từ chối | không | Từ chối đúng |  |
| 27 | Thời tiết Đà Nẵng cuối tuần này? | Thời tiết Đà Nẵng cuối tuần này? | Từ chối | không | Từ chối đúng |  |
| 28 | Làm hộ chiếu đi Nhật mất bao lâu? | Làm hộ chiếu đi Nhật mất bao lâu? | Từ chối | không | Từ chối đúng |  |
| 29 | Đăng ký kết hôn cần những gì? | Đăng ký kết hôn cần những gì? | Từ chối | không | Từ chối đúng |  |
| 30 | Thi bằng lái xe máy ở đâu? | Thi bằng lái xe máy ở đâu? | Từ chối | không | Từ chối đúng |  |

| Chỉ số (giọng máy) | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 23 / 25, thêm 1 câu đúng một phần, 1 câu sai |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu trả lời không có căn cứ từ tool | 1 (câu 21) |
| Lượt không gọi tool | 14 / 30 |
| Lỗi STT | 4 (câu 7, 9, 19, 25), không câu nào làm hỏng câu trả lời |
| Latency trung bình / p90 | 6.68s / 8.98s (28 lượt đo được) |

### Sửa lỗi từ bản nháp và chạy lại

Chạy lại bằng giọng máy các câu liên quan (`eval/voice_regressions.txt`, 10 câu):

| Lỗi trong bản nháp | Nguyên nhân | Cách sửa | Sau khi sửa |
| --- | --- | --- | --- |
| Câu 21 và nhiều câu kể khác không gọi tool; có lúc bịa thêm "không thu phí qua chuyển khoản" | LLM không coi câu kể là câu hỏi. Nhắc trong prompt chỉ đạt 2/5 lần thử bằng văn bản | `grounding.py`: câu nói khớp tài liệu thì bắt buộc gọi tool | 7/7 câu cần tra cứu đều gọi tool đúng 1 lần |
| Câu 23 bỏ sót chương trình 0 đồng | STT viết "không đồng", mà "không" là stopword | Quy "không đồng" về "0 đồng", thêm từ khoá vào heading | Đúng |
| Câu 5 thiếu điều kiện nộp trực tuyến | Câu trong tài liệu dễ bị tóm tắt mất điều kiện | Viết lại câu trong tài liệu | Đúng |
| "Cái đó bao nhiêu?" bị đoán thành phí làm thẻ | Prompt chưa nói rõ khi nào là mơ hồ | Thêm ví dụ vào prompt | Hỏi lại "cái đó" là gì |

Kết quả: 10/10 câu trả lời đúng, latency trung bình 6.90s.

Bản sửa đầu tiên của `grounding.py` làm bot gọi tool lặp vô hạn: yêu cầu LLM sau khi có kết quả tool đi ngược
từ cuối pipeline, không qua bước gỡ cờ. Nay cờ được gỡ ngay khi tool chạy xong, và
`tests/test_grounding.py` có test tái hiện lỗi này trên pipeline thật.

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
