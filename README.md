# vertical-promo-video · 用代码做 60 秒竖屏宣传片

一套给 [Claude Code](https://docs.anthropic.com/en/docs/claude-code) 用的技能（skill）：从资料到逐镜脚本，再到用代码逐帧生成画面、合成音效和配乐、自动质检，交付一条 1080×1920、约 60 秒的竖屏宣传 / 获客短视频。

不用视频大模型、不实拍、不外包，零外部费用；每一帧都由代码算出来，改一个字、调一拍节奏都能精确重出。

*A Claude Code skill for making ~60s vertical (9:16) promo videos entirely in code: HTML animation rendered frame-by-frame with headless Chrome, sound effects and music synthesized with ffmpeg, plus automated QA. Docs are in Chinese.*

![样例片段：痛点 → 转折 → 解决 → 落版](docs/preview.png)

上图是自带样例（检测行业获客片，数据全部虚构）里的 6 帧：锁屏开场（第 0 帧就是封面）→ 手工填单 → 手抄数据 → 转折 → 系统回填 → 落版。

## 它解决什么问题

做一条 1 分钟的产品 / 获客短片，常见的选择是外包、剪辑软件，或者视频大模型。这三种要么贵，要么改一处就得重来，要么画面不可控、文字容易出错。这个模版换了一种思路：

- **画面 = 一个函数 `seek(t)`**：给定时间 t 算出这一帧每个元素的状态。同一个 t 永远得到同一帧，所以能任意拖动预览、逐帧导出、精确返工
- **声画一体**：音效时间点从同一份时间轴推出，改节奏声音自动跟着走；整片一首配乐按段落编曲
- **流程沉淀**：两部实际交付片子的返工经验，写成了七条底线、检查清单和「修改意见 → 规则」表

## 工作原理

```
film.html（内容 + 时间轴 + 镜头编排）
   │  window.seek(t)
   ▼
tools/render.py ── 无头 Chrome（DevTools 协议）逐帧截图 ──► ffmpeg H.264
   │                                                    │
   └── window.CUES / MUSIC ──► ffmpeg 合成音效与配乐 ──► 两遍响度标准化（-14 LUFS）
                                                        ▼
                                   成片.mp4 + 成片_封面.png（实测时长、响度、真峰值，合格才发布）
```

`tools/check.py` 在导出前做质检：顺序和乱序跳转的报错扫描、「往回拖进度条」的状态残留检查、音效表与配乐段落校验，并生成带安全区参考线的镜头总览图。

## 依赖

- Python 3.9+（只用标准库；`check.py` 另需 [Pillow](https://pypi.org/project/pillow/)）
- Google Chrome（找不到时用环境变量 `WX_CHROME` 指定可执行文件）
- ffmpeg / ffprobe

## 安装

作为 Claude Code 技能使用，把仓库克隆到技能目录（地址用本仓库页面上「Code」按钮里的那个）：

```bash
git clone <本仓库地址> ~/.claude/skills/vertical-promo-video
```

也可以直接下载 ZIP，解压后把文件夹改名为 `vertical-promo-video`，放进 `~/.claude/skills/`。

之后在 Claude Code 里说「做一条 XX 行业的获客视频」或「把这个 PPT 做成 1 分钟竖屏宣传片」，Claude 会按 `SKILL.md` 的流程推进：先对齐需求、出逐镜脚本给你确认，再做画面。

## 手动使用

```bash
# 新建项目（从检测样例起步）
python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py ~/my-video

cd ~/my-video
python3 -I tools/check.py      # 质检 + 镜头总览图 out/质检/总览.png
python3 -I tools/render.py     # 导出 out/成片.mp4 + out/成片_封面.png（60 秒约 3–10 分钟）
```

用浏览器直接打开项目里的 `film.html` 就能预览，底部进度条可以拖动；地址后加 `#12.5` 定位到第 12.5 秒。

## 目录

```
SKILL.md                 技能入口：七条底线、流程、命令
references/              流程详解、叙事、组件目录、画面规范、声音、检查清单、修改意见 → 规则
templates/               逐镜脚本填空模板
starter/lib/             engine（时间轴、转场、逐字字幕、测量）· brand（配色、转折、落版）· components（镜头组件）
starter/tools/           render.py 导出 · check.py 质检 · gen_music.py 配乐
starter/audio/ fonts/    合成音效 · 字体（Noto Sans SC、Inter）
scripts/new_project.py   新建项目
examples/jiance/         完整样例：film.html + 逐镜脚本 + 封面
```

## 几个默认做法

- **第 0 帧就是封面**：视频发进微信，对方先看到的是第一帧
- **画面默认不露出品牌**：实践中 Logo、品牌名、官网会让平台判成硬广。需要品牌时，把 `starter/lib/brand.js` 里的占位 Logo 和品牌信息换成自己的
- **只展示做得到的**：脚本里每项能力都要标依据，没验证的单独列出
- **安全区**：关键文字放在 y 230–1500、x ≤ 930，避开视频号 / 抖音的界面遮挡

## 许可

- 代码和文档：MIT（见 `LICENSE`）
- 字体：SIL Open Font License 1.1（见 `starter/fonts/NOTICE.md`）
- 音效与配乐：全部由 ffmpeg 合成，随仓库按 MIT 发布
- 样例里的公司、人名、单号均为虚构
