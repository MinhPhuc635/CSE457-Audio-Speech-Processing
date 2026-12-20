const CLASSES=['CARDINAL','IDENTIFIER','DATE','TIME','DECIMAL','PERCENT','MEASURE','FREQUENCY','ABBREVIATION','MATH'];
const $=id=>document.getElementById(id);let toastTimer=null;
function toast(message){const e=$('toast');e.textContent=message;e.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>e.classList.remove('show'),2300);}
function setupClasses(){CLASSES.forEach(c=>{const o=document.createElement('option');o.value=c;o.textContent=c;$('classSelect').appendChild(o);});}
function renderTrace(tokens){const root=$('tokenTrace');root.innerHTML='';$('traceCount').textContent=String(tokens.length);if(!tokens.length){const x=document.createElement('span');x.className='trace-empty';x.textContent='Không phát hiện token thuộc 10 lớp.';root.appendChild(x);return;}tokens.forEach(t=>{const item=document.createElement('div');item.className='trace-item';const raw=document.createElement('code');raw.textContent=t.token;const arrow=document.createElement('span');arrow.textContent='→';const result=document.createElement('span');result.textContent=t.normalized_text;const cls=document.createElement('b');cls.textContent=t.class;item.append(raw,arrow,result,cls);root.appendChild(item);});}
async function normalize(){const text=$('inputText').value.trim();if(!text)return toast('Nhập câu hoặc chọn mẫu thử.');const payload={text,mode:$('modeSelect').value,token_class:$('classSelect').value};$('normalizeBtn').disabled=true;$('resultStatus').textContent='Đang xử lý…';try{const r=await fetch('/api/normalize',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.error||'Lỗi chuẩn hóa');$('outputText').textContent=d.normalized_text||'';$('outputText').classList.toggle('empty',!d.normalized_text);renderTrace(d.tokens||[]);$('resultStatus').textContent=d.message||'Hoàn tất';}catch(e){$('resultStatus').textContent='Có lỗi';toast(e.message||'Không kết nối được engine.');}finally{$('normalizeBtn').disabled=false;}}
let exampleRequest=0;
async function showExamples(cls){const request=++exampleRequest;$('backClasses').hidden=false;const root=$('exampleChips');root.innerHTML='';$('exampleSource').textContent='Đang tải '+cls+'…';try{const r=await fetch('/api/examples?class='+encodeURIComponent(cls));const d=await r.json();if(request!==exampleRequest)return;if(!r.ok)throw new Error('Không tải được mẫu');$('exampleSource').textContent=d.examples.length+' mẫu · bấm để nạp';d.examples.forEach(x=>{const b=document.createElement('button');b.className='chip';b.textContent=x.token+' · '+x.template_id;b.title=x.raw_sentence;b.addEventListener('click',()=>{$('inputText').value=x.raw_sentence;$('modeSelect').value='auto';$('classWrap').hidden=true;$('resultStatus').textContent='Đã nạp mẫu '+x.token_class+' từ dataset';$('inputText').focus();});root.appendChild(b);});if(!d.examples.length)$('exampleSource').textContent='Chưa có mẫu';}catch(e){if(request===exampleRequest)$('exampleSource').textContent='Không tải được mẫu';}}
async function showMathExamples(){
  const request=++exampleRequest, root=$('exampleChips');
  document.querySelector('.examples-head span:first-child').textContent='THỬ NHANH MATH';
  $('backClasses').hidden=false; root.innerHTML='';
  $('exampleSource').textContent='Đang tải MATH…';
  try{
    const response=await fetch('/api/examples?class=MATH');
    const data=await response.json();
    if(request!==exampleRequest)return;
    if(!response.ok)throw new Error('Không tải được mẫu MATH');
    $('exampleSource').textContent=data.dataset_count+' mẫu dataset · '+data.rule_count+' ví dụ quy tắc';
    const browser=document.createElement('div'); browser.className='math-browser';
    const controls=document.createElement('div'); controls.className='math-controls';
    const search=document.createElement('input'); search.type='search';
    search.placeholder='Tìm ký hiệu, công thức…'; search.setAttribute('aria-label','Tìm mẫu MATH');
    const filter=document.createElement('select'); filter.setAttribute('aria-label','Nguồn mẫu MATH');
    [['all','Tất cả'],['dataset','Dataset'],['rule','Ví dụ quy tắc']].forEach(([value,label])=>{
      const option=document.createElement('option');option.value=value;option.textContent=label;filter.appendChild(option);
    });
    const topic=document.createElement('select');topic.setAttribute('aria-label','Chủ đề MATH');
    const topics=[...new Set(data.examples.filter(x=>x.kind==='rule').map(x=>x.category))];
    [['all','Mọi chủ đề'],...topics.map(x=>[x,x])].forEach(([value,label])=>{
      const option=document.createElement('option');option.value=value;option.textContent=label;topic.appendChild(option);
    });
    controls.append(search,filter,topic);
    const shortcuts=document.createElement('div');shortcuts.className='math-topics';
    [['∑ Sigma / Tổng','Sigma và tổng'],['× Dấu nhân','Dấu nhân']].forEach(([label,value])=>{
      const button=document.createElement('button');button.type='button';button.className='chip';button.textContent=label;
      button.addEventListener('click',()=>{topic.value=value;filter.value='all';search.value='';page=0;render();});
      shortcuts.appendChild(button);
    });
    const list=document.createElement('div');list.className='math-list';
    const pager=document.createElement('div');pager.className='math-pager';
    const prev=document.createElement('button'),next=document.createElement('button'),count=document.createElement('span');
    prev.type=next.type='button';prev.textContent='← Trước';next.textContent='Sau →';
    prev.className=next.className='chip';pager.append(prev,count,next);
    browser.append(shortcuts,controls,list,pager);root.appendChild(browser);
    let page=0;const size=12;
    function render(){
      const query=search.value.trim().toLocaleLowerCase('vi');
      const rows=data.examples.filter(x=>(filter.value==='all'||x.kind===filter.value)&&
        (topic.value==='all'||x.category===topic.value)&&
        (!query||[x.raw_sentence,x.token,x.category,x.keywords].join(' ').toLocaleLowerCase('vi').includes(query)))
        .sort((a,b)=>(a.kind==='rule'?0:1)-(b.kind==='rule'?0:1));
      const pages=Math.max(1,Math.ceil(rows.length/size));page=Math.min(page,pages-1);
      list.innerHTML='';
      if(!rows.length){const empty=document.createElement('p');empty.textContent='Không tìm thấy mẫu phù hợp.';list.appendChild(empty);}
      rows.slice(page*size,(page+1)*size).forEach(x=>{
        const button=document.createElement('button');button.type='button';button.className='math-example';
        const text=document.createElement('span');text.textContent=x.raw_sentence;
        const label=document.createElement('small');label.textContent=x.kind==='dataset'?'Dataset · '+x.template_id:'Quy tắc · '+x.category;
        button.append(text,label);
        button.addEventListener('click',()=>{
          $('inputText').value=x.raw_sentence;$('modeSelect').value='auto';$('classWrap').hidden=true;
          normalize();
        });
        list.appendChild(button);
      });
      count.textContent=rows.length?'Trang '+(page+1)+' / '+pages+' · '+rows.length+' mẫu':'0 mẫu';
      prev.disabled=page===0;next.disabled=page>=pages-1;
    }
    search.addEventListener('input',()=>{topic.value='all';page=0;render();});
    filter.addEventListener('change',()=>{page=0;render();});
    topic.addEventListener('change',()=>{page=0;render();});
    prev.addEventListener('click',()=>{if(page>0){page--;render();}});
    next.addEventListener('click',()=>{page++;render();});
    render();
  }catch(e){if(request===exampleRequest)$('exampleSource').textContent='Không tải được mẫu MATH';}
}
function classButtons(){++exampleRequest;document.querySelector('.examples-head span:first-child').textContent='THỬ NHANH TỪ DATASET';$('backClasses').hidden=true;$('exampleSource').textContent='Chọn một lớp';const root=$('exampleChips');root.innerHTML='';CLASSES.forEach(c=>{const b=document.createElement('button');b.className='chip';b.textContent=c;b.addEventListener('click',()=>c==='MATH'?showMathExamples():showExamples(c));root.appendChild(b);});}
async function copyResult(){const text=$('outputText').textContent;if(!text||$('outputText').classList.contains('empty'))return toast('Chưa có kết quả.');try{await navigator.clipboard.writeText(text);toast('Đã sao chép kết quả.');}catch(e){toast('Trình duyệt không cho phép sao chép.');}}
function speakResult(){const text=$('outputText').textContent;if(!text||$('outputText').classList.contains('empty'))return toast('Hãy chuẩn hóa văn bản trước.');if(!('speechSynthesis'in window))return toast('Trình duyệt chưa hỗ trợ nghe thử.');speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);const voices=speechSynthesis.getVoices();const vi=voices.find(v=>String(v.lang).toLowerCase().startsWith('vi'));u.lang='vi-VN';if(vi)u.voice=vi;u.rate=.92;speechSynthesis.speak(u);if(!vi)toast('Máy chưa có giọng tiếng Việt; đang thử giọng mặc định.');}
$('modeSelect').addEventListener('change',()=>{$('classWrap').hidden=$('modeSelect').value!=='token';});$('normalizeBtn').addEventListener('click',normalize);$('copyBtn').addEventListener('click',copyResult);$('speakBtn').addEventListener('click',speakResult);$('clearBtn').addEventListener('click',()=>{$('inputText').value='';$('outputText').textContent='Kết quả chuẩn hóa sẽ xuất hiện ở đây.';$('outputText').classList.add('empty');$('resultStatus').textContent='Sẵn sàng';renderTrace([]);$('inputText').focus();});$('inputText').addEventListener('keydown',e=>{if(e.ctrlKey&&e.key==='Enter')normalize();});$('backClasses').addEventListener('click',classButtons);setupClasses();classButtons();
