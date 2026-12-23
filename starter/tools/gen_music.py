"""全片统一配乐生成器（ffmpeg 合成，无版权问题）

四种风格（film.html 的 music 里写 style，默认 trap），都是 120 BPM（一拍 0.5 秒），段落结构相同：
  trap     A 小调 Am-F-C-G，trap / future bass：铺底 + 琶音 + 808 + 拍手踩镲。偏暗、有力（检测片用的）
  marimba  C 大调 C-G-Am-F，明快木琴：木琴八分音符琶音 + 拨弦贝斯 + 拍手 + 沙锤，全编制段加轻底鼓。轻快、干净
  lofi     F 大调 Fmaj7-Em7-Dm7-Cmaj7，低保真：电钢（颤音 + 轻微走音）+ 黑胶底噪 + 半速 boom-bap 鼓 + 贝斯。放松、温暖
  dawn     夜到晨：前半 A 小调（低沉铺底 + 钟表滴答 + 闷低音，律动段加心跳和高音颤音，紧张），全编制段转 C 大调
           （中低音区四分音符柔和木琴 + 暖铺底 + 轻底鼓）。适合「深夜痛点 → 天亮解决」的片子（微缩小镇样例用的）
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

def sel(idx, vals):
    """按序号挑值：sel('mod(floor(t/2),4)', [a,b,c,d]) → 嵌套 if 表达式"""
    e = str(vals[-1])
    for i in range(len(vals) - 2, -1, -1):
        e = f"if(eq({idx},{i}),{vals[i]},{e})"
    return e


def mix_down(name, parts, dur, hold, tail_af="", gain_db=0):
    ins = sum([["-i", p] for p in parts], [])
    out = os.path.join(OUT, f"music-{name}.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex",
                    f"amix=inputs={len(parts)}:normalize=0{tail_af}" + (f",volume={gain_db}dB" if gain_db else "")
                    + f",afade=t=out:st={dur - hold:.3f}:d={hold},alimiter=limit=0.85",
                    "-ac", "2", out], check=True)
    for p in parts:
        os.remove(p)
    print("wrote", out)


def build_marimba(name, s):
    """明快木琴：C 大调 C-G-Am-F。每个音在结束前 12ms 淡出，换音时不会「咔嗒」。"""
    dur, hold = s["total"], 0.9
    intro, build_, verse, drop, brk, end = (s[k] for k in ("intro", "build", "verse", "drop", "break", "end"))
    chords = [(523.25, 659.26, 783.99), (493.88, 587.33, 783.99), (523.25, 659.26, 880.0), (523.25, 698.46, 880.0)]  # C G Am F，声部就近
    order = [0, 1, 2, 3, 2, 1, 2, 1]                                     # 3 = 根音高八度
    f = sel(K, [sel("mod(floor(t/0.25),8)", [chords[c][i] if i < 3 else chords[c][0] * 2 for i in order]) for c in range(4)])
    tau = "mod(t,0.25)"
    marimba = (f"0.2*(sin(2*PI*({f})*t)+0.28*sin(2*PI*4*({f})*t)*exp(-38*{tau}))"
               f"*exp(-11*{tau})*min(1,{tau}/0.004)*min(1,(0.25-{tau})/0.012)")
    fb, tb = sel(K, [65.41, 98.0, 110.0, 87.31]), "mod(t,0.5)"
    bass = (f"0.34*(sin(2*PI*({fb})*t)+0.55*sin(2*PI*2*({fb})*t)+0.25*sin(2*PI*3*({fb})*t))"
            f"*exp(-5.5*{tb})*min(1,{tb}/0.006)*min(1,(0.5-{tb})/0.012)")
    pad = ("0.045*(" + "+".join(f"sin(2*PI*({sel(K, [c[i] / 2 for c in chords])})*t)" for i in range(3))
           + f")*{BAR_ENV}*(0.8+0.2*sin(2*PI*0.25*t))")
    clap = "0.4*(random(0)*2-1)*exp(-30*mod(t+0.5,1))"
    shaker = "0.1*(random(1)*2-1)*exp(-55*mod(t,0.125))*(0.55+0.45*eq(mod(floor(t/0.125),2),1))"
    kick = "0.7*sin(2*PI*(45*mod(t,0.5)+90*(1-exp(-30*mod(t,0.5)))/30))*exp(-9*mod(t,0.5))"
    E = end[0]
    ring = (f"gte(t,{E})*0.25*(sin(2*PI*523.25*t)+sin(2*PI*659.26*t)+sin(2*PI*783.99*t)+0.6*sin(2*PI*1046.5*t))"
            f"*exp(-1.3*max(0,t-{E}))*min(1,max(0,t-{E})/0.004)")
    parts = [
        layer("mar", marimba, [(intro[0], intro[1], .55, .3, .04), (build_[0], build_[1], .7, .04, .04), (verse[0], verse[1], .75, .04, .02),
                               (drop[0], drop[1], .95, .02, .06), (brk[0], brk[1], .6, .08, .04), (end[0], dur, .45, .04, hold)],
              dur, "highpass=f=180,aecho=0.5:0.4:375:0.18"),
        layer("pad", pad, [(intro[0], intro[1], .8, .5, .1), (build_[0], build_[1], .5, .1, .1), (brk[0], brk[1], .9, .2, .1),
                           (end[0], dur, 1.0, .1, hold)], dur, "lowpass=f=1600"),
        layer("mbass", bass, [(build_[0] + (build_[1] - build_[0]) * .5, build_[1], .6, .2, .04), (verse[0], verse[1], .8, .02, .02),
                              (drop[0], drop[1], .95, .01, .04)], dur, "lowpass=f=900"),
        layer("mclap", clap, [(verse[0], verse[1], .45, .01, .02), (drop[0], drop[1], .55, .01, .02)], dur, "bandpass=f=1500:w=1200"),
        layer("shk", shaker, [(build_[0], build_[1], .7, .8, .04), (verse[0], verse[1], .6, .02, .02), (drop[0], drop[1], .75, .02, .04)],
              dur, "highpass=f=6500"),
        layer("mkick", kick, [(drop[0], drop[1], .75, .005, .03)], dur, "lowpass=f=260"),
        layer("ring", ring, [(end[0], dur, 1.0, .002, hold)], dur, "aecho=0.6:0.5:300:0.25"),
    ]
    mix_down(name, parts, dur, hold, gain_db=4)     # 段落起伏对齐 trap：全编制约 -12 dB，前奏 / 喘息低约 14 dB，收尾低约 7 dB


def build_lofi(name, s):
    """低保真 lo-fi：F 大调 Fmaj7-Em7-Dm7-Cmaj7，每秒弹一次和弦；鼓是半速 boom-bap，踩镲带一点摇摆。"""
    dur, hold = s["total"], 1.2
    intro, build_, verse, drop, brk, end = (s[k] for k in ("intro", "build", "verse", "drop", "break", "end"))
    chords = [(174.61, 220.0, 261.63, 329.63), (164.81, 196.0, 246.94, 293.66), (146.83, 174.61, 220.0, 261.63), (130.81, 164.81, 196.0, 246.94)]
    wow, ts = "(1+0.0025*sin(2*PI*0.5*t))", "mod(t,1)"                    # wow：磁带式的轻微走音
    keys = ("0.19*(" + "+".join(
        f"(sin(2*PI*({sel(K, [c[i] for c in chords])})*{wow}*t)+0.22*sin(2*PI*2*({sel(K, [c[i] for c in chords])})*{wow}*t))"
        for i in range(4)) + f")*exp(-1.5*{ts})*min(1,{ts}/0.012)*min(1,(1-{ts})/0.03)*(1+0.12*sin(2*PI*4.5*t))")
    fb, tb = sel(K, [87.31, 82.41, 73.42, 65.41]), "mod(t,2)"
    bass = f"0.32*(sin(2*PI*({fb})*t)+0.4*sin(2*PI*2*({fb})*t))*exp(-0.9*{tb})*min(1,{tb}/0.02)*min(1,(2-{tb})/0.05)"
    def kk(off):
        tau = f"mod(t-{off},2)"
        return f"sin(2*PI*(48*{tau}+70*(1-exp(-24*{tau}))/24))*exp(-8*{tau})"
    kick = f"0.75*({kk(0)}+0.8*{kk(0.75)})"
    sn = "mod(t-1,2)"
    snare = f"(0.4*(random(2)*2-1)*exp(-16*{sn})+0.25*sin(2*PI*185*{sn})*exp(-22*{sn}))"
    hats = "0.09*((random(3)*2-1)*exp(-70*mod(t,0.5))+0.6*(random(4)*2-1)*exp(-70*mod(t-0.29,0.5)))"
    crackle = "0.22*gt(random(5),0.9993)*(random(6)*2-1)+0.004*(random(7)*2-1)"
    notes = [440, 523.25, 587.33, 523.25, 440, 392, 349.23, 392, 440, 523.25, 698.46, 587.33, 523.25, 440, 392, 440]
    fm, tm = sel("mod(floor(t/0.5),16)", notes), "mod(t,0.5)"
    mel = f"0.12*(sin(2*PI*({fm})*t)+0.18*sin(2*PI*3*({fm})*t))*exp(-4*{tm})*min(1,{tm}/0.008)*min(1,(0.5-{tm})/0.015)"
    parts = [
        layer("keys", keys, [(intro[0], intro[1], .8, .6, .04), (build_[0], build_[1], .8, .04, .04), (verse[0], verse[1], .8, .04, .02),
                             (drop[0], drop[1], .9, .02, .06), (brk[0], brk[1], .9, .08, .04), (end[0], dur, 1.0, .04, hold)],
              dur, "lowpass=f=2400,aecho=0.6:0.4:420:0.2"),
        layer("crk", crackle, [(0, dur, 1.0, .3, hold)], dur, "highpass=f=900,lowpass=f=7000"),
        layer("lhat", hats, [(build_[0], build_[1], .45, .8, .04), (verse[0], verse[1], .45, .02, .02), (drop[0], drop[1], .75, .02, .04)],
              dur, "highpass=f=7000"),
        layer("lkick", kick, [(verse[0], verse[1], .55, .005, .02), (drop[0], drop[1], .9, .005, .04)], dur, "lowpass=f=220"),
        layer("lsnare", snare, [(verse[0], verse[1], .5, .005, .02), (drop[0], drop[1], .85, .005, .04)], dur, "highpass=f=180,lowpass=f=5000"),
        layer("lbass", bass, [(verse[0], verse[1], .75, .05, .02), (drop[0], drop[1], .9, .02, .06), (end[0], end[0] + 1.6, .8, .02, .6)],
              dur, "lowpass=f=500"),
        layer("mel", mel, [(drop[0], drop[1], .6, .3, .1)], dur, "lowpass=f=3000,aecho=0.6:0.5:500:0.3"),
    ]
    mix_down(name, parts, dur, hold, ",lowpass=f=9000", gain_db=5)   # 段落起伏对齐 trap


def build_dawn(name, s):
    """夜到晨：前半段（前奏 → 推进 → 律动）是深夜和危机，A 小调 Am-F-Dm-E，低沉铺底 + 钟表滴答 + 低音，律动段加心跳和紧张的高音颤音；
    半拍静音后的全编制段天亮，转 C 大调 C-G-Am-F：中低音区四分音符的柔和木琴 + 暖铺底 + 轻底鼓。不用高音区的密集八分音符（听感像「哔啵」）。"""
    dur, hold = s["total"], 1.2
    intro, build_, verse, drop, brk, end = (s[k] for k in ("intro", "build", "verse", "drop", "break", "end"))
    night = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (73.42, 87.31, 110.0), (82.41, 103.83, 123.47)]   # Am F Dm E（低八度）
    day = [(261.63, 329.63, 392.0), (246.94, 293.66, 392.0), (261.63, 329.63, 440.0), (261.63, 349.23, 440.0)]    # C G Am F（中音区）
    npad = ("0.07*(" + "+".join(f"({saw(sel(K, [c[i] for c in night]))}+{saw(sel(K, [c[i] * 1.006 for c in night]))})" for i in range(3))
            + f")*{BAR_ENV}")
    tk, tc = "mod(t,1)", "mod(t-0.5,1)"                                   # 钟表：滴（高）· 答（低），各一秒一次
    clock = f"0.5*(sin(2*PI*2400*{tk})*exp(-160*{tk})+0.8*sin(2*PI*1700*{tc})*exp(-160*{tc}))"
    tf = "mod(t,0.25)"                                                    # 危机段：滴答加快
    clock_fast = f"0.3*sin(2*PI*2200*{tf})*exp(-170*{tf})"
    fl, tl = sel(K, [55.0, 43.65, 36.71, 41.2]), "mod(t,0.5)"             # 低音：四分音符，闷
    nbass = f"0.4*(sin(2*PI*({fl})*t)+0.5*sin(2*PI*2*({fl})*t))*exp(-4*{tl})*min(1,{tl}/0.01)*min(1,(0.5-{tl})/0.02)"
    th = "mod(t,1)"                                                       # 心跳：咚-咚
    heart = (f"0.9*(sin(2*PI*(48*{th}+40*(1-exp(-25*{th}))/25))*exp(-11*{th})"
             f"+0.7*gte({th},0.24)*sin(2*PI*(44*({th}-0.24)+30*(1-exp(-25*({th}-0.24)))/25))*exp(-12*({th}-0.24)))")
    trem = "0.05*sin(2*PI*659.26*t)*(0.5+0.5*sin(2*PI*6*t))*(0.6+0.4*sin(2*PI*0.25*t))"   # 高音颤音（E5），紧张
    fm = sel(K, [sel("mod(floor(t/0.5),4)", [c[0], c[1], c[2], c[1]]) for c in day])   # 天亮：四分音符木琴，中音区
    tm = "mod(t,0.5)"
    mar = (f"0.22*(sin(2*PI*({fm})*t)+0.18*sin(2*PI*4*({fm})*t)*exp(-30*{tm}))"
           f"*exp(-6*{tm})*min(1,{tm}/0.008)*min(1,(0.5-{tm})/0.02)")
    dpad = ("0.05*(" + "+".join(f"sin(2*PI*({sel(K, [c[i] / 2 for c in day])})*t)" for i in range(3))
            + f")*{BAR_ENV}*(0.85+0.15*sin(2*PI*0.25*t))")
    fb, tb = sel(K, [65.41, 98.0, 110.0, 87.31]), "mod(t,1)"
    dbass = f"0.32*(sin(2*PI*({fb})*t)+0.45*sin(2*PI*2*({fb})*t))*exp(-2.8*{tb})*min(1,{tb}/0.008)*min(1,(1-{tb})/0.02)"
    kick = "0.6*sin(2*PI*(45*mod(t,1)+80*(1-exp(-30*mod(t,1)))/30))*exp(-8*mod(t,1))"
    shaker = "0.06*(random(1)*2-1)*exp(-60*mod(t,0.25))"
    E = s.get("hit", end[0])                                              # 收尾和弦的时刻：可指定（对准片尾的高光动作），默认收尾段开头
    ring = (f"gte(t,{E})*0.22*(sin(2*PI*261.63*t)+sin(2*PI*329.63*t)+sin(2*PI*392*t)+0.6*sin(2*PI*523.25*t)+0.4*sin(2*PI*587.33*t))"
            f"*exp(-0.8*max(0,t-{E}))*min(1,max(0,t-{E})/0.004)")
    bellhit = f"gte(t,{E})*0.16*(sin(2*PI*1567.98*t)+0.5*sin(2*PI*2.76*1567.98*t)*exp(-6*max(0,t-{E})))*exp(-2.2*max(0,t-{E}))"
    # 全编制段的递进：后半加铃音副旋律（二分音符、高音区但稀疏），日出处铺底加强；喘息段加暖电钢和弦，不让能量掉空
    L = drop[1] - drop[0]
    lift, bell0 = drop[0] + 0.7 * L, drop[0] + 0.45 * L
    fbell = sel(K, [sel("mod(floor(t),2)", [c[2] * 2, c[1] * 2]) for c in day])
    tbl = "mod(t,1)"
    bell = f"0.09*(sin(2*PI*({fbell})*t)+0.35*sin(2*PI*2.76*({fbell})*t)*exp(-9*{tbl}))*exp(-2.6*{tbl})*min(1,{tbl}/0.004)*min(1,(1-{tbl})/0.02)"
    ts2 = "mod(t,2)"
    ekeys = ("0.12*(" + "+".join(f"(sin(2*PI*({sel(K, [c[i] for c in day])})*t)+0.25*sin(2*PI*2*({sel(K, [c[i] for c in day])})*t))" for i in range(3))
             + f")*exp(-1.1*{ts2})*min(1,{ts2}/0.01)*min(1,(2-{ts2})/0.04)*(1+0.1*sin(2*PI*4*t))")
    parts = [
        layer("npad", npad, [(intro[0], intro[1], .45, .6, .04), (build_[0], build_[1], .5, .04, .04), (verse[0], verse[1], .6, .04, .4)],
              dur, "lowpass=f=700,lowpass=f=700"),
        layer("clock", clock, [(intro[0], intro[1], .42, .3, .04), (build_[0], build_[1], .33, .04, .04)], dur, "highpass=f=900,lowpass=f=7500"),
        layer("clockf", clock_fast, [(verse[0], verse[1], .3, .04, .3)], dur, "highpass=f=900,lowpass=f=5000"),
        layer("nbass", nbass, [(build_[0], build_[1], .4, .5, .04), (verse[0], verse[1], .55, .02, .3)], dur, "lowpass=f=300"),
        layer("heart", heart, [(verse[0], verse[1], .65, .3, .3)], dur, "lowpass=f=160"),
        layer("trem", trem, [(verse[0] + 1.5, verse[1], .5, 1.5, .4)], dur, "lowpass=f=2500,aecho=0.6:0.5:300:0.3"),
        layer("dmar", mar, [(drop[0], drop[1], 1.1, .02, .1), (brk[0], brk[1], .55, .1, .1), (end[0], dur, .45, .04, hold)],
              dur, "highpass=f=120,lowpass=f=4000,aecho=0.6:0.5:500:0.25"),
        layer("dpad", dpad, [(drop[0], lift, 1.0, .6, .5), (lift - .5, drop[1], 1.5, .5, .1), (brk[0], brk[1], 1.2, .1, .1), (end[0], dur, 1.2, .1, hold)],
              dur, "lowpass=f=1800"),
        layer("dbell", bell, [(bell0, drop[1], .9, 1.5, .1), (end[0], dur, .6, .1, hold)], dur, "lowpass=f=6000,aecho=0.6:0.5:500:0.3"),
        layer("ekeys", ekeys, [(brk[0], brk[1], .9, .3, .1), (end[0], dur, .8, .1, hold)], dur, "lowpass=f=3000,aecho=0.6:0.4:420:0.2"),
        layer("dbass", dbass, [(drop[0], drop[1], 1.1, .3, .05)], dur, "lowpass=f=600"),            # 天亮第一拍就进，别在高潮后留空
        layer("dkick", kick, [(drop[0] + 1.5, drop[1], .95, .01, .05)], dur, "lowpass=f=240"),
        layer("dshk", shaker, [(drop[0] + 6, drop[1], .8, 1.0, .1)], dur, "highpass=f=6500"),
        layer("dring", ring, [(min(E, end[0]), dur, 1.0, .002, hold)], dur, "aecho=0.6:0.5:400:0.3"),
        layer("dbellhit", bellhit, [(min(E, end[0]), dur, 1.0, .002, hold)], dur, "aecho=0.6:0.5:300:0.3"),
    ]
    mix_down(name, parts, dur, hold, gain_db=4)     # 段落起伏对齐其他风格：前奏、推进比全编制低约 8–12 dB，危机段低约 5 dB


STYLES = {"trap": build, "marimba": build_marimba, "lofi": build_lofi, "dawn": build_dawn}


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
    if sec.get("style", "trap") not in STYLES:
        problems.append(f"style 应为 {list(STYLES)} 之一：{sec.get('style')}")
    if "hit" in sec:
        if sec.get("style", "trap") != "dawn":
            problems.append(f"hit 只对 style:'dawn' 有效，{sec.get('style', 'trap')} 风格请删掉这一项")
        elif not is_number(sec["hit"]) or not 0 <= sec["hit"] < total:
            problems.append(f"hit={sec['hit']} 应为片长 0–{total} 秒之内的数字")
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
        STYLES[sec.get("style", "trap")]("track", sec)
        os.replace(os.path.join(OUT, "music-track.wav"), out)
    finally:
        shutil.rmtree(OUT, ignore_errors=True)
    print("music ->", out)


if __name__ == "__main__":
    main()
