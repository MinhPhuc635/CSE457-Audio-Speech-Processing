"""Add explicitly labeled synthetic examples to raise sparse classes to 300."""
from pathlib import Path
import hashlib
import pandas as pd
from normalize_web_scraped_dataset import time_words, numeric_with_unit, math_words

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV = PROJECT_ROOT / '01_Dataset' / 'Vietnamese_TN_WebScraped_3000.csv'
TARGET = 300
TIME_FRAMES = [
    'Cuộc họp bắt đầu lúc {x}; các đại biểu đã có mặt tại hội trường.',
    'Chuyến tàu rời ga vào lúc {x} theo lịch chạy trong ngày.',
    'Hệ thống ghi nhận thời điểm {x} là lúc thiết bị khởi động.',
    'Buổi phát trực tiếp dự kiến bắt đầu lúc {x} theo giờ địa phương.',
    'Nhân viên kỹ thuật sẽ kiểm tra đường truyền vào lúc {x}.',
    'Cửa tiếp nhận hồ sơ mở lúc {x} và đóng vào cuối buổi.',
    'Bản tin được phát lúc {x} trên kênh thông tin chính thức.',
    'Trạm quan trắc ghi nhận dữ liệu mới vào lúc {x}.',
    'Lịch vận hành hôm nay bắt đầu từ {x} để tránh giờ cao điểm.',
    'Thông báo điều chỉnh lịch có hiệu lực từ {x}.',
]
FREQ_FRAMES = [
    'Thiết bị được kiểm tra ở tần số {x} trước khi đưa vào vận hành.',
    'Bộ thu có thể dò tín hiệu tại mức {x} trong dải được cấp phép.',
    'Kỹ thuật viên ghi nhận thành phần tín hiệu chính ở {x}.',
    'Mạch dao động được hiệu chỉnh để làm việc tại {x}.',
    'Báo cáo thử nghiệm nêu tần số hoạt động là {x} trong điều kiện chuẩn.',
    'Băng thông được cấu hình quanh {x} nhằm giảm nhiễu giữa các kênh.',
    'Cảm biến phản hồi ổn định khi tín hiệu được phát ở {x}.',
    'Thông số {x} được ghi vào biên bản đo kiểm thiết bị.',
    'Bộ lọc âm thanh cho phép xử lý tín hiệu có thành phần {x}.',
    'Đài phát thử nghiệm chuyển sang kênh có tần số {x}.',
]
MATH_FRAMES = [
    'Bài tập yêu cầu tính biểu thức {x} và đối chiếu kết quả.',
    'Trong ví dụ này, phép tính {x} được dùng để minh họa quy tắc số học.',
    'Học sinh cần giải phương trình {x} trước khi rút ra kết luận.',
    'Kỹ sư kiểm tra mô hình bằng quan hệ toán học {x}.',
    'Đáp án của câu hỏi phụ thuộc vào việc tính đúng {x}.',
    'Tài liệu trình bày phép biến đổi {x} trong phần hướng dẫn.',
    'Biểu thức {x} xuất hiện trong bước kiểm tra cuối cùng.',
]

def frequency_tokens(n):
    # Ensure all four requested scales are represented instead of filling with Hz only.
    groups = {
        'Hz': [f'{20 + i*7} Hz' for i in range(63)],
        'kHz': [f'{(i+1)/10:.1f}'.replace('.', ',') + ' kHz' for i in range(63)],
        'MHz': [f'{i+1} MHz' for i in range(63)],
        'GHz': [f'{(i+1)/10:.1f}'.replace('.', ',') + ' GHz' for i in range(63)],
    }
    vals=[]
    for i in range(max(map(len, groups.values()))):
        for unit, group in groups.items():
            if i < len(group): vals.append(group[i])
            if len(vals) >= n: return vals
    return vals[:n]

def math_tokens(n):
    vals = []
    for a in range(2, 40):
        for b in range(2, 20):
            for expr in (f'{a} + {b} = {a+b}', f'{a+b} - {b} = {a}',
                         f'{a} × {b} = {a*b}', f'{a*b} ÷ {b} = {a}'):
                if expr not in vals: vals.append(expr)
                if len(vals) >= n: return vals
    return vals[:n]

def main():
    df = pd.read_csv(CSV, encoding='utf-8-sig', keep_default_na=False)
    # Rebuild this clearly disclosed supplement from the article-only base each run.
    df = df.loc[~df.origin_type.eq('synthetic_balancing_template')].copy()
    counts = df.token_class.value_counts().to_dict()
    deficits = {c: max(0, TARGET - int(counts.get(c, 0))) for c in ('TIME', 'FREQUENCY', 'MATH')}
    additions = []
    def add(cls, token, frame, normalizer):
        sentence = frame.format(x=token)
        pos = sentence.find(token)
        rid = 'SYN-' + hashlib.sha1((cls + '|' + token + '|' + sentence).encode('utf-8')).hexdigest()
        additions.append({
            'record_id': rid, 'raw_sentence': sentence, 'token': token, 'token_class': cls,
            'normalized_text': normalizer(token), 'context_left': sentence[max(0, pos-80):pos],
            'context_right': sentence[pos+len(token):pos+len(token)+80],
            'source_name': 'synthetic_balancing', 'source_url': '',
            'origin_type': 'synthetic_balancing_template',
            'manual_review_status': 'AUTO_GENERATED_NEEDS_REVIEW',
            'normalization_status': 'AUTO_GENERATED_RULE'
        })
    times = [f'{h:02d}:{m:02d}' for h in range(6, 24) for m in (0,10,20,30,40,50)]
    times += [f'{h:02d}:{m:02d}' for h in range(0, 6) for m in (5,15,25,35,45,55)]
    for i, t in enumerate(times[:deficits['TIME']]):
        add('TIME', t, TIME_FRAMES[i % len(TIME_FRAMES)], time_words)
    for i, t in enumerate(frequency_tokens(deficits['FREQUENCY'])):
        add('FREQUENCY', t, FREQ_FRAMES[i % len(FREQ_FRAMES)], numeric_with_unit)
    for i, t in enumerate(math_tokens(deficits['MATH'])):
        add('MATH', t, MATH_FRAMES[i % len(MATH_FRAMES)], math_words)
    if len(additions) != sum(deficits.values()):
        raise RuntimeError(f'Generated count mismatch: deficits={deficits}, additions={len(additions)}')
    out = pd.concat([df, pd.DataFrame(additions)], ignore_index=True)
    out = out.drop_duplicates(['raw_sentence', 'token', 'token_class'], keep='first')
    out.to_csv(CSV, index=False, encoding='utf-8-sig')
    print('Deficits filled to 300:', deficits)
    print('Generated rows, explicitly marked synthetic with blank source_url:', len(additions))
    print('Total:', len(out))
    print(out.token_class.value_counts().sort_index().to_string())
    print('Blank normalized_text:', int(out.normalized_text.astype(str).str.strip().eq('').sum()))

if __name__ == '__main__': main()
