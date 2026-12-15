const fs=require('fs');const {JSDOM}=require('jsdom');
const html=fs.readFileSync(process.argv[2],'utf8');
const out={};
(async()=>{
for(const lg of ['zh-TW','zh-CN','en','ja']){
 const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'https://example.test/',beforeParse(w){w.__c=[];w.HTMLAnchorElement.prototype.click=function(){w.__c.push(this.href)};w.HTMLElement.prototype.scrollIntoView=function(){};}});
 const w=dom.window,d=w.document,$=id=>d.getElementById(id);
 $('language-switcher').value=lg;$('language-switcher').dispatchEvent(new w.Event('change',{bubbles:true}));
 $('btn-open-feedback').click();
 const ch=lg==='en'?'a':'測';
 $('fb-detail').value=ch.repeat(450);$('fb-target').value=ch.repeat(80);$('fb-version').value=ch.repeat(60);
 $('feedback-form').dispatchEvent(new w.Event('submit',{bubbles:true,cancelable:true}));
 $('fb-public-confirm').checked=true;$('btn-submit-github').click();
 out[lg]=w.__c.filter(x=>/github\.com/.test(x)).pop()||null;
}

for(const k in out)console.log(k,out[k]?out[k].length:null);
process.exit(0);})();
