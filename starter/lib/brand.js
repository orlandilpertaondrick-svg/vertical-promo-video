/* =====================================================================
   品牌与转场组件（依赖 engine.js）
   默认不露出品牌（实践经验：Logo、品牌名、官网会让平台判成硬广，影响流量）：
     转折用 TurnTitle，落版用 ClosingCard，画面里不放角标。
   LogoHandoff / EndCard / 角标（.wm + fillLogoSlots）只在用户明确要求露出品牌时用。
   ===================================================================== */
var BRAND={name:'你的品牌', nameHTML:'你的品牌', url:'example.com'};   // 占位：要露出品牌时换成自己的

/* ---------- Logo（占位） ----------
   一个通用占位图形：黑色圆底 + 白环 + 白点。要露出品牌时，按官方矢量文件测量几何参数改写这里，
   不要凭感觉画（品牌标识画错是硬伤）。spin 是旋转角度，登场动画会用到。 */
function logoSVG(size, spin){
  return '<svg width="'+size+'" height="'+size+'" viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" fill="#111114"/>'+
    '<g transform="rotate('+(spin||0)+' 50 50)"><circle cx="50" cy="50" r="27" fill="none" stroke="#fff" stroke-width="6"/>'+
    '<circle cx="50" cy="23" r="8" fill="#fff"/></g></svg>';
}
// 把页面里的 <i class="logo-slot"></i> 换成 44px Logo（角标用）
function fillLogoSlots(){
  [].forEach.call(document.querySelectorAll('.logo-slot'),function(s){var id=s.id;s.outerHTML=logoSVG(44,0).replace('<svg','<svg'+(id?' id="'+id+'"':''));});
}
// 角标里 Logo 的中心（SVG 元素没有 offsetLeft，量外层胶囊再加内边距 7 + 边框 1.5 + 半个 Logo 22）
function watermarkLogoCenter(wmEl, root){ var b=box(wmEl,root); return {x:b.x+30.5, y:b.y+30.5}; }

/* ---------- 亮色背景的流动光晕 ---------- */
function backdropGlow(el,t){
  var bx=78+Math.sin(t*.35)*10, by=82+Math.cos(t*.28)*6, vx=12+Math.cos(t*.3)*8, vy=58+Math.sin(t*.25)*8;
  el.style.background='radial-gradient(900px 760px at '+bx+'% '+by+'%, rgba(76,110,245,.26), transparent 70%),'+
    'radial-gradient(760px 700px at '+vx+'% '+vy+'%, rgba(139,92,246,.13), transparent 70%),'+
    'radial-gradient(1100px 700px at 30% 0%, rgba(255,255,255,.85), transparent 65%)';
}

/* ---------- 品牌轨道线 ----------
   两条椭圆轨道放大成横贯全屏的细线，节点沿轨道缓慢运行。
   用法：var orbit=Orbit(svgEl); orbit.render(t, 中心y, 缩放) */
function ellipsePoint(cx,cy,rx,ry,rot,a){var r=rot*Math.PI/180,x=rx*Math.cos(a),y=ry*Math.sin(a);return [cx+x*Math.cos(r)-y*Math.sin(r),cy+x*Math.sin(r)+y*Math.cos(r)];}
function Orbit(svg){
  svg.setAttribute('viewBox','0 0 1080 1920');
  svg.innerHTML='<ellipse fill="none" stroke="rgba(30,36,70,.09)" stroke-width="2.5"/><ellipse fill="none" stroke="rgba(30,36,70,.09)" stroke-width="2.5"/>'+
    '<circle r="9" fill="#3B66E7" opacity=".55"/><circle r="9" fill="#3B66E7" opacity=".55"/>';
  var orbs=[].slice.call(svg.querySelectorAll('ellipse')), nods=[].slice.call(svg.querySelectorAll('circle'));
  var spec=[{rx:980,ry:430,rot:12},{rx:1000,ry:430,rot:114}];
  return {render:function(t,cy,scale,cx){
    cx=cx==null?540:cx;
    spec.forEach(function(o,i){
      var e=orbs[i], rx=o.rx*scale, ry=o.ry*scale, rot=o.rot+t*1.8;
      e.setAttribute('cx',cx);e.setAttribute('cy',cy);e.setAttribute('rx',rx);e.setAttribute('ry',ry);
      e.setAttribute('transform','rotate('+rot+' '+cx+' '+cy+')');
      var pt=ellipsePoint(cx,cy,rx,ry,rot,t*0.36+i*2.4);
      nods[i].setAttribute('cx',pt[0]);nods[i].setAttribute('cy',pt[1]);
    });
  }};
}

/* ---------- 光晕（Logo 出现时亮一下） ----------
   events: [{at: 秒, y: 光晕中心的纵向百分比}] */
function Bloom(el, events){
  function amt(t,at){var c=t-at;return c<0?0:(c<0.12?c/0.12:Math.max(0,1-(c-0.12)/1.0));}
  return {render:function(t){
    var best=0, y=events.length?events[0].y:30;
    events.forEach(function(e){var a=amt(t,e.at); if(a>best){best=a;y=e.y;}});
    el.style.opacity=best*0.6;
    el.style.background='radial-gradient(900px 900px at 50% '+y+'%, rgba(120,150,255,.9), rgba(120,150,255,0) 60%)';
  }};
}

/* ---------- 转折：亮色世界作为一张面板从底部推上来，盖住暗色的痛点 ----------
   t0→t1 推上来；返回 {darkOn, lightOn, sh}，调用方据此决定渲染哪个世界 */
function Sheet(darkEl, lightEl, t0, t1){
  return {render:function(t){
    var sh=eInOut(seg(t,t0,t1)), darkOn=t<t1+0.05, lightOn=t>=t0;
    showWorld(darkEl,darkOn); showWorld(lightEl,lightOn);
    if(darkOn){
      darkEl.style.transform='scale('+lerp(1,.92,sh)+')';
      darkEl.style.filter=sh>0?'brightness('+lerp(1,.35,sh)+')':'none';
    }
    if(lightOn){
      lightEl.style.transform='translateY('+lerp(1920,0,sh)+'px)';
      lightEl.style.borderRadius=lerp(64,0,sh)+'px '+lerp(64,0,sh)+'px 0 0';
    }
    return {darkOn:darkOn, lightOn:lightOn, sh:sh};
  }};
}

/* ---------- 转折（默认，无品牌）：两行大字逐字出现 → 上移淡出 ----------
   opts: {line1:[parts], line2:[parts], top:820, textAt:[0.25,0.6], textOut:[2.2,2.6]}
   render(w) —— w 是相对本镜头起点的时间；center 是两行字的中心（轨道线、光晕从这里展开） */
function TurnTitle(sceneEl, opts){
  var top=opts.top==null?820:opts.top;
  sceneEl.innerHTML='<div class="big" style="top:'+top+'px"></div><div class="big" style="top:'+(top+120)+'px"></div>';
  var l1=sceneEl.children[0], l2=sceneEl.children[1], ta=opts.textAt||[0.25,0.6], to=opts.textOut||[2.2,2.6];
  return {center:{x:540, y:top+115}, render:function(w){
    kinetic(l1,opts.line1,ta[0],w,0.06,0.42);
    kinetic(l2,opts.line2,ta[1],w,0.05,0.42);
    var out=eInOut(seg(w,to[0],to[1]));
    [l1,l2].forEach(function(el){el.style.opacity=1-out;el.style.transform='translateY('+(-40*out)+'px)';});
  }};
}

/* ---------- 落版（默认，无品牌）：主张语两行逐字出现 → 定位小字 → 引导按钮（扫两道光）；停留 ≥3 秒 ----------
   opts: {line1:[parts], line2:[parts], subHTML:'…<b>…</b>', ctaHTML:'不放网址、二维码、联系方式', top:700}
   center 是主张语的中心：落版前画面收拢到这里，轨道线从这里展开 */
function ClosingCard(sceneEl, opts){
  var top=opts.top==null?700:opts.top;
  sceneEl.innerHTML='<div class="big" style="top:'+top+'px"></div><div class="big" style="top:'+(top+120)+'px"></div>'+
    '<div class="end-sub" style="top:'+(top+290)+'px">'+opts.subHTML+'</div>'+
    (opts.ctaHTML?'<div class="end-cta" style="top:'+(top+400)+'px">'+opts.ctaHTML+'<div class="shine"></div></div>':'');
  var l1=sceneEl.children[0], l2=sceneEl.children[1], sub=sceneEl.querySelector('.end-sub'),
      cta=sceneEl.querySelector('.end-cta'), sh=cta&&cta.querySelector('.shine');
  return {center:{x:540, y:top+115}, render:function(c){
    kinetic(l1,opts.line1,0.1,c,0.05,0.42);
    kinetic(l2,opts.line2,0.45,c,0.05,0.42);
    fadeUp(sub,c,1.2);
    if(cta){
      var ct=seg(c,1.6,2.0);
      cta.style.opacity=eOut(ct); cta.style.transform='translateX(-50%) translateY('+lerp(40,0,eBack(ct))+'px)';
      var sw=c<4.0?seg(c,2.6,3.3):seg(c,4.4,5.1);
      sh.style.left=lerp(-300,900,eInOut(sw))+'px';
    }
  }};
}

/* ---------- 品牌版（只在用户明确要求露出品牌时用） ---------- */

/* ---------- Logo 交接：Logo 随面板一起上来、旋转登场 → 两行大字 → Logo 飞到右上角变成角标 ----------
   opts: {line1:[parts], line2:[parts], appear:-0.3, textAt:[0.25,0.6], textOut:[2.2,2.6], fly:[2.3,2.95]}
   render(w, 角标Logo中心) —— w 是相对本镜头起点的时间 */
function LogoHandoff(sceneEl, opts){
  sceneEl.innerHTML='<div class="handoff-logo"></div><div class="big handoff-l1"></div><div class="big handoff-l2"></div>';
  var logo=sceneEl.children[0], l1=sceneEl.children[1], l2=sceneEl.children[2];
  var ap=opts.appear==null?-0.3:opts.appear, ta=opts.textAt||[0.25,0.6], to=opts.textOut||[2.2,2.6], fl=opts.fly||[2.3,2.95];
  return {render:function(w,target){
    var lg=seg(w,ap,ap+0.5), fly=eInOut(seg(w,fl[0],fl[1]));
    var cx=lerp(540,target.x,fly), cy=lerp(660,target.y,fly), sc=lerp(1,44/220,fly);
    logo.innerHTML=logoSVG(220,lerp(-200,0,eOut(seg(w,ap,ap+1.3))));
    logo.style.transform='translate('+(cx-540)+'px,'+(cy-660)+'px) scale('+(lg>0?Math.max(0,eBack(lg))*sc:0)+')';
    logo.style.opacity=1-seg(w,fl[1]-0.07,fl[1]+0.05);
    kinetic(l1,opts.line1,ta[0],w,0.06,0.42);
    kinetic(l2,opts.line2,ta[1],w,0.05,0.42);
    var out=eInOut(seg(w,to[0],to[1]));
    [l1,l2].forEach(function(el){el.style.opacity=1-out;el.style.transform='translateY('+(-40*out)+'px)';});
  }};
}

/* ---------- 落版：Logo 旋转入场 + 光晕 → 品牌名扫光 → 主张语 → 官网按钮（扫两道光）→ 定位小字 ----------
   opts: {slogan:'…', ctaHTML:'了解更多 <span class="en">网址</span>', subHTML:'…<b>…</b>'}；停留 ≥3 秒 */
function EndCard(sceneEl, opts){
  sceneEl.innerHTML='<div class="end-logo"></div><div class="end-name">'+BRAND.nameHTML+'</div><div class="end-slogan"></div>'+
    '<div class="end-cta">'+opts.ctaHTML+'<div class="shine"></div></div><div class="end-sub">'+opts.subHTML+'</div>';
  var logo=sceneEl.querySelector('.end-logo'), nm=sceneEl.querySelector('.end-name'), sl=sceneEl.querySelector('.end-slogan'),
      cta=sceneEl.querySelector('.end-cta'), sh=cta.querySelector('.shine'), sub=sceneEl.querySelector('.end-sub');
  return {render:function(c){
    var lg=seg(c,0,0.55);
    logo.innerHTML=logoSVG(240,lerp(-200,0,eOut(seg(c,0,1.3))));
    logo.style.transform='scale('+(lg>0?Math.max(0,eBack(lg)):0)+')';
    var n=eOut(seg(c,0.45,0.85));
    nm.style.opacity=n; nm.style.transform='translateY('+lerp(30,0,n)+'px)';
    nm.style.backgroundPosition=lerp(130,-30,eInOut(seg(c,0.9,1.8)))+'% 0';
    kinetic(sl,[{t:opts.slogan}],0.95,c,0.035,0.4);
    var ct=seg(c,1.45,1.85);
    cta.style.opacity=eOut(ct); cta.style.transform='translateX(-50%) translateY('+lerp(40,0,eBack(ct))+'px)';
    fadeUp(sub,c,1.95);
    var sw=c<4.0?seg(c,2.6,3.3):seg(c,4.4,5.1);
    sh.style.left=lerp(-300,900,eInOut(sw))+'px';
  }};
}
