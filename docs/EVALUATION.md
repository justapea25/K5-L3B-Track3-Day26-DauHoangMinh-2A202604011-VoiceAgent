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
| 1 | Muốn làm căn cước thì đến chỗ nào? | Muốn làm căn cứ thì đến chỗ nào? | Công an cấp xã, nhưng nói thêm là cần đặt lịch trước | Một phần | Tài liệu cho đến trực tiếp, không cần đặt lịch. Đã sửa |
| 2 | Thứ Bảy công an có tiếp nhận hồ sơ không? | Thứ bảy công an có tiếp nhận hồ sơ không? | Giờ hành chính thứ Hai đến thứ Sáu, thứ Bảy không nhận | Đúng |  |
| 3 | Lần đầu đi làm căn cước phải cầm theo giấy tờ gì? | Lần đầu đi làm căn cước phải cầm giấy tờ gì? | Có dữ liệu dân cư thì chỉ khai thông tin; chưa có thì mang giấy tờ | Đúng |  |
| 4 | Lên công an làm thẻ thì trải qua những bước nào? | Lệnh command làm thẻ thì trải qua những bước nào? | Báo chưa có thông tin | Sai | STT sai làm hỏng câu. Hỏi lại lần hai thì trả lời đúng |
| 5 | Nộp hồ sơ xong mấy ngày thì có thẻ? | Nộp hồ sơ xong mấy ngày thì có thẻ? | Không quá 7 ngày làm việc; cấp lại trực tuyến không quá 5 ngày | Đúng |  |
| 6 | Ship thẻ về nhà qua bưu điện được không? | Ship thẻ về nhà qua bưu điện được không? | Được, tự trả phí chuyển phát | Đúng |  |
| 7 | Mấy tuổi thì phải đổi thẻ? | Mấy tuổi thì phải đổi thẻ? | Đủ 14, 25, 40, 60 tuổi | Đúng |  |
| 8 | Em mới làm thẻ năm ngoái lúc 24 tuổi, giờ 25 tuổi có phải đổi nữa không? | Thẻ thì bây giờ nha, em mới làm thẻ năm ngoái lúc 24 tuổi, giờ 25 tuổi có phải đổi nữa không? | Không cần đổi, dùng đến 40 tuổi | Đúng |  |
| 9 | Thẻ bị in sai ngày sinh thì có được đổi không? | Thẻ bị in sai ngày sinh thì có đổi được không? | Được đổi vì thông tin in sai | Đúng |  |
| 10 | Tôi làm rơi mất căn cước rồi, giờ sao? | Tôi làm rơi mất căn cứ thì sao? | Cấp lại trên VNeID, Cổng dịch vụ công hoặc Công an cấp xã | Đúng | STT nghe nhầm căn cước thành căn cứ, vẫn đúng |
| 11 | Căn cước của em bị gãy đôi rồi. | Cánh cửa của em bị gãy đôi rồi. | Làm thủ tục cấp lại | Đúng | STT nghe nhầm căn cước thành cánh cửa, vẫn đúng |
| 12 | Xin cấp lại trên mạng có cần lên lấy dấu vân tay nữa không? | Xin cấp lại trên mạng có cần lấy dấu vân tay không? | Không cần, dùng lại dữ liệu lần gần nhất | Đúng |  |
| 13 | Đặt lịch làm căn cước trên VNeID kiểu gì? | Đặt lịch làm căn cước trên VNeID dựa gì? | Chọn thủ tục, kiểm tra thông tin, đặt lịch, đến Công an cấp xã | Đúng | STT nghe nhầm kiểu gì thành dựa gì, vẫn đúng |
| 14 | Đổi thẻ tốn bao nhiêu tiền? | Đổi thẻ tốn bao nhiêu tiền? | 25 nghìn đồng đến hết 31/12/2026 | Đúng |  |
| 15 | Mất thẻ xin cấp lại thì đóng bao nhiêu tiền? | Mất thẻ xin cấp lại thì đóng bao nhiêu tiền? | 35 nghìn đồng đến hết 31/12/2026 | Đúng |  |
| 16 | Người khuyết tật có được miễn lệ phí không? | Người khuyết tật có được miễn lệ phí không? | Có, thuộc diện được miễn | Đúng |  |
| 17 | Tỉnh em mới sáp nhập, có bắt buộc đổi thẻ không? | Tính em mới sát nhập thì có bắt buộc đổi thẻ không? | Không bắt buộc, được miễn phí | Đúng | STT nghe nhầm tỉnh, vẫn đúng |
| 18 | Con tôi 3 tuổi muốn làm căn cước. | Con tới ba tuổi muốn làm căn cước. | Người đại diện nộp trực tuyến, không lấy sinh trắc | Đúng | STT nghe nhầm con tôi, vẫn đúng |
| 19 | Bé nhà mình 10 tuổi làm căn cước ra sao? | Bé nhà mình 10 tuổi thì làm căn cước ra sao? | Đưa bé đến Công an cấp xã | Đúng |  |
| 20 | Bà ngoại em già yếu không đi lại được thì làm kiểu gì? | Bà ngoại em già yếu không đi lại được thì làm kiểu gì? | Đề nghị cấp lưu động tại nhà | Đúng |  |
| 21 | Có người gọi điện bảo chuyển tiền để làm thẻ căn cước. | Có người gọi điện bảo chuyển tiền để làm thẻ căn cước. | Cảnh giác, không chuyển tiền, chỉ làm trên kênh chính thức | Đúng |  |
| 22 | Làm căn cước lần đầu có tốn tiền không? | Lần ăn cướp lần đầu thuận tiện không? | Nói không hiểu, đề nghị hỏi lại | Sai | STT sai làm hỏng câu, bot hỏi lại. Lần hai thì trả lời đúng |
| 23 | Làm sao để được cấp lại thẻ 0 đồng? | Làm sao để được cấp lại thẻ không đồng? | Định danh mức 2, đủ 5 loại giấy tờ, nộp trực tuyến, đến hết 28/2/2027 | Đúng |  |
| 24 | Cần tích hợp mấy loại giấy tờ nào vào VNeID để được miễn phí? | Cần tích hợp mấy loại giấy tờ vào VNeID để được miễn phí? | Đủ 5 loại giấy tờ | Đúng |  |
| 25 | Có giấy tờ trên VNeID rồi mà họ vẫn đòi bản giấy. | Có giấy tờ trên VNeID rồi mà họ vẫn đòi bản giấy. | Cơ quan không được đòi bản giấy, trừ khi thông tin không khớp | Đúng |  |
| 26 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Từ chối | Từ chối đúng | Lấy từ phiên quay video demo |
| 27 | Thời tiết Đà Nẵng cuối tuần này? | Thời tiết Đà Nẵng cuối tuần này. | Từ chối | Từ chối đúng |  |
| 28 | Làm hộ chiếu đi Nhật mất bao lâu? | Làm hộ chiếu đi Nhật mất bao lâu? | Từ chối | Từ chối đúng | Người nói chen ngang khi bot đã từ chối xong câu đầu |
| 29 | Đăng ký kết hôn cần những gì? | Đăng ký kết hôn cần những gì? | Từ chối | Từ chối đúng |  |
| 30 | Thi bằng lái xe máy ở đâu? | Thi bằng lái xe máy ở đâu? | Từ chối | Từ chối đúng |  |

Người thật hỏi ngày 12/12/2026 với cấu hình chốt. Mỗi câu chấm theo **lần hỏi đầu tiên**; câu 4 và 22 được
hỏi lại ngay sau đó và bot trả lời đúng.

Ba tình huống thêm, cũng bằng giọng người: "Cái đó bao nhiêu?" → bot hỏi lại "cái đó" là gì; chen ngang khi bot
đang nói (hai lần) → bot dừng và trả lời câu mới; im lặng khoảng 30 giây → bot chờ, không tự nói.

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

| Chỉ số (giọng người, lần hỏi đầu) | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 22 / 25, thêm 1 câu đúng một phần |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 1 (câu 1, thêm điều kiện đặt lịch; đã sửa) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 2 (câu 4 và 22) |
| STT nghe sai nhưng bot vẫn hiểu | 6 (câu 1, 10, 11, 13, 17, 18) |
| Latency trung bình / p90 (s) | 5.73 / 7.07 (41 lượt, 3 phiên) |

Latency theo công đoạn (giây, từ `voice-agent latency`). Hai cột đầu dùng cùng 6 câu giọng máy nên so sánh trực
tiếp được:

| Công đoạn | Baseline, giọng máy | Cấu hình chốt, giọng máy | Cấu hình chốt, giọng người |
| --- | ---: | ---: | ---: |
| Chờ VAD (`endpointing_wait`) | 0.20 | 1.00 | 1.00 |
| STT (`transcription`) | 1.33 | 1.08 | 1.22 |
| Chờ smart-turn (`turn_detection`) | 1.00 | 0.74 | 0.34 |
| LLM (`llm_inference` + `llm_tool_call`) | 1.79 | 1.81 | 2.00 |
| Gom câu (`sentence_aggregation`) | 0.54 | 0.38 | 0.40 |
| TTS (`speech_synthesis`) | 0.75 | 0.80 | 0.73 |
| Tổng | 5.62 | 5.82 | 5.73 |

Tăng `VAD_STOP_SECS` thêm 0.8s chỉ làm tổng tăng 0.2s: chờ lâu hơn thì smart-turn ít phải chờ thêm, và STT
không phải xử lý nhiều đoạn vụn.

## 4. Phân tích lỗi

1. **STT nghe nhầm "căn cước" (STT).** Từ khoá của cả domain bị nghe thành "căn cứ" (câu 1, 10), "cánh cửa" (câu
   11), "ăn cướp" (câu 22); "lên công an" thành "lệnh command" (câu 4). LLM tự đoán lại được phần lớn nhờ ngữ
   cảnh, nhưng hai câu sai nhiều từ cùng lúc thì hỏng. Bản nháp giọng máy chỉ lộ một lỗi kiểu này ("canh
   cúc"), nên đánh giá bằng giọng người là cần thiết. Đề xuất, chưa làm: đưa danh sách từ khoá ("căn cước",
   "VNeID", "công an cấp xã") vào prompt của STT, hoặc thử Deepgram.
2. **Bịa điều kiện "cần đặt lịch trước" (retrieval + LLM).** Câu 1 lấy về cả mục làm trực tiếp và mục đặt lịch
   online, LLM trộn hai mục thành một điều kiện bắt buộc. Đã sửa bằng cách ghi rõ trong tài liệu "không bắt
   buộc đặt lịch online trước"; thử lại bằng văn bản 10 lần đều đúng. Chưa hỏi lại bằng giọng nói.
3. **LLM bỏ qua tool với câu kể (prompt).** Trong bản nháp, 14/30 lượt không gọi tool và có lúc bịa. Đã sửa bằng
   `grounding.py`; trong lần đo giọng người, cả 25 câu trong phạm vi đều gọi tool.
4. **Retrieval so khớp từ khoá (retrieval).** "Con tôi 3 tuổi" không khớp "Trẻ em dưới 6 tuổi", "trên mạng" không
   khớp "online". Đưa từ người dân hay nói vào heading, kết quả offline từ 77% lên 90%. "Đăng ký kết hôn"
   vẫn khớp nhầm vì chung từ "đăng ký", nhưng bot từ chối đúng trong mọi lần hỏi bằng giọng nói.
