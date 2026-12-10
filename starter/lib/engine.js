/* =====================================================================
   竖屏宣传片 · 引擎（与内容、品牌无关）

   核心思路：整部片子是一个函数 seek(t) —— 给定时间 t，算出这一帧每个元素的状态。
   不用 CSS transition / 定时器，所以同一个 t 永远得到同一帧：
     - 预览时用进度条驱动，可任意拖动、往回跳；
     - 导出时 tools/render.py 用无头 Chrome 逐帧调用 seek(t) 截图。

   film.html 只需要调用 Film.mount({...})，约定如下（render.py / check.py 依赖它）：
     duration  片长（秒）
     scenes    [{id, name, start, end}]，质检按它挑代表帧
     measure() 排版完成后量位置（字体加载完会再量一次）
     render(t) 画第 t 秒
     cues()    音效表 [[秒, 音效名, 音量], ...]，音效名对应 audio/<名>.wav
     music     配乐段落（见 tools/gen_music.py），可省略
     beds      额外背景声 [[文件, 起, 止, 音量], ...]，可省略
   ===================================================================== */

/* ---------- 数学与缓动 ---------- */
function clamp(x,a,b){return Math.max(a,Math.min(b,x));}
function seg(t,a,b){return clamp((t-a)/(b-a),0,1);}             // t 在 [a,b] 里走到几成
function eOut(x){return 1-Math.pow(1-x,3);}
function eInOut(x){return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;}
function eBack(x){var c=1.70158,c3=c+1;return 1+c3*Math.pow(x-1,3)+c*Math.pow(x-1,2);}   // 略微冲过头再回弹
function lerp(a,b,x){return a+(b-a)*x;}
function $(id){return document.getElementById(id);}

/* ---------- 显隐 ---------- */
// 隐藏时同时把透明度置 0：父元素 visibility:hidden 挡不住子元素自己设的 visible（往回拖进度条会闪回），透明度会连同后代一起屏蔽
function show(el,on){el.style.visibility=on?'visible':'hidden'; if(!on) el.style.opacity='0'; else if(el.style.opacity==='0') el.style.opacity='';}
// 整个暗色 / 亮色世界用 display 切换：visibility:hidden 挡不住子元素自己设的 visible，往回拖进度条时会闪回
function showWorld(el,on){el.style.display=on?'':'none';}

/* ---------- 小效果 ---------- */
// 一圈荡开的光环（落地、点击、提醒呼吸）。r 从 0 走到 1
function ring(el,r,rgba,size){el.style.boxShadow=r>0&&r<1?'0 0 0 '+((size||14)*r)+'px rgba('+rgba+','+(.38*(1-r))+')':'none';}
// 逐字上浮的字幕：parts = [{t:'文字', c:'hl'}]，t0 起每字错开 stagger 秒
function kinetic(el, parts, t0, t, stagger, dur){
  stagger=stagger||0.035; dur=dur||0.42;
  var key=JSON.stringify(parts);
  if(el._k!==key){
    el._k=key; el.innerHTML=''; el._ch=[];
    parts.forEach(function(p){
      Array.from(p.t).forEach(function(ch){
        var s=document.createElement('span'); s.className='ch '+(p.c||''); s.textContent=ch===' '?' ':ch;
        el.appendChild(s); el._ch.push(s);
      });
    });
  }
  el._ch.forEach(function(s,i){
    var q=eOut(seg(t,t0+i*stagger,t0+i*stagger+dur));
    s.style.opacity=q; s.style.transform='translateY('+lerp(0.32,0,q)+'em)';
  });
}
function fadeUp(el,t,t0,dur){var q=eOut(seg(t,t0,t0+(dur||0.4)));el.style.opacity=q;el.style.transform='translateY('+lerp(16,0,q)+'px)';return q;}

/* ---------- 测量 ----------
   用排版坐标（offsetLeft/Top 累加），不受 transform 影响。
   推镜、滑入、收拢都会带偏 getBoundingClientRect，用它算飞行起点终点会错。 */
function pos(el,root){var x=0,y=0;while(el&&el!==root){x+=el.offsetLeft;y+=el.offsetTop;el=el.offsetParent;}return {x:x,y:y};}
function box(el,root){var p=pos(el,root);return {x:p.x,y:p.y,w:el.offsetWidth,h:el.offsetHeight,cx:p.x+el.offsetWidth/2,cy:p.y+el.offsetHeight/2};}

/* ---------- 镜头切换 ----------
   暗色世界「上推」（忙碌的一天被不停往上刷），亮色世界「左滑」（翻看产品能力）。
   返回 false 表示这一帧该镜头不可见，调用方可以跳过渲染。 */
function vSwap(el,t,tin,tout){
  var on=(tin==null||t>=tin-0.15)&&(tout==null||t<tout);
  show(el,on); if(!on) return false;
  var pi=tin==null?1:eOut(seg(t,tin-0.15,tin+0.35)), po=tout==null?0:eInOut(seg(t,tout-0.35,tout));
  el.style.transform='translateY('+(lerp(260,0,pi)+lerp(0,-260,po))+'px)';
  el.style.opacity=pi*(1-po);
  return true;
}
function hSwap(el,t,tin,tout){
  var on=(tin==null||t>=tin-0.15)&&(tout==null||t<tout);
  show(el,on); if(!on) return false;
  var pi=tin==null?1:eOut(seg(t,tin-0.15,tin+0.4)), po=tout==null?0:eInOut(seg(t,tout-0.35,tout));
  el.style.transform='translateX('+(lerp(380,0,pi)+lerp(0,-380,po))+'px)';
  el.style.opacity=pi*(1-po);
  el.style.filter=po>0?'blur('+(po*10)+'px)':'none';
  return true;
}
// 从略大缩回原尺寸的入场（用在收束段，和前面的左滑区分开）
function zoomIn(el,t,tin,tout){
  var on=t>=tin-0.15&&(tout==null||t<tout);
  show(el,on); if(!on) return false;
  var pi=eOut(seg(t,tin-0.15,tin+0.35));
  el.style.opacity=pi; el.style.transform='scale('+lerp(1.06,1,pi)+')';
  return true;
}
// 缓慢推镜：镜头内整体从 1 放大到 1+amount
function camPush(el,t,t0,t1,amount){el.style.transform='scale('+lerp(1,1+(amount||0.02),eInOut(seg(t,t0,t1)))+')';}

/* ---------- 飞行信息块 ----------
   f / to 是排版坐标 {x,y}；沿带弧度的二次贝塞尔飞行，途中轻微旋转、由小变大 */
function flyChip(ch,f,to,p,arc){
  var q=eInOut(p), mx=(f.x+to.x)/2+(arc||120), my=Math.min(f.y,to.y)-30;
  var x=(1-q)*(1-q)*f.x+2*(1-q)*q*mx+q*q*to.x, y=(1-q)*(1-q)*f.y+2*(1-q)*q*my+q*q*to.y;
  ch.style.opacity=Math.min(1,p*6);
  ch.style.transform='translate('+x+'px,'+y+'px) scale('+lerp(.7,1,q)+') rotate('+(Math.sin(p*Math.PI)*-6)+'deg)';
}
function makeChips(parent,values,cls){
  if(typeof parent==='string') parent=$(parent);
  return values.map(function(v){var c=document.createElement('div');c.className='chip '+(cls||'');c.textContent=v;parent.appendChild(c);return c;});
}

/* ---------- 收拢到一点（落版前，各块飞向 Logo 并失焦） ----------
   items: [{el, g: 排版盒子, base: 平时的 transform, o: 平时的透明度}]；cv 是收拢进度 0→1 */
function gatherTo(items, cv, fade, target, minScale){
  items.forEach(function(it){
    it.el.style.opacity=it.o*(1-fade);
    if(cv===0){it.el.style.transform=it.base||'none';it.el.style.filter='none';return;}
    it.el.style.transform='translate('+((target.x-it.g.cx)*cv)+'px,'+((target.y-it.g.cy)*cv)+'px) scale('+lerp(1,minScale==null?.15:minScale,cv)+')';
    it.el.style.filter='blur('+(cv*8)+'px)';
  });
}

/* ---------- 影片挂载：预览播放器 + 导出约定 ---------- */
var Film=(function(){
  var cfg=null, measured=false, curT=0, playing=false, last=0;
  var RENDER=/render=1/.test(location.search);
  function ensure(){ if(!measured){ cfg.measure&&cfg.measure(); measured=true; } }
  function seek(t){ ensure(); cfg.render(t); }
  function fit(){
    var k=RENDER?1:Math.min(window.innerWidth/1080,(window.innerHeight-60)/1920);
    var st=$('stage');
    st.style.transform='scale('+k+')';
    st.style.left=RENDER?'0':((window.innerWidth-1080*k)/2)+'px';
  }
  function mount(c){
    cfg=c;
    window.DURATION=c.duration;
    window.SCENES=c.scenes||[];
    window.MUSIC=c.music||null;
    window.BEDS=c.beds||[];
    window.seek=seek;
    Object.defineProperty(window,'CUES',{configurable:true,get:function(){ensure();return c.cues?c.cues():[];}});
    if(RENDER){ document.body.classList.add('render'); }
    fit(); window.addEventListener('resize',function(){fit();seek(curT);});
    document.fonts.ready.then(function(){measured=false;});
    if(RENDER){ seek(0); return; }
    // 预览控制条：播放 / 暂停、拖动；地址栏 #12.5 直接定位到第 12.5 秒并暂停
    var bar=document.createElement('div'); bar.className='wx-ctrl';
    bar.innerHTML='<button>▶</button><input type="range" min="0" step="0.01"><span>0.00s</span>';
    document.body.appendChild(bar);
    var btn=bar.children[0], scrub=bar.children[1], tc=bar.children[2];
    scrub.max=c.duration; playing=true;
    var h=parseFloat((location.hash||'').slice(1)); if(h>=0&&h<=c.duration){curT=h;playing=false;}
    btn.textContent=playing?'❚❚':'▶';
    btn.addEventListener('click',function(){playing=!playing;btn.textContent=playing?'❚❚':'▶';});
    scrub.addEventListener('input',function(){curT=+scrub.value;});
    (function frame(ts){
      if(playing){ if(last) curT+=(ts-last)/1000; if(curT>c.duration) curT=0; }
      last=ts; seek(curT); scrub.value=curT; tc.textContent=curT.toFixed(2)+'s';
      requestAnimationFrame(frame);
    })(0);
  }
  return {mount:mount, remeasure:function(){measured=false;}};
})();
