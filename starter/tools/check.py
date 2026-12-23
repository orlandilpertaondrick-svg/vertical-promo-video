"""质检：在导出成片之前跑一遍，一两分钟出结果。

在项目根目录运行：
  python3 -I tools/check.py                       全量检查 + 生成镜头总览图 out/质检/总览.png
  python3 -I tools/check.py --times=0,24.6,37.4   另外按指定时刻截全尺寸图（out/质检/t_*.png）
  python3 -I tools/check.py --compare=旧版.html    与另一个页面逐 0.5 秒比对像素（改结构后做回归）
检查项：
  1. 报错：从头到尾每 0.25 秒 seek 一次，再随机乱序 seek 一遍；第 2 项顺播时每一帧也查；打不开的图片也算报错
  2. 状态残留：新开一个干净页面，像导出时那样逐帧顺着播，在每个镜头「切进来 0.25 秒」和「中点」截参照帧；
     再在跑过乱序扫描的页面上，从片头、片尾、下一个检查点分别跳回这一刻截图，
     「亮度差超过 6 级的像素多于 500 个」且「看得见的元素状态不同」才算残留（专抓往回拖进度条时的闪回）。
     只比像素不够：元素连续缩放时 Chrome 何时按新比例重画文字不固定，两次同样的顺播也会差上千像素
  3. 文字出画：每个检查点上，看得见的文字超出 1080×1920 画布就报（长标题一行放不下时，画面不会报错，只会悄悄被裁掉）
  4. 音效表、背景声、配乐段落：时间在片长内、音量 0–1、audio/ 下有文件；配乐段落规则和 gen_music.py 共用
  5. 总览图：每个镜头取两帧，叠加安全区参考线（顶部 230、底部 1500、右侧 930）
依赖：Pillow（python3 -I 找不到时，用装了 Pillow 的 python 运行，或 pip install pillow）
"""
import importlib.util, io, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('wxrender', os.path.join(HERE, 'render.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
spec = importlib.util.spec_from_file_location('wxmusic', os.path.join(HERE, 'gen_music.py'))
GM = importlib.util.module_from_spec(spec); spec.loader.exec_module(GM)
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
except ImportError:
    raise SystemExit('缺少 Pillow：用装了 Pillow 的 Python 运行本脚本（例如去掉 -I），或先 pip install pillow')

ROOT = R.ROOT
OUTDIR = os.path.join(ROOT, 'out', '质检')
FONT = os.path.join(ROOT, 'fonts', 'NotoSansSC-VF.ttf')


def opt(name, default=None):
    return next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith(f'--{name}=')), default)


def png(cdp, t):
    return Image.open(io.BytesIO(R.shot(cdp, t, 'png'))).convert('RGB')


def diff(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def changed(a, b, level=6):
    """亮度差超过 level 级的像素数。同一帧两次截图的抗锯齿差异最多 2 级，淡残影在 6 级以上。"""
    return sum(ImageChops.difference(a, b).convert('L').histogram()[level + 1:])


# 看得见的元素状态：跳过 display:none 和整体透明的子树；隐藏镜头里的子元素若自己设了 visible 照样记录（正是闪回的来源）
# 样式按属性名排序后再比：同一个元素设置样式的先后不同，属性在字符串里的顺序就不同，但画面一样
VISIBLE_STATE = """(function(){var out=[];(function walk(el,op){var cs=getComputedStyle(el);if(cs.display==='none')return;
op*=parseFloat(cs.opacity);if(op<0.004)return;if(cs.visibility==='visible'){out.push(el.tagName+(el.id?'#'+el.id:'')+
(el.getAttribute('class')?'.'+el.getAttribute('class').trim().replace(/\\s+/g,'.'):'')+' style="'+Array.prototype.slice.call(el.style).sort().map(function(k){return k+':'+el.style.getPropertyValue(k);}).join(';')+'"'+
(el.getAttribute('d')?' d="'+el.getAttribute('d')+'"':'')+(el.children.length?'':' text="'+el.textContent.trim()+'"'));}
for(var c=el.firstElementChild;c;c=c.nextElementSibling)walk(c,op);})(document.getElementById('stage')||document.body,1);return out;})()"""


# 看得见的文字（叶子元素、整体不透明）越出画布的：返回 [文字, 左, 右, 上, 下]
# 量的是文字本身占的范围（Range），不是元素边框：居中的整行文字元素边框贴边很正常，不算出画
# 只报「一部分在画面里、一部分被裁掉」的；整个在画面外的（转场卷走、还没入场）观众看不到，不算
OVERFLOW = """(function(){var out=[],W=1080,H=1920,st=document.getElementById('stage')||document.body,s=st.getBoundingClientRect(),k=s.width/W;
(function walk(el,op){var cs=getComputedStyle(el);if(cs.display==='none')return;op*=parseFloat(cs.opacity);if(op<0.05)return;
var txt=el.children.length?'':el.textContent.trim();if(txt&&cs.visibility==='visible'){var rg=document.createRange();rg.selectNodeContents(el);var r=rg.getBoundingClientRect(),
l=(r.left-s.left)/k,rt=(r.right-s.left)/k,t=(r.top-s.top)/k,b=(r.bottom-s.top)/k;
if(r.width>0&&rt>0&&l<W&&b>0&&t<H&&(l<-2||rt>W+2||t<-2||b>H+2))out.push([(txt.length<=2&&el.parentElement?el.parentElement.textContent.trim():txt).slice(0,24),Math.round(l),Math.round(rt),Math.round(t),Math.round(b)]);}
for(var c=el.firstElementChild;c;c=c.nextElementSibling)walk(c,op);})(st,1);return out;})()"""


def state_diff(a, b):
    """两份可见状态的第一处不同，给报错定位用；完全一样返回 None。"""
    if a == b:
        return None
    for x, y in zip(a, b):
        if x != y:
            return f'顺播：{x[:120]}｜跳转：{y[:120]}'
    return f'可见元素数量不同（顺播 {len(a)} 个，跳转 {len(b)} 个）'


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except Exception:
        return ImageFont.load_default()


def guides(img):
    d = ImageDraw.Draw(img, 'RGBA')
    for y in (230, 1500):
        d.line([(0, y), (1080, y)], fill=(255, 40, 40, 150), width=4)
    d.line([(930, 230), (930, 1500)], fill=(255, 40, 40, 110), width=3)
    return img


def check_data(dur, cues, beds, music, problems):
    """先查类型再比大小：数据写错时报问题，而不是让质检自己崩掉。"""
    audio, num = os.path.join(ROOT, 'audio'), GM.is_number
    for c in cues:
        if not (isinstance(c, list) and len(c) == 3 and num(c[0]) and isinstance(c[1], str) and num(c[2])
                and 0 <= c[0] <= dur and 0 < c[2] <= 1):
            problems.append(f'音效项不合法（应为 [秒, 名字, 音量 0–1]）：{c}')
        elif not os.path.exists(os.path.join(audio, f'{c[1]}.wav')):
            problems.append(f'缺音效文件：audio/{c[1]}.wav')
    for b in beds:
        if not (isinstance(b, list) and len(b) == 4 and isinstance(b[0], str) and all(num(x) for x in b[1:])
                and 0 <= b[1] < b[2] <= dur and 0 < b[3] <= 1):
            problems.append(f'背景声项不合法（应为 [文件, 起, 止, 音量]）：{b}')
        elif not os.path.exists(os.path.join(audio, f'{b[0]}.wav')):
            problems.append(f'缺背景声文件：audio/{b[0]}.wav')
    if music:
        if not isinstance(music, dict):
            problems.append(f'配乐设置应为对象：{music}')
            return
        problems += ['配乐：' + p for p in GM.validate({k: v for k, v in music.items() if k != 'gain'}, dur)]
        g = music.get('gain', 0.5)
        if not (num(g) and 0 < g <= 1):
            problems.append(f'配乐音量 gain={g} 应在 0–1')


CLS = r'(?<![\w-])\.(-?[A-Za-z_][\w-]*)'


def css_classes(css, top_only=False):
    """CSS 选择器里的类名（只看 { 前面，不看属性值里的 .5s）。
    top_only：只取每条选择器最左边那一段的类（.row .k 只在 .row 里生效，不算会外溢的顶层规则）。"""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = set()
    for sels in re.findall(r'([^{}]+)\{', css):
        if sels.strip().startswith('@'):
            continue
        for sel in sels.split(','):
            part = re.split(r'[\s>+~]+', sel.strip())[0] if top_only else sel
            out |= set(re.findall(CLS, part))
    return out


def class_collisions(page_path):
    """页面顶层规则定义、自己标记里使用、组件库顶层也定义了的类名 = 撞车（组件样式会套到页面元素上）。
    有意沿用组件的类（照组件结构手写再换皮）时，在页面 <style> 里写一行注释声明：/* 沿用组件类: paper tb */"""
    html = open(page_path, encoding='utf-8').read()
    style = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', html, flags=re.S))
    own = css_classes(style, top_only=True)                           # #cardB .gh 这种限定过范围的微调是有意的，不算
    used = set()
    for m in re.findall(r'class(?:Name)?\s*=\s*\\?["\']([^"\'+]*)', html):
        used |= set(m.split())
    used |= set(re.findall(r'classList\.(?:add|toggle)\(\s*["\']([\w-]+)', html))
    declared = {'stage'}                                               # 画布根，每个页面本来就要自己定背景
    for m in re.findall(r'沿用组件类\s*[:：]([^*<]+)', style):
        declared |= {c.lstrip('.') for c in re.split(r'[\s,，、]+', m) if c}
    found = []
    for href in re.findall(r'<link[^>]+href="([^"]+\.css)"', html):
        p = os.path.join(os.path.dirname(page_path), href)
        if os.path.exists(p):
            for c in sorted((own & used & css_classes(open(p, encoding='utf-8').read(), top_only=True)) - declared):
                found.append(f'类名撞车：页面自己定义并使用的 .{c} 也是 {href} 里的类，组件样式会套到你的元素上。'
                             f'不是有意的就给页面的类改名；是有意沿用组件的类，在页面 <style> 里加注释 /* 沿用组件类: {c} */')
    return found


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    problems = class_collisions(str(R.PAGE_PATH))                     # 0. 静态检查，不用开浏览器
    with R.Browser(R.PAGE) as br:
        cdp = br.cdp
        dur = cdp.val('window.DURATION')
        scenes = cdp.val('window.SCENES') or []
        # 1. 报错：顺序 + 乱序
        ts = [round(i * 0.25, 2) for i in range(int(dur / 0.25) + 1)]
        shuffled = ts[:]; random.Random(7).shuffle(shuffled)
        for t in ts + shuffled:
            r = cdp.call('Runtime.evaluate', expression=f'seek({t});1')
            if 'exceptionDetails' in r:
                problems.append(f'报错 t={t}: ' + r['exceptionDetails'].get('exception', {}).get('description', '')[:200])
                if len(problems) > 8:
                    break
        if problems:                                                   # 页面本身报错时，后面的截图检查没有意义：先报出来
            print('发现问题（页面报错，修好后再看其他检查）：'); [print('  - ' + p) for p in problems]
            sys.exit(1)
        # 2. 状态残留。参照帧：新开干净页面逐帧顺播（和导出成片的历史完全一样）；
        #    测试帧：在上面跑过乱序扫描的页面上跳过来（历史越乱，越容易暴露没复位的状态）
        fps = 30
        marks = [m for sc in scenes for m in (sc['start'] + 0.25, sc['start'] + (sc['end'] - sc['start']) * 0.5)] \
            or [dur * k / 8 for k in range(1, 8)]
        probe = sorted({round(m * fps) for m in marks if 0 < m < dur})
        ref = {}
        out_seen = set()
        with R.Browser(R.PAGE) as fresh:
            for i in range(int(round(dur * fps)) + 1):
                if i in probe:
                    ref[i] = (png(fresh.cdp, i / fps), fresh.cdp.val(VISIBLE_STATE))
                    # 3. 文字出画（逐字出现的字幕拆成单字，按所在行合并报一次）
                    for txt, l, r, t, b in fresh.cdp.val(OVERFLOW) or []:
                        key = (round(t / 40), 'L' if l < 0 else 'R' if r > 1080 else 'V')
                        if key not in out_seen:
                            out_seen.add(key)
                            problems.append(f'文字出画 t={round(i / fps, 2)}s：「{txt}」在 x {l}–{r}、y {t}–{b}，超出 1080×1920 画布（太长就断行或缩短）')
                else:
                    r = fresh.cdp.call('Runtime.evaluate', expression=f'seek({i / fps!r});1')
                    if 'exceptionDetails' in r:                        # 只错一两帧的，0.25 秒一次的扫描会漏掉
                        raise SystemExit(f'发现问题：第 {i} 帧（{i / fps:.3f}s）报错：'
                                         + r['exceptionDetails'].get('exception', {}).get('description', '')[:300])
        for k, i in enumerate(probe):
            t = i / fps
            nxt = next((p / fps for p in probe[k + 1:] if p / fps - t >= 1), dur - 0.3)
            for src, label in ((0.3, '从片头跳过来'), (dur - 0.3, '从片尾拖回来'), (nxt, '从后面拖回来')):
                if abs(src - t) < 0.5:
                    continue
                cdp.call('Runtime.evaluate', expression=f'seek({src!r});1')
                b = png(cdp, t)
                m = changed(ref[i][0], b)
                where = state_diff(ref[i][1], cdp.val(VISIBLE_STATE)) if m > 500 else None
                if where:
                    tt = round(t, 2)
                    problems.append(f'状态残留 t={tt}s：{label}的画面和顺着播放的不一样（{m} 个像素明显不同），左右对比见 out/质检/残留_{tt}.png\n      {where}')
                    side = Image.new('RGB', (1080, 960)); side.paste(ref[i][0].resize((540, 960)), (0, 0)); side.paste(b.resize((540, 960)), (540, 0))
                    side.save(os.path.join(OUTDIR, f'残留_{tt}.png'))
                    break
        # 4. 数据
        cues = cdp.val('window.CUES') or []
        beds = cdp.val('window.BEDS') or []
        music = cdp.val('window.MUSIC')
        check_data(dur, cues, beds, music, problems)
        # 5. 总览图
        pick = []
        for s in scenes:
            ln = s['end'] - s['start']
            pick += [(f"{s['id']} {s['name']}", round(s['start'] + ln * 0.45, 2)), (f"{s['id']} 末", round(max(s['start'], s['end'] - 0.35), 2))]
        if not pick:
            pick = [(f'{t}s', t) for t in range(0, int(dur) + 1, 5)]
        thumbs = []
        for label, t in pick:
            im = guides(png(cdp, t)).resize((270, 480))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 270, 34], fill=(0, 0, 0))
            d.text((8, 4), f'{label}  {t}s', fill=(255, 255, 255), font=font(20))
            thumbs.append(im)
        cols = 6
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 274, rows * 484), (40, 40, 40))
        for i, im in enumerate(thumbs):
            sheet.paste(im, ((i % cols) * 274 + 2, (i // cols) * 484 + 2))
        sheet.save(os.path.join(OUTDIR, '总览.png'))
        for t in [float(x) for x in (opt('times', '') or '').split(',') if x.strip()]:
            guides(png(cdp, t)).save(os.path.join(OUTDIR, f't_{t:06.2f}.png'))
        # 6. 回归比对（只保留差值；图片只为差异最大的 3 个时刻重新截）
        other = opt('compare')
        if other:
            o_url = Path_uri(other)
            with R.Browser(o_url) as br2:
                diffs = []
                for t in [round(x * 0.5, 2) for x in range(int(dur * 2))]:
                    diffs.append((diff(png(cdp, t), png(br2.cdp, t)), t))
                diffs.sort(key=lambda x: -x[0])
                print('回归比对：平均像素差最大的 8 个时刻（0 = 完全一致，>2 肉眼可见）')
                for m, t in diffs[:8]:
                    print(f'  t={t:6.2f}s  差 {m:.2f}')
                for m, t in diffs[:3]:
                    if m > 0.5:
                        a, b = png(cdp, t), png(br2.cdp, t)
                        side = Image.new('RGB', (1080, 960)); side.paste(a.resize((540, 960)), (0, 0)); side.paste(b.resize((540, 960)), (540, 0))
                        side.save(os.path.join(OUTDIR, f'差异_{t:06.2f}.png'))
    print(f'片长 {dur}s · 镜头 {len(scenes)} 个 · 音效 {len(cues)} 个 · 背景声 {len(beds)} 段 · 配乐 {"有" if music else "无"}')
    print(f'总览图 → {os.path.join(OUTDIR, "总览.png")}')
    if problems:
        print('发现问题：'); [print('  - ' + p) for p in problems]
        sys.exit(1)
    print('检查通过：无报错、无状态残留、无文字出画、音效表 / 背景声 / 配乐段落合法')


def Path_uri(p):
    from pathlib import Path
    return Path(ROOT, p).resolve().as_uri() + '?render=1'


if __name__ == '__main__':
    main()
