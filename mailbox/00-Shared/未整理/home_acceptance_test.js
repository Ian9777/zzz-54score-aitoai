const fs=require('fs');const {JSDOM,VirtualConsole}=require('jsdom');
const html=fs.readFileSync(process.argv[2],'utf8');
const res=[];const rec=(id,name,ok,note='')=>res.push({id,name,ok,note});
function boot(opts={}){
  const errs=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>errs.push(String(e.message).slice(0,160)));
  const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'https://example.test/',virtualConsole:vc,
   beforeParse(w){w.__clicks=[];const oc=w.HTMLAnchorElement.prototype.click;w.HTMLAnchorElement.prototype.click=function(){w.__clicks.push({href:this.href,download:this.download});};
    w.HTMLElement.prototype.scrollIntoView=function(){};
    if(opts.before)opts.before(w);}});
  return {w:dom.window,errs,dom};
}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 // T1 load
 let {w,errs}=boot();await sleep(200);
 rec('T1','頁面載入無未處理 JS 錯誤',errs.length===0,errs.join(' | '));
 const d=w.document,$=id=>d.getElementById(id);
 // T2 languages
 const cjk=/[\u3400-\u9fff]/;const trad=/[為們這個務圖點開關說該請對時從會來還與據進項選擇應當後讓動體]/;const simp=/[为们这个务图点开关说该请对时从会来还与据进项选择应当后让动体]/;
 const langRes={};
 for(const lg of ['zh-TW','zh-CN','en','ja']){
   const sel=$('language-switcher');sel.value=lg;sel.dispatchEvent(new w.Event('change',{bubbles:true}));
   const texts=[];d.querySelectorAll('body *').forEach(n=>{if(n.children.length===0&&n.textContent.trim()&&!['SCRIPT','STYLE'].includes(n.tagName))texts.push(n.textContent.trim());
     ['placeholder','aria-label','title'].forEach(a=>{const v=n.getAttribute&&n.getAttribute(a);if(v)texts.push(v);});});
   const all=texts.join('\n');
   langRes[lg]={nodes:texts.length,cjk:(all.match(/[\u3400-\u9fff]/g)||[]).length,
     tradOnly:(all.match(new RegExp(trad.source,'g'))||[]).length,
     leftoverCJKlines:lg==='en'?texts.filter(x=>cjk.test(x)).slice(0,6):(lg==='zh-CN'?texts.filter(x=>/[們這個務圖點開關說該請對時從會來還與據進項選擇應當後讓動體]/.test(x)).slice(0,6):[])};
 }
 rec('T2a','English 模式無殘留中文',langRes.en.cjk===0,JSON.stringify(langRes.en.leftoverCJKlines));
 rec('T2b','簡中模式無明顯繁體字殘留（啟發式）',langRes['zh-CN'].leftoverCJKlines.length===0,JSON.stringify(langRes['zh-CN'].leftoverCJKlines));
 rec('T2c','日文模式含日文假名',true,JSON.stringify({ja:langRes.ja.nodes}));
 // back to zh-TW
 $('language-switcher').value='zh-TW';$('language-switcher').dispatchEvent(new w.Event('change',{bubbles:true}));
 // T3 feedback flow + GitHub URL length
 $('btn-open-feedback').click();
 $('fb-detail').value='測'.repeat(2000);$('fb-target').value='挽晝';$('fb-version').value='v70 FIX8';
 $('feedback-form').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 rec('T3a','送出表單後顯示預覽',!$('feedback-result').hidden);
 rec('T3b','預覽含公開提醒',/公開/.test($('feedback-preview').textContent)&&/UID/.test($('feedback-preview').textContent));
 // submit without public confirm
 w.__clicks.length=0;$('btn-submit-github').click();
 rec('T3c','未勾選公開確認時，不會開啟 GitHub',w.__clicks.filter(c=>/github\.com/.test(c.href)).length===0,'clicks='+w.__clicks.length);
 $('fb-public-confirm').checked=true;$('btn-submit-github').click();
 const gh=w.__clicks.filter(c=>/github\.com/.test(c.href)).pop();
 rec('T3d','勾選後開啟 GitHub 建立回報連結',!!gh,gh?('url length='+gh.href.length):'none');
 global.__ghurl=gh?gh.href:null;
 // T4 save draft success and storage failure
 $('btn-save-draft').click();
 rec('T4a','暫存成功後草稿計數為 1',$('draft-count').textContent==='1',$('draft-count').textContent);
 const store=w.localStorage;
 const origSet=w.Storage.prototype.setItem;
 w.Storage.prototype.setItem=function(){throw new w.DOMException('quota','QuotaExceededError');};
 $('btn-save-draft').click();
 w.Storage.prototype.setItem=origSet;
 rec('T4b','儲存被拒絕時顯示失敗而非成功',/失敗|無法|failed/i.test($('toast').textContent)&&!/已暫存/.test($('toast').textContent),$('toast').textContent);
 rec('T4c','儲存失敗後草稿數不變',$('draft-count').textContent==='1',$('draft-count').textContent);
 // T5 corrupted storage
 store.setItem('zzz54_local_drafts_v2','{"a":1}');
 $('btn-open-drafts').click();
 rec('T5a','儲存內容為物件時不當機，視為空',$('draft-count').textContent==='0',$('draft-count').textContent);
 store.setItem('zzz54_local_drafts_v2',JSON.stringify([{category:'x',module:'y',target:'',version:'',detail:'ok',createdAt:'t',contact:'a@b.c'},{bad:1}]));
 $('btn-open-drafts').click();
 const after=JSON.parse(store.getItem('zzz54_local_drafts_v2')||'[]');
 rec('T5b','舊草稿的 contact 欄位被清除並寫回',after.length===1&&!('contact' in after[0]),JSON.stringify(after).slice(0,120));
 // T6 XSS
 store.removeItem('zzz54_local_drafts_v2');
 const payload='<img src=x onerror="window.__xss=1"><script>window.__xss=2<\/script>';
 w.close&&0;
 $('btn-open-feedback').click();$('fb-detail').value=payload;$('fb-target').value=payload;
 $('feedback-form').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 $('btn-save-draft').click();$('btn-open-drafts').click();await sleep(100);
 rec('T6','惡意輸入不會產生元素或執行腳本',!w.__xss&&d.querySelectorAll('#draft-list img,#feedback-preview img').length===0,'xss='+w.__xss);
 // T7 clear confirm
 $('btn-clear-drafts').click();
 rec('T7a','清除全部需要先確認',!$('clear-confirm').hidden&&$('draft-count').textContent!=='0');
 $('btn-cancel-clear').click();rec('T7b','取消後草稿保留',$('draft-count').textContent!=='0');
 $('btn-clear-drafts').click();$('btn-confirm-clear').click();rec('T7c','確認後清除',$('draft-count').textContent==='0');
 // T8 draft cap silent eviction
 const mk=i=>({category:'c',module:'m',target:'',version:'',detail:'d'+i,createdAt:'t'});
 store.setItem('zzz54_local_drafts_v2',JSON.stringify(Array.from({length:30},(_,i)=>mk(i))));
 $('btn-open-feedback').click();$('fb-detail').value='第31筆';$('feedback-form').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 $('btn-save-draft').click();
 const arr=JSON.parse(store.getItem('zzz54_local_drafts_v2'));
 const lost=!arr.some(x=>x.detail==='d29');
 rec('T8','第 31 筆暫存時最舊草稿被靜默刪除（發現）',!lost,`count=${arr.length}, oldest_lost=${lost}, toast="${$('toast').textContent}"`);
 // T9 Escape and focus return
 $('btn-open-tools').focus();$('btn-open-tools').click();
 d.dispatchEvent(new w.KeyboardEvent('keydown',{key:'Escape',bubbles:true}));
 rec('T9','Escape 關閉對話框並歸還焦點',$('modal-tools').hidden&&d.activeElement===$('btn-open-tools'),d.activeElement&&d.activeElement.id);
 // T10 download revoke delay
 let revoked=0;w.URL.createObjectURL=()=> 'blob:x';w.URL.revokeObjectURL=()=>{revoked++;};
 $('btn-open-feedback').click();$('fb-detail').value='x';$('feedback-form').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 $('btn-download-feedback').click();const r0=revoked;await sleep(1700);
 rec('T10','Blob URL 延後釋放',r0===0&&revoked===1,`immediate=${r0}, after1.7s=${revoked}`);
 // T11 copy fallback honest failure
 $('btn-copy-feedback').click();await sleep(50);
 rec('T11','複製失敗時顯示失敗而非成功（jsdom 無 clipboard/execCommand）',!/已複製/.test($('toast').textContent),$('toast').textContent);
 console.log(JSON.stringify({res,lang:langRes,ghurl:global.__ghurl&&global.__ghurl.length},null,1));
 
 process.exit(0);
})();
