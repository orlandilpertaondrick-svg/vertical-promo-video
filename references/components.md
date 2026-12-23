# 组件目录

所有组件在 `lib/components.js`（外观在 `components.css`），转折、落版和背景在 `lib/brand.js`，通用能力在 `lib/engine.js`。
**默认不露出品牌**：转折用 `TurnTitle`、落版用 `ClosingCard`；带 Logo 的 `LogoHandoff` / `EndCard` 和角标只在用户明确要求时用。
用法范例全部能在 `examples/jiance/film.html` 里找到。约定：

- 工厂函数 `组件(容器, 选项)` 按数据生成 DOM；**位置**写在 film.html 自己的 `<style>` 里或通过选项传入
- `measure()` 放进 `Film.mount` 的 `measure` 里（排版完成后量坐标）
- `render(t)` 的 t 是「本镜头局部时间」，除非说明是全片时间

## 目录

| 组件 | 效果 | 用在（检测片） | 别的行业可以怎么用 |
|---|---|---|---|
| `LockScreen` | 锁屏 + 大号细体时间 + 消息通知（带条数和消息堆）→ 点开 | S1 开场 | 任何「客户来消息」的开场 |
| `ChatThread` | 多条消息的聊天框；可扫描、点亮关键词、置灰寒暄、状态胶囊 | S1（暗）/ S7（亮） | 客户需求、量尺预约、订单咨询 |
| `FormFill` | 灰色老系统表单 + 身后一摞待办 + 灰白鼠标越点越快；可标一个错误格 | S2 | 任何手工录入 |
| `ErrorChain` | 错误从出错格出发，沿流程节点一路传下去，盖「作废重做」 | S3 | 报价算错 → 下单 → 生产 → 返工 |
| `tableRows` / `ManualCopy` | 纸面数据表；鼠标一行行手抄，越抄越快 | S4 | 对账、抄单、录尺寸 |
| `AutoFill` | 扫描数据表 → 结果一次飞进记录 → 人点「核对无误」确认 | S8 | 自动回填任何结构化数据 |
| `StampPile` | 文件一份份签名、盖章、归档，越来越快 | S5 | 合同、报价单、验收单 |
| `NotifPile` | 新消息一条条压进来（痛点高潮） | S5 | 催单、加单 |
| `ChipFlight` | 信息块从来源飞进卡片槽位；槽位可带「预填」小标、可标黄 | S7 | 聊天 → 工单 / 量尺单 / 订单 |
| `generateFx` | 卡片生成：徽章弹出 + 边框变蓝 + 一道光 | S7 | 任何「生成完成」 |
| `renderFlags` | 黄色提醒依次出现、图标呼吸 | S7 | 任何「交给人确认」 |
| `MergeTable` | 多份导出表一份份飞进汇总表的一行；表头叫法不同的同名指标对齐（紫色提示）；有问题的那一行标黄 + 提醒；全部落位后表格上移居中 | 报表汇总样片（未附源码） | 多门店 / 多平台报表汇总、对账 |
| `RiskRank` | 汇总表和昨日 / 近 7 日比 → 异常标出来 → 行按轻重重新排序 → 人点确认 | 报表汇总样片（未附源码） | 巡检、风险预警、工单排优先级 |
| `ReportCompose` | 几份来源合成一份正式文件 → 签名 → 公章 → 多页骑缝章 → 徽章 | S9 | 报价书、合同、方案 |
| `GroupToSystem` | 留痕卡圈成一组 → 时间线串起 → 一条线整组接进现有系统 | S10 | 接入 ERP / CRM / 现有系统 |
| `TurnTitle` | 两行大字逐字出现 → 上移淡出；`center` 给轨道线和光晕定位 | S6 | 所有片子的转折（默认） |
| `ClosingCard` | 主张语两行逐字出现 + 定位小字 + 引导按钮扫光；`center` 给收拢和轨道线定位 | S11 | 所有片子的落版（默认） |
| `LogoHandoff`（品牌版） | Logo 随面板上来旋转登场 + 两行大字 → 飞到右上角变角标 | — | 只在用户要求露出品牌时 |
| `EndCard`（品牌版） | Logo + 品牌名扫光 + 主张语 + 官网按钮扫光 + 定位小字 | — | 只在用户要求露出品牌时 |
| `Sheet` | 亮色世界作为面板从底部推上来，暗色世界缩小变暗 | 18.5–19s | 痛点 → 解决的转折 |
| `Orbit` / `Bloom` / `backdropGlow` | 轨道线、揭晓时的光晕、背景流动光 | 亮色段 | 通用 |

## 调用方式（摘要）

```js
LockScreen(el, {date, time, sender, count, text, open:1.0, travel:-210}) → render(a) 返回 {unlock, chatIn}
ChatThread(el, {avatar, name, msgs, theme:'on-dark'|'on-light', keywords:[[消息序号,原文]], ignore, ignoreLabel, status})
  .measure(root) .renderScan(b,起点,时长) .renderStatus(b,{showAt,doneAt,readingText,doneText})
  .kwPos(i, 缩放, 上移) 关键词在缩小后聊天框里的位置   .kwTime(i,起点,时长) 扫描线经过的时刻（给音效用）
FormFill(el, {title, fields:[[标签,值]], start:i=>开始时刻, counter, bad:{index,tag}}) .measure() .render(a, 待办淡出) .setBad(a,出错时刻,标签时刻) .fieldBox(i)
ErrorChain(scene, {nodes, top, hits, start, chainIn, voidText, voidAt}) .setFrom(x,y) .render(a)
ManualCopy({scene, paperRows, recRows, values, schedule:[{s,d}], counter:{el,label}}) .measure() .render(全片t, 局部u)
AutoFill({cam, paper, rec, paperRows, recRows, values, scan, badge, act:{el,tx,rip,text,okText}, shine, t:{SC0,SCD,rec,chip0,chipGap,chipDur,btn,press}}) .measure() .render(x) .cueTimes()
StampPile(container, {pile:[[旋转,x,y]], pages:[{e,k}], page:{title,no,signers}, sealText}) .render(全片t)
NotifPile(container, [[头像字,名字,内容,角标]], {top,gap}) .render(t, 起点)
ChipFlight(parent, card, [{slot,value,tag}]) .measure() .render(b, i=>起点, t0, gap, dur, arc) .landTimes(t0,gap,dur) .slots
generateFx(card, badge, shine, b, 时刻)    renderFlags([提醒元素], b, 起点, 间隔)
MergeTable(cam, {files:[{tag,cls,src,name,colsHTML,row,warn}], columns, widths, right, title, sub, badgeText, moreFiles, moreRows, note, map:{text,col,at}, top:{files,table}, settle, card:{w,h}, t:{in,inGap,table,fly,flyGap,flyDur}})（对齐时该列表头加 class「hit」，换风格时可整格亮起） .measure() .render(b) .landTimes() .doneAt
RiskRank(cam, {rows:[{name,tag,cls,value,delta,down,issue,level:'high'|'mid'}], order, columns, grid, rowH, title, sub, badgeText, top, confirm:{text,done}, t:{in,delta,deltaGap,issue,issueGap,sort,sortDur,confirm,press}}) .render(b) .cueTimes()（行用 div 网格画，排序时每行独立移动）
StampPile / ReportCompose 加 `seal:false` 不盖章（日报、清单这类文件）；ReportCompose 的 `signers:[]` 不签名
ReportCompose(cam, {sources:[{icon,title,id}], bodyHTML(逐行出现的块加 class="rb"), signers, sealText, badgeText, merge, t:{src,merge,page,rows,sig,seal,fan,qf,done}}) .render(y) .blocks
GroupToSystem(cam, {items:[{icon,title,lineHTML,tag}], system:{titleHTML,sub,iconSVG}, top}) .measure() .render(z,收拢进度) .gatherItems()
TurnTitle(scene, {line1, line2, top}) .render(w) .center      ClosingCard(scene, {line1, line2, subHTML, ctaHTML, top}) .render(c) .center
（品牌版）LogoHandoff(scene, {line1, line2}) .render(w, 角标Logo中心)      EndCard(scene, {slogan, ctaHTML, subHTML}) .render(c)
Sheet(暗世界, 亮世界, 起, 止) .render(t) 返回 {darkOn, lightOn}
sealSVG(章名, 备注) 示意印章（章名必须写「示例…」，备注默认「（示意）」）
```

引擎里的通用件：`kinetic`（逐字上浮字幕）、`fadeUp`、`vSwap`（上推）/ `hSwap`（左滑）/ `zoomIn`（收束段）、`camPush`（缓慢推镜）、`flyChip`、`ring`（荡开的光环）、`gatherTo`（收拢到一点）、`pos` / `box`（排版坐标）。

## 换风格：组件只管结构和动作，外观在页面里覆盖

- 组件的外观来自 `components.css`。换风格（例：「大字报」风格）时，在 film.html 自己的 `<style>` 里覆盖同名类即可，组件代码不用改。`generateFx` 会写行内 `border-color`，要固定边框颜色时加 `!important`
- **页面里不要自己起和组件库同名的类**，否则组件样式会套到你的元素上（有一条样片把场景容器叫 `.page`，结果被「一份份盖章」的文件页样式压成一个小白框）。常用的占用名：`.page .paper .title .small .kicker .scene .cam .glass .badge .flag .chip .tb .row .rows .cell .slot .src .rep .big .disclaimer .shine .world .stage`；起名前可以用 `grep -o '^\.[a-z-]*' lib/*.css` 查。**check.py 会自动查**：页面顶层规则定义、自己标记里也用、组件库顶层也定义的类名直接报。有意照组件结构手写再换皮时，用 `#id .类名` 限定范围，或在页面 `<style>` 里写注释 `/* 沿用组件类: paper tb */` 声明
- `ClosingCard` / `TurnTitle` 两行间距按 92px 字号设计（行距 120px），加大字号会让两行叠在一起；逐字的 `.hl` 色块不要加 padding（会撑开字距），用左右 box-shadow 把字块连成一条
- `.scene` 只负责显隐，**不负责定位**。场景直接放在画布下（不在 `.world` 里）时，要自己写 `position:absolute;inset:0`

## 数量上限（超出会直接报错，避免导出后才发现出画）

| 组件 | 上限 | 说明 |
|---|---|---|
| `ErrorChain` 节点 | 2–6 个 | 节点宽度按数量自动缩，4 个时 200px |
| `ReportCompose` 来源 | 1–3 份 | 来源卡宽度按数量自动排，2 份时 430px、3 份时 261px；标题和单号太长会显示省略号，3 份时单号尽量短 |
| `GroupToSystem` 留痕卡 | 2–4 张 | 系统框紧跟组框下方；4 张时底边约 1508。自定义 `top` 让系统框底边超过 1510 会报错 |
| `RiskRank` 行数 | 3–8 行 | 每行 62px；6 行时整张卡约 590px 高 |
| `MergeTable` 导出表 | 2–6 份 | 3 列网格，每份 288×124；表格每行 56px，6 行时整张卡约 600px 高 |
| `ChatThread` 关键词 | 必须能在对应消息里找到原文 | 改聊天文案后找不到会直接报错 |
| `ChipFlight` 槽位 | 卡片里必须有对应 `data-slot` | 未落位的槽位保留内容、文字透明，尺寸不跳 |

## 换行业替换清单（从检测样例改成新片子时逐项过）

1. **内容常量**：`CHAT`、`KW7`、`CH7`、`FIELDS`/`BAD_FIELD`、`NOTIFS`、`RESULTS`、`TRACE`
2. **HTML 里写死的文案**：各镜头 `.small` 小字、S4/S8 表头（「液相色谱检测报告」「结果（g/kg）」）、S7 工单卡结构（`wo-top` 三格、`smp` 分块的槽位）、S8 按钮文案（「写入 LIMS」）
3. **组件参数里的文案**：`LockScreen` 的日期时间发件人、`FormFill.title`、`ErrorChain.nodes`、`StampPile.page`、`ReportCompose.bodyHTML/sources`、`GroupToSystem.system`、`TurnTitle` 两行大字、`ClosingCard` 主张语、定位小字和引导按钮
4. **渲染函数里的字幕**：各 `renderSx` 里 `kinetic(...)` 的主字幕、`renderStatus` 的「已识别 2 个样品」
5. **时间轴与节拍**：`T`、`S3_HITS`、`S4_ROWS`（行数跟着 `RESULTS` 走，版面按 8 行排，最多 8 行；更多行会压到下面的卡片和示意标注）、`S5_PAGES`、`S7`/`S8`/`S9`；镜头时长变了，`music` 段落跟着改
6. **删镜头时**：从 HTML、组装段、`measure()`、`render()`、`cues()`、`Film.mount` 的 `scenes` 里一起删，再跑 check.py
7. **印章**：`sealSVG` 的章名改成新行业的「示例…专用章」
8. 改完跑 `check.py`，逐张看总览图；不要只改数据常量就以为改完了

## 已经踩过的坑（组件里已处理，新写组件时别再犯）

| 坑 | 现象 | 做法 |
|---|---|---|
| 用 `scale` 放大带边框的元素 | 按钮涟漪放大 80 倍后边框变成实心大圆，挡住内容 | 改 `width/height`，边框保持细线，容器 `overflow:hidden` |
| 父元素 `visibility:hidden` | 子元素自己设了 `visible` 就会露出来；往回拖进度条时后面镜头的元素闪回 | 整个世界用 `display:none`（`showWorld`）；镜头隐藏时 `show()` 同时把透明度置 0；组件内部显隐只用透明度。check.py 会比对「顺着播」和「跳过来」的截图 |
| 用 `getBoundingClientRect` 算位置 | 推镜、滑入、缩放都会把坐标带偏，飞行信息块落不到格子里 | 用 `pos/box`（offsetTop 累加，不受 transform 影响） |
| SVG 元素量位置 | SVG 没有 `offsetLeft`，得到 NaN | 量外层 HTML 元素再加偏移（`watermarkLogoCenter`） |
| 两层文字交叉淡入淡出 | 中间时刻两层半透明文字叠在一起，很脏 | 错开时间：一个先退场，另一个再进场 |
| CSS 选择器太宽 | `#lims span` 把标题里的英文也缩成小灰字 | 用子选择器精确命中（`.sysbox > div > span`） |
| 测量时元素是 `display:none` | offset 全是 0 | `measure()` 开头先把两个世界都设回可见 |
| 卡片太高 | 压住「界面为示意」、超出安全区 | 先缩小上方元素、收紧内边距，底边留在 1500 以内 |
| 起点终点都在动 | 信息块飞错位置 | 起点按「缩小后的聊天框」换算（`kwPos`），等动画定格后再起飞；终点槽位始终保留内容，尺寸不变 |
| 扫描线和高亮不同步 | 扫描线还没到，关键词先亮了 | 命中时刻按扫描线真实轨迹（上方 70px 起步、亮边在 96% 处）计算 |
| 只有音效没有配乐 | 音轨比画面短，封装时片尾画面被截掉 | render.py 把音轨补齐到片长，并从成品实测时长 |
