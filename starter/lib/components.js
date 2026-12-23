/* =====================================================================
   竖屏宣传片 · 组件（依赖 engine.js、brand.js）

   约定：每个组件 = 工厂函数(容器元素, 选项) → 对象 {measure(), render(t), …}
     - 工厂函数只负责按数据生成 DOM；位置用 film.html 自己的 CSS 或选项决定
     - measure() 在 Film.mount 的 measure 里调用（排版完成后量坐标）
     - render(t) 的 t 一律是「本镜头的局部时间」或调用方说明的时间
   每个组件第一次在哪部片子里用、效果什么样，见 references/components.md
   ===================================================================== */

/* ---------- 公共小件 ---------- */
// 示意签名（三种笔迹）
var SIGS=['M4 34 C 16 6, 26 46, 38 22 S 56 4, 64 30 S 82 44, 94 18 S 118 6, 136 28',
          'M6 30 C 20 10, 30 40, 44 18 S 62 40, 76 20 S 96 6, 108 30 S 124 36, 134 14',
          'M4 26 C 14 40, 30 4, 42 26 S 60 42, 72 16 S 92 30, 104 24 S 122 10, 136 32'];
// 示意印章：机构名写明「示例」，并带「（示意）」，避免被当成真实机构的印章
var _sealN=0;
function sealSVG(text, note, extraClass, id){
  var aid='wxarc'+(_sealN++), pts=[];
  for(var i=0;i<10;i++){var a=(-90+i*36)*Math.PI/180, r=i%2?11:27; pts.push((100+r*Math.cos(a)).toFixed(1)+','+(104+r*Math.sin(a)).toFixed(1));}
  return '<svg class="seal'+(extraClass?' '+extraClass:'')+'"'+(id?' id="'+id+'"':'')+' viewBox="0 0 200 200"><defs><path id="'+aid+'" d="M 34 108 A 66 66 0 1 1 166 108"/></defs>'+
    '<circle cx="100" cy="100" r="90" fill="none" stroke="#D33A2C" stroke-width="7"/>'+
    '<text fill="#D33A2C" font-size="22" font-weight="800" letter-spacing="3" font-family="WX Noto Sans SC"><textPath href="#'+aid+'" startOffset="50%" text-anchor="middle">'+(text||'示例检测机构专用章')+'</textPath></text>'+
    '<polygon points="'+pts.join(' ')+'" fill="#D33A2C"/>'+
    '<text x="100" y="160" text-anchor="middle" font-size="18" font-weight="700" fill="#D33A2C" font-family="WX Noto Sans SC">'+(note==null?'（示意）':note)+'</text></svg>';
}
var PTR_SVG='<svg class="ptr" viewBox="0 0 24 24"><path d="M3 2 L3 19 L7.5 15 L10.5 22 L13.5 20.7 L10.6 14 L17 14 Z" fill="#F2F2F4" stroke="#2A2C35" stroke-width="1.4" stroke-linejoin="round"/></svg>';
function _el(html){var d=document.createElement('div');d.innerHTML=html;return d.firstChild;}
function _drawPath(pathEl,p){pathEl.setAttribute('pathLength',1);pathEl.style.strokeDasharray=1;pathEl.style.strokeDashoffset=1-p;}
// 鼠标按下：位置在 from→to 之间移动，到点时轻按一下
function _pointer(ptr,from,to,mv,press,opacity){
  ptr.style.opacity=opacity;
  ptr.style.transform='translate('+lerp(from.x,to.x,mv)+'px,'+lerp(from.y,to.y,mv)+'px) scale('+(1-0.14*press)+')';
}

/* =====================================================================
   LockScreen：锁屏来消息（开场；第 0 帧就是微信里的预览图）
   opts: {date, time, sender, count, text, open:1.0, travel:-210}
   render(a) → {unlock, chatIn}：解锁进度、聊天框进场进度（给调用方接聊天框）
   ===================================================================== */
function LockScreen(root, o){
  root.classList.add('lockscreen');
  root.innerHTML='<div class="lock-date">'+o.date+'</div><div class="lock-clock">'+o.time+'</div>'+
    '<div class="nstack s2"></div><div class="nstack s1"></div>'+
    '<div class="notif-card"><div class="nh"><div class="ai"><svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/></svg></div>'+
    '<span class="nn">'+o.sender+'</span>'+(o.count>1?'<span class="ncnt">'+o.count+' 条</span>':'')+'<span class="nt">刚刚</span></div><div class="nm"></div></div>';
  var date=root.querySelector('.lock-date'), clock=root.querySelector('.lock-clock'), card=root.querySelector('.notif-card'),
      stacks=[].slice.call(root.querySelectorAll('.nstack')), ai=card.querySelector('.ai');
  card.querySelector('.nm').textContent=o.text;
  if(!(o.count>1)) stacks.forEach(function(s){s.style.display='none';});
  var op=o.open==null?1.0:o.open, tr=o.travel==null?-210:o.travel;
  return {render:function(a){
    var lk=eInOut(seg(a,op,op+0.6)), tap=seg(a,op-0.05,op+0.4), ap=eOut(seg(a,op+0.3,op+0.8));
    root.style.opacity=1-lk;
    [date,clock].forEach(function(el){el.style.transform='translateY('+(-70*lk)+'px)';el.style.filter=lk>0?'blur('+(lk*12)+'px)':'none';});
    var glow=0.5+0.5*Math.sin(a*4.2);                                  // 点开前，通知轻轻呼吸
    card.style.boxShadow='0 24px 60px rgba(0,0,0,.45), 0 0 '+(26+16*glow)+'px rgba(120,150,255,'+(0.18+0.14*glow)*(1-lk)+')';
    ring(ai,tap,'255,255,255',22);
    card.style.opacity=1-eInOut(seg(a,op+0.1,op+0.32));                // 通知先退场，聊天框再进来，避免两层文字叠影
    stacks.forEach(function(s){s.style.opacity=a<op+0.32?'':'0';});
    card.style.transform='translateY('+lerp(0,tr,lk)+'px) scale('+(1-0.03*Math.sin(Math.PI*tap))+')';
    return {unlock:lk, chatIn:ap};
  }};
}

/* =====================================================================
   ChatThread：多条消息的聊天框
   opts: {avatar:'张', name:'张经理 · 客户', msgs:[...], theme:'on-dark'|'on-light',
          keywords:[[消息序号, 原文], ...], ignore:消息序号, ignoreLabel:'寒暄 · 不生成工单', status:true}
   measure(root) 量关键词位置；renderScan(b, 起点, 时长) 扫描点亮；renderStatus(b, {...})
   ===================================================================== */
function ChatThread(el, o){
  el.classList.add('chat', o.theme||'on-light');
  el.innerHTML='<div class="chat-head"><div class="avatar">'+o.avatar+'</div>'+o.name+
    (o.status?'<div class="status"><span class="sp"><i></i><i></i><i></i></span><span class="stx"></span></div>':'')+'</div>'+
    '<div class="msgs"></div>'+(o.keywords?'<div class="scanline"></div>':'');
  var msgsEl=el.querySelector('.msgs'), scan=el.querySelector('.scanline'), status=el.querySelector('.status');
  var kws=o.keywords||[];
  o.msgs.forEach(function(m,mi){
    var html=m;
    kws.forEach(function(k,ki){ if(k[0]===mi) html=html.replace(k[1],'<span class="kw" data-k="'+ki+'"><i class="mk"></i><span>'+k[1]+'</span></span>'); });
    var d=document.createElement('div'); d.className='mb';
    d.innerHTML='<span class="mt">'+html+'</span>'+(o.ignore===mi?'<i class="igtag">'+(o.ignoreLabel||'寒暄 · 不生成工单')+'</i>':'');
    msgsEl.appendChild(d);
  });
  var bubbles=[].slice.call(msgsEl.children), kwEls=kws.map(function(k,i){return msgsEl.querySelector('.kw[data-k="'+i+'"]');});
  kwEls.forEach(function(k,i){ if(!k) throw new Error('ChatThread：第 '+kws[i][0]+' 条消息里找不到关键词「'+kws[i][1]+'」（改了聊天文案要同步改 keywords）'); });
  // 扫描线（高 70，亮边在 96% 处）从消息区上方 70px 扫到底：亮边经过 y 的进度 = (y - 顶 + 3) / (高 + 70)
  function hitAt(y){return (y-g.ms.top+3)/(g.ms.h+70);}
  var g=null;
  return {
    el:el, bubbles:bubbles,
    measure:function(root){
      var cb=box(el,root), ms=box(msgsEl,el);
      g={chat:cb, ms:{top:ms.y,h:ms.h}};
      g.kw=kwEls.map(function(k){var p=pos(k,el);return {x:p.x,y:p.y,t:hitAt(p.y+k.offsetHeight/2)};});
      if(o.ignore!=null){var ig=bubbles[o.ignore], igp=pos(ig,el); g.ig=hitAt(igp.y+ig.offsetHeight/2);}
      return g;
    },
    geo:function(){return g;},
    // 关键词在「缩小后的聊天框」里的位置（聊天框以顶边中点为原点缩放 s 倍、上移 dy）
    kwPos:function(i,s,dy){var C=g.chat,k=g.kw[i];return {x:C.x+C.w/2+(k.x-C.w/2)*s, y:C.y+dy+k.y*s};},
    // 扫描线经过关键词 i 的时刻
    kwTime:function(i,t0,dur){return t0+dur*clamp(g.kw[i].t,0,1);},
    ignoreTime:function(t0,dur){return t0+dur*g.ig;},
    renderScan:function(b,t0,dur){
      var sp=seg(b,t0,t0+dur);
      scan.style.top=(g.ms.top-70+sp*(g.ms.h+70))+'px';
      scan.style.opacity=(b>t0&&b<t0+dur)?1:0;
      kwEls.forEach(function(k,i){
        var ht=t0+dur*clamp(g.kw[i].t,0,1), p=eOut(seg(b,ht,ht+0.3));
        k.querySelector('.mk').style.height=(p*26)+'px'; k.classList.toggle('hit',p>0.4);
      });
      if(o.ignore!=null){
        var it=t0+dur*g.ig, ip=seg(b,it,it+0.35), bb=bubbles[o.ignore];
        bb.querySelector('.mt').style.opacity=lerp(1,.38,eOut(ip));      // 只置灰文字，标签保持清楚
        bb.style.background=ip>0?'rgba(255,255,255,'+lerp(1,.6,eOut(ip))+')':'';
        bb.querySelector('.igtag').style.transform='scale('+Math.max(0,eBack(ip))+')';
      }
    },
    // 状态胶囊：读取中（三个点跳动）→ 识别完成
    renderStatus:function(b,s){
      var done=b>=s.doneAt;
      status.classList.toggle('done',done);
      status.querySelector('.stx').textContent=done?s.doneText:s.readingText;
      status.querySelector('.sp').style.display=done?'none':'flex';
      [].forEach.call(status.querySelectorAll('.sp i'),function(dot,i){dot.style.opacity=0.3+0.7*Math.max(0,Math.sin((b*7)-i*0.9));});
      status.style.transform='scale('+lerp(.85,1,done?eBack(seg(b,s.doneAt,s.doneAt+0.35)):1)+')';
      status.style.opacity=seg(b,s.showAt==null?0.2:s.showAt,(s.showAt==null?0.2:s.showAt)+0.25);
    }
  };
}

/* =====================================================================
   FormFill：手工填表（灰色老系统 + 身后一摞待办 + 灰白鼠标越点越快）
   opts: {title, fields:[[标签, 值], ...], start:function(i)→第 i 格开始填的时间,
          counter:'已填', bad:{index, tag:'旧版本'}, ghostAt:[秒,秒]（默认开填前 0.3 / 0.15 秒）, ptrOut:[秒,秒]（默认填完后 0.1 秒起淡出）}
   render(a, ghostFade)；setBad(a, 出错时刻, 标签弹出时刻)；fieldBox(i) 给错误链定起点
   ===================================================================== */
function FormFill(wrap, o){
  wrap.classList.add('form-wrap');
  wrap.innerHTML='<div class="ghost"></div><div class="ghost"></div><div class="grey-card"><div class="form-head"><span>'+o.title+'</span><span class="cnt"></span></div><div class="form-grid"></div></div>'+PTR_SVG;
  var ghosts=[].slice.call(wrap.querySelectorAll('.ghost')), grid=wrap.querySelector('.form-grid'), cnt=wrap.querySelector('.cnt'), ptr=wrap.querySelector('.ptr');
  var bad=o.bad||{};
  var flds=o.fields.map(function(f,i){
    var d=document.createElement('div');d.className='fld';
    d.innerHTML='<div class="lb">'+f[0]+'</div><div class="val"></div>'+(i===bad.index?'<i class="errtag">'+(bad.tag||'有误')+'</i>':'');
    grid.appendChild(d);return d;
  });
  function dur(i){return o.start(i+1)-o.start(i);}
  var val=null, t0=o.start(0), t1=o.start(flds.length), ga=o.ghostAt||[t0-0.3,t0-0.15], po=o.ptrOut||[t1+0.11,t1+0.51];
  return {
    fields:flds, card:wrap.querySelector('.grey-card'),
    measure:function(){ val=flds.map(function(f){var v=f.querySelector('.val'),p=pos(v,wrap);return {x:p.x+v.offsetWidth*0.62,y:p.y+20};}); },
    fieldBox:function(i){var v=flds[i].querySelector('.val');return box(v,wrap);},
    render:function(a,ghostFade){
      var g1=eOut(seg(a,ga[0],ga[0]+0.75)), g2=eOut(seg(a,ga[1],ga[1]+0.8)), gf=ghostFade||0;
      ghosts[0].style.transform='translate('+lerp(0,26,g1)+'px,'+lerp(0,-34,g1)+'px) rotate('+lerp(0,3,g1)+'deg)';
      ghosts[0].style.opacity=.55*g1*(1-gf);
      ghosts[1].style.transform='translate('+lerp(0,-22,g2)+'px,'+lerp(0,-62,g2)+'px) rotate('+lerp(0,-4,g2)+'deg)';
      ghosts[1].style.opacity=.35*g2*(1-gf);
      var filled=0, cur=-1;
      flds.forEach(function(el,i){
        var s=o.start(i), d=dur(i), v=o.fields[i][1], p=seg(a,s+d*0.3,s+d*0.85);
        el.querySelector('.val').textContent=v.slice(0,Math.round(v.length*p));
        el.classList.toggle('on',a>=s&&a<s+d);
        if(a>=s+d*0.85) filled++;
        if(a>=s) cur=i;
      });
      cnt.innerHTML='<b>'+(o.counter||'已填')+'</b>'+filled+' / '+flds.length;
      if(cur<0){ ptr.style.opacity=0; return; }
      var s=o.start(cur), d=dur(cur), mv=eInOut(seg(a,s,s+d*0.3));
      var from=cur>0?val[cur-1]:{x:val[0].x+160,y:val[0].y+260};
      _pointer(ptr,from,val[cur],mv,Math.max(0,1-Math.abs(a-(s+d*0.3))/0.06),1-seg(a,po[0],po[1]));
    },
    setBad:function(a,at,tagAt){
      if(bad.index==null) return;
      flds[bad.index].classList.toggle('bad',a>=at);
      var tg=flds[bad.index].querySelector('.errtag'); if(tg) tg.style.transform='scale('+Math.max(0,eBack(seg(a,tagAt,tagAt+0.3)))+')';
    }
  };
}

/* =====================================================================
   ErrorChain：一个错误沿流程一路传下去，最后盖「作废重做」
   opts: {nodes:['委托单','检测','原始记录','报告'], top:1230, hits:[各节点被传到的时刻],
          start:红线出发时刻, chainIn:节点链出现时刻, voidText:'作废重做', voidAt}
   setFrom(x,y) 设红线起点（一般是出错的那个格子）；render(a)
   ===================================================================== */
function ErrorChain(scene, o){
  var top=o.top==null?1230:o.top, cy=top+75;
  var svg=_el('<svg class="chain-svg"><path fill="none" stroke="#E5484D" stroke-width="4" stroke-linecap="round"/></svg>');
  var chain=_el('<div class="chain" style="top:'+top+'px"><div class="chain-bar"></div></div>');
  var pulse=_el('<div class="pulse"></div>'), stamp=_el('<div class="void-stamp">'+(o.voidText||'作废重做')+'</div>');
  [svg,chain,pulse,stamp].forEach(function(e){scene.appendChild(e);});
  if(o.voidPos){stamp.style.left=o.voidPos.x+'px';stamp.style.top=o.voidPos.y+'px';}
  var trail=svg.querySelector('path'), bar=chain.querySelector('.chain-bar'), n=o.nodes.length;
  if(n<2||n>6) throw new Error('ErrorChain：节点数要在 2–6 个之间（现在 '+n+' 个），再多会挤不下');
  var GAP=45, NW=Math.min(200,Math.floor((936-(n-1)*GAP)/n)), step=NW+GAP;   // 4 个节点时正好 200 宽、间距 245
  o.nodes.forEach(function(name,i){
    var d=document.createElement('div');d.className='node';d.style.left=(i*step)+'px';d.style.width=NW+'px';
    d.innerHTML='<small>0'+(i+1)+'</small>'+name+'<i class="x">✕</i>';chain.appendChild(d);
    if(i<n-1){var l=document.createElement('div');l.className='link';l.style.left=(i*step+NW)+'px';l.style.width=GAP+'px';chain.appendChild(l);}
  });
  bar.style.left=(NW/2)+'px';
  var nodes=[].slice.call(chain.querySelectorAll('.node')), nodeX=o.nodes.map(function(_,i){return 72+NW/2+i*step;}), L=0, X0=nodeX[0];
  var H=o.hits, st=o.start, ci=o.chainIn, va=o.voidAt;
  return {
    setFrom:function(fx,fy){ trail.setAttribute('d','M '+fx+' '+fy+' C '+fx+' '+(fy+150)+', '+X0+' '+(top-170)+', '+X0+' '+cy); L=trail.getTotalLength(); },
    render:function(a){
      var ch=eOut(seg(a,ci,ci+0.35));
      chain.style.opacity=ch; chain.style.transform='translateY('+lerp(30,0,ch)+'px)';
      var tp=eInOut(seg(a,st,H[0]));
      trail.style.strokeDasharray=L; trail.style.strokeDashoffset=L*(1-tp);
      trail.style.opacity=a>=st?1:0;
      var px, py=cy, on=a>=st&&a<H[n-1]+0.25;
      if(a<H[0]){ var pt=trail.getPointAtLength(L*tp); px=pt.x; py=pt.y; }
      else{
        px=nodeX[n-1];
        for(var i=0;i<n-1;i++){ if(a<H[i+1]){ px=lerp(nodeX[i],nodeX[i+1],eInOut(seg(a,H[i]+0.05,H[i+1]))); break; } }
      }
      pulse.style.opacity=on?1:0; pulse.style.left=px+'px'; pulse.style.top=py+'px';
      bar.style.width=Math.max(0,px-X0)*(a>=H[0]?1:0)+'px';
      nodes.forEach(function(nd,i){
        nd.classList.toggle('bad',a>=H[i]);
        nd.querySelector('.x').style.transform='scale('+Math.max(0,eBack(seg(a,H[i],H[i]+0.3)))+')';
      });
      var vs=seg(a,va,va+0.25);
      stamp.style.opacity=vs>0?1:0;
      stamp.style.transform='rotate(-12deg) scale('+lerp(1.8,1,eOut(vs))+')';
    }
  };
}

/* =====================================================================
   数据表（仪器导出的 PDF / 原始记录）
   tableRows(tbody, rows, withCells)：rows = [[列1, 列2, 结果], ...]；withCells=true 时结果列是待填的格子
   ===================================================================== */
function tableRows(tbody, rows, withCells){
  if(typeof tbody==='string') tbody=$(tbody);
  rows.forEach(function(r){
    var tr=document.createElement('tr');
    tr.innerHTML='<td class="en">'+r[0]+'</td><td>'+r[1]+'</td><td class="r">'+(withCells?'<span class="cell"></span>':r[2])+'</td>';
    tbody.appendChild(tr);
  });
  return [].slice.call(tbody.children);
}

/* ManualCopy：对着仪器结果一行行手抄（灰白鼠标越抄越快）
   opts: {scene, paperRows, recRows, values, schedule:[{s,d}](全片时间), counter:{el, label:'已录'},
          ptrStart:{x,y}, ptrIn:[0.5,0.8], ptrOut:[3.6,3.9](镜头局部时间)}
   render(t 全片时间, u 镜头局部时间) */
function ManualCopy(o){
  if(o.values.length!==o.schedule.length||o.values.length!==o.recRows.length||o.values.length!==o.paperRows.length)
    throw new Error('ManualCopy：values '+o.values.length+' 条、schedule '+o.schedule.length+' 条、表格 '+o.recRows.length+' 行，数量必须一样');
  var ptr=_el(PTR_SVG); o.scene.appendChild(ptr);
  var cells=null, ps=o.ptrStart||{x:700,y:1500}, pi=o.ptrIn||[0.5,0.8], pout=o.ptrOut||[3.6,3.9];
  return {
    measure:function(){ cells=o.recRows.map(function(tr){var c=tr.querySelector('.cell'),p=pos(c,o.scene);return {x:p.x+70,y:p.y+14};}); },
    render:function(t,u){
      var done=0, cur=-1;
      o.schedule.forEach(function(r,i){
        var lt=t-r.s, p=seg(lt,r.d*0.35,r.d*0.85), v=o.values[i];
        o.paperRows[i].classList.toggle('on',lt>=0&&lt<r.d);
        var c=o.recRows[i].querySelector('.cell');
        c.textContent=v.slice(0,Math.round(v.length*p));
        c.classList.toggle('on',lt>=0&&lt<r.d);
        if(lt>=r.d*0.85) done++;
        if(lt>=0) cur=i;
      });
      if(o.counter) o.counter.el.innerHTML='<b>'+(o.counter.label||'已录')+'</b>'+done+' / '+o.values.length;
      if(cur<0){ ptr.style.opacity=seg(u,pi[0],pi[1]); ptr.style.transform='translate('+ps.x+'px,'+ps.y+'px)'; return; }
      var r=o.schedule[cur], mv=eInOut(seg(t,r.s,r.s+r.d*0.35));
      _pointer(ptr,cur>0?cells[cur-1]:ps,cells[cur],mv,Math.max(0,1-Math.abs(t-(r.s+r.d*0.35))/0.06),1-seg(u,pout[0],pout[1]));
    }
  };
}

/* AutoFill：扫描仪器结果 → 结果一次飞进原始记录 → 人点「核对无误」确认写入
   opts: {cam, paper, rec, paperRows, recRows, values, scan, badge, act:{el, tx, rip, text, okText}, shine,
          t:{SC0, SCD, rec, chip0, chipGap, chipDur, btn, press}}
   render(x 镜头局部时间) */
function AutoFill(o){
  var chips=makeChips(o.cam,o.values,'sm'), k=null, tbH=0, T=o.t;
  return {
    measure:function(){
      k=o.values.map(function(v,i){return {f:box(o.paperRows[i].querySelector('.r'),o.cam), to:box(o.recRows[i].querySelector('.cell'),o.cam)};});
      tbH=o.paper.querySelector('.tbwrap').offsetHeight;
    },
    render:function(x){
      var sp=seg(x,T.SC0,T.SC0+T.SCD), n=o.values.length;
      o.scan.style.top=lerp(-60,tbH,sp)+'px';
      o.scan.style.opacity=(x>T.SC0&&x<T.SC0+T.SCD)?1:0;
      o.paperRows.forEach(function(tr,i){tr.classList.toggle('scan',x>=T.SC0+T.SCD*(i+1.5)/(n+1.5));});
      var rp=seg(x,T.rec,T.rec+0.5);
      o.rec.style.opacity=eOut(rp); o.rec.style.transform='translateY('+lerp(80,0,eBack(rp))+'px)';
      var bdg=seg(x,T.SC0+T.SCD,T.SC0+T.SCD+0.35);
      o.badge.style.opacity=bdg>0?1:0; o.badge.style.transform='scale('+lerp(.5,1,eBack(bdg))+')';
      o.values.forEach(function(v,i){
        var s=T.chip0+i*T.chipGap, e=s+T.chipDur, c=o.recRows[i].querySelector('.cell'), landed=x>=e;
        if(x<s||landed) chips[i].style.opacity=0; else flyChip(chips[i],k[i].f,k[i].to,seg(x,s,e),90);
        c.classList.toggle('filled',landed); c.textContent=landed?v:'';
        ring(c,seg(x,e,e+0.4),'59,102,231',10);
      });
      var A=o.act, ba=seg(x,T.btn,T.btn+0.4), ok=x>=T.press+0.1;
      A.el.style.opacity=eOut(ba);
      A.el.classList.toggle('ok',ok);
      A.tx.textContent=ok?A.okText:A.text;
      var pr=Math.max(0,1-Math.abs(x-T.press)/0.08);
      A.el.style.transform='translateY('+lerp(20,0,eOut(ba))+'px) scale('+(1-0.05*pr)+')';
      // 涟漪：直接改尺寸（用 scale 会把边框一起放大成实心圆），并限制在按钮内
      var rr=seg(x,T.press,T.press+0.5), rs=40+eOut(rr)*900;
      A.rip.style.width=A.rip.style.height=rs+'px'; A.rip.style.margin=(-rs/2)+'px 0 0 '+(-rs/2)+'px';
      A.rip.style.opacity=rr>0&&rr<1?1-rr:0;
      o.rec.style.borderColor=ok?'var(--blue)':'rgba(255,255,255,.9)';
      o.shine.style.left=lerp(-300,1080,eInOut(seg(x,T.press+0.1,T.press+0.8)))+'px';
    },
    cueTimes:function(){ // 给音效表用：扫描点亮、落位
      var n=o.values.length;
      return {scan:o.values.map(function(v,i){return T.SC0+T.SCD*(i+1.5)/(n+1.5);}), land:o.values.map(function(v,i){return T.chip0+i*T.chipGap+T.chipDur;})};
    }
  };
}

/* =====================================================================
   StampPile：文件一份份签名、盖章、归档到左下角，越来越快
   opts: {pile:[[旋转, x, y], ...] 开场就堆着的, pages:[{e:入场时刻(全片), k:速度系数}],
          page:{title:'检 验 报 告', no:'No. …', signers:['编制','审核','批准']}, sealText, center:{x:260,y:560}}
   每份：入场 0.3 → 三个签名各 0.25 → 盖章 → 1.35 起归档（均乘 k）
   ===================================================================== */
function docPageHTML(p, sealText){
  var bars='';[.9,.75,.85,.6,.8,.7,.88,.55].forEach(function(w){bars+='<div class="bar" style="width:'+(w*100)+'%"></div>';});
  return '<div class="pt">'+p.title+'</div><div class="pn">'+p.no+'</div>'+bars+
    '<div class="sg">'+p.signers.map(function(n,i){return '<div>'+n+'<svg class="sig" viewBox="0 0 140 46"><path d="'+SIGS[i%3]+'"/></svg></div>';}).join('')+'</div>'+sealSVG(sealText);
}
function StampPile(container, o){
  var C=o.center||{x:260,y:560}, total=o.pile.length+o.pages.length, els=[];
  for(var i=0;i<total;i++){var d=document.createElement('div');d.className='page';d.innerHTML=docPageHTML(o.page,o.sealText);
    if(o.seal===false) d.querySelector('.seal').remove();             // seal:false：不盖章（日报、清单这类文件）
    container.appendChild(d);els.push(d);}
  return {render:function(t){
    els.forEach(function(pg,i){
      var sigs=pg.querySelectorAll('.sig path'), seal=pg.querySelector('.seal');
      if(i<o.pile.length){
        var P=o.pile[i]; pg.style.transform='translate('+P[1]+'px,'+P[2]+'px) scale(.42) rotate('+P[0]+'deg)';
        [].forEach.call(sigs,function(s){_drawPath(s,1);});
        if(seal){ seal.style.opacity=.88; seal.style.transform='none'; } return;
      }
      var S=o.pages[i-o.pile.length], lt=(t-S.e)/S.k;                       // 局部时间按速度系数拉伸
      var enter=eOut(seg(lt,0,0.3)), exit=eInOut(seg(lt,1.35,1.65)), rot=-5+i*4;
      var x=lerp(lerp(1100,C.x,enter),50+i*30,exit), y=lerp(C.y,1220+i*14,exit), sc=lerp(1,.42,exit);
      pg.style.opacity=lt<0?0:1;
      pg.style.transform='translate('+x+'px,'+y+'px) scale('+sc+') rotate('+(rot*exit)+'deg)';
      [].forEach.call(sigs,function(s,j){_drawPath(s,eInOut(seg(lt,0.3+j*0.25,0.3+j*0.25+0.22)));});
      var sp=seg(lt,1.05,1.25);
      if(seal){ seal.style.opacity=sp>0?.88:0; seal.style.transform='scale('+lerp(1.7,1,eOut(sp))+')'; }
    });
  }};
}

/* NotifPile：新消息一条条压进来（痛点段的高潮）
   items: [[头像字, 名字, 内容, 角标数], ...]；render(t, 起点) */
function NotifPile(container, items, o){
  o=o||{}; var top=o.top==null?450:o.top, gap=o.gap==null?108:o.gap;
  var els=items.map(function(n,i){
    var d=document.createElement('div');d.className='notif';d.style.top=(top+i*gap)+'px';
    d.innerHTML='<div class="av">'+n[0]+'<i>'+n[3]+'</i></div><div class="tx"><b>'+n[1]+'</b><span>'+n[2]+'</span></div><div class="tm">刚刚</div>';
    container.appendChild(d);return d;
  });
  return {render:function(t,t0){
    els.forEach(function(el,i){
      var p=seg(t,t0+i*0.2,t0+i*0.2+0.45);
      el.style.opacity=Math.min(1,p*3); el.style.transform='translateX('+lerp(140,0,eBack(p))+'px)';
    });
  }};
}

/* =====================================================================
   ChipFlight：信息块从来源（关键词 / 数据格）飞进卡片里的槽位
   specs: [{slot:'槽位名', value:'写入值', tag:'小标(可选)'}]，槽位是卡片里 data-slot="名" 的元素
   render(b, fromFn(i)→起点{x,y}, t0, gap, dur, arc)：第 i 块在 t0+i*gap 起飞，飞 dur 秒
   槽位带 .warn 时落地光环用琥珀色（表示待人确认）
   ===================================================================== */
function ChipFlight(parent, card, specs){
  var slots={}; [].forEach.call(card.querySelectorAll('[data-slot]'),function(s){slots[s.dataset.slot]=s;});
  specs.forEach(function(s){ if(!slots[s.slot]) throw new Error('ChipFlight：卡片里没有 data-slot="'+s.slot+'" 的槽位'); });
  var chips=makeChips(parent,specs.map(function(s){return s.value;}),'sm'), to=null;
  function fill(s){return s.value+(s.tag?'<span class="from pre">'+s.tag+'</span>':'');}
  return {
    slots:slots,
    measure:function(){ specs.forEach(function(s){slots[s.slot].innerHTML=fill(s);}); to=specs.map(function(s){return box(slots[s.slot],parent);}); },
    render:function(b,fromFn,t0,gap,dur,arc){
      specs.forEach(function(sp,i){
        var s=t0+i*gap, e=s+dur, slot=slots[sp.slot], landed=b>=e;
        if(b<s||landed) chips[i].style.opacity=0; else flyChip(chips[i],fromFn(i),to[i],seg(b,s,e),arc==null?110:arc);
        if(slot._v!==sp.value){slot.innerHTML=fill(sp);slot._v=sp.value;}   // 内容一直在，未落位时文字透明（.pending）
        slot.classList.toggle('filled',landed); slot.classList.toggle('pending',!landed);
        ring(slot,seg(b,e,e+0.4),slot.classList.contains('warn')?'224,162,58':'59,102,231',10);
      });
    },
    landTimes:function(t0,gap,dur){return specs.map(function(s,i){return t0+i*gap+dur;});}
  };
}

/* 卡片「生成完成」：徽章弹出 + 边框变蓝 + 一道光扫过 */
function generateFx(card, badge, shine, b, at, shineTo){
  var bp=seg(b,at,at+0.4);
  badge.style.opacity=bp>0?1:0; badge.style.transform='scale('+(bp>0?lerp(.4,1,eBack(bp)):.4)+')';
  card.style.borderColor=b>=at?'var(--blue)':'rgba(255,255,255,.9)';
  shine.style.left=lerp(-300,shineTo||1080,eInOut(seg(b,at,at+0.7)))+'px';
}
/* 黄色提醒依次出现，图标持续呼吸 */
function renderFlags(els, b, t0, gap){
  els.forEach(function(el,i){
    var f0=t0+i*(gap||0.3), fp=eOut(seg(b,f0,f0+0.4));
    el.style.opacity=fp; el.style.transform='translateY('+lerp(-12,0,fp)+'px)';
    var pr=b>f0+0.5?((b-f0-0.5)%1.1)/1.1:0;
    ring(el.querySelector('b'),pr,'224,162,58',14);
  });
}

/* =====================================================================
   ReportCompose：几份来源合成一份正式文件 → 签名 → 公章 → 展开多页加骑缝章 → 完成徽章
   opts: {sources:[{icon, title, id}], bodyHTML(页面正文，需要逐行出现的块加 class="rb"),
          signers:['编制','审核','批准'], sealText, badgeText:'✓ PDF 已生成 · 3 页', merge:{x:540,y:760},
          t:{src, merge, page, rows, sig, seal, fan, qf, done}}
   ===================================================================== */
function ReportCompose(cam, o){
  var ns=o.sources.length;
  if(ns<1||ns>3) throw new Error('ReportCompose：来源 1–3 份（现在 '+ns+' 份）');
  var SW=Math.floor((936-(ns-1)*76)/ns);                                   // 2 份时 430 宽、间距 506
  var srcs=o.sources.map(function(s,i){
    var d=_el('<div class="src" style="left:'+(72+i*(SW+76))+'px;width:'+SW+'px"><div class="ic">'+s.icon+'</div><div><b>'+s.title+'</b><span>'+s.id+'</span></div></div>');
    cam.appendChild(d); return d;
  });
  var rb2=_el('<div class="repb"></div>'), rb1=_el('<div class="repb"></div>');
  var rep=_el('<div class="rep">'+o.bodyHTML+'<div class="rp-s">'+o.signers.map(function(n,i){return '<div>'+n+'<svg class="sig" viewBox="0 0 140 46"><path d="'+SIGS[i%3]+'"/></svg></div>';}).join('')+'</div>'+
    sealSVG(o.sealText)+'<div class="shine"></div></div>');
  var qf=_el(sealSVG(o.sealText,null,'qf')), badge=_el('<div class="badge rep-badge">'+(o.badgeText||'✓ 已生成')+'</div>');
  if(o.seal===false){ rep.querySelector('.seal').remove(); qf=null; }   // seal:false：不盖公章、不加骑缝章
  [rb2,rb1,rep,qf,badge].forEach(function(e){if(e) cam.appendChild(e);});
  var rbs=[].slice.call(rep.querySelectorAll('.rb')), sigs=[].slice.call(rep.querySelectorAll('.sig path')),
      seal=rep.querySelector('.seal'), shine=rep.querySelector('.shine'), M=o.merge||{x:540,y:760}, T=o.t;
  return {
    blocks:rbs,
    render:function(y){
      srcs.forEach(function(el,i){
        var a=eOut(seg(y,T.src+i*0.12,T.src+i*0.12+0.35)), mg=eInOut(seg(y,T.merge,T.merge+0.5));
        var b=box(el,cam), dx=(M.x-b.cx)*mg, dy=(M.y-b.cy)*mg;
        el.style.opacity=a*(1-seg(y,T.merge+0.3,T.merge+0.5));
        el.style.transform='translate('+dx+'px,'+(lerp(30,0,a)+dy)+'px) scale('+lerp(1,.35,mg)+')';
      });
      var pg=seg(y,T.page,T.page+0.45);
      rep.style.opacity=eOut(pg); rep.style.transform='scale('+lerp(.9,1,eBack(pg))+')';
      rbs.forEach(function(el,i){el.style.opacity=eOut(seg(y,T.rows+i*0.05,T.rows+i*0.05+0.3));});
      sigs.forEach(function(p){_drawPath(p,eInOut(seg(y,T.sig,T.sig+0.45)));});
      if(seal){ var sl=seg(y,T.seal,T.seal+0.22);
        seal.style.opacity=sl>0?.88:0; seal.style.transform='scale('+lerp(1.7,1,eOut(sl))+')'; }
      var fn=eOut(seg(y,T.fan,T.fan+0.35));
      rb1.style.opacity=fn; rb1.style.transform='translate('+(18*fn)+'px,'+(14*fn)+'px) rotate('+(1.6*fn)+'deg)';
      rb2.style.opacity=fn; rb2.style.transform='translate('+(36*fn)+'px,'+(28*fn)+'px) rotate('+(3.2*fn)+'deg)';
      if(qf){ var q=seg(y,T.qf,T.qf+0.22);
        qf.style.opacity=q>0?.88:0; qf.style.transform='scale('+lerp(1.7,1,eOut(q))+')'; }
      var bd=seg(y,T.done,T.done+0.4);
      badge.style.opacity=bd>0?1:0; badge.style.transform='scale('+lerp(.4,1,eBack(bd))+')';
      shine.style.left=lerp(-300,800,eInOut(seg(y,T.done,T.done+0.7)))+'px';
    }
  };
}

/* =====================================================================
   GroupToSystem：几张留痕卡圈成一组 → 图标串成时间线 → 组框亮起 → 一条线把整组接进客户现有系统
   （连线从组框出发，而不是从某一张卡出发 —— 否则会被读成「只有那一样进了系统」）
   opts: {items:[{icon, title, lineHTML, tag:'已留痕'}], system:{titleHTML, sub, iconSVG}, top:450}
   render(z 镜头局部时间, cv 收拢进度)；gatherItems() 交给 gatherTo 收拢
   ===================================================================== */
var DB_ICON='<svg width="86" height="96" viewBox="0 0 86 96"><g fill="none" stroke="#fff" stroke-width="5"><ellipse cx="43" cy="16" rx="36" ry="12"/><path d="M7 16v64c0 7 16 12 36 12s36-5 36-12V16"/><path d="M7 48c0 7 16 12 36 12s36-5 36-12"/></g></svg>';
function GroupToSystem(cam, o){
  var top=o.top==null?450:o.top, n=o.items.length;
  if(n<2||n>4) throw new Error('GroupToSystem：留痕卡 2–4 张（现在 '+n+' 张），再多系统框会超出安全区');
  var bottom=top+n*168+22+194+170;                                         // 系统框底边（框高 170）
  if(bottom>1510) throw new Error('GroupToSystem：系统框底边 y='+bottom+'，超出安全区（≤1510）；调小 top 或减少卡片');
  var grp=_el('<div class="grp" style="top:'+top+'px;height:'+(n*168+22)+'px"></div>'); cam.appendChild(grp);
  var cards=o.items.map(function(it,i){
    var d=_el('<div class="lg" style="top:'+(top+18+i*168)+'px"><div class="ic">'+it.icon+'</div><div class="tx"><b>'+it.title+'</b><div>'+it.lineHTML+'</div></div><div class="pl">'+(it.tag||'已留痕')+'</div></div>');
    cam.appendChild(d); return d;
  });
  var bus=_el('<div class="bus-wrap"><svg width="1080" height="1920" viewBox="0 0 1080 1920"><defs><linearGradient id="wx-busg" gradientUnits="userSpaceOnUse" x1="0" y1="500" x2="0" y2="1300"><stop offset="0" stop-color="#3B66E7"/><stop offset="1" stop-color="#8B5CF6"/></linearGradient></defs><path/><path/></svg></div>');
  var rail=_el('<div class="rail"></div>'); cam.appendChild(bus); cam.appendChild(rail);
  var pds=[0,1,2].map(function(){var p=_el('<i class="pd"></i>');cam.appendChild(p);return p;});
  var sys=_el('<div class="sysbox" style="top:'+(top+n*168+22+194)+'px">'+(o.system.iconSVG||DB_ICON)+'<div><b>'+o.system.titleHTML+'</b><span>'+o.system.sub+'</span></div></div>'); cam.appendChild(sys);   // 3 张卡时 y=1170
  var paths=bus.querySelectorAll('path'), chainP=paths[0], arrow=paths[1], g={}, chainLen=0, R={top:0,len:0};
  return {
    measure:function(){
      g.grp=box(grp,cam); g.bus=box(bus,cam); g.rail=box(rail,cam); g.sys=box(sys,cam);
      g.cards=cards.map(function(c){return box(c,cam);});
      var ic=cards.map(function(c){return box(c.querySelector('.ic'),cam);}), d='';
      for(var k=0;k<n-1;k++) d+='M '+ic[k].cx+' '+(ic[k].y+ic[k].h+6)+' V '+(ic[k+1].y-6)+' ';
      chainP.setAttribute('d',d); chainLen=chainP.getTotalLength();
      R={top:g.grp.y+g.grp.h, len:g.sys.y-(g.grp.y+g.grp.h)};
      rail.style.top=R.top+'px';
      arrow.setAttribute('d','M 528 '+(g.sys.y-16)+' L 540 '+(g.sys.y-3)+' L 552 '+(g.sys.y-16));
      g.rail=box(rail,cam);
    },
    render:function(z,cv){
      var gp=eOut(seg(z,0.05,0.45)), lk=seg(z,1.3,1.6);
      grp.style.opacity=gp; grp._base='scale('+lerp(.97,1,gp)+')'; grp._o=gp;
      grp.style.borderColor='rgba('+Math.round(lerp(255,59,lk))+','+Math.round(lerp(255,102,lk))+','+Math.round(lerp(255,231,lk))+','+lerp(.85,.55,lk)+')';
      cards.forEach(function(c,i){
        var p=seg(z,0.2+i*0.2,0.65+i*0.2);
        c.style.opacity=eOut(p); c._o=eOut(p); c._base='translateX('+lerp(-120,0,eBack(p))+'px)';
        c.querySelector('.pl').style.transform='scale('+Math.max(0,eBack(seg(z,2.1+i*0.15,2.45+i*0.15)))+')';
      });
      var lm=seg(z,0.9,1.3);
      sys.style.opacity=eOut(lm); sys._o=eOut(lm); sys._base='scale('+lerp(.85,1,eBack(lm))+')';
      var cd=eInOut(seg(z,0.95,1.35));
      chainP.style.strokeDasharray=chainLen; chainP.style.strokeDashoffset=chainLen*(1-cd);
      rail.style.height=(R.len*eInOut(seg(z,1.5,1.9)))+'px';
      arrow.style.opacity=seg(z,1.85,2.0);
      var hit=0;
      pds.forEach(function(dd,i){
        var ph=z-2.0-i*0.3; if(ph<0){dd.style.opacity=0;return;}
        var q=(ph%0.9)/0.9;
        dd.style.opacity=Math.min(1,Math.sin(q*Math.PI)*1.6)*(1-cv); dd.style.top=(R.top+q*R.len)+'px';
        hit=Math.max(hit,seg(q,0.85,1));
      });
      sys.style.boxShadow='0 24px 60px rgba(20,24,60,.3), 0 0 0 '+(10*hit)+'px rgba(59,102,231,'+(0.35*hit)+')';
    },
    gatherItems:function(){
      var items=[{el:grp,g:g.grp,base:grp._base,o:grp._o}];
      cards.forEach(function(c,i){items.push({el:c,g:g.cards[i],base:c._base,o:c._o});});
      items.push({el:bus,g:g.bus,base:'none',o:1},{el:rail,g:g.rail,base:'none',o:1},{el:sys,g:g.sys,base:sys._base,o:sys._o});
      return items;
    }
  };
}

/* =====================================================================
   MergeTable：多份导出表 → 一张汇总表
   每份表飞进汇总表的一行；表头叫法不同的同名指标对齐（map 提示）；有问题的表那一行标黄，并出一条提醒交给人确认。
   opts: {files:[{tag:'系统A', cls:'dy'|'tb', src:'收银导出', name:'城南店', colsHTML:'<em>实收金额</em> · 客流',
                  row:['城南店','系统A','48,260','3,912','4.62'], warn:'这份是 12-06 的，请重新导出'}],
          columns:['门店','来源','营业额','客流','评分'], widths:[270,110,190,130,120], right:2（从第几列起右对齐）,
          title, sub, badgeText, moreFiles:'…另 24 份同时丢进来', moreRows:'…另 24 家已汇总', note:'只读官方导出表',
          map:{text:'支付金额 → 成交额', col:2, at:1（第几份表落下时出现）}, top:{files:440, table:800},
          settle:180（全部落位后汇总表上移多少 px，填上导出表飞走后的空白；0 不动）, card:{w:288,h:124}（导出表卡片尺寸）,
          t:{in:0.5, inGap:0.12, table:1.6, fly:2.2, flyGap:0.45, flyDur:0.5}}
   对齐提示出现时，对应列的表头加 class「hit」约 1.2 秒（换风格时可以让它整格亮起）
   .measure() .render(b)（b 为本镜头局部时间） .landTimes() .doneAt .cards .card
   ===================================================================== */
function MergeTable(cam, o){
  var n=o.files.length;
  if(n<2||n>6) throw new Error('MergeTable：导出表 2–6 份（现在 '+n+' 份），多了一屏放不下');
  var T={in:0.5,inGap:0.12,table:1.6,fly:2.2,flyGap:0.45,flyDur:0.5}, k;
  for(k in (o.t||{})) T[k]=o.t[k];
  var top={files:440,table:800}; for(k in (o.top||{})) top[k]=o.top[k];
  var CW=(o.card&&o.card.w)||288, CH=(o.card&&o.card.h)||124, GX=36, GY=26, R=o.right==null?2:o.right;
  var cards=o.files.map(function(f,i){
    var d=_el('<div class="xf" style="left:'+(72+(i%3)*(CW+GX))+'px;top:'+(top.files+Math.floor(i/3)*(CH+GY))+'px;width:'+CW+'px;height:'+CH+'px">'+
      '<div class="xf-h"><span class="xt '+(f.cls||'')+'">'+f.tag+'</span><b>'+f.src+'</b></div>'+
      '<div class="xf-n">'+f.name+'</div><div class="xf-c">'+(f.colsHTML||'')+'</div></div>');
    cam.appendChild(d); return d;
  });
  var moreF=o.moreFiles?_el('<div class="xf-more" style="top:'+(top.files+Math.ceil(n/3)*(CH+GY)-6)+'px">'+o.moreFiles+'</div>'):null;
  if(moreF) cam.appendChild(moreF);
  var cols=o.widths?'<colgroup>'+o.widths.map(function(w){return '<col style="width:'+w+'px">';}).join('')+'</colgroup>':'';
  var head='<tr>'+o.columns.map(function(c,j){return '<th'+(j>=R?' class="r"':'')+'>'+c+'</th>';}).join('')+'</tr>';
  var body=o.files.map(function(f){
    return '<tr class="mt-r">'+f.row.map(function(v,j){
      return j===1?'<td><span class="xt '+(f.cls||'')+'">'+v+'</span></td>':'<td'+(j>=R?' class="r"':'')+'>'+v+'</td>';
    }).join('')+'</tr>';
  }).join('');
  var warns=o.files.map(function(f,i){return f.warn?i:-1;}).filter(function(i){return i>=0;});
  var card=_el('<div class="glass mt" style="top:'+top.table+'px">'+
    '<div class="gh"><div><div class="t">'+o.title+'</div><div class="id">'+(o.sub||'')+'</div></div><div class="badge">'+(o.badgeText||'✓ 已汇总')+'</div></div>'+
    '<div class="tbwrap"><table class="tb">'+cols+'<thead>'+head+'</thead><tbody>'+body+'</tbody></table>'+
    (o.moreRows?'<div class="mt-more">'+o.moreRows+'</div>':'')+'</div>'+
    (o.note?'<div class="mt-note">'+o.note+'</div>':'')+
    (warns.length?'<div class="flags">'+warns.map(function(i){return '<div class="flag"><b>!</b><span>'+o.files[i].row[0]+'：'+o.files[i].warn+'</span></div>';}).join('')+'</div>':'')+
    (o.map?'<div class="mt-map">'+o.map.text+'</div>':'')+
    '<div class="shine"></div></div>');
  cam.appendChild(card);
  var rows=[].slice.call(card.querySelectorAll('tbody tr')), badge=card.querySelector('.badge'), shine=card.querySelector('.shine'),
      flags=[].slice.call(card.querySelectorAll('.flag')), mapEl=card.querySelector('.mt-map'), moreR=card.querySelector('.mt-more'),
      ths=[].slice.call(card.querySelectorAll('th'));
  function flyAt(i){return T.fly+i*T.flyGap;}
  function landAt(i){return flyAt(i)+T.flyDur;}
  var doneAt=landAt(n-1)+0.45, g={};
  return {
    cards:cards, card:card, doneAt:doneAt,
    landTimes:function(){return o.files.map(function(f,i){return landAt(i);});},
    measure:function(){
      g.cards=cards.map(function(c){return box(c,cam);});
      g.rows=rows.map(function(r){return box(r,cam);});
      if(mapEl){ var th=box(card.querySelectorAll('th')[o.map.col],card);
        mapEl.style.left=(th.x+th.w-mapEl.offsetWidth)+'px'; mapEl.style.top=(th.y-mapEl.offsetHeight-6)+'px'; }
    },
    render:function(b){
      cards.forEach(function(c,i){
        var a=eOut(seg(b,T.in+i*T.inGap,T.in+i*T.inGap+0.4)), p=seg(b,flyAt(i),landAt(i)), q=eInOut(p);
        var dx=(g.rows[i].cx-g.cards[i].cx)*q, dy=(g.rows[i].cy-g.cards[i].cy)*q;
        c.style.opacity=a*(1-seg(p,0.7,1));
        c.style.transform='translate('+dx+'px,'+(dy+lerp(30,0,a))+'px) scale('+lerp(1,0.3,q)+')';
      });
      if(moreF){ var mf=fadeUp(moreF,b,T.in+n*T.inGap+0.2); moreF.style.opacity=mf*(1-seg(b,landAt(n-1)-0.3,landAt(n-1))); }
      var cp=seg(b,T.table,T.table+0.55), st=eInOut(seg(b,landAt(n-1)+0.1,landAt(n-1)+0.7))*(o.settle||0);
      card.style.opacity=eOut(cp); card.style.transform='translateY('+(lerp(120,0,eBack(cp))-st)+'px)';
      rows.forEach(function(r,i){
        var l=landAt(i);
        r.style.opacity=b<l?0.12:1;
        r.classList.toggle('scan',b>=l&&b<l+0.35);
        r.classList.toggle('on',!!o.files[i].warn&&b>=l+0.2);
      });
      if(mapEl){ var mp=eOut(seg(b,landAt(o.map.at)-0.05,landAt(o.map.at)+0.3));
        mapEl.style.opacity=mp; mapEl.style.transform='translateY('+lerp(8,0,mp)+'px) scale('+lerp(.7,1,eBack(mp))+')';
        ths[o.map.col].classList.toggle('hit',b>=landAt(o.map.at)-0.05&&b<landAt(o.map.at)+1.2); }
      renderFlags(flags,b,warns.length?landAt(warns[0])+0.45:0,0.3);
      if(moreR) fadeUp(moreR,b,doneAt-0.25);
      generateFx(card,badge,shine,b,doneAt);
    }
  };
}

/* =====================================================================
   RiskRank：和昨天、近 7 天比 → 异常标出来 → 按轻重重新排序 → 交给人确认
   用 div 网格画行（不用 <table>）：重新排序时每行要独立上下移动，表格行上的 transform 不可靠。
   opts: {rows:[{name, tag, cls:'dy'|'tb', value, delta, down:true, issue:'差评 1 条未回', level:'high'|'mid'|''}],
          columns:['门店','来源','客流','较昨日','需要处理'], grid:'190px 100px 120px 130px 1fr', rowH:62,
          title, sub, badgeText, top:760, order:[排序后从上到下依次是原来的第几行],
          confirm:{text:'确认这 3 项', done:'✓ 运营已确认'},
          t:{in:0.2, delta:1.0, deltaGap:0.18, issue:2.4, issueGap:0.25, sort:3.4, sortDur:0.8, confirm:4.8, press:5.6}}
   .render(b) .cueTimes() → {deltas, issues, sort, press}
   ===================================================================== */
function RiskRank(cam, o){
  var n=o.rows.length;
  if(n<3||n>8) throw new Error('RiskRank：3–8 行（现在 '+n+' 行）');
  var T={in:0.2,delta:1.0,deltaGap:0.18,issue:2.4,issueGap:0.25,sort:3.4,sortDur:0.8,confirm:4.8,press:5.6}, k;
  for(k in (o.t||{})) T[k]=o.t[k];
  var RH=o.rowH||62, top=o.top==null?760:o.top, grid=o.grid||'190px 100px 120px 130px 1fr';
  var order=o.order||o.rows.map(function(r,i){return i;}), slot={};
  order.forEach(function(orig,k2){slot[orig]=k2;});
  var issueIdx=o.rows.map(function(r,i){return r.issue?i:-1;}).filter(function(i){return i>=0;});
  var rowsHTML=o.rows.map(function(r,i){
    return '<div class="rr-row lv-'+(r.level||'none')+'" style="top:'+(i*RH)+'px;height:'+RH+'px;grid-template-columns:'+grid+'">'+
      '<div class="c nm">'+r.name+'</div><div class="c"><span class="xt '+(r.cls||'')+'">'+r.tag+'</span></div>'+
      '<div class="c r">'+r.value+'</div><div class="c r dl'+(r.down?' down':'')+'">'+(r.delta||'')+'</div>'+
      '<div class="c is">'+(r.issue?'<span class="rr-tag">'+r.issue+'</span>':'')+'</div></div>';
  }).join('');
  var card=_el('<div class="glass rr" style="top:'+top+'px">'+
    '<div class="gh"><div><div class="t">'+o.title+'</div><div class="id">'+(o.sub||'')+'</div></div><div class="badge">'+(o.badgeText||'✓ 已确认')+'</div></div>'+
    '<div class="rr-head" style="grid-template-columns:'+grid+'">'+o.columns.map(function(c,j){return '<div class="c'+(j===2||j===3?' r':'')+'">'+c+'</div>';}).join('')+'</div>'+
    '<div class="rr-body" style="height:'+(n*RH)+'px">'+rowsHTML+'</div>'+
    (o.confirm?'<div class="rr-act"><span class="rr-btn">'+o.confirm.text+'</span></div>':'')+'<div class="shine"></div></div>');
  cam.appendChild(card);
  var rows=[].slice.call(card.querySelectorAll('.rr-row')), btn=card.querySelector('.rr-btn'),
      badge=card.querySelector('.badge'), shine=card.querySelector('.shine');
  function issueAt(i){return T.issue+issueIdx.indexOf(i)*T.issueGap;}
  return {
    card:card,
    cueTimes:function(){return {deltas:o.rows.map(function(r,i){return T.delta+i*T.deltaGap;}), issues:issueIdx.map(issueAt), sort:T.sort, press:T.press};},
    render:function(b){
      var ci=seg(b,T.in,T.in+0.45);
      card.style.opacity=eOut(ci); card.style.transform='translateY('+lerp(60,0,eOut(ci))+'px)';
      var q=eInOut(seg(b,T.sort,T.sort+T.sortDur));
      rows.forEach(function(el,i){
        el.querySelector('.dl').style.opacity=eOut(seg(b,T.delta+i*T.deltaGap,T.delta+i*T.deltaGap+0.3));
        var tg=el.querySelector('.rr-tag');
        if(tg){ var ip=eOut(seg(b,issueAt(i),issueAt(i)+0.3)); tg.style.opacity=ip; tg.style.transform='translateX('+lerp(-16,0,ip)+'px)'; }
        el.classList.toggle('on',!!o.rows[i].issue&&b>=issueAt(i));
        el.style.transform='translateY('+((slot[i]-i)*RH*q)+'px)';
      });
      if(btn){
        var bp=eOut(seg(b,T.confirm,T.confirm+0.35)), pr=seg(b,T.press,T.press+0.12);
        btn.style.opacity=bp; btn.style.transform='scale('+(b>=T.press&&b<T.press+0.12?0.96:1)+')';
        btn.classList.toggle('ok',b>=T.press+0.12); btn.textContent=b>=T.press+0.12?o.confirm.done:o.confirm.text;
      }
      generateFx(card,badge,shine,b,T.press+0.3);
    }
  };
}
