/* 四福音书深读 GROKstudy v2.1.0 · 2026-11-14 — 屏幕外/滚动中暂停装饰动画、CSS 滚动进度条、 无布局抖动的滚动、IntersectionObserver 目录高亮、标记开关、顺滑滚动、讲解图交互、信经朗读 */
(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var html=document.documentElement,mqWide=matchMedia('(min-width:1101px)'),wide=function(){return mqWide.matches};
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){}}
function on(el,ev,fn,o){if(el)el.addEventListener(ev,fn,o)}
/* ---------- TOC ---------- */
var toc=$('#toc');
function tocToggle(force){
  if(wide()){var off=force!==undefined?!force:!html.classList.contains('toc-off');html.classList.toggle('toc-off',off);store('fg-toc',off?'0':'1')}
  else{html.classList.toggle('toc-open',force!==undefined?force:!html.classList.contains('toc-open'))}
}
on($('#tocbtn'),'click',function(){tocToggle()});
on($('#tocx'),'click',function(){tocToggle(false)});
on($('#scrim'),'click',function(){html.classList.remove('toc-open')});
/* 目录跳转：屏幕外区块按估计高度占位，跳转后再校正一次落点 */
/* v2.1.0：跳转 = 立即定位 + 逐帧校正，直到目标标题稳定在顶栏下方（屏幕外区块 content-visibility 的估计高度会在落地后才变成真实高度） */
function jumpY(y){if(lenis){try{lenis.resize()}catch(x){}lenis.scrollTo(y,{immediate:true,force:true})}else scrollTo({top:y,behavior:'instant'})}
function goTo(t){var n=0,ok=0;function step(){var d=t.getBoundingClientRect().top-70;if(Math.abs(d)>3){ok=0;jumpY(window.scrollY+d)}else ok++;if(ok<3&&++n<40)setTimeout(step,50)}jumpY(window.scrollY+t.getBoundingClientRect().top-70);setTimeout(step,30)}
function fixLand(t){goTo(t)}
$$('#toc a').forEach(function(a){on(a,'click',function(e){if(!wide())html.classList.remove('toc-open');var li0=a.closest('li');if(li0&&li0.classList.contains('has')&&li0.classList.contains('shut'))tocSet(li0,true);var t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;
  e.preventDefault();goTo(t);history.replaceState(null,'',a.getAttribute('href'))})});
/* 页内锚点（地图总览卡片等）与带 #hash 打开页面时，同样精确落点 */
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('main a[href^="#"]');if(!a||e.defaultPrevented)return;var t=document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));if(!t)return;e.preventDefault();goTo(t);history.replaceState(null,'',a.getAttribute('href'))});
if(location.hash.length>1){var h0=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(h0){if('scrollRestoration' in history)history.scrollRestoration='manual';addEventListener('load',function(){goTo(h0)})}}
/* 三级目录：折叠 / 展开 */
function tocSet(li,open){li.classList.toggle('shut',!open);var b=li.querySelector(':scope>.tcr>.tg');if(b)b.setAttribute('aria-expanded',open)}
$$('#toc .tg').forEach(function(b){on(b,'click',function(e){e.preventDefault();var li=b.closest('li');tocSet(li,li.classList.contains('shut'))})});
$$('#toc [data-tx]').forEach(function(b){on(b,'click',function(){var m=b.dataset.tx;$$('#toc [data-tx]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});$$('#toc li.has').forEach(function(li){var l1=li.classList.contains('l1');var open=(m==='all'||m==='l3')?true:(m==='l2'?l1:false);tocSet(li,open)})})});
function tocReveal(a){for(var li=a.closest('li');li;li=li.parentElement&&li.parentElement.closest('#toc li')){if(li.classList.contains('has')&&li.classList.contains('shut')&&li.querySelector(':scope>ol').contains(a))tocSet(li,true)}}
on($('#tocq'),'input',function(){var q=this.value.trim().toLowerCase();$$('#toc li').forEach(function(li){var hit=!q||li.textContent.toLowerCase().indexOf(q)>=0;li.classList.toggle('hid',!hit);if(q&&hit&&li.classList.contains('has'))tocSet(li,true)})});
/* 拖动目录边缘调整宽度（鼠标 / 触控笔 / 平板触摸；键盘 ←→；双击复原），宽度存 localStorage */
var rs=$('#tocrs'),TW0=290;
function tocMax(){return wide()?Math.min(720,Math.round(innerWidth*0.6)):Math.round(innerWidth*0.92)}
function setTW(w,save){w=Math.max(220,Math.min(tocMax(),Math.round(w)));html.style.setProperty('--tocw',w+'px');if(save)store('fg-tocw',String(w));return w}
if(rs){
  var dragW=0,dragRaf=0,pid=null;
  on(rs,'pointerdown',function(e){if(e.button>0)return;e.preventDefault();pid=e.pointerId;try{rs.setPointerCapture(pid)}catch(x){}html.classList.add('tocdrag')});
  on(rs,'pointermove',function(e){if(pid===null||e.pointerId!==pid)return;dragW=e.clientX;if(!dragRaf)dragRaf=requestAnimationFrame(function(){dragRaf=0;setTW(dragW)})});
  function endDrag(e){if(pid===null)return;pid=null;html.classList.remove('tocdrag');setTW(parseFloat(getComputedStyle(html).getPropertyValue('--tocw'))||TW0,true);window.dispatchEvent(new Event('resize'))}
  on(rs,'pointerup',endDrag);on(rs,'pointercancel',endDrag);on(rs,'lostpointercapture',endDrag);
  on(rs,'dblclick',function(){html.style.removeProperty('--tocw');store('fg-tocw','');window.dispatchEvent(new Event('resize'))});
  on(rs,'keydown',function(e){var cur=parseFloat(getComputedStyle(html).getPropertyValue('--tocw'))||TW0;if(e.key==='ArrowLeft'){e.preventDefault();setTW(cur-24,true)}if(e.key==='ArrowRight'){e.preventDefault();setTW(cur+24,true)}});
}
/* ---------- nav / theme / marks ---------- */
on($('#navbtn'),'click',function(e){e.stopPropagation();$('#navdrop').classList.toggle('open')});
document.addEventListener('click',function(e){var nd=$('#navdrop');if(nd&&!e.target.closest('#navdrop'))nd.classList.remove('open')});
on($('#themebtn'),'click',function(){var t=html.dataset.theme==='light'?'night':'light';html.dataset.theme=t;store('fg-theme',t)});
var mb=$('#markbtn'),mb2=$('#markbtn2');
function marks(onv){html.classList.toggle('nomark',!onv);store('fg-mark',onv?'1':'0');if(mb){mb.setAttribute('aria-pressed',onv);mb.textContent='🖍️ 标记：'+(onv?'开':'关')}if(mb2)mb2.setAttribute('aria-pressed',onv)}
marks(!html.classList.contains('nomark'));
on(mb,'click',function(){marks(html.classList.contains('nomark'))});on(mb2,'click',function(){marks(html.classList.contains('nomark'))});
var lg=$('#legend');if(lg){if(store('fg-legend')==='1')lg.open=true;on(lg,'toggle',function(){store('fg-legend',lg.open?'1':'0')})}
document.addEventListener('keydown',function(e){
  if(/INPUT|TEXTAREA/.test(e.target.tagName)||e.ctrlKey||e.metaKey||e.altKey)return;
  if(e.key==='t'||e.key==='T')tocToggle();
  if(e.key==='m'||e.key==='M')marks(html.classList.contains('nomark'));
  if(e.key==='Escape'){html.classList.remove('toc-open');var nd=$('#navdrop');if(nd)nd.classList.remove('open')}
});
/* ---------- 顺滑滚动（仅桌面精细指针；可关闭） ---------- */
var lenis=null,sb=$('#smoothbtn');
var smoothOK=matchMedia('(pointer:fine)').matches&&!reduce;
function setSmooth(v){
  store('fg-smooth',v?'1':'0');if(sb){sb.setAttribute('aria-pressed',v&&smoothOK);sb.textContent='🌊 顺滑滚动：'+(v&&smoothOK?'开':smoothOK?'关':'系统原生')}
  if(v&&smoothOK&&!lenis){
    var s=document.createElement('script');s.src='assets/vendor/lenis.min.js';s.async=true;
    s.onload=function(){try{lenis=new window.Lenis({lerp:0.1,wheelMultiplier:0.95,smoothWheel:true,syncTouch:false,autoRaf:true,prevent:function(n){return !!(n.closest&&n.closest('#toc,.tbl,.mm-canvas,.mm-layers,#navdrop,#vpop,.fb,.mtree'))}});lenis.on('scroll',queue)}catch(e){lenis=null}};
    document.head.appendChild(s);
  }else if(!v&&lenis){lenis.destroy();lenis=null}
}
on(sb,'click',function(){setSmooth(store('fg-smooth')==='0')});
if(smoothOK)(window.requestIdleCallback||setTimeout)(function(){setSmooth(store('fg-smooth')!=='0')});else setSmooth(false);
/* ---------- 滚动：只读 scrollY，写 transform；无强制同步布局 ---------- */
var prog=$('#prog'),top=$('#totop'),tocFab=$('#totoc'),ticking=false,maxS=1,shown=false,bodyH=0,vh=innerHeight;
/* 进度条：支持 CSS scroll-timeline 的浏览器完全交给合成线程，JS 不再写样式 */
var cssProg=!!(window.CSS&&CSS.supports&&CSS.supports('animation-timeline','scroll()'));if(cssProg)html.classList.add('sprog');
function measure(){maxS=Math.max(1,(bodyH||html.scrollHeight)-vh)}
function frame(){var y=window.scrollY;if(!cssProg)prog.style.transform='scaleX('+Math.min(1,y/maxS).toFixed(4)+')';var sh=y>600;if(sh!==shown){shown=sh;top.classList.toggle('show',sh);if(tocFab)tocFab.classList.toggle('show',sh)}ticking=false}
/* 滚动进行中：给 html 加 .scrolling，暂停“行进虚线”等需要重绘的装饰动画，滚动停下 160ms 后恢复 */
var sT=0,sOn=false;function scrolling(){if(!sOn){sOn=true;html.classList.add('scrolling')}clearTimeout(sT);sT=setTimeout(function(){sOn=false;html.classList.remove('scrolling')},160)}
function queue(){scrolling();if(!ticking){ticking=true;requestAnimationFrame(frame)}}
addEventListener('scroll',queue,{passive:true});addEventListener('resize',function(){vh=innerHeight;measure();if(!ticking){ticking=true;requestAnimationFrame(frame)}},{passive:true});
/* 文档高度由 ResizeObserver 提供（不在脚本执行时强制同步布局） */
if('ResizeObserver' in window)new ResizeObserver(function(es){var r=es[0];bodyH=(r.borderBoxSize&&r.borderBoxSize[0]?r.borderBoxSize[0].blockSize:r.contentRect.height)+ (parseFloat(getComputedStyle(document.body).marginTop)||0);measure()}).observe(document.body);
else addEventListener('load',function(){measure();frame()});
requestAnimationFrame(function(){requestAnimationFrame(frame)});
/* 装饰动画只在屏幕内播放（地图行进线、船、波浪、轨道图、热区） */
if('IntersectionObserver' in window){
  var anim=$$('.mapmod,.mm,.orbitf,.twoage,.svgwrap,.pchart,.jbox,.mapbox,.hero,.gwrap,.fwheel,.quick,.sa,.agri,.pass3,.hrs,.tri3,.vids,.fl-ful');
  anim.forEach(function(el){el.classList.add('ap')});
  var aio=new IntersectionObserver(function(es){es.forEach(function(e){e.target.classList.toggle('ap',!e.isIntersecting)})},{rootMargin:'80px 0px'});
  anim.forEach(function(el){aio.observe(el)});
}
on(top,'click',function(){if(lenis)lenis.scrollTo(0);else scrollTo({top:0,behavior:reduce?'auto':'smooth'})});
/* scrollspy via IntersectionObserver */
var links=$$('#toc a'),map={},act=null;
links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
if('IntersectionObserver' in window&&links.length){
  var vis={};
  var spy=new IntersectionObserver(function(es){
    es.forEach(function(e){vis[e.target.id]=e.isIntersecting?e.boundingClientRect.top:undefined});
    var best=null,bt=1e9;for(var k in vis){if(vis[k]!==undefined&&vis[k]<bt){bt=vis[k];best=k}}
    if(best&&map[best]&&map[best]!==act){if(act)act.classList.remove('act');act=map[best];act.classList.add('act');tocReveal(act);
      if(wide()&&!html.classList.contains('toc-off')){var tr=toc.getBoundingClientRect(),ar=act.getBoundingClientRect();if(ar.top<tr.top+60||ar.bottom>tr.bottom-20)toc.scrollTo({top:toc.scrollTop+ar.top-tr.top-tr.height/3,behavior:'smooth'})}}
  },{rootMargin:'-64px 0px -55% 0px'});
  Object.keys(map).forEach(function(id){var h=document.getElementById(id);if(h)spy.observe(h)});
}
/* reveal */
if('IntersectionObserver' in window&&!reduce){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});
  $$('.reveal').forEach(function(el){io.observe(el)});
}else $$('.reveal').forEach(function(el){el.classList.add('in')});
/* ---------- flip cards ---------- */
document.addEventListener('click',function(e){var f=e.target.closest('.flip');if(f&&!e.target.closest('.vr'))f.classList.toggle('on')});
document.addEventListener('keydown',function(e){var f=e.target.closest&&e.target.closest('.flip');if(f&&(e.key==='Enter'||e.key===' ')){e.preventDefault();f.classList.toggle('on')}});
/* ---------- timeline filter ---------- */
$$('.tlf button').forEach(function(b){on(b,'click',function(){
  $$('.tlf button').forEach(function(x){x.classList.toggle('on',x===b)});var f=b.dataset.f;
  $$('.tli').forEach(function(li){var show=f==='all'||(f==='ep'?li.classList.contains('ep'):li.classList.contains('c-'+f));li.classList.toggle('hid',!show);if(show)li.classList.add('in')});
})});
/* ---------- 讲解图：热点、图层、播放、幔子 ---------- */
$$('.mapmod').forEach(function(m){
  var info=$('.mm-info',m),svg=$('.mm-concept svg',m);
  $$('.mm-concept .hot',m).forEach(function(h){
    function sel(){$$('.hot.sel',m).forEach(function(x){x.classList.remove('sel')});h.classList.add('sel');if(!info)return;info.textContent='';var b=document.createElement('b');b.textContent='📍 '+h.dataset.n+'：';info.appendChild(b);if(h.dataset.ih){var sp=document.createElement('span');sp.innerHTML=h.dataset.ih;info.appendChild(sp)}else info.appendChild(document.createTextNode(h.dataset.i||''))}
    on(h,'click',sel);on(h,'keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sel()}});
  });
  $$('.maptools .lb[data-l]',m).forEach(function(b){on(b,'click',function(){b.classList.toggle('on');$$('.lyr[data-l="'+b.dataset.l+'"]',m).forEach(function(g){g.classList.toggle('off',!b.classList.contains('on'))})})});
  var pl=$('.maptools .lb.play',m),gm=$('.gmap',m);
  if(pl&&gm)on(pl,'click',function(){gm.classList.remove('playing');void gm.getBoundingClientRect();gm.classList.add('playing')});
  var vb=$('.veilbtn',m),tp=$('.temple',m);
  if(vb&&tp)on(vb,'click',function(){tp.classList.toggle('torn');vb.classList.toggle('on',tp.classList.contains('torn'))});
  if(svg&&reduce&&svg.pauseAnimations)svg.pauseAnimations();
});
$$('.fw-wrap').forEach(function(w){var info=w.nextElementSibling;$$('.hot',w).forEach(function(h){function sel(){$$('.hot.sel',w).forEach(function(x){x.classList.remove('sel')});h.classList.add('sel');if(!info)return;info.textContent='';var b=document.createElement('b');b.textContent='🕎 '+h.dataset.n+'：';info.appendChild(b);if(h.dataset.ih){var sp=document.createElement('span');sp.innerHTML=h.dataset.ih;info.appendChild(sp)}else info.appendChild(document.createTextNode(h.dataset.i||''))}
  on(h,'click',sel);on(h,'keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();sel()}})})});
/* ---------- 信经背诵模式 + 朗读 ---------- */
var synth=window.speechSynthesis,speaking=null;
$$('.recite').forEach(function(r){
  var body=$('.rbody',r);
  $$('.rmodes button',r).forEach(function(b){on(b,'click',function(){
    var m=b.dataset.m;
    if(m==='big'){b.classList.toggle('on');body.classList.toggle('big');return}
    if(m==='tts'){
      if(!synth){b.textContent='🔇 浏览器不支持朗读';return}
      if(speaking===b){synth.cancel();speaking=null;b.classList.remove('on');b.textContent='🔊 朗读';return}
      synth.cancel();$$('.rmodes .tts.on').forEach(function(x){x.classList.remove('on');x.textContent='🔊 朗读'});
      var txt=$$('.rt',body).map(function(x){return x.dataset.o||x.textContent}).join('');
      var u=new SpeechSynthesisUtterance(txt);u.lang='zh-CN';u.rate=0.95;
      var vs=synth.getVoices().filter(function(v){return /zh/i.test(v.lang)});if(vs.length)u.voice=vs[0];
      u.onend=u.onerror=function(){if(speaking===b){speaking=null;b.classList.remove('on');b.textContent='🔊 朗读'}};
      speaking=b;b.classList.add('on');b.textContent='⏹ 停止朗读';synth.speak(u);return}
    $$('.rmodes button:not([data-m=big]):not([data-m=tts])',r).forEach(function(x){x.classList.toggle('on',x===b)});
    body.classList.remove('hint','hide');$$('.rt.show',body).forEach(function(x){x.classList.remove('show')});
    $$('.rt',body).forEach(function(x){if(x.dataset.o){x.textContent=x.dataset.o;delete x.dataset.o}});
    if(m==='hint'){body.classList.add('hint');$$('.rt',body).forEach(function(x){var t=x.textContent;x.dataset.o=t;var k=t.replace(/^\d+\)\s*/,'');var pre=t.slice(0,t.length-k.length);x.textContent='';x.appendChild(document.createTextNode(pre));var s=document.createElement('b');s.className='hint1';s.textContent=k.charAt(0);x.appendChild(s);x.appendChild(document.createTextNode(k.slice(1)))})}
    if(m==='hide')body.classList.add('hide');
  })});
  on(body,'click',function(e){var t=e.target.closest('.rt');if(t&&(body.classList.contains('hint')||body.classList.contains('hide')))t.classList.toggle('show')});
});
addEventListener('pagehide',function(){if(synth)synth.cancel()});
/* ---------- memory page ---------- */
var dEl=$('#qdata');
if(dEl){
  var D=JSON.parse(dEl.textContent);
  var shuffle=function(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a};
  var fc=$('#fcards');
  if(fc){on($('#fcshuf'),'click',function(){var fr=document.createDocumentFragment();shuffle($$('.flip',fc)).forEach(function(c){fr.appendChild(c)});fc.appendChild(fr)});
  on($('#fcall'),'click',function(){$$('.flip.on',fc).forEach(function(c){c.classList.remove('on')})});}
  var cz=$('#cloze');
  function mkCloze(){var fr=document.createDocumentFragment();shuffle(D.cz).slice(0,6).forEach(function(d){
    var t=d.t,cands=d.w.filter(function(w){return t.indexOf(w)>=0});
    var w=cands.length?cands[Math.floor(Math.random()*cands.length)]:t.slice(2,4),i=t.indexOf(w);
    var row=document.createElement('div');row.className='cz2';var p=document.createElement('p');
    p.appendChild(document.createTextNode(t.slice(0,i)));var g=document.createElement('span');g.className='gap';g.textContent=w;p.appendChild(g);p.appendChild(document.createTextNode(t.slice(i+w.length)));
    var s=document.createElement('small');s.textContent='— '+d.r;var b=document.createElement('button');b.className='btn';b.textContent='显示';b.addEventListener('click',function(){row.classList.toggle('rev')});
    row.appendChild(p);row.appendChild(s);row.appendChild(b);fr.appendChild(row);
  });cz.textContent='';cz.appendChild(fr)}
  if(cz){mkCloze();on($('#czre'),'click',mkCloze)}
  var qi=0,sc=0,done=false,ord=[];
  function newQ(){
    if(!ord.length)ord=shuffle(D.q);var k=ord.pop();
    var opts=shuffle(k.o.filter(function(x,i,a){return x!==k.a&&a.indexOf(x)===i})).slice(0,3);opts.push(k.a);done=false;
    $('#qzn').textContent='第 '+(++qi)+' 题 / 题库 '+D.q.length;$('#qzq').textContent=k.q;$('#qzf').textContent='';var o=$('#qzo');o.textContent='';
    shuffle(opts).forEach(function(t){var b=document.createElement('button');b.textContent=t;b.addEventListener('click',function(){if(done)return;done=true;var ok=t===k.a;if(ok)sc++;else if(window.__addWrong)window.__addWrong(k);b.classList.add(ok?'ok':'no');$$('button',o).forEach(function(x){if(x.textContent===k.a)x.classList.add('ok')});$('#qzs').textContent='得分 '+sc+' / '+qi;$('#qzf').textContent=(ok?'✅ 正确！':'❌ 正确答案：'+k.a)+(k.x?'　'+k.x:'')});o.appendChild(b)});
  }
  if($('#quiz')){on($('#qznext'),'click',newQ);on($('#qzre'),'click',function(){qi=0;sc=0;ord=[];$('#qzs').textContent='得分 0';newQ()});newQ();}
  var saved={};try{saved=JSON.parse(store('fg-plan')||'{}')}catch(e){}
  $$('#plan input').forEach(function(c){c.checked=!!saved[c.dataset.d];on(c,'change',function(){saved[c.dataset.d]=c.checked;store('fg-plan',JSON.stringify(saved))})});
}
/* draw svg in twoage */
if('IntersectionObserver' in window)$$('.twoage').forEach(function(f){var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){$$('.draw',f).forEach(function(d){d.classList.add('in')});o.disconnect()}})});o.observe(f)});

/* v2.5.0 回到本页目录：打开目录抽屉 / 侧栏，并滚动到当前章节 */
on(tocFab,'click',function(){tocToggle(true);var a=$('#toc a.act');if(a){tocReveal(a);try{a.scrollIntoView({block:'center'})}catch(e){}}if(!wide()){var f=$('#tocq');}});
/* v2.5.0 可拖动的年代轴 */
(function(){
  var box=$('#dxt'); if(!box) return;
  var sc=$('.dx-scroll',box), track=$('.dx-track',box), scrub=$('.dx-scrub',box);
  var nodes=$$('.dx-node',box), cards=$$('.dx-card',box), count=$('.dx-count',box), cur=0;
  function center(n){var x=n.offsetLeft+track.offsetLeft-sc.clientWidth/2;sc.scrollTo({left:Math.max(0,x),behavior:reduce?'auto':'smooth'})}
  function sel(k,scroll){k=Math.max(0,Math.min(nodes.length-1,k));cur=k;
    nodes.forEach(function(n,i){n.classList.toggle('on',i===k);n.setAttribute('aria-pressed',i===k?'true':'false')});
    cards.forEach(function(c,i){c.hidden=i!==k});
    scrub.style.left=nodes[k].style.left;scrub.setAttribute('aria-valuenow',k+1);
    scrub.setAttribute('aria-valuetext',nodes[k].getAttribute('aria-label'));
    if(count)count.textContent=(k+1)+' / '+nodes.length;
    if(scroll)center(nodes[k]);}
  nodes.forEach(function(n,i){on(n,'click',function(e){e.stopPropagation();sel(i,false)})});
  on($('.dx-prev',box),'click',function(){sel(cur-1,true)});
  on($('.dx-next',box),'click',function(){sel(cur+1,true)});
  function keynav(e){if(e.key==='ArrowRight'||e.key==='ArrowDown'){e.preventDefault();sel(cur+1,true)}else if(e.key==='ArrowLeft'||e.key==='ArrowUp'){e.preventDefault();sel(cur-1,true)}else if(e.key==='Home'){e.preventDefault();sel(0,true)}else if(e.key==='End'){e.preventDefault();sel(nodes.length-1,true)}}
  on(sc,'keydown',function(e){if(e.target===sc||e.target===scrub||e.target.classList.contains('dx-node'))keynav(e)});
  /* 鼠标拖动横向滚动（触屏交给原生滚动） */
  var down=false,sx=0,sl=0,moved=false,pid=null;
  on(sc,'pointerdown',function(e){if(e.pointerType!=='mouse'||e.button!==0||scrub.contains(e.target))return;down=true;moved=false;sx=e.clientX;sl=sc.scrollLeft;pid=e.pointerId});
  on(sc,'pointermove',function(e){if(!down)return;var dx=e.clientX-sx;if(Math.abs(dx)>4){moved=true;sc.classList.add('drag');try{sc.setPointerCapture(pid)}catch(x){}}if(moved)sc.scrollLeft=sl-dx});
  function up(){down=false;sc.classList.remove('drag')}
  on(sc,'pointerup',up);on(sc,'pointercancel',up);
  on(sc,'click',function(e){if(moved){e.preventDefault();e.stopPropagation();moved=false}},true);
  /* 拖动滑块：跟随指针，松手吸附到最近事件 */
  var sd=false;
  function nearest(clientX){var r=track.getBoundingClientRect();var best=0,bd=1e9;nodes.forEach(function(n,i){var d=Math.abs(n.getBoundingClientRect().left+n.offsetWidth/2-clientX);if(d<bd){bd=d;best=i}});return best}
  on(scrub,'pointerdown',function(e){sd=true;e.preventDefault();try{scrub.setPointerCapture(e.pointerId)}catch(x){}});
  on(scrub,'pointermove',function(e){if(!sd)return;var r=track.getBoundingClientRect();var p=Math.max(0,Math.min(100,(e.clientX-r.left)/r.width*100));scrub.style.left=p+'%';
    var k=nearest(e.clientX);if(k!==cur){cur=k;nodes.forEach(function(n,i){n.classList.toggle('on',i===k)});cards.forEach(function(c,i){c.hidden=i!==k});if(count)count.textContent=(k+1)+' / '+nodes.length}
    var sr=sc.getBoundingClientRect();if(e.clientX>sr.right-30)sc.scrollLeft+=12;else if(e.clientX<sr.left+30)sc.scrollLeft-=12});
  function sup(e){if(!sd)return;sd=false;sel(nearest(e.clientX),false)}
  on(scrub,'pointerup',sup);on(scrub,'pointercancel',function(){sd=false;sel(cur,false)});
  sel(0,false);
})();
})();
/* ===== v2.2.0：视频点击后载入 · 十幕动画 · 必背钥节 ===== */
(function(){
"use strict";
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.addEventListener('click',function(e){
  var b=e.target.closest&&e.target.closest('.vid-play');if(!b)return;e.preventDefault();
  var fig=b.closest('.vid');if(!fig||fig.classList.contains('on'))return;var id=fig.dataset.yt;if(!id)return;
  var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(id)+'?autoplay=1&rel=0&modestbranding=1';
  f.setAttribute('allow','accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture;fullscreen');f.allowFullscreen=true;
  f.title=(b.getAttribute('aria-label')||'视频').replace(/^播放：/,'');fig.classList.add('on');b.replaceWith(f);
});
$$('.sa').forEach(function(sa){
  var s=$$('.sa-s',sa),d=$$('.sa-dot',sa),pl=sa.querySelector('.sa-play'),i=0,t=0,playing=false,DUR=4200,vis=true;
  function show(k){i=(k+s.length)%s.length;s.forEach(function(x,j){x.classList.toggle('on',j===i)});d.forEach(function(x,j){x.classList.toggle('on',j===i);x.setAttribute('aria-current',j===i?'step':'false')});
    if(playing){var p=sa.querySelector('.sa-prog i');sa.classList.remove('playing');void p.offsetWidth;sa.classList.add('playing')}}
  function tick(){clearTimeout(t);if(!playing)return;t=setTimeout(function(){if(!vis||document.hidden){tick();return}show(i+1);tick()},DUR)}
  function setPlay(v){playing=v;pl.textContent=v?'⏸ 暂停':'▶ 播放';pl.setAttribute('aria-pressed',v);sa.classList.toggle('playing',v);if(v){show(i);tick()}else clearTimeout(t)}
  sa.style.setProperty('--dur',DUR+'ms');
  pl.addEventListener('click',function(){setPlay(!playing)});
  sa.querySelector('.sa-prev').addEventListener('click',function(){show(i-1);tick()});
  sa.querySelector('.sa-next').addEventListener('click',function(){show(i+1);tick()});
  d.forEach(function(x,j){x.addEventListener('click',function(){show(j);tick()})});
  if('IntersectionObserver' in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;if(vis&&!reduce&&!sa._auto){sa._auto=1;setPlay(true)}}).observe(sa);
  show(0);
});
$$('.kvc').forEach(function(c){function tg(){c.classList.toggle('show');c.setAttribute('aria-pressed',c.classList.contains('show'))}
  c.addEventListener('click',function(e){if(e.target.closest('.vr'))return;tg()});c.addEventListener('keydown',function(e){if(e.target!==c)return;if(e.key==='Enter'||e.key===' '){e.preventDefault();tg()}})});
var ka=document.getElementById('kvall'),kn=document.getElementById('kvnone');
if(ka)ka.addEventListener('click',function(){$$('.kvc').forEach(function(c){c.classList.add('show');c.setAttribute('aria-pressed','true')})});
if(kn)kn.addEventListener('click',function(){$$('.kvc').forEach(function(c){c.classList.remove('show');c.setAttribute('aria-pressed','false')})});
})();
/* v2.3.0 图标记忆地图：模式切换（记住选择）+ ▶ 串讲（屏幕外自动停止） */
(function(){
var maps=document.querySelectorAll('.imap');if(!maps.length)return;
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
maps.forEach(function(m){
  var key='fg-im-'+(m.dataset.im||''),tabs=m.querySelectorAll('.im-tab'),panes=m.querySelectorAll('.im-pane'),cap=m.querySelector('.im-cap'),pb=m.querySelector('.im-play'),timer=0,k=-1;
  m.classList.add('reveal');
  function cur(){return m.querySelector('.im-pane:not([hidden])')}
  function stop(){clearInterval(timer);timer=0;k=-1;pb.setAttribute('aria-pressed','false');pb.textContent='▶ 串讲';m.querySelectorAll('.im-t.on,.im-kw.on').forEach(function(x){x.classList.remove('on')})}
  function show(name,anim){stop();tabs.forEach(function(t){var on=t.dataset.pane===name;t.classList.toggle('on',on);t.setAttribute('aria-selected',on?'true':'false')});
    panes.forEach(function(p){var on=p.dataset.pane===name;p.hidden=!on;p.classList.remove('pop');if(on&&anim&&!reduce){void p.offsetWidth;p.classList.add('pop')}});
    try{localStorage.setItem(key,name)}catch(e){}}
  tabs.forEach(function(t){t.addEventListener('click',function(){show(t.dataset.pane,true)})});
  try{var s=localStorage.getItem(key);if(s&&m.querySelector('.im-pane[data-pane="'+s+'"]'))show(s,false)}catch(e){}
  function step(){var els=cur().querySelectorAll('.im-t,.im-kw');if(!els.length)return;if(k>=0&&els[k])els[k].classList.remove('on');k=(k+1)%els.length;var el=els[k];el.classList.add('on');
    cap.textContent='▶ '+(el.dataset.cap||el.title||el.textContent)}
  pb.addEventListener('click',function(){if(timer){stop();return}pb.setAttribute('aria-pressed','true');pb.textContent='⏸ 暂停';step();timer=setInterval(step,reduce?2600:1500)});
  m.addEventListener('mouseover',function(e){var t=e.target.closest&&e.target.closest('.im-t,.im-kw');if(t&&!timer)cap.textContent='👆 '+(t.dataset.cap||t.title)},{passive:true});
  m.addEventListener('focusin',function(e){var t=e.target.closest&&e.target.closest('.im-t,.im-kw');if(t&&!timer)cap.textContent='👆 '+(t.dataset.cap||t.title)});
  if('IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)m.classList.add('in');else if(timer)stop()})},{rootMargin:'0px 0px -8% 0px'}).observe(m)}else m.classList.add('in');
});
})();


/* ===== v2.4.0：自适应桌面顶栏(更多▾) · 全站搜索 · 讲解图放大 · 错题本 ===== */
(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
/* 1. 自适应桌面导航：把放不下的入口收进「更多 ▾」，保证当前页(.on)始终可见，1024-1920px 零裁切 */
var nav=$('#mainnav'),wrap=$('#navmore-wrap'),btn=$('#navmore-btn'),menu=$('#navmore-menu');
if(nav&&wrap&&btn&&menu){
  var allLinks=$$('a',nav);
  function closeMore(){menu.hidden=true;btn.setAttribute('aria-expanded','false')}
  function fitNav(){
    if(innerWidth<=860){wrap.hidden=true;closeMore();allLinks.forEach(function(a){nav.appendChild(a)});return}
    allLinks.forEach(function(a){nav.appendChild(a)});
    wrap.hidden=true;menu.textContent='';
    if(nav.scrollWidth<=nav.clientWidth+1)return;
    wrap.hidden=false;
    var active=nav.querySelector('a.on'),moved=[];
    for(var i=allLinks.length-1;i>=0&&nav.scrollWidth>nav.clientWidth+1;i--){
      var a=allLinks[i];
      if(a===active&&i>0)continue;
      moved.unshift(a);menu.insertBefore(a,menu.firstChild);
    }
    if(!moved.length){wrap.hidden=true}
    else{btn.textContent='更多 ('+moved.length+') ▾'}
  }
  btn.addEventListener('click',function(e){e.stopPropagation();var open=menu.hidden;menu.hidden=!open;btn.setAttribute('aria-expanded',open?'true':'false')});
  document.addEventListener('click',function(e){if(!menu.hidden&&!wrap.contains(e.target))closeMore()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!menu.hidden)closeMore()});
  var rt=0;addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(fitNav,60)},{passive:true});
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fitNav);
  fitNav();
}
/* 2. 全站搜索模态框 */
var sbtn=$('#searchbtn'),smod=$('#searchmodal'),sq=$('#smodal-q'),sres=$('#smodal-res'),sx=$('#smodal-x'),sidx=null;
function openSearch(){
  if(!smod)return;smod.hidden=false;if(sq){sq.focus();sq.select()}
  if(!sidx){fetch('assets/search-index.json').then(function(r){return r.json()}).then(function(d){sidx=d;if(sq&&sq.value.trim())runSearch(sq.value)}).catch(function(){sres.innerHTML='<p class="smodal-hint">搜索索引暂不可用</p>'})}
}
function closeSearch(){if(smod)smod.hidden=true}
function runSearch(val){
  var q=(val||'').trim().toLowerCase();
  if(!q){sres.innerHTML='<p class="smodal-hint">输入关键词即可搜索全站 16 页标题、小节与核心条目。</p>';return}
  if(!sidx){sres.innerHTML='<p class="smodal-hint">正在载入全站索引…</p>';return}
  var terms=q.split(/\s+/).filter(Boolean),hits=[];
  for(var i=0;i<sidx.length;i++){
    var it=sidx[i],hay=(it.pt+' '+it.t+' '+it.s).toLowerCase(),ok=true,sc=0;
    for(var j=0;j<terms.length;j++){if(hay.indexOf(terms[j])<0){ok=false;break}if(it.t.toLowerCase().indexOf(terms[j])>=0)sc+=3;else sc+=1}
    if(ok)hits.push({it:it,sc:sc});
  }
  hits.sort(function(a,b){return b.sc-a.sc});
  if(!hits.length){sres.innerHTML='<p class="smodal-hint">没有找到“'+q.replace(/</g,'&lt;')+'”相关内容。</p>';return}
  sres.textContent='';
  hits.slice(0,24).forEach(function(h){
    var it=h.it,a=document.createElement('a');a.className='sres';a.href=it.p+'#'+it.id;
    var sm=document.createElement('small');sm.textContent=it.pt;
    var b=document.createElement('b');b.textContent=it.t;
    var p=document.createElement('p');p.textContent=it.s.slice(0,110)+(it.s.length>110?'…':'');
    a.appendChild(sm);a.appendChild(b);a.appendChild(p);
    a.addEventListener('click',closeSearch);
    sres.appendChild(a);
  });
}
if(sbtn)sbtn.addEventListener('click',openSearch);
if(sx)sx.addEventListener('click',closeSearch);
if(smod)smod.addEventListener('click',function(e){if(e.target===smod)closeSearch()});
if(sq)sq.addEventListener('input',function(){runSearch(sq.value)});
document.addEventListener('keydown',function(e){
  if(e.key==='Escape'){if(smod&&!smod.hidden)closeSearch();if(imod&&!imod.hidden)closeImg()}
  if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)){e.preventDefault();openSearch()}
});
/* 3. 讲解图全屏放大查看 */
var imod=$('#imgmodal'),ibd=$('#imodal-bd'),ititle=$('#imodal-t'),ix=$('#imodal-x');
function closeImg(){if(imod){imod.hidden=true;if(ibd)ibd.textContent=''}}
if(ix)ix.addEventListener('click',closeImg);
if(imod)imod.addEventListener('click',function(e){if(e.target===imod)closeImg()});
document.addEventListener('click',function(e){
  var zb=e.target.closest&&e.target.closest('.mm-zoom');if(!zb||!imod||!ibd)return;
  var c=zb.closest('.mm-concept'),svg=c&&c.querySelector('svg'),hd=zb.closest('.mapmod');
  if(!svg)return;
  if(ititle)ititle.textContent='🔍 '+(hd&&hd.querySelector('.mm-h b')?hd.querySelector('.mm-h b').textContent:'讲解图放大查看');
  ibd.textContent='';ibd.appendChild(svg.cloneNode(true));imod.hidden=false;
});
/* 4. 记忆页错题本（localStorage） */
var wbtn=$('#qzwrong'),wbox=$('#wrongbox');
if(wbtn&&wbox){
  var WKEY='fg-wrong-v24',wlist=[];
  try{wlist=JSON.parse(localStorage.getItem(WKEY)||'[]')}catch(e){wlist=[]}
  function renderWrong(){
    wbtn.hidden=!wlist.length;wbtn.textContent='📒 错题本 ('+wlist.length+')';
    if(!wlist.length){wbox.hidden=true;wbox.textContent='';return}
    wbox.textContent='';
    var h=document.createElement('h4');h.textContent='📒 错题复习（'+wlist.length+' 题）';
    var clr=document.createElement('button');clr.className='btn sm ghost';clr.textContent='清空错题';
    clr.addEventListener('click',function(){wlist=[];try{localStorage.removeItem(WKEY)}catch(e){}renderWrong()});
    h.appendChild(clr);wbox.appendChild(h);
    var ul=document.createElement('ul');
    wlist.forEach(function(it){
      var li=document.createElement('li');
      var b=document.createElement('b');b.textContent=it.q;
      li.appendChild(b);li.appendChild(document.createTextNode(' → 正解：'+it.a+(it.x?'（'+it.x+'）':'')));
      ul.appendChild(li);
    });
    wbox.appendChild(ul);
  }
  window.__addWrong=function(k){
    if(!wlist.some(function(x){return x.q===k.q})){wlist.push({q:k.q,a:k.a,x:k.x||''});try{localStorage.setItem(WKEY,JSON.stringify(wlist))}catch(e){}renderWrong()}
  };
  wbtn.addEventListener('click',function(){wbox.hidden=!wbox.hidden});
  renderWrong();
}

/* v2.6.0 分组下拉导航交互 */
(function(){
  var ngs=$$('.mainnav .ng');
  function closeAll(except){
    ngs.forEach(function(g){
      if(g===except)return;
      g.classList.remove('open');
      var b=g.querySelector('.ngb');
      if(b)b.setAttribute('aria-expanded','false');
    });
  }
  ngs.forEach(function(g){
    var b=g.querySelector('.ngb');
    if(!b)return;
    b.addEventListener('click',function(e){
      e.stopPropagation();
      var willOpen=!g.classList.contains('open');
      closeAll(g);
      g.classList.toggle('open',willOpen);
      b.setAttribute('aria-expanded',willOpen?'true':'false');
    });
  });
  document.addEventListener('click',function(e){if(!e.target.closest('.mainnav .ng'))closeAll(null)});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeAll(null)});
})();
})();
