# 生图模板（完整版，逐项齐全：母版填空/分幕变体/填好示例/负面词与平台折法/参数/壮观词库）

审美硬标准（定版标准）：**大气、场景壮观，不要小家子气、不要细小感觉。**
每镜提示词必须带壮观构图词；全景/航拍感镜头占比 ≥50%、全屏壮观镜 ≥2，
由 `selfcheck.grandeur_storyboard` 机检；单图 `grandeur_still` 显著性铺展 ≥0.35
为代理指标，最终逐镜人工核「大气壮观」一项。

## 1. 生图参数（两模板通用）

| 项 | 参数 |
|---|---|
| 比例 | 竖屏 9:16（提示词明写 vertical 9:16 composition） |
| 尺寸 | 尽量大：ChatGPT/豆包/Gemini 选最高清档，至少 1080×1920 等效；不够后期超分 |
| 构图指令 | 主体居中偏下三分之一、地平线在画面下 1/3、天空/水面占上 2/3 给尺度感 |
| 光线 | 框中城=黄金时段暖光；一笔点亮=蓝调时刻暗版（灯未亮） |
| 禁忌 | 画面内无文字/招牌大字/水印/边框（框与字全代码层） |
| 一致性 | 全片同一光线词+色调词+胶片词，只换地标词与景别词 |

## 2. 大气壮观构图词库（每镜至少取 3 个）

- 景别：`vast panoramic wide shot` / `epic establishing shot` / `aerial drone view` / `sweeping vista`
- 机位：`low-angle hero shot looking up`（低机位仰拍显高大）/ `high aerial overlooking the whole city`
- 尺度参照：`tiny human silhouettes for scale` / `river stretching to the horizon` / `sea of clouds below the peak` / `mountain ranges layering into the distance`
- 气势：`majestic, monumental, grand scale, awe-inspiring, cinematic epic`
- 天象：`dramatic golden clouds` / `sun rays breaking through clouds` / `morning mist over the river`
- 禁用词（小家子气来源）：cozy / cute / small / miniature / intimate close-up（特写镜除外且全片 ≤25%）

## 3. 《框中城》母版填空提示词

```
{地标大全景描述}, vast panoramic wide shot, epic establishing shot,
{机位词}, {尺度参照词}, majestic grand scale, subject centered,
generous sky above, no frame, no border, no text, no watermark,
cinematic film still, 35mm grain, soft golden-hour light,
muted warm color palette, photorealistic, vertical 9:16 composition
```

分幕变体（只换景别与机位段）：
- 幕一推窗（山水）：`aerial drone view over {山川江河}, sea of clouds, river stretching to the horizon`
- 幕二入门（街巷）：`low-angle hero shot looking up at {城门/老街牌坊}, crowds tiny below for scale`（街巷也要仰拍显气势，不拍小摊特写）
- 幕三举镜（人文）：`monumental {地标建筑/化石/大鼓} filling the frame, dramatic side light`（主体占满画面，不拍小物件）
- 幕四落框（全景）：`high aerial overlooking the whole city of {城市}, {江河} winding through, golden clouds`（穿框全屏壮观镜，至少 2 镜）

填好示例（诸城）：
1. `Chaoran Tower above the Wei River in Zhucheng at dawn, vast panoramic wide shot, aerial drone view, morning mist over the river stretching to the horizon, tiny human silhouettes on the bridge for scale, majestic grand scale, subject centered, generous sky above, no frame, no border, no text, no watermark, cinematic film still, 35mm grain, soft golden-hour light, muted warm color palette, photorealistic, vertical 9:16 composition`
2. `Zhucheng dinosaur museum hall with a giant hadrosaur skeleton, low-angle hero shot looking up, monumental scale filling the frame, dramatic side light, visitors tiny below for scale, no text, no watermark, cinematic film still, 35mm grain, soft golden-hour light, muted warm color palette, photorealistic, vertical 9:16 composition`

## 4. 《一笔点亮》母版填空提示词（只生暗版）

```
{地标夜景大全景}, vast panoramic wide shot at blue hour dusk,
dim ambient light, landmark lights off, deep blue shadows,
{机位词}, {尺度参照词}, majestic grand scale,
one clear subject centered slightly below middle, generous sky above,
no text, no watermark, cinematic film still, 35mm grain,
photorealistic, vertical 9:16 composition
```

分幕变体：
- 幕一星火：`{山巅} under a vast starry sky, Milky Way arching overhead, epic scale`
- 幕二点亮·山水：`aerial view of {江河大桥/湖面} at dusk, river stretching to the horizon, lights off`
- 幕三点亮·城中：`high aerial overlooking {城市} skyline at blue hour, city lights still off, dramatic clouds`
- 幕四光路/落版底图：`top-down aerial of the whole city and river at night, dark blue, vast and quiet`（光路代码画，底图只给大势）

夜景壮观要点：暗不等于小——必须有大面积天空/江面/城市天际线铺陈，
地标是画面中的「锚」不是全部；点亮暖光与蓝调对比放大气势。
填好示例（临沂）：
1. `Yi River bridge in Linyi at blue hour dusk, vast panoramic wide shot, aerial drone view, river stretching to the horizon, bridge lights off, deep blue shadows, majestic grand scale, subject centered slightly below middle, generous sky above, no text, no watermark, cinematic film still, 35mm grain, photorealistic, vertical 9:16 composition`
2. `Mengshan mountain peak under a vast starry sky near Linyi, Milky Way arching overhead, sea of clouds below the peak, epic scale, dim blue night, no text, no watermark, cinematic film still, 35mm grain, photorealistic, vertical 9:16 composition`

## 5. 负面词与各平台折法

负面清单（通用）：文字、招牌大字、水印、边框、画框、人物正脸特写、
小物件特写、微缩模型感、卡通、插画、低清、模糊、畸变建筑。
- ChatGPT（无负面参数）：折进正文自然句——`... with no text, no signs, no watermark, no frame or border, photorealistic not illustration`；比例明写 `vertical 9:16 image`，必要时先说「生成一张竖屏 9:16 图片：」。
- 豆包（中文优先）：可用中文提示词，负面写成「不要出现文字、招牌、水印、边框，不要卡通插画风，不要微缩模型感」；比例在界面选 9:16，提示词再补「竖屏构图」。
- Gemini：英文母版直用，负面折正文同 ChatGPT；比例明写 `aspect ratio 9:16`，出图后核实际尺寸，不对就重出不裁切凑数。
- 三平台共同：一次一镜、逐张核（居中/无字/够壮观），不合格只重绘该镜。

## 6. 审阅清单「大气壮观」逐镜核（新增硬项）

- [ ] 全景/航拍感镜占比 ≥50%（机检 grandeur_storyboard）
- [ ] 全屏壮观镜 ≥2（穿框全屏/光路全景/落版）
- [ ] 每镜提示词含 ≥3 个壮观词、无禁用词
- [ ] 单图显著性铺展 ≥0.35（机检代理）+ 人工看：天空/江面/山峦有尺度铺陈、主体不显小
- [ ] 特写镜 ≤25%，且特写主体占满画面（不拍小物件）
