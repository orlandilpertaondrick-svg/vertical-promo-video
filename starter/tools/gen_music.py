"""全片统一配乐生成器（ffmpeg 合成，无版权问题）

同一首曲子：A 小调、120 BPM（一拍 0.5 秒）、Am-F-C-G，trap / future bass 配器。
按影片的段落时间编曲：前奏 → 推进 → 半速律动 → 半拍静音 → 全编制 → 喘息 → 收尾。
全片只用这一首、靠段落强弱变化，避免「前几秒和后面风格不协调」。

用法（一般由 render.py 自动调用，读的是 film.html 里的 window.MUSIC）：
  python3 -I tools/gen_music.py --sections '{"intro":[0,3],"build":[3,10],"verse":[10,18.25],
      "drop":[18.75,48.5],"break":[48.5,54.5],"end":[54.5,60],"total":60}' --out audio/_music.wav
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

OUT = os.path.dirname(os.path.abspath(__file__))  # 临时分轨目录，main() 里会改成输出文件所在目录
R = 48000
FPS = 30

# 和弦（每小节 2 秒）：Am F C G
K = "mod(floor(t/2),4)"
def pick(a, b, c, d):
    return f"if(eq({K},0),{a},if(eq({K},1),{b},if(eq({K},2),{c},{d})))"
F1 = pick(220, 174.61, 261.63, 196)
F2 = pick(261.63, 220, 329.63, 246.94)
F3 = pick(329.63, 261.63, 392, 293.66)
ROOT = pick(55, 43.65, 65.41, 49)  # 808 贝斯：低一个八度
BAR_ENV = "min(1,mod(t,2)/0.06)*min(1,(2-mod(t,2))/0.06)"

def saw(f):
    return f"(2*mod({f}*t,1)-1)"

def gate(a, b, fi=0.04, fo=0.04):
    return f"clip((t-{a})/{fi},0,1)*clip(({b}-t)/{fo},0,1)"

def gates(spans):
    # spans: [(a, b, gain, fade_in, fade_out)]
    return "(" + "+".join(f"{g}*{gate(a, b, fi, fo)}" for a, b, g, fi, fo in spans) + ")" if spans else "0"

def layer(name, expr, spans, dur, af=None):
    path = os.path.join(OUT, f"_{name}.wav")
    full = f"({expr})*{gates(spans)}"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{full}':s={R}:d={dur}"]
    if af:
        cmd += ["-af", af]
    cmd += ["-ac", "2", path]
    subprocess.run(cmd, check=True)
    return path

def build(name, s):
    """s: 段落时间（秒）"""
    dur = s["total"]
    intro, build_, verse, drop, brk, end = s["intro"], s["build"], s["verse"], s["drop"], s["break"], s["end"]
    hold = 0.6  # 片尾延音淡出
    pad = f"0.05*({saw(F1)}+{saw(F1+'*1.007')}+{saw(F2)}+{saw(F2+'*0.994')}+{saw(F3)}+{saw(F3+'*1.005')})*{BAR_ENV}"
    arp_idx8 = "mod(floor(t/0.25),4)"
    arp_idx16 = "mod(floor(t/0.125),4)"
    def arp(idx, step):
        f = f"if(eq({idx},0),2*{F1},if(eq({idx},1),2*{F2},if(eq({idx},2),2*{F3},4*{F1})))"
        return f"0.16*sin(2*PI*{f}*t)*exp(-14*mod(t,{step}))"
    kick = lambda step: f"0.9*sin(2*PI*(42*mod(t,{step})+120*(1-exp(-28*mod(t,{step})))/28))*exp(-7*mod(t,{step}))"
    clap = "0.45*(random(0)*2-1)*exp(-28*mod(t+0.5,1))"
    hat = lambda step: f"0.22*(random(0)*2-1)*exp(-90*mod(t,{step}))"
    bass = lambda decay, step: f"0.42*tanh(1.6*sin(2*PI*{ROOT}*t))*exp(-{decay}*mod(t,{step}))*{BAR_ENV}"

    parts = [
        # 柔和铺底（前奏、推进、律动、喘息、收尾）
        layer("pad_soft", pad, [
            (intro[0], intro[1], 0.9, 0.35, 0.04), (build_[0], build_[1], 0.7, 0.04, 0.04),
            (verse[0], verse[1], 0.55, 0.04, 0.02), (brk[0], brk[1], 0.95, 0.1, 0.04),
            (end[0], dur, 1.0, 0.04, hold),
        ], dur, "lowpass=f=900,lowpass=f=900"),
        # 明亮铺底（全编制段）
        layer("pad_full", pad, [(drop[0], drop[1], 0.6, 0.02, 0.06)], dur, "lowpass=f=3200,highpass=f=120"),
        # 八分音符琶音
        layer("arp8", arp(arp_idx8, 0.25), [
            (intro[0], intro[1], 0.7, 0.2, 0.04), (build_[0], build_[1], 0.8, 0.04, 0.04),
            (verse[0], verse[1], 0.55, 0.04, 0.02), (brk[0], brk[1], 0.8, 0.1, 0.04), (end[0], dur, 0.8, 0.04, hold),
        ], dur, "aecho=0.6:0.5:250:0.3"),
        # 十六分音符琶音（全编制段的主旋律）
        layer("arp16", arp(arp_idx16, 0.125), [(drop[0], drop[1], 0.6, 0.02, 0.06)], dur, "aecho=0.6:0.5:375:0.3"),
        # 四拍底鼓：推进段后半 + 全编制段
        layer("kick4", kick(0.5), [(build_[0] + (build_[1] - build_[0]) * 0.45, build_[1] - 0.05, 0.9, 0.01, 0.02), (drop[0], drop[1], 1.0, 0.005, 0.02)], dur),
        # 半速底鼓：律动段
        layer("kick2", kick(1), [(verse[0], verse[1], 0.95, 0.005, 0.02)], dur),
        # 收尾重拍
        layer("kick_end", kick(4), [(end[0], end[0] + 1.2, 1.0, 0.005, 0.3)], dur),
        # 拍手（反拍）
        layer("clap", clap, [(verse[0], verse[1], 0.6, 0.01, 0.02), (drop[0], drop[1], 0.7, 0.01, 0.02)], dur, "bandpass=f=1600:w=1400"),
        # 踩镲
        layer("hat8", hat(0.25), [(verse[0], verse[1], 0.45, 0.01, 0.02)], dur, "highpass=f=7000"),
        layer("hat16", hat(0.125), [(build_[0], build_[1] - 0.05, 0.5, 0.6, 0.02), (drop[0], drop[1], 0.42, 0.01, 0.02)], dur, "highpass=f=7000"),
        # 808 贝斯
        layer("bass", bass(1.2, 1), [(verse[0], verse[1], 0.85, 0.02, 0.02)], dur, "lowpass=f=400"),
        layer("bass_drop", bass(2.4, 0.5), [(drop[0], drop[1], 0.95, 0.01, 0.04), (end[0], end[0] + 1.6, 0.8, 0.01, 0.6)], dur, "lowpass=f=400"),
    ]
    ins = sum([["-i", p] for p in parts], [])
    out = os.path.join(OUT, f"music-{name}.wav")
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex",
         f"amix=inputs={len(parts)}:normalize=0,afade=t=out:st={dur - hold:.3f}:d={hold},alimiter=limit=0.85", "-ac", "2", out],
        check=True,
    )
    for p in parts:
        os.remove(p)
    print("wrote", out)

SECTIONS = ("intro", "build", "verse", "drop", "break", "end")


def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def validate(sec, dur=None):
    """检查配乐段落，返回问题列表（空列表 = 合法）。check.py 和本脚本共用这一份规则。"""
    total = sec.get("total")
    if not is_number(total) or total <= 0:
        return [f"total 缺失或不是正数：{total}"]
    problems = []
    if dur is not None and abs(total - dur) > 0.01:
        problems.append(f"total={total} 与片长 {dur} 不一致")
    last = 0
    for k in SECTIONS:
        v = sec.get(k)
        if not (isinstance(v, (list, tuple)) and len(v) == 2 and all(is_number(x) for x in v)):
            problems.append(f"段落 {k} 缺失或格式不对（应为 [起, 止] 秒）：{v}")
            continue
        a, b = v
        if a < last - 1e-6 or b < a or b > total + 1e-6:
            problems.append(f"段落 {k}={list(v)} 不递增或超出 total")
        last = b
    e = sec.get("end")
    if isinstance(e, (list, tuple)) and len(e) == 2 and is_number(e[1]) and abs(e[1] - total) > 0.01:
        problems.append(f"end 段结束 {e[1]} 应等于 total {total}（收尾各轨一直铺到片尾）")
    return problems


def main():
    global OUT
    ap = argparse.ArgumentParser(description="按段落时间生成整片配乐")
    ap.add_argument("--sections", required=True, help="JSON：intro/build/verse/drop/break/end 各为 [起, 止] 秒，total 为总长")
    ap.add_argument("--out", required=True, help="输出 wav 路径")
    a = ap.parse_args()
    sec = json.loads(a.sections)
    problems = validate(sec)
    if problems:
        sys.exit("配乐段落不合法：\n  " + "\n  ".join(problems))
    sec = {k: (tuple(v) if k in SECTIONS else v) for k, v in sec.items()}
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    OUT = tempfile.mkdtemp(prefix=".music-", dir=os.path.dirname(out))   # 分轨放私有目录，同时生成两首也不会互相覆盖
    try:
        build("track", sec)
        os.replace(os.path.join(OUT, "music-track.wav"), out)
    finally:
        shutil.rmtree(OUT, ignore_errors=True)
    print("music ->", out)


if __name__ == "__main__":
    main()
