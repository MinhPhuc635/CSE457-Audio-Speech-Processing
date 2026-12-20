"""Generate a reproducible, controlled Vietnamese TN corpus."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED = 20261219
DIG = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def words(n):
    n = int(n)
    if n < 10:
        return DIG[n]
    if n < 20:
        return "mười" + ("" if n == 10 else " " + ("lăm" if n == 15 else DIG[n % 10]))
    if n < 100:
        a, b = divmod(n, 10)
        return DIG[a] + " mươi" + ("" if not b else " mốt" if b == 1 else " lăm" if b == 5 else " " + DIG[b])
    if n < 1000:
        a, b = divmod(n, 100)
        return DIG[a] + " trăm" + ("" if not b else " lẻ " + DIG[b] if b < 10 else " " + words(b))
    a, b = divmod(n, 1000)
    return words(a) + " nghìn" + ("" if not b else " " + words(b))


def decimal(a, b):
    tail = " ".join(DIG[int(x)] for x in str(b)) if str(b).startswith("0") else words(b)
    return words(a) + " phẩy " + tail


TEMPLATES = {
    "CARDINAL": ["Mạch có {t} phần tử.", "Nhóm đo ghi nhận {t} lần.", "Bộ nhớ chứa {t} bản ghi.", "Có {t} mẫu tín hiệu.", "Thiết bị đếm được {t} xung.", "Tổng số phép đo là {t}.", "Hệ thống xử lý {t} yêu cầu.", "Bảng có {t} hàng dữ liệu.", "Bộ lọc dùng {t} hệ số.", "Mô hình gồm {t} nút."],
    "IDENTIFIER": ["Mã thiết bị là {t}.", "Trạm dùng mã {t}.", "Tên cổng là {t}.", "Tài liệu mang mã {t}.", "Phiên bản phần cứng có mã {t}.", "Bảng kê ghi mã {t}.", "Kỹ thuật viên nhập mã {t}.", "Hệ thống nhận mã {t}.", "Kênh truyền có mã {t}.", "Nhãn linh kiện là {t}."],
    "DATE": ["Buổi đo được lên lịch vào {t}.", "Bản ghi được lập vào {t}.", "Ngày kiểm tra được ghi là {t}.", "Lịch bảo trì ghi {t}.", "Nhóm chọn mốc {t} để nghiệm thu.", "Hồ sơ ghi thời điểm {t}.", "Ca thực hành diễn ra vào {t}.", "Phiếu bàn giao đề ngày {t}.", "Đợt hiệu chuẩn dự kiến vào {t}.", "Lịch họp xác định mốc {t}."],
    "TIME": ["Ca đo bắt đầu lúc {t}.", "Bộ đếm dừng lúc {t}.", "Buổi thử kết thúc lúc {t}.", "Lịch vận hành ghi {t}.", "Máy được bật lúc {t}.", "Sự kiện xảy ra lúc {t}.", "Phiếu ghi giờ {t}.", "Nhóm hẹn gặp lúc {t}.", "Dữ liệu được lưu lúc {t}.", "Ca trực bắt đầu lúc {t}."],
    "DECIMAL": ["Sai số đo được là {t}.", "Hệ số trong phép tính bằng {t}.", "Giá trị trung bình là {t}.", "Biểu thức dùng số thập phân {t}.", "Kết quả phép chia là {t}.", "Nhiệt độ trung bình đạt {t}.", "Phương trình có hệ số {t}.", "Giá trị hiệu dụng là {t}.", "Trong phép tính, số thập phân là {t}.", "Mô hình nhận hệ số {t}."],
    "PERCENT": ["Tỷ lệ lỗi là {t}.", "Pin còn {t}.", "Mức suy hao tăng đến {t}.", "Tỷ lệ mẫu đạt là {t}.", "Bộ đếm báo {t}.", "Hiệu suất đạt {t}.", "Dung lượng sử dụng là {t}.", "Tỷ lệ hoàn thành là {t}.", "Mức tải trung bình là {t}.", "Tỷ lệ sai lệch là {t}."],
    "MEASURE": ["Phiếu đo ghi {t}.", "Giá trị hiển thị là {t}.", "Kết quả đo là {t}.", "Màn hình hiển thị {t}.", "Bảng số liệu ghi {t}.", "Giá trị tham chiếu là {t}.", "Thiết bị ghi nhận {t}.", "Kết quả hiệu chuẩn là {t}.", "Bản ghi lưu giá trị {t}.", "Thông số đọc được là {t}."],
    "FREQUENCY": ["Tần số lấy mẫu là {t}.", "Bộ dao động chạy ở {t}.", "Sóng mang có tần số {t}.", "Mạch cộng hưởng tại {t}.", "Tần số trung tâm là {t}.", "Bộ phát hoạt động ở {t}.", "Giới hạn băng tần là {t}.", "Tín hiệu có tần số {t}.", "Xung nhịp đạt {t}.", "Máy phân tích ghi tần số {t}."],
    "ABBREVIATION": ["Tài liệu có viết tắt {t}.", "Bảng thuật ngữ ghi {t}.", "Báo cáo nhắc đến {t}.", "Nhóm tra cứu {t}.", "Tài liệu giải thích {t}.", "Bản thuyết minh ghi {t}.", "Kỹ thuật viên đọc được {t}.", "Bản ghi đề cập {t}.", "Giảng viên giới thiệu {t}.", "Danh mục có mục {t}."],
    "MATH": ["Xét biểu thức {t}.", "Xét công thức {t}.", "Xét quan hệ {t}.", "Ta có biểu thức {t}.", "Bài toán yêu cầu xét {t}.", "Viết lại biểu thức {t}.", "Kiểm tra biểu thức {t}.", "Tài liệu nêu quan hệ {t}.", "Ví dụ toán học là {t}.", "Giảng viên phân tích {t}."],
}
ABBR = [("PGS.TS.", "phó giáo sư tiến sĩ"), ("GS.TS.", "giáo sư tiến sĩ"), ("TS.", "tiến sĩ"), ("ThS.", "thạc sĩ"), ("PGS.", "phó giáo sư"), ("GS.", "giáo sư"), ("BS.", "bác sĩ"), ("KS.", "kỹ sư"), ("NCS.", "nghiên cứu sinh"), ("CNTT", "công nghệ thông tin"), ("QCVN", "quy chuẩn Việt Nam"), ("TCVN", "tiêu chuẩn Việt Nam"), ("CPU", "xê pê u"), ("RAM", "ram"), ("ROM", "rom"), ("TTS", "ti ti ét"), ("AI", "ây ai"), ("FFT", "ép ép tê"), ("DFT", "đê ép tê"), ("DSP", "đê ét pê")]
MATH = [("x ∈ R", "ích thuộc tập số thực"), ("x ∉ Z", "ích không thuộc tập số nguyên"), ("a ≤ b", "a nhỏ hơn hoặc bằng bê"), ("a ≥ b", "a lớn hơn hoặc bằng bê"), ("a ≠ b", "a khác bê"), ("a ≈ b", "a xấp xỉ bê"), ("A ∪ B", "a hợp bê"), ("A ∩ B", "a giao bê"), ("A ⊆ B", "a là tập con hoặc bằng của bê"), ("A ⊂ B", "a là tập con của bê"), ("x² = 4", "ích mũ hai bằng bốn"), ("x³ = 8", "ích mũ ba bằng tám"), ("1/2 ∉ Z", "một phần hai không thuộc tập số nguyên"), ("2 + 3 = 5", "hai cộng ba bằng năm"), ("9 − 4 = 5", "chín trừ bốn bằng năm"), ("3 × 4 = 12", "ba nhân bốn bằng mười hai"), ("12 ÷ 3 = 4", "mười hai chia ba bằng bốn"), ("√9 = 3", "căn bậc hai của chín bằng ba"), ("x ∈ Q", "ích thuộc tập số hữu tỉ"), ("x ∈ N", "ích thuộc tập số tự nhiên")]
UNIT = [("m", "mét"), ("km", "ki lô mét"), ("cm", "xen ti mét"), ("mm", "mi li mét"), ("kg", "ki lô gam"), ("g", "gam"), ("mg", "mi li gam"), ("V", "vôn"), ("kV", "ki lô vôn"), ("mV", "mi li vôn"), ("W", "oát"), ("kW", "ki lô oát"), ("MW", "mê ga oát"), ("Pa", "pascal"), ("kPa", "ki lô pascal"), ("MPa", "mê ga pascal"), ("ms", "mi li giây"), ("km/h", "ki lô mét trên giờ"), ("m/s", "mét trên giây"), ("dB", "đề xi ben")]
FREQ = [("Hz", "héc"), ("kHz", "ki lô héc"), ("MHz", "mê ga héc"), ("GHz", "ghi ga héc")]


def item(cls, i, group, rng):
    n = 21 + i + group * 20
    if cls == "CARDINAL":
        return str(n * 13), words(n * 13)
    if cls == "IDENTIFIER":
        digit = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]
        number = f"{n:03d}"
        return "A-" + number, "a gạch ngang " + " ".join(digit[int(x)] for x in number)
    if cls == "DATE":
        day, month = 1 + i % 20, 1 + (i * 3 + group) % 12
        if group % 2:
            return f"{day}.{month}", f"ngày {words(day)} tháng {words(month)}"
        year = 2026 + group
        return f"{day:02d}/{month:02d}/{year}", f"ngày {words(day)} tháng {words(month)} năm {words(year)}"
    if cls == "TIME":
        h, m = (i + group) % 24, (i * 3 + group) % 60
        return f"{h:02d}:{m:02d}", f"{words(h)} giờ {words(m)} phút"
    if cls == "DECIMAL":
        a, b = 1 + (i + group) % 20, 1 + (i * 7 + group) % 20
        sep = "." if group % 2 else ","
        return f"{a}{sep}{b}", decimal(a, b)
    if cls == "PERCENT":
        return f"{n % 99 + 1}%", words(n % 99 + 1) + " phần trăm"
    if cls == "MEASURE":
        unit, spoken = UNIT[i]
        return f"{n} {unit}", words(n) + " " + spoken
    if cls == "FREQUENCY":
        unit, spoken = FREQ[i % 4]
        a = 1 + group * 20 + i
        return f"{a} {unit}", words(a) + " " + spoken
    if cls == "ABBREVIATION":
        token, spoken = ABBR[i]
        return token.rstrip("."), spoken
    if cls == "MATH":
        return MATH[i]
    raise ValueError(cls)


def main():
    rng = random.Random(SEED)
    rows = []
    for cls, templates in TEMPLATES.items():
        for group, template in enumerate(templates):
            split = "train" if group < 7 else "validation" if group == 7 else "test"
            for i in range(20):
                token, spoken = item(cls, i, group, rng)
                reviewed = (group, i) in {(0, 0), (4, 5), (8, 10)}
                rows.append(dict(record_id=f"{cls}_{group:02d}_{i:02d}", raw_sentence=template.format(t=token),
                    token=token, token_class=cls, normalized_text=spoken, template_id=f"{cls}_{group:02d}",
                    split=split, origin_type="controlled_template",
                    manual_review_status="REVIEWED_ASSISTED" if reviewed else "PENDING"))
    rng.shuffle(rows)
    path = ROOT / "normalization_dataset.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Đã ghi {len(rows)} mẫu vào {path}")


if __name__ == "__main__":
    main()
