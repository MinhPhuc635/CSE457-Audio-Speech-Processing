"""Recover missed clock-time candidates from already scraped article sentences.
No sentence templates are created; provenance stays attached to the original URL.
"""
import hashlib
from pathlib import Path
import re
import pandas as pd
from normalize_web_scraped_dataset import time_words

PROJECT_ROOT=Path(__file__).resolve().parents[1]
CSV=PROJECT_ROOT/'01_Dataset'/'Vietnamese_TN_WebScraped_3000.csv'
TIME_RE=re.compile(r'(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?!\d)|(?<!\d)(?:[01]?\d|2[0-3])\s*h(?:[0-5]\d)?(?!\w)',re.I)
TIME_CUE=re.compile(r'\b(?:lúc|từ|đến|khoảng|sau|trước|vào|sáng|trưa|chiều|tối|đêm|giờ|khai mạc|bắt đầu|kết thúc|diễn ra|xuất phát|hạ cánh)\b',re.I)

def key(sentence, token, cls):
    sent=re.sub(r'\W+',' ',str(sentence).casefold(),flags=re.UNICODE).strip()
    return sent,str(token).casefold(),str(cls).upper()

def main():
    df=pd.read_csv(CSV,encoding='utf-8-sig',keep_default_na=False)
    # The scraper regex is case-insensitive, so lowercase Vietnamese pronoun "ai" was
    # falsely labeled as the abbreviation AI. Keep actual uppercase acronym rows only.
    false_ai=(df.token_class.eq('ABBREVIATION') & df.token.astype(str).str.casefold().eq('ai') & df.token.astype(str).ne('AI'))
    removed=int(false_ai.sum())
    df=df.loc[~false_ai].copy()
    existing={key(r.raw_sentence,r.token,r.token_class) for r in df.itertuples(index=False)}
    # Scan only real sentence text carrying a real source URL; exclude metadata snippets.
    src=df[df.origin_type.astype(str).eq('web_scraped')]
    source_sentences=src.drop_duplicates(['source_url','raw_sentence'])
    added=[]
    for r in source_sentences.itertuples(index=False):
        sent=str(r.raw_sentence)
        for m in TIME_RE.finditer(sent):
            token=m.group().strip()
            # Clock forms HH:MM are clear; h-forms require nearby time-of-day context.
            if ':' not in token:
                near=sent[max(0,m.start()-55):min(len(sent),m.end()+55)]
                if not TIME_CUE.search(near):
                    continue
            k=key(sent,token,'TIME')
            if k in existing:
                continue
            existing.add(k)
            rid=hashlib.sha1((str(r.source_url)+'|reextract|TIME|'+sent+'|'+token).encode('utf-8')).hexdigest()
            added.append({
                'record_id':rid,'raw_sentence':sent,'token':token,'token_class':'TIME',
                'normalized_text':time_words(token),'context_left':sent[max(0,m.start()-100):m.start()],
                'context_right':sent[m.end():m.end()+100],'source_name':r.source_name,
                'source_url':r.source_url,'origin_type':'web_scraped_reextracted',
                'manual_review_status':'AUTO_RULE_NEEDS_REVIEW',
                'normalization_status':'AUTO_RULE_NEEDS_REVIEW'
            })
    if added:
        df=pd.concat([df,pd.DataFrame(added)],ignore_index=True)
    df=df.drop_duplicates(['raw_sentence','token','token_class'],keep='first')
    df.to_csv(CSV,index=False,encoding='utf-8-sig')
    print('Loại false ABBREVIATION ai/Ai:',removed)
    print('Thêm TIME tái trích xuất từ câu báo có URL thật:',len(added))
    print('Tổng dòng:',len(df),'| TIME:',int(df.token_class.eq('TIME').sum()),
          '| FREQUENCY:',int(df.token_class.eq('FREQUENCY').sum()),
          '| MATH:',int(df.token_class.eq('MATH').sum()),
          '| normalized_text trống:',int(df.normalized_text.astype(str).str.strip().eq('').sum()))

if __name__=='__main__': main()
