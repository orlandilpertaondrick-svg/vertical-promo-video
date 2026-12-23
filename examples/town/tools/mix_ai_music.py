"""把 AI 生成的配乐（三段）和 AI 语音生成的旁白，拼成微缩小镇片用的配乐床和逐句旁白（配合 film.html 的 ASSETS.aiAudio=true）。

步骤（都在项目根目录运行）：
  1. python3 -I tools/mix_ai_music.py --script             打印旁白稿（取自 film.html 的 VO 表），贴进语音生成工具（如 Google AI Studio）
  2. 把下载的配乐、旁白原文件放进 audio_ai/
  3. python3 -I tools/mix_ai_music.py --segments=文件名      按停顿列出这个旁白文件里每段的起止秒数，填进下面的 VO_SRC
  4. 把每句时长填回 film.html 的 VO 表；配乐文件名、截取点、响度补偿填进下面的 MUSIC
  5. python3 -I tools/mix_ai_music.py                       生成 audio/music_ai.wav 和 audio/voNN.wav
  6. film.html 里 ASSETS.aiAudio 改成 true，再渲染

旁白的摆放时间和换段时间只写在 film.html 里（VO、LAPSE、T.s10、T.end），这里打开页面直接读，两边用同一套数字。
"""
import importlib.util
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'audio_ai'), os.path.join(ROOT, 'audio')

# ========== 每条片子都要改。下面是示例数值（文件要自己生成后放进 audio_ai/） ==========
# 配乐三段：(文件, 从原曲第几秒截起, 补音量 dB)。起点选小节第一拍；先用 ebur128 量三段各自的响度，都往 B 段对齐
MUSIC = {'A': ('music_A_night.mp3', 0.0, -1.0),         # 深夜段
         'B': ('music_B_dawn.mp3', 21.0, 0.0),          # 天亮段
         'C': ('music_C_outro.mp3', 142.0, -2.9)}       # 收尾段：截取点选在解决和弦前，让和弦落在新店落地那一拍
B_SHIFT, C_SHIFT = 0.0, 0.1                             # B 段从 film.html 的 LAPSE（快进到早上）起，C 段从 T.s10（留痕那一镜）起；要提前或错后几分之一秒改这里
# 旁白：整篇一条 TK + 一次补录 PU。每句 (文件, [(起, 止), …], 提速, 补音量 dB)，后两项可省
# 写多段 = 把句内过长的停顿剪短后拼起来；补录的音量要对齐整篇。起止秒数用 --segments 实测
TK, PU = 'vo_take.wav', 'vo_pickup.wav'
VO_SRC = {'vo01': (TK, [(0.00, 3.29)]),
          'vo02': (TK, [(3.78, 6.99)]),
          'vo03': (TK, [(7.45, 9.89)]),
          'vo05': (TK, [(10.38, 13.09)]),
          'vo06': (TK, [(13.90, 15.25)]),
          'vo07': (TK, [(15.80, 19.01)]),
          'vo08': (TK, [(19.50, 23.77)]),
          'vo09': (PU, [(0.00, 4.95), (5.21, 7.10)], 1.0, 0.3),
          'vo10': (PU, [(7.90, 11.04)], 1.0, 0.3),
          'vo14': (TK, [(32.32, 35.79)]),
          'vo11': (TK, [(36.30, 40.62)]),
          'vo12': (TK, [(41.10, 42.75)]),
          'vo13': (PU, [(16.39, 20.05)], 1.0, 0.3)}
DUCK_DB, ATTACK, RELEASE = -6.0, 0.12, 0.40             # 旁白出现时配乐压低多少、提前多久压、之后多久放开
DUCK_DB_LINE = {'vo11': -7.5}                           # 个别句子压得更深（例：撞上收尾段弦乐起势）
# ========== 以下一般不用改 ==========


def run(args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'] + args, check=True)


def film():
    """打开 film.html，读旁白表、片长和两个换段时间，保证混音和画面用同一套数字。
    直接问页面，不从源码里抠文字：时间可以写成 T.s2+0.7，稿子里可以有引号。"""
    spec = importlib.util.spec_from_file_location('wxrender', os.path.join(ROOT, 'tools', 'render.py'))
    render = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(render)
    with render.Browser(render.PAGE) as br:
        got = br.cdp.val('typeof VO==="undefined"||typeof T==="undefined"||typeof LAPSE==="undefined"?null:{vo:VO,end:T.end,b:LAPSE,c:T.s10}')
    if not got:
        raise SystemExit('film.html 里没找到 VO、T 或 LAPSE（这个脚本只配合微缩小镇片用）')
    for r in got['vo']:
        if not (isinstance(r, list) and len(r) >= 4 and all(isinstance(x, (int, float)) for x in (r[0], r[2])) and r[2] > 0
                and re.match(r'vo\d+$', str(r[1]))):
            raise SystemExit(f"VO 表这一行格式不对，应为 [秒, 'voNN', 时长, '稿子']：{r}")
    if not got['vo']:
        raise SystemExit('film.html 的 VO 表是空的')
    plan = sorted((round(float(r[0]), 3), r[1], float(r[2]), r[3]) for r in got['vo'])
    return plan, float(got['end']), round(got['b'] + B_SHIFT, 3), round(got['c'] + C_SHIFT, 3)


def length(path):
    got = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(got.stdout)
    except ValueError:
        raise SystemExit(f'读不出时长，文件可能没下载完或不是音频：{path}')


def segments(name):
    """按停顿切句（-38dB、停顿 ≥0.28 秒算断开），列出每段起止；已留前 0.05s、后 0.12s 余量。"""
    path = os.path.join(SRC, name)
    if not os.path.isfile(path):
        raise SystemExit(f'没有 {path}')
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=n=-38dB:d=0.28', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    total = length(path)
    segs, at = [], 0.0
    for k, v in re.findall(r'silence_(start|end): (-?[\d.]+)', log):
        if k == 'end':
            at = float(v)
        else:
            if float(v) - at > 0.15:
                segs.append((at, float(v)))
            at = total                                                    # 文件以静音收尾时，后面没有下一段
    if total - at > 0.15:
        segs.append((at, total))
    print(f'{name}：{total:.2f}s，{len(segs)} 段（句内停顿长也会断开，对着稿子合并）')
    for n, (x, y) in enumerate(segs, 1):
        x, y = max(0.0, x - 0.05), min(total, y + 0.12)
        print(f'  {n:2d}  ({x:.2f}, {y:.2f})  时长 {y - x:.2f}')


def main():
    seg = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--segments=')), None)
    if seg:
        segments(seg)
        return
    plan, dur, b_at, c_at = film()
    if '--script' in sys.argv:
        print('\n\n'.join(text for _, _, _, text in plan))
        return
    # 0) 先查齐：缺文件、缺切点、时长对不上，一次性说清楚，不生成一半
    bad = [f'{name} 没有切点，补进 VO_SRC' for _, name, _, _ in plan if name not in VO_SRC]
    need = {m[0] for m in MUSIC.values()} | {VO_SRC[n][0] for _, n, _, _ in plan if n in VO_SRC}
    bad += [f'audio_ai/ 里缺 {f}' for f in sorted(need) if not os.path.isfile(os.path.join(SRC, f))]
    for t, name, d, _ in plan:
        if name in VO_SRC:
            _, parts, *opt = VO_SRC[name]
            span = sum(y - x for x, y in parts) / (opt[0] if opt else 1.0)
            if abs(span - d) > 0.02:
                bad.append(f'{name} 时长对不上：film.html 写 {d}s，切点算出来是 {span:.2f}s')
        if t + d > dur:
            bad.append(f'{name} 在 {t}s 开始、长 {d}s，超出片长 {dur}s')
    for (t, name, d, _), nxt in zip(plan, plan[1:]):
        if t + d > nxt[0]:
            bad.append(f'{name} 还没说完（{t + d:.2f}s），{nxt[1]} 就在 {nxt[0]}s 开始了')
    # 截取点超出原文件时 ffmpeg 不报错，只会混出一段静音，所以先量长度
    a_end, b_len, c_len = b_at + 0.6, c_at - b_at + 0.8, dur - c_at           # A 延续到 B 进来之后 0.6s，B 延续到 C 进来之后 0.8s
    have = {f: length(os.path.join(SRC, f)) for f in need if os.path.isfile(os.path.join(SRC, f))}
    for part, use in (('A', a_end), ('B', b_len), ('C', c_len)):
        f, start = MUSIC[part][:2]
        if use <= 0:
            bad.append(f'配乐 {part} 段长度算出来是 {use:.2f}s：检查 film.html 里 LAPSE、T.s10、T.end 的先后')
        elif f in have and start + use > have[f] + 0.05:
            bad.append(f'配乐 {part} 段要用到 {f} 的第 {start + use:.1f}s，文件只有 {have[f]:.1f}s：截取点往前挪，或换一首更长的')
    for _, name, _, _ in plan:
        if name in VO_SRC and VO_SRC[name][0] in have:
            f, parts = VO_SRC[name][:2]
            for x, y in parts:
                if not 0 <= x < y or y > have[f] + 0.05:
                    bad.append(f'{name} 的切点 ({x}, {y}) 不在 {f} 的 0–{have[f]:.2f}s 之内')
    if bad:
        raise SystemExit('还不能混音：\n  ' + '\n  '.join(bad))
    # 1) 逐句旁白：切开、（提速、补音量）、两头淡入淡出、转 48k 立体声。每段两头 15ms 淡入淡出再拼，剪停顿处不会有爆音
    for t, name, d, _ in plan:
        src, parts, *opt = VO_SRC[name]
        tempo, gain = (list(opt) + [1.0, 0.0][len(opt):])[:2]
        fc = ''.join(f'[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={y - x - 0.015:.3f}:d=0.015[p{i}];'
                     for i, (x, y) in enumerate(parts))
        fc += ''.join(f'[p{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1'
        fc += (f',atempo={tempo}' if tempo != 1.0 else '') + (f',volume={gain}dB' if gain else '')
        fc += f',afade=t=in:d=0.02,afade=t=out:st={d - 0.04:.3f}:d=0.04,aresample=48000[v]'
        run(['-i', os.path.join(SRC, src), '-filter_complex', fc, '-map', '[v]', '-ac', '2', os.path.join(OUT, f'{name}.wav')])
    # 2) 闪避包络：每句一个梯形 × 这句的压低量，叠加取最大
    def depth(name):
        return 1 - 10 ** (DUCK_DB_LINE.get(name, DUCK_DB) / 20)
    expr = '0'
    for t, name, d, _ in plan:
        ramp = (f"{depth(name):.4f}*clip((t-{t - ATTACK:.3f})/{ATTACK},0,1)"
                f"*clip(({t + d + RELEASE:.3f}-t)/{RELEASE},0,1)")
        expr = f'max({expr},{ramp})'
    # 3) 配乐床：三段全部交叉淡化。A 延续到 B 进来之后再收（提前 1.4s 开始淡出），B 淡入 2.0s，C 淡入 1.5s。
    #    实践中被反馈过「突然很响、变了首歌」：A 停掉后有近乎无声的空档，B 满音量硬切进来，C 又比 B 响 2.9dB
    (fa, sa, ga), (fb, sb, gb), (fc_, sc, gc) = MUSIC['A'], MUSIC['B'], MUSIC['C']
    a_fade = b_at - 1.4
    fc = (f'[0:a]atrim={sa}:{sa + a_end:.2f},asetpts=PTS-STARTPTS,afade=t=out:st={a_fade:.2f}:d={a_end - a_fade:.2f},volume={ga}dB,aresample=48000[a];'
          f'[1:a]atrim={sb}:{sb + b_len:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=2.0,afade=t=out:st={b_len - 1.0:.2f}:d=1.0,volume={gb}dB,aresample=48000,adelay={b_at * 1000:.0f}:all=1[b];'
          f'[2:a]atrim={sc}:{sc + c_len:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=1.5,afade=t=out:st={c_len - 0.9:.2f}:d=0.8,volume={gc}dB,aresample=48000,adelay={c_at * 1000:.0f}:all=1[c];'
          f"[a][b][c]amix=inputs=3:normalize=0,equalizer=f=2000:t=q:w=1:g=-2.5,volume='1-({expr})':eval=frame,"   # 2kHz 轻挖 2.5dB，给人声让位
          f'apad=whole_dur={dur},atrim=0:{dur}[out]')
    run(['-i', os.path.join(SRC, fa), '-i', os.path.join(SRC, fb), '-i', os.path.join(SRC, fc_), '-filter_complex', fc, '-map', '[out]',
         '-ar', '48000', '-ac', '2', os.path.join(OUT, 'music_ai.wav')])
    print(f'audio/music_ai.wav（{dur:.1f}s，B 段 {b_at}s 起、C 段 {c_at}s 起，旁白处压低 {-DUCK_DB:.0f}dB）+ {len(plan)} 句旁白')


if __name__ == '__main__':
    main()
