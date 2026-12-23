# 微缩小镇风格（样例 `examples/town/`）

方法来自一部实际交付的多门店获客片；样例的门店、文字和 8 张底图都是重新做的虚构内容（连锁门店巡店）。核心做法：**一座 3D 微缩模型 + 时间和光线讲故事 + 代码画的信息层**。画面真实感来自 AI 底图，文字、数字、动作全部由代码画，所以改文案不用重新生成素材。

## 1 什么时候用它

| | 微缩小镇（town） | 界面卡片（jiance） |
|---|---|---|
| 适合讲 | 「管很多个同类对象」：门店、网点、工地、设备、项目、客户 | 「处理一份材料」：聊天变工单、填表、出报告 |
| 观感 | 真实、有情绪，适合信息流抢停留 | 信息密、专业，适合销售私发 |
| 素材 | 换场景要用 AI 重新生成底图 | 纯代码，不依赖外部模型 |

两套的视觉语法完全不同：连着做几条时交替用，避免「跟上一条太像」。

## 2 三种复用深度（先和用户定是哪一种）

| 深度 | 改什么 | 适合 |
|---|---|---|
| **A 只换内容** | `film.html` 的 `CONTENT`（+ 需要时微调时间、旁白） | 同样是「很多家店 / 网点 / 门店」：连锁餐饮、药店、加盟督导 |
| **B 换场景** | A + 重新生成 8 张底图 + 重量 `GEO` | 对象不是店：工地、车间设备、仓库、楼盘。叙事骨架不变 |
| **C 只借方法** | 重写镜头，保留第 3 节的骨架和第 5–7 节的做法 | 对象不是「很多个同类」，或用户要新鲜感 |

## 3 叙事骨架（可直接套）

1. **深夜还没干完**（大钟 + 剩余数，第 0 帧即封面；3 秒内数字就变一次）
2. **一个个手工看** → 时钟快进 → **还是漏了一个**
3. **漏掉的后果**一层层叠上去 → 客户来问
4. **催促从四面八方冒出来**
5. **转折在 15 秒左右**：系统作为一个「建筑」从镇子后面升起来、点亮、天亮了
6. **三步解决**：一眼看完 → 照出问题、排轻重（人点确认）→ 结果一起出（人点确认）
7. **一块看板 + 留痕**
8. **同样的人，多管几个**：底图里真的多长出一排，计数从 30 往上数、停在 N

时间本身就是剧情：深夜 → 熄灯 → 阴天 → 当晚 → 黎明 → 日出 → 白天。每个镜头换一种光线，不切场景也不单调。

## 4 动手步骤

```bash
python3 -I ~/.claude/skills/vertical-promo-video/scripts/new_project.py "<项目文件夹>" --from town
```

新项目直接能渲染（自带底图、合成配乐、没有旁白）。`film.html` 开头五个区，按顺序改：

1. **内容区 `CONTENT`**：所有上屏文字都在这里；页面 HTML 里没有文案。主字幕 84px，一行 ≤11 个汉字。条数是和动画对好的，换文字不换条数：`risks` 3 条（`house` 是 hero / second / amber 各一）、`reports.lines` 3 行、`todos.lines` 3 行、`effects` 3 条、`log` 3 条、`nags` 5 条。条数不对，`check.py` 会直接报是哪一项；真要增减，把代码里对应的时间表（`NAGS`、`LOG`……）一起改
2. **素材开关 `ASSETS`**：`opening`（AI 开场视频的帧数）、`showGeo`（坐标标尺）、`aiAudio`（AI 配乐 + 旁白）
3. **底图坐标 `GEO`**：同一座镇不用动。换了底图：打开 `showGeo`，用 `check.py --times=1,22,55` 截图对照，屋顶编号、桌子三点、灯室、灯塔擦出框都要落在对的地方；要精确数字时用 `tools/plates.py grid` 出坐标格。出片前关掉
4. **时间区**：`T` 镜头起止 → 各段时间点 → `CLK` 画面里的时钟 → `VO` 旁白表。除开场几秒外都写成「某镜起点 + 几秒」（`T.s8+5.4`），所以改 `T` 里一个数，这一镜的动作、音效、时钟、旁白一起挪；把一镜改短了，动作先后乱掉或超出这一镜，页面会报错并指出是哪几个
5. 动效代码：一般不动

总数 30 来自 `GEO.shops` 的 30 个屋顶点（6×5 网格顺序：后排到前排 5 排，每排从左到右 6 栋）。底图里的楼不成整齐网格就逐栋量；楼不够 30 栋时，宽楼上放两个点。对象数量不是 30 时，画面文案写大数（「几百个工地」），计数条仍按 30 走。真要改总数：`GEO.shops` 换成新的 NC×NR 个点 → 改 `NC`/`NR` → `GEO.hot` 三家的 `k`、`DONE0`、`PLANES`、`NAGS`、`EXPORT` 里的编号都要小于总数（从 0 数起）→ `CONTENT` 和旁白里写着「30」的句子手工改。计数条、「还剩几家」会自己算；编号越界、点数不够会报错。

每改一轮：`check.py` → 看总览图 → `render.py`。

## 5 底图怎么生成（深度 B）

样例这 8 张就是照本节做的：一个对话里出完，约 40 分钟（不含量坐标）。

**工具**：任选一个能在同一个对话里接着编辑前面某张图的图像模型。样例用的是 Gemini 网页版「制作图片」，宽高比选 9:16、分辨率选 2K（出图 1530×2720）。1K 出图比 1080×1920 的画面还小，放进片子先被放大一次，S3 再推近 1.6 倍就糊了。2K 出图缩到 1080×1920（JPEG 质量 88）再放进 `img/`，片子按 1080×1920 读图。

**星型，不串行**：先出一张白天母图。之后每张都只从一张已经定稿的图改一次（大多是母图；熄灯图和夜里加灯塔从 night 改；黎明、日出、加新店从 day 改，见下表），不在返工出来的图上接着改。每多改一层，楼就多漂一点。白天图（母图和加了灯塔的 day）几何最清楚，夜景、黎明从白天图改最稳。

| 文件（`img/`） | 从哪张改 | 只改什么 | 收尾 |
|---|---|---|---|
| （母图，不进片子） | — | 白天，没有灯塔 | |
| `town_night.jpg` | 母图 | 深夜，约三分之二窗户亮着 | `check` |
| `town_night_dim.jpg` | night | 凌晨 2:40，几乎全熄灯，只剩漏看的那家亮着 | `check` |
| `town_overcast.jpg` | 母图 | 第二天阴天，灯全灭 | `check` |
| `town_night_tower.jpg` | night | 只加一座灯塔（代表系统） | `lock`（以 night 为底） |
| `town_day.jpg` | 母图 | 只加同一座灯塔（白天，灯室不亮） | `check` |
| `town_dawn.jpg` / `town_sunrise.jpg` | day | 蓝调黎明 / 日出 | `check` |
| `town_day_plus5.jpg` | day | 底盘边上只加一排 5 栋新店 | `lock`（以 day 为底） |

每张生成后跑一次 `tools/plates.py`（只依赖 Pillow，安装见 README「依赖」）：

- `check 原图 新图`：量楼有没有错位，dx、dy 都是 0 才能叠化。样例 8 张全部是 0。不是 0 就重新生成；`--fix 输出` 能平移缩放对回去，但边上会缺一条，只在差 1–2 像素时用
- `lock 原图 加了东西的图 输出`：按两张图的像素差自动找出改动的地方（加灯塔就是灯塔那一块），只留下它，其余部分换回原图；会打印改动区域。灯塔擦出来、新店长出来时别处看不出变化（输出存 `.png` 才逐像素一致，`.jpg` 有细微压缩误差）。改动区域比你加的东西大很多，说明模型动了别处，重新生成
- `grid 图 x0,y0,x1,y1`：把图上一块放大 2 倍、画 25/50 像素的坐标格（`out/grid.jpg`），量 `GEO` 用；坐标都是 1080×1920 底图上的像素

两张带灯塔的图（night_tower、day）各自生成，塔要在同一个位置：生成 day 那张时紧接在 night_tower 后面，提示词里说「和最近这张图里的灯塔一样」；做完用 `grid` 看两张图的塔顶坐标是否相同。

母图提示词（样例实际用的；换场景时改加粗的部分）：

> Vertical 9:16 key art. Isometric 3D miniature diorama of **a lively small shopping district: 30 chunky little shop buildings with FLAT roofs, arranged as a 6 by 5 grid separated by light grey streets with white crosswalks, on a thick square base plate of warm honey-sand stone**. High three-quarter isometric angle; the whole base plate is a diamond: left corner about 1% from the left edge, right corner about 1% from the right edge, top corner at about 45% of the frame height, bottom corner at about 84%. **Buildings: cream, white, peach and terracotta walls, big glass shopfronts, flat roofs in deep teal, sage green and slate blue with tiny rooftop planters, striped fabric awnings in teal, mustard and coral.** Plenty of small round trees, tiny street lamps, a few tiny scooters and bicycles. In the front-left corner of the base plate a tiny outdoor office desk with a desk lamp, a computer, a tall stack of papers and one small person sitting at it. Bright clear late-morning daylight, tilt-shift photography, shallow depth of field, matte clay and paper-craft texture. The top 40% of the frame is a large clean very light pale sky, completely empty, kept for dark text overlay. No tower, no text, no letters, no numbers, no logos, no signs.

改光线的句式（在同一个对话里，用「第几张图」指明从哪张改；N 换成那张图在对话里的序号）：

> Edit the DAYTIME image (image N in this chat). Keep the exact same district: every building, roof, awning, street, tree, the desk with the tiny person, the base plate and the camera framing absolutely identical, at the same positions. Change only the time and lighting to **…**. Vertical 9:16, no text, no letters, no logos.

加东西的句式（灯塔；新增一排店同理）：

> …identical. Add only one new object: **a tall slender miniature lighthouse-style watchtower standing on the ground just behind the far back-right edge of the base plate, its centre at about 82% of the frame width; white tower with deep teal bands, a small gallery railing, and a glass lantern room at the top glowing warm golden-white. The top of the tower reaches about 26% from the top of the frame.** No light beams. Everything else unchanged.

给白天图加灯塔时写 `the exact same … watchtower as in the most recent image, at exactly the same position and size`，两张图里的塔才对得上。

黎明、日出（加粗部分换成对应的时间和光线）：

> …Change only the time and lighting to **early blue-hour dawn, a few windows still lit, the lighthouse lantern glowing softly**. The top 40% of the sky stays fairly dark and saturated deep navy so white text stays readable; any warm glow only low near the horizon. Vertical 9:16, no text, no letters, no logos.

新增一排店：

> …identical. Add only one new short row of **5 small new shops** on a new extension of the same thick honey-sand stone base plate at the **front-right edge**, same miniature clay style, fresh brighter colours so they read as new. Everything else unchanged.

提示词里要了「同样厚的底盘」，模型也常常只画一块薄板；新店颜色也容易太鲜艳，像贴上去的。样例的处理是降低这一排的饱和度、稍微偏暖，让它和镇上的楼是一套颜色。

模型常常画不满 30 栋（样例只有 29 栋）。不用重出：在一栋宽楼上放两个点（见第 4 节），片子会自动只画一个勾。

样例里返工过的三处：

1. **天色要越来越亮**：黎明、日出两张要写明上方 40% 的天空 `fairly dark and saturated … so white text stays readable`，暖光只在地平线附近。第一版日出天空太浅，白字「一起出」几乎看不见；黎明还比日出亮，叠化时像天又黑了回去
2. 白天、阴天用深色字，要写 `very light pale sky, kept empty for dark text`
3. 漏看的那家要在熄灯图里点名（`Only ONE building is still lit: the teal-roofed rounded corner shop in the very centre`），`GEO.hot.hero` 就量这一栋；S3 的推镜（`CAM` 里 `T.s3` 那一行的 `fx`/`fy`）对准它

**量坐标**（`GEO`）：`shops` 30 个屋顶 · `desk` 的人、纸堆、电脑三个点 · `lantern` 灯室 · `towerClip` 灯塔擦出的矩形 · `hot` 三家问题店的屋顶和门面· `plusTag` 新店标签。

**「看完一家熄一家」不用另外量坐标**：代码把熄灯图盖在夜景图上，每看完一家，就在那家屋顶点周围露出一个柔边椭圆。所以两张图必须 dx、dy 都是 0；熄灯图里窗户要真的暗下来，不能只是整张调暗，不然看着像楼烧黑了、窗还亮着。

**AI 开场视频（可选）**：用图生视频模型（实际用的是 Gemini 的「制作视频」，即 Veo）上传夜景图。写清第几秒哪栋楼熄灯、`buildings stay perfectly stable: no morphing, no new objects, no camera shake`。拿到后抽成 24fps 帧序列 `video/opening/f_000.jpg…`（先 `mkdir -p video/opening`，再 `ffmpeg -i 开场.mp4 -t 3.2 -vf fps=24 -q:v 2 -start_number 0 video/opening/f_%03d.jpg`；片子只用到前 3 秒左右，之后叠化到底图，熄灯动作要排在 2.5 秒之前；不加 `-start_number 0` 会从 001 开始），`ASSETS.opening` 填帧数，不用开场视频就保持 0；逐帧看一遍，有闪灯的帧用前一帧替换，`COVER_OFF` 对准真实熄灯的那一帧。

样例底图由 2K 原图缩到 1080×1920，可随本仓库自由使用；当大图海报用时分辨率不够。

## 6 声音（`aiAudio:true`）

- **配乐**：用音乐生成模型（实际用的是 Gemini 的「制作音乐」）分三段生成，再由 `tools/mix_ai_music.py` 拼
  - A 深夜：`minimalist modern corporate tension, late-night office, A minor, 92 BPM, deep muted synth bass pulse, subtle mechanical clock ticking, sparse low felt piano, no drums, no vocals`
  - B 天亮：`uplifting modern minimalist tech, dawn to bright morning, C major, 108 BPM, warm marimba and soft plucked strings, gentle kick, builds gradually, no vocals`
  - C 收尾：`warm resolving indie-corporate outro, C major, 108 BPM, Rhodes chords, airy pad, building to a bright major-chord resolution with a chime tail, no vocals`
  - 三段在成片里各用多长（按样例时间轴，不算截取起点）：A 约 18 秒、B 约 28 秒、C 约 14 秒，生成时要比这长。换段时间从 `film.html` 的 `LAPSE`、`T.s10` 读，改了时间轴不用再抄一遍；原文件不够长，脚本会报缺多少
  - 三段要**交叉淡化 + 响度对齐**（差 3dB 听感就是「突然很响、换了首歌」）；C 段的解决和弦对准新店落地
- **旁白稿**：`mix_ai_music.py --script` 从 `VO` 表打印。写法：短句、口语、一句一个意思；拆掉四字词连排和对称句（「不登后台，不换表格」一听就是广告腔）；列举时加「还有」「再」打破报菜名节奏
- **旁白生成**：用支持风格描述的语音模型（实际用的是 Google AI Studio 的语音生成，男声），风格描述：
  > Relaxed, conversational Mandarin Chinese, like a man in his early 30s who runs **a chain of retail stores**, chatting with a peer over tea, not reading a script, not announcing. Natural uneven rhythm: speeds up a little on familiar details, slows down and drops slightly in volume at the end of a thought. Warm, a hint of a knowing smile on the pain points, plain and sincere on the last two lines. No hype, no broadcast tone, no exaggerated emphasis.
- 同一稿生成 2–3 条，让另一个模型盲听排序，只重录最假的几句；补录用同一音色和描述，补齐响度
- 切点用 `--segments=` 实测，**不要用模型听出来的秒数**（误差 0.2–0.4 秒，还报过超出文件长度的时间）
- **拼起来（六步，都在项目根目录运行）**：
  1. `python3 -I tools/mix_ai_music.py --script` 打印旁白稿，拿去生成语音
  2. `mkdir -p audio_ai`，把配乐、旁白原文件放进去
  3. `python3 -I tools/mix_ai_music.py --segments=文件名` 列出每段起止，填进脚本开头的 `VO_SRC`：`(文件, [(起, 止), …], 提速, 补音量 dB)`，后两项可省
  4. 每句的时长（起止相减，多段相加，再除以提速）填回 `film.html` 的 `VO` 表；配乐填 `MUSIC`：`(文件, 从原曲第几秒截起, 补音量 dB)`
  5. `python3 -I tools/mix_ai_music.py` 生成 `audio/music_ai.wav` 和逐句旁白；缺文件、时长对不上、切点超出文件，会一次列全再停下
  6. `ASSETS.aiAudio` 改成 `true`，再质检、导出
- 不用 AI 声音时：程序合成的 `dawn` 配乐 + 音效，也是完整成片

## 7 这条片子换来的规则

- **业务逻辑先问清再画**：谁把数据给谁、看板给谁看、一块还是多块。这三处在实际项目里都被改过；画面和字幕、旁白、计数、留痕文案要一起改
- 结尾不写死上限：用「N 家」，不写一个具体的数
- 系统的比喻（灯塔）只「看、汇总、照出来」，发出去之前一定有人点确认；取数方式不上镜
- 投放版：方案 15 秒左右必须出现，重复的痛点删掉；每个镜头只留一个要看的东西（屋顶颜色图例就是这样删的）
- 镜头平移有边界保护（`cam()` 末尾），底图不会露边
- 定稿后、删过程文件**之前**，先把源码和底图收进模板
