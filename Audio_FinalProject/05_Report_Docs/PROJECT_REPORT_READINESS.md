# Tình trạng project và ghi chú viết báo cáo

## Đối chiếu với yêu cầu đề tài

| Yêu cầu | Trạng thái hiện tại |
|---|---|
| Engine chuẩn hóa trước TTS | Có engine rule-based xuất `normalized_text` và dấu vết token. |
| Số, ngày, giờ, đơn vị, tần số, viết tắt | Có các luật nhận diện và cách đọc theo lớp/ngữ cảnh. |
| Phạm vi 8–12 lớp token | Có 10 lớp: CARDINAL, IDENTIFIER, DATE, TIME, DECIMAL, PERCENT, MEASURE, FREQUENCY, ABBREVIATION, MATH. |
| Rules và finite-state patterns | Regex hữu hạn, thứ tự ưu tiên candidate và quy tắc ngữ cảnh được triển khai trong engine. |
| Classifier nhỏ cho nhập nhằng | Chưa huấn luyện classifier; hiện dùng luật ngữ cảnh. Nhãn dataset chưa được rà soát đủ để huấn luyện an toàn. |
| Dataset và kiểm tra thủ công một phần | Có dataset 6.859 dòng và mẫu rà soát thủ công 30 dòng, 3 dòng mỗi lớp ban đầu. |
| Giao diện demo | Web local chạy bằng Python standard library, có API chuẩn hóa, mẫu dataset và nghe thử qua giọng trình duyệt. |

## Dataset chính

File duy nhất dùng làm dataset chính: `../01_Dataset/Vietnamese_TN_WebScraped_3000.csv`.

- 6.859 bản ghi; 4.004 câu gốc khác nhau.
- 6.313 bản ghi có URL, thuộc 344 URL nguồn; origin `web_scraped` có 3.291 câu gốc khác nhau.
- Có 546 bản ghi `synthetic_balancing_template`; phải tách rõ khi báo cáo số liệu cào web.
- Có 43 mẫu từ tài liệu giảng dạy; chi tiết nguồn toán nằm trong `MATH_SYMBOLS_SOURCE_NOTES.md` cùng thư mục này.
- Không có ô trống ở `raw_sentence`, `token`, `token_class`, `normalized_text`; không có bản ghi trùng theo câu + token + lớp.
- Phân bố vẫn lệch: CARDINAL 2.455, DECIMAL 868, MEASURE 659, DATE 580, PERCENT 544, IDENTIFIER 431, ABBREVIATION 379, MATH 343, TIME 300, FREQUENCY 300.
- Đã rà soát thủ công 30 mẫu nguồn web. Ba lỗi phát hiện đã sửa trong dataset: một nhãn `689.589 chiếc` thành CARDINAL và hai cách đọc MATH. 30 mẫu được ghi trạng thái đã rà soát; các dòng còn lại chưa phải gold labels.
- Một dòng khác có cùng token `a = 2S` đã được cập nhật `normalized_text` theo luật mới nhưng vẫn giữ trạng thái cần rà soát thủ công.

Dataset có nhiều hơn mức gợi ý 1.000–3.000 mẫu vì project đồng thời giữ các câu cào web và các token instances. Khi báo cáo, cần phân biệt số bản ghi token, số câu gốc, số câu từ web và số câu template.

## Engine và demo

- Engine: `../02_Engine/normalization_engine.py`.
- Máy chủ/giao diện: `../03_Demo_Local/local_web_demo.py`, thư mục `../03_Demo_Local/web_demo`.
- Chạy bằng `../03_Demo_Local/run_demo.ps1`; URL mặc định `http://127.0.0.1:8765`.
- Không cần cài thư viện bên ngoài; demo chỉ lắng nghe trên loopback/local machine.
- TTS độc lập chưa được tích hợp. Engine hoàn thành phần front-end tạo chuỗi đọc; nút “Nghe thử” dùng Web Speech API có sẵn của trình duyệt.

## Kiểm tra hồi quy đã chạy

Đã kiểm tra cú pháp Python và các đầu vào đại diện cho đủ nhóm lỗi đã gặp, gồm ngày giờ ISO, ngày viết tắt `11.12`, số thập phân trong phép tính, `5G` so với `5 g`, phân số/quan hệ tập hợp, `F₂`, `Fₙ`, phép hợp, số mũ, `a = 2S`, phép nhân `x`, đơn vị `m2`, và đường dẫn nhiều bước có dấu `>`.

Các ca này là kiểm tra chức năng theo ví dụ, chưa phải benchmark định lượng. Báo cáo không nên gọi chúng là độ chính xác tổng quát của engine.

## Giới hạn và hướng phát triển

1. Chỉ 30 dòng được kiểm tra thủ công; cần người làm đề tài rà soát thêm một tập độc lập nếu muốn công bố metric.
2. Quy tắc `d.m` là heuristic: ngữ cảnh toán được giữ dạng số thập phân, còn câu thường có thể được hiểu là ngày.
3. Viết tắt như AI và mã model có thể có nhiều quy ước phát âm; báo cáo cần nêu quy ước sử dụng.
4. Classifier không bắt buộc để trình bày sản phẩm rule-based tối thiểu. Nếu triển khai, cần tạo nhãn đã xác nhận, chia train/validation/test theo câu hoặc nguồn để tránh rò rỉ.
5. Phần đánh giá âm thanh cần chạy trên một TTS cụ thể nếu báo cáo muốn kết luận về chất lượng giọng đọc; demo hiện mới cung cấp chuỗi tiền xử lý và nghe thử qua trình duyệt.

## Tài liệu tham khảo được đề tài gợi ý

“Investigation of learning abilities on linguistic features in sequence-to-sequence text-to-speech synthesis”, DOI: [10.1016/j.csl.2020.101183](https://doi.org/10.1016/j.csl.2020.101183).
