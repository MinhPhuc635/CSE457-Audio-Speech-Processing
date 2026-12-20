"""Local-only HTTP server for the Vietnamese TN web demo."""
from __future__ import annotations
import argparse
import csv
import json
import mimetypes
import sys
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
sys.path.insert(0,str(PROJECT/'02_Engine'))
from normalization_engine import CLASSES, normalize_text
WEB=ROOT/'web_demo'
DATASET=PROJECT/'01_Dataset'/'normalization_dataset.csv'
def load_rows():
    if not DATASET.exists(): return []
    with DATASET.open('r',encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
ROWS=load_rows()
class Handler(BaseHTTPRequestHandler):
    server_version='VietnameseTNLocalDemo/1.0'
    def _send(self,body,content_type,status=200):
        self.send_response(status); self.send_header('Content-Type',content_type); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
    def _json(self,value,status=200): self._send(json.dumps(value,ensure_ascii=False).encode('utf-8'),'application/json; charset=utf-8',status)
    def _file(self,name):
        if name not in {'index.html','app.js','app.css'}: return self._json({'error':'Tệp không được phép.'},404)
        path=WEB/name
        if not path.exists(): return self._json({'error':'Thiếu tệp giao diện.'},404)
        ctype=mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
        if ctype.startswith('text/') or ctype=='application/javascript': ctype+='; charset=utf-8'
        self._send(path.read_bytes(),ctype)
    def do_GET(self):
        route=urlparse(self.path)
        if route.path in ('/','/index.html'): return self._file('index.html')
        if route.path in ('/app.js','/app.css'): return self._file(route.path.lstrip('/'))
        if route.path=='/api/stats':
            return self._json({'rows':len(ROWS),'classes':Counter((r.get('token_class') or '').upper() for r in ROWS),'origins':Counter(r.get('origin_type') or 'unknown' for r in ROWS),'engine_classes':CLASSES,'dataset_loaded':DATASET.exists()})
        if route.path=='/api/examples':
            cls=(parse_qs(route.query).get('class',[''])[0] or '').upper()
            candidates=[r for r in ROWS if r.get('token_class','').upper()==cls and r.get('raw_sentence','').strip()]
            if cls=='MATH':
                from math_examples import build_math_examples
                dataset_examples=[]
                seen=set()
                for row in candidates:
                    key=row['raw_sentence']
                    if key in seen: continue
                    seen.add(key)
                    dataset_examples.append({**{k:row.get(k,'') for k in
                        ('raw_sentence','token','token_class','normalized_text','template_id','split')},
                        'kind':'dataset','category':'Mẫu dataset'})
                rule_examples=[{**r,'kind':'rule','token_class':'MATH'} for r in build_math_examples()]
                return self._json({'examples':dataset_examples+rule_examples,
                    'dataset_count':len(dataset_examples),'rule_count':len(rule_examples)})
            candidates.sort(key=lambda r:(str(r.get('origin_type','')).startswith('synthetic'),r.get('source_name','')))
            out=[]; seen=set()
            for row in candidates:
                key=row.get('raw_sentence','')
                if key in seen: continue
                seen.add(key); out.append({k:row.get(k,'') for k in ('raw_sentence','token','token_class','normalized_text','template_id','split','origin_type')})
                if len(out)>=15: break
            return self._json({'examples':out})
        return self._json({'error':'Không tìm thấy đường dẫn.'},404)
    def do_POST(self):
        if urlparse(self.path).path!='/api/normalize': return self._json({'error':'Không tìm thấy API.'},404)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if size>1_000_000: return self._json({'error':'Văn bản vượt quá giới hạn 1 MB.'},413)
            payload=json.loads(self.rfile.read(size).decode('utf-8'))
            text=str(payload.get('text','')); mode=str(payload.get('mode','auto'))
            hint=str(payload.get('token_class','AUTO')) if mode=='token' else 'AUTO'
            return self._json(normalize_text(text,hint))
        except (ValueError,TypeError,json.JSONDecodeError) as exc:
            return self._json({'error':f'Dữ liệu đầu vào không hợp lệ: {exc}'},400)
    def log_message(self,fmt,*args): print('[local-demo] '+(fmt%args))
def main():
    parser=argparse.ArgumentParser(description='Vietnamese text normalization local web demo')
    parser.add_argument('--host',default='127.0.0.1'); parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args(); server=ThreadingHTTPServer((args.host,args.port),Handler)
    print(f'Demo: http://{args.host}:{args.port} (Ctrl+C to stop)')
    print(f'Dataset: {len(ROWS)} dòng' if ROWS else 'Không đọc được dataset; engine vẫn chạy')
    try: server.serve_forever()
    except KeyboardInterrupt: print('\nĐã dừng demo.')
    finally: server.server_close()
if __name__=='__main__': main()
