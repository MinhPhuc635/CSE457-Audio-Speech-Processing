"""Append curated math expressions found in Vietnamese faculty teaching materials."""
from pathlib import Path
import hashlib
import pandas as pd

PROJECT_ROOT=Path(__file__).resolve().parents[1]
CSV=PROJECT_ROOT/'01_Dataset'/'Vietnamese_TN_WebScraped_3000.csv'
TVU='https://s3.cloud.cmctelecom.vn/tvu/IT/110003_ToanRoiRac/Slide/Chuong2_v1.0.pdf'
VNUA='https://fita.vnua.edu.vn/wp-content/uploads/2013/06/Baigiang_Coso_Mahoathongtin_Ch1.pdf'
# Each formula below was observed in the cited lecturer/university teaching material.
# normalized_text is a Vietnamese spoken-form draft, manually composed for TTS.
rows=[
('A = {n ∈ N / (n > 3) ∧ (n ≤ 7)}','A bằng tập hợp các n thuộc tập số tự nhiên sao cho n lớn hơn ba và n nhỏ hơn hoặc bằng bảy.','Trường Đại học Trà Vinh',TVU),
('B = {x ∈ Z / x² < 5}','B bằng tập hợp các x thuộc tập số nguyên sao cho x bình phương nhỏ hơn năm.','Trường Đại học Trà Vinh',TVU),
('A = {x ∈ N / x² < 0}','A bằng tập hợp các x thuộc tập số tự nhiên sao cho x bình phương nhỏ hơn không.','Trường Đại học Trà Vinh',TVU),
('A ⊂ B','A là tập con của B.','Trường Đại học Trà Vinh',TVU),
('∀x ∈ A ⇒ x ∈ B','Với mọi x thuộc A thì x thuộc B.','Trường Đại học Trà Vinh',TVU),
('∅ ⊂ A','Tập rỗng là tập con của A.','Trường Đại học Trà Vinh',TVU),
('2ⁿ','Hai mũ n.','Trường Đại học Trà Vinh',TVU),
('2ⁿ − 1','Hai mũ n trừ một.','Trường Đại học Trà Vinh',TVU),
('A = {x ∈ R / x² − 3x + 2 = 0}','A bằng tập hợp các x thuộc tập số thực sao cho x bình phương trừ ba x cộng hai bằng không.','Trường Đại học Trà Vinh',TVU),
('x² − 3x + 2 = 0','X bình phương trừ ba x cộng hai bằng không.','Trường Đại học Trà Vinh',TVU),
('x⁴ − 3x³ + 3x² − 3x + 2 = 0','X mũ bốn trừ ba x mũ ba cộng ba x bình phương trừ ba x cộng hai bằng không.','Trường Đại học Trà Vinh',TVU),
('x² − 2x − x + 2 = 0','X bình phương trừ hai x trừ x cộng hai bằng không.','Trường Đại học Trà Vinh',TVU),
('x(x − 2) − (x − 2) = 0','X nhân với x trừ hai, rồi trừ x trừ hai, bằng không.','Trường Đại học Trà Vinh',TVU),
('(x − 2)(x − 1) = 0','Mở ngoặc x trừ hai đóng ngoặc nhân mở ngoặc x trừ một đóng ngoặc bằng không.','Trường Đại học Trà Vinh',TVU),
('A ∩ B = {x / (x ∈ A) ∧ (x ∈ B)}','A giao B bằng tập hợp các x sao cho x thuộc A và x thuộc B.','Trường Đại học Trà Vinh',TVU),
('A ∪ B = {x / (x ∈ A) ∨ (x ∈ B)}','A hợp B bằng tập hợp các x sao cho x thuộc A hoặc x thuộc B.','Trường Đại học Trà Vinh',TVU),
('A \\ B = {x / (x ∈ A) ∧ (x ∉ B)}','Hiệu A trừ B bằng tập hợp các x sao cho x thuộc A và x không thuộc B.','Trường Đại học Trà Vinh',TVU),
('Ā = {x ∈ U / x ∉ A}','Phần bù của A bằng tập hợp các x thuộc U sao cho x không thuộc A.','Trường Đại học Trà Vinh',TVU),
('A ∩ B = B ∩ A','A giao B bằng B giao A.','Trường Đại học Trà Vinh',TVU),
('(A ∩ B) ∩ C = A ∩ (B ∩ C)','A giao B, rồi giao C, bằng A giao với B giao C.','Trường Đại học Trà Vinh',TVU),
('overline(A ∩ B) = overline(A) ∪ overline(B)','Phần bù của A giao B bằng phần bù A hợp phần bù B.','Trường Đại học Trà Vinh',TVU),
('overline(A ∪ B) = overline(A) ∩ overline(B)','Phần bù của A hợp B bằng phần bù A giao phần bù B.','Trường Đại học Trà Vinh',TVU),
('A ∩ ∅ = ∅','A giao tập rỗng bằng tập rỗng.','Trường Đại học Trà Vinh',TVU),
('A ∪ U = U','A hợp U bằng U.','Trường Đại học Trà Vinh',TVU),
('Fₙ = {0, 1, …, n − 1}','F chỉ số n bằng tập hợp gồm không, một, dấu ba chấm, n trừ một.','Học viện Nông nghiệp Việt Nam',VNUA),
('F₂ = {0, 1}','F chỉ số hai bằng tập hợp gồm không và một.','Học viện Nông nghiệp Việt Nam',VNUA),
('x ∈ Z','X thuộc tập số nguyên.','Học viện Nông nghiệp Việt Nam',VNUA),
('1/2 ∉ Z','Một phần hai không thuộc tập số nguyên.','Học viện Nông nghiệp Việt Nam',VNUA),
('{x ∈ Z | x > 0}','Tập hợp các x thuộc tập số nguyên sao cho x lớn hơn không.','Học viện Nông nghiệp Việt Nam',VNUA),
('{2n | n ∈ Z}','Tập hợp các hai n sao cho n thuộc tập số nguyên.','Học viện Nông nghiệp Việt Nam',VNUA),
('T ⊆ S','T là tập con hoặc bằng S.','Học viện Nông nghiệp Việt Nam',VNUA),
('A ∪ B = {x | x ∈ A ∨ x ∈ B}','A hợp B bằng tập hợp các x sao cho x thuộc A hoặc x thuộc B.','Học viện Nông nghiệp Việt Nam',VNUA),
('A ∩ B = {x | x ∈ A ∧ x ∈ B}','A giao B bằng tập hợp các x sao cho x thuộc A và x thuộc B.','Học viện Nông nghiệp Việt Nam',VNUA),
('A ∩ B = ∅','A giao B bằng tập rỗng.','Học viện Nông nghiệp Việt Nam',VNUA),
('|S| = n','Lực lượng của S bằng n.','Học viện Nông nghiệp Việt Nam',VNUA),
('card(S)','Lực lượng của S.','Học viện Nông nghiệp Việt Nam',VNUA),
('Z₂ = {0, 1}','Z chỉ số hai bằng tập hợp gồm không và một.','Học viện Nông nghiệp Việt Nam',VNUA),
('|Z₂| = 2','Lực lượng của Z chỉ số hai bằng hai.','Học viện Nông nghiệp Việt Nam',VNUA),
('A × B','Tích Đề-các của A và B.','Học viện Nông nghiệp Việt Nam',VNUA),
('A × B = {(a, b) | a ∈ A ∧ b ∈ B}','Tích Đề-các A và B bằng tập hợp các cặp a, b sao cho a thuộc A và b thuộc B.','Học viện Nông nghiệp Việt Nam',VNUA),
('Sⁿ','S mũ n.','Học viện Nông nghiệp Việt Nam',VNUA),
('Sⁿ = {(s₁, …, sₙ) | sᵢ ∈ S}','S mũ n bằng tập hợp các bộ s một đến s n sao cho mỗi s chỉ số i thuộc S.','Học viện Nông nghiệp Việt Nam',VNUA),
('|Sⁿ| = |S|ⁿ','Lực lượng của S mũ n bằng lực lượng của S mũ n.','Học viện Nông nghiệp Việt Nam',VNUA),
]

def main():
    df=pd.read_csv(CSV,encoding='utf-8-sig',keep_default_na=False)
    have={(str(r.raw_sentence),str(r.token),str(r.token_class)) for r in df.itertuples(index=False)}
    new=[]
    for formula,spoken,source,url in rows:
        key=(formula,formula,'MATH')
        if key in have: continue
        have.add(key)
        rid='MATHDOC-'+hashlib.sha1((source+'|'+url+'|'+formula).encode()).hexdigest()
        new.append({
          'record_id':rid,'raw_sentence':formula,'token':formula,'token_class':'MATH',
          'normalized_text':spoken,'context_left':'Biểu thức lấy từ tài liệu giảng dạy toán tiếng Việt.',
          'context_right':'Cách đọc được biên soạn cho chuẩn hóa trước TTS.',
          'source_name':source,'source_url':url,
          'origin_type':'web_scraped_teaching_material',
          'manual_review_status':'CURATED_READING_NEEDS_REVIEW',
          'normalization_status':'MANUALLY_NORMALIZED_NEEDS_REVIEW'
        })
    if new:
        df=pd.concat([df,pd.DataFrame(new)],ignore_index=True)
    df=df.drop_duplicates(['raw_sentence','token','token_class'],keep='first')
    df.to_csv(CSV,index=False,encoding='utf-8-sig')
    print('Added sourced complex math examples:',len(new))
    print('Dataset rows:',len(df),'| MATH:',int(df.token_class.eq('MATH').sum()))
    print('Normalized_text blank:',int(df.normalized_text.astype(str).str.strip().eq('').sum()))
    print('Sourced teaching-material rows:',int(df.origin_type.eq('web_scraped_teaching_material').sum()))

if __name__=='__main__': main()
