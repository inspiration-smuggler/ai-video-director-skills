# 模型适配档案（方言编译层）

## 总则

**编译原则：内容不变，只按目标模型重排句式与字段。** 同一份九栏/四段式内容，交付前按目标模型这一卡的长度带、句式骨架、负面处理、专属句法重新编译——各家官方要求互相矛盾，一条提示词不可能同时满足所有模型（出处：M Studio 五家厂商官方指南对照表）。

**交付前逐卡核对三项**（缺一不许交付）：

1. **长度带**——词数/字数是否落在该模型的带内、正文是否触上限红线；
2. **负面处理**——该模型有没有独立负面字段、负面内容是单列还是折进正文；
3. **音频默认态**——该模型音频默认开还是关、要不要显式开启。

本文件只收两份 GitHub 调研报告（调研-A、调研-C，2026-11-28）中有出处的内容；报告未覆盖的字段如实标注「未覆盖，待官方文档复核」，不臆测、不外推。

---

## 卡一 · 即梦 Seedance 2.5

**1. 长度带**
- 简单式 60–100 词 / 叙事式 <250 词（出处：M Studio 对照表）。
- 正文（不含格式标签）≤1000 字是硬红线，超了会被截断或降质（出处：sheacoding/Ericoding-skills `seedance-storyboard`）。
- 文生/图生：两份报告未给 Seedance 分开的图生词数带，图生暂按同一带执行、待复核；消费端豆包 App 时长锁 5s/10s（出处：jnMetaCode/ai-shortfilm-prompts 逐模型忠告）。

**2. 句式骨架**
- 官方推荐顺序：References → look → scene → timed shots → what must not change → audio → 以 "No subtitles." 收尾（出处：Hooked 转述字节官方句法）。
- 长场景用编号分镜 `Shot 1…`（出处：polloaiofficial/skills 官方公式表）。
- 节拍用 first / then / finally 排序（出处：M Studio 对照表）；画面按「空间层（画面里有什么）+ 时间层（如何变化）」双层组织（出处：Hooked）。

**3. 负面提示处理**
- 有独立负面字段：贴预制块、只用名词短语、禁用 `no…` 命令句（出处：jnMetaCode/ai-shortfilm-prompts 负面词按模型路由）。
- 例外：消费端豆包 App 里负面字段并不稳定暴露，豆包端应把负面内容折进正文（出处：同上）。

**4. 专属句法/标记**
- 行内标记直接写进正文：`{ }` 对白、`< >` 音效、`( )` 音乐（出处：jacobye2017-afk/jacob-ye-seedance-prompt §19，与字节官方指南一致；Hooked 亦确认 `{…}` 台词、`<…>` 音效）。
- 每条提示词可固定携带一段稳定性约束样板句（脸部稳定不变形、身体结构正常、服装发型不变）（出处：kissdstudio/Seedance-2.0-Skill）。

**5. 音频默认态**
- `generate_audio` 默认 true，即默认带声（出处：Prompt Architects 声音对照，按厂商文档核对）。
- 指令语言：官方支持多语种指令（出处：LUVI 语言对照）。

**6. 参考图用法**
- `@` 多模态引用逐素材分工（出处：kissdstudio/Seedance-2.0-Skill；polloaiofficial/skills 同向）。
- 参考素材配比建议：3–5 图、1–2 视频、1 音频（出处：JHBOY-ha/seedance-2-prompt-guide）。
- 保留强度三级标注（fully_preserved / weak_reference / reference）是 xxjrq 对 H3 编译产物的格式（见卡三），Seedance 侧报告未给出同等分级，仍用「继承什么/不继承什么」声明。

**7. 词序权重**
- 首 20–30 词权重最高：模型从开头锁定主体与核心动作，最重要的信息必须前置（出处：mike-inman/awesome-seedance-2.5-api-prompts）。

**8. 避坑**
- 封 IP 名：点名 IP 会被拦，必须转译成视觉特征描述（如 "Iron Man" → 原子朋克红金战甲的特征描写）（出处：jnMetaCode/ai-shortfilm-prompts）。
- 写实真人脸素材会被合规过滤拦截（哪怕是 AI 生成的锚图），真人锚图图生视频改走 Kling（出处：evgyur/ralphy 路由经验、JHBOY-ha/seedance-2-prompt-guide 互证）。
- 延长超过 3 次质量衰减，应另起新起点（出处：JHBOY-ha/seedance-2-prompt-guide）。

主要来源仓库：polloaiofficial/skills、jacobye2017-afk/jacob-ye-seedance-prompt、jnMetaCode/ai-shortfilm-prompts、sheacoding/Ericoding-skills、mike-inman/awesome-seedance-2.5-api-prompts、JHBOY-ha/seedance-2-prompt-guide（另含 M Studio、Hooked、Prompt Architects 等厂商文档对照网页）。

---

## 卡二 · 可灵 Kling

**1. 长度带**
- 文生视频（T2V）60–100 词；**图生视频（I2V）只写 15–40 词，且只写运动、不重写场景**（出处：M Studio 对照表）。
- 长度上限 8000 tokens（出处：NemoVideo 语法对照，按厂商文档核对）。

**2. 句式骨架**
- 官方公式：主体 + 主体运动 + 场景 +（运镜 + 光线 + 氛围）（出处：polloaiofficial/skills 官方公式表）。
- 长场景用编号分镜 `Shot 1…`（Kling 3.0）（出处：同上）。
- 相机词前置（与富段落模型的「相机词放句尾」相反）（出处：zvoque/docs 对照）；粗粒度时间标记服从度高，写法如 `0–2s: …; 2–4s: …`（出处：Kayforkind/skill-slice）。

**3. 负面提示处理**
- 字段存在（jnMetaCode 将 Kling 列入有独立负面字段名单，贴名词短语预制块），但 **Kling 4.0 官方明确不鼓励负面提示**：多数负面指令反而增加出错率，只值得写两条——无字幕、无背景音乐（出处：NemoVideo 语法对照）。
- 落库口径：默认只写这两条，其余约束改用正向表述。

**4. 专属句法/标记**
- 说话者格式 `人名 says: 台词`，不加引号（防被渲成屏内文字）（出处：AI Prompt Geneer 声音写法，新版 Veo/Kling 指南同此格式）。

**5. 音频默认态**
- **默认关**：`settings.audio=off`，不显式开启就是默片（出处：Prompt Architects 声音对照）。
- 台词口型支持语言（Kling 3.0）：中文、英文、日文、韩文、西班牙文（出处：LUVI 语言对照）。
- 带音频的人物表演是选型强项（出处：OSideMedia 舞蹈模板模型选型）。

**6. 参考图用法**
- 图生视频时参考图承载主体与场景，正文只补运动（与 I2V 15–40 词长度带同源，出处：M Studio 对照表）。
- 写实真人脸锚图可走 Kling——这是 Seedance 拦截真人锚图时的替代路由（出处：evgyur/ralphy）。

**7. 词序权重**
- 相机词前置（出处：zvoque/docs 对照表）；机制上编码器对靠前 token 赋更强条件权重、相邻即语义关联（出处：Kayforkind/skill-slice）。

**8. 避坑**
- 预生成违禁词过滤会整条拒稿：身体/接触类词先净化再提交（出处：jnMetaCode/ai-shortfilm-prompts 逐模型忠告）。
- 亚秒级时间标记不可靠，要帧准就拆短片拼（出处：Kayforkind/skill-slice）。
- 忘了显式开音频 = 默片交付（出处：Prompt Architects 声音对照）。

主要来源仓库：polloaiofficial/skills、jnMetaCode/ai-shortfilm-prompts、Kayforkind/skill-slice（另含 M Studio、NemoVideo、Prompt Architects、LUVI 等厂商文档对照网页）。

---

## 卡三 · 海螺 MiniMax H3

**1. 长度带**
- **正文上限按模型分带**：`MiniMax-H3-Max` ≤ 50000 字符，其余模型（含 MiniMax-H3）≤ 7000 字符（出处：MiniMax 官方平台文档 platform.minimax.io「Video Generation」指南 Input Requirements，文档更新 2026-12-16、2026-12-20 核实）。旧记「2000 字符」（NemoVideo 语法对照）与官方冲突，以官方为准；编译时先确认投的是不是 H3-Max 再算账，非 Max 按 7000 字符、Max 按 50000 字符，不再按 2000 字符砍词。
- **叙事式词数分带（全参考模式）**：`detailed_description` 目标约 350–500 英文词（生成类任务；编辑类按源素材复杂度缩放、无固定区间）（出处：MiniMax 官方 h3-prompt-writing 技能 ref-en.txt 全参考指南，github.com/MiniMax-AI/MiniMax-H3，2026-12-23 核实）。编译口径：全参考编译时正文主体段按 350–500 词算账，短于下限先补每镜构图/光线/动作/声音与参考素材出现点，不靠堆形容词凑数；基础模式 `integrated_multimodal_description` 官方未给同等固定词数带，不外推此数。
- 时长-分辨率权衡：1080p ≈ 6s / 768p ≈ 10s（出处：jnMetaCode/ai-shortfilm-prompts 逐模型忠告，海螺/Hailuo 口径）。

**2. 句式骨架**
- `subject_definitions` 块先行定义主体，再写其余部分（出处：调研-A 汇总引 xxjrq/seedance-minimax-prompts 的按模型编译器与 polloaiofficial/skills 方言层）。
- 编译产物带 `retention_analysis`，逐参考素材标注保留强度（见本卡第 6 项）（出处：xxjrq/seedance-minimax-prompts）。

**3. 负面提示处理**
- **无独立负面字段**：MiniMax 官方 API 文档（platform.minimax.io「Create Video Generation Task」video-generation-v2-create，2026-12-13 核实）请求体参数为 model/content/resolution/duration/ratio/extra/generate_audio/callback_url/response_format，无 negative_prompt 参数；与 NemoVideo 对照口径一致，jnMetaCode 将 Hailuo 列入「有独立负面字段」名单的说法不成立（或为旧版海螺口径），以官方 v2 文档为准。
- 编译口径：排除项按总则折进正文、优先正面改写，不单列负面段。

**4. 专属句法/标记**
- 15 个官方括号运镜命令，如 `[Pan left]`、`[Push in]`，海螺专属，贴到别的模型只会被当普通文本（出处：NemoVideo 语法对照）。

**5. 音频默认态**
- **默认带声**：原生立体声是模型输出的一部分，非附加项；漏写声音层不会变默片，模型会自配声音（出处：MiniMax 官方产品页 hailuoai.video/tools/minimax-h3 FAQ「Does MiniMax H3 generate audio with the video?」；MiniMax 官方平台文档 platform.minimax.io「Video Generation」指南）。
- API 端开关：`generate_audio` 布尔值，默认 `true`（带声）；`false` 出无声片；文生 / 图生 / 参考生成三端点通用；再生任务（regeneration）省略时继承源任务设置（出处：MiniMax 官方平台文档 platform.minimax.io，API 参考 video-generation-v2-create 与 video-generation-v2-regeneration，2026-12-10 核实）。
- 编译口径：H3 出片默认有声——要无声须显式关 `generate_audio=false`（提示词里只写「无配乐」不够）；安静片仍须写清底噪 / 环境声层，防模型自配怪响。
- 台词口型支持 11 种语言且稳定（出处：LUVI 语言对照）。
- 口径注：个别第三方中转文档称 H3「无静音开关、恒有声」，与官方 v2 文档冲突，以官方文档为准（2026-12-10 核实）。

**6. 参考图用法**
- 保留强度三级，逐素材标注：`fully_preserved`（外观全保留）/ `weak_reference`（只跟运动与节奏）/ `reference`（只借音色、不复制信号）（出处：xxjrq/seedance-minimax-prompts）。

**7. 词序权重**
- **段序即权重纪律（官方口径）**：MiniMax 官方 h3-prompt-writing 技能（github.com/MiniMax-AI/MiniMax-H3，2026-12-21 核实）要求字段名、段序、标签与计时记法原样保留——基础模式（文生/首帧/首尾帧/尾帧）三字段固定序 `integrated_multimodal_description` → `overall_soundscape` → `non_diegetic_music`；全参考模式六段固定序 `subject_definitions` → `summary` → `retention_analysis` → `detailed_description` → `overall_soundscape` → `non_diegetic_music`，参考标签（`<Picture 1>`/`<Video 1>`/`<Audio 1>`）跨段一致。编译口径：先判输入模式再套对应段序，不自创段名、不调段序；正文用英文写，对白/歌词/画面可见文字保留原文；每镜按构图→主体→环境→动作→摄影机→声音→参考内容出现点展开，总时长与请求时长（4–15 秒）对齐。官方未给 token 级权重机制说明，不外推「靠前更重」为 H3 专属结论。

**8. 避坑**
- 括号运镜命令跨模型无效，别把 `[Push in]` 这类写法带进其他模型的提示词（出处：NemoVideo 语法对照）。
- 高分辨率会把可用时长压短（1080p ≈ 6s），长镜先算分辨率-时长账（出处：jnMetaCode/ai-shortfilm-prompts）。
- 无独立负面字段已由官方 API 文档核实（见第 3 项），别再按旧对照表预留负面段。

主要来源仓库：xxjrq/seedance-minimax-prompts、jnMetaCode/ai-shortfilm-prompts（另含 NemoVideo、LUVI 等厂商文档对照网页）。

---

## 卡四 · Vidu

**1. 长度带**
- **图生视频（Q3 系）正文上限 20000 字符**：viduq3-turbo / viduq3-pro / viduq3-pro-fast 三个图生视频端点（`POST /ent/v2/img2video`）的 `prompt` 参数最大长度均为 20000 字符（出处：Vidu 官方 API 文档 platform.vidu.com「Image to Video」，2026-12-18 核实）。旧记「正文上限 5000 字符」（NemoVideo 语法对照）与官方 Q3 图生端点冲突，以官方为准；5000 口径至多适用于未核实的旧端点/其他端点，提交前逐端点确认，不再当 Vidu 全局上限。
- **文生视频（Q3 系）正文上限按模型分带**：viduq3-pro 上限 20000 字符、viduq3-turbo 上限 5000 字符（出处：Vidu 官方 API 文档 platform.vidu.com「Text to Video」，2026-12-19 核实）。编译口径：同一正文投 turbo 前先按 5000 字符算账，超了先砍冗余不砍主体/动作/声音层；pro 与图生端点同为 20000，不必为 pro 预砍。
- **简单式/叙事式词数分带：官方无此分带，只有字符上限且按渠道分**。Vidu 官方与阿里云百炼官方提示词指南均未给简单式/叙事式的推荐词数区间，不外推其他模型的词数带；实际约束是字符上限——Vidu 直连端点见上两条（20000 / turbo 文生 5000），经阿里云百炼渠道投递时另有一道 5000 字符上限且超限自动截断：图生视频 viduq2-pro-fast 与参考生视频 viduq3-ad/drama/mix 三模型均为 prompt ≤ 5000 字符、超出自动截断（出处：阿里云百炼官方文档「Vidu-I2V-First Frame-based API Reference」「Vidu-Reference-to-Video API Reference」，2026-12-24 核实）。编译口径：走百炼渠道先按 5000 字符算账，主体/动作/声音层排在截断线之前，别把关键约束埋在 5000 字之后等它被静默砍掉；直连 Vidu 才按端点上限算。

**2. 句式骨架**
- **四段公式**：主体/场景 + 场景描述 + 环境描述 + 艺术风格/媒介（出处：阿里云百炼官方文档「Vidu Video Generation Prompt Guide」Prompt Formula，2026-12-15 核实；百炼为 Vidu 的官方托管渠道）。展开顺序：先主体+场景+动作，再叠光线、色调、质感与镜头感；氛围词在开头/中段/结尾同向呼应、不机械重复。
- 编译纪律（同源）：主体别太多太复杂、别散布；忌含糊词、要具体；用流畅自然的表述、忌过度文学化；描述须丰富准确完整。
- **结构化变体**（同源 Prompt Optimization）：正文分 `# Subject`（主体与动作叙述）+ `# Requirements`（如 `Camera movement: zoom out`）两块，运镜等硬要求单列，不埋进叙述句——图生/参考生视频优化例均用此式。

**3. 负面提示处理**
- **无独立负面字段**：Vidu 官方 API 文档（platform.vidu.com「Text to Video」，viduq4-preview，2026-12-12 核实）请求体参数为 model/prompt/duration/resolution/audio/seed/payload/callback_url/aspect_ratio/watermark 等，无 negative_prompt 参数；与 jnMetaCode「有独立负面字段」名单不含 Vidu 一致。编译口径：排除项按总则折进正文、优先正面改写，不单列负面段。

**4. 专属句法/标记**
- **主体调用标记**：参考生视频时正文用 `[@subjects_name]` 指代已登记主体，也可用序号式 `@1`、`@2`（官方示例：「@1 and @2 are eating hot pot together…」；主体登记时 `name` 字段即调用名，如 `[@Image1]`）（出处：Vidu 官方 API 文档 platform.vidu.com「Reference to Video」，2026-12-16 核实）。编译口径：多主体参考生视频逐主体用标记点名，不靠「第一个人/第二个人」的自然语言指代；标记与上传/登记顺序逐一对账。
- 例外：viduq4-preview 暂不支持主体调用方式（官方文档明示），该端点改用序号式指代并在正文写清各图职责（出处：同上）。

**5. 音频默认态**
- **viduq4-preview 默认带声**：文生视频与参考生视频两端点 `audio` 参数默认均为 `true`（音画同出，含对白与音效），`false` 出无声片（出处：Vidu 官方 API 文档 platform.vidu.com「Text to Video」「Reference to Video」，2026-12-17 核实）。编译口径：要无声须显式关 `audio=false`，只在正文写「无配乐」不够；安静片仍须写清底噪/环境声层。
- 旧口径「随端点而变、无统一默认态」（Prompt Architects 声音对照）为 Q4 之前的对照结论；非 viduq4-preview 的旧端点提交前仍逐端点确认。
- 台词口型支持语言（Vidu Q3）：仅英文、日文、中文（出处：LUVI 语言对照）。

**6. 参考图用法**
- 官方参考生视频端点（viduq2-pro）支持多图参考：`images` 传主体图，模型以图内主体为参照生成主体一致的视频；无参考视频时 1–7 张，有参考视频时 1–4 张。图须 png/jpeg/jpg/webp、至少 128×128、宽高比在 1:4 与 4:1 之间（出处：Vidu 官方 API 文档 platform.vidu.com「Reference to Video」，2026-12-11 核实）。
- 同端点另支持 1–2 段参考视频（`videos`，viduq2-pro 专属）：最多 1 段 8 秒或 2 段 5 秒，mp4/avi/mov、至少 128×128、宽高比同上（出处：同上）。
- 编译口径：多主体一致性优先走多图参考并在正文逐主体点名对应关系；参考图数量按「有无参考视频」先算账，超上限先砍图不砍正文。

**7. 词序权重**
- **只有段序纪律，无官方权重机制**：阿里云百炼官方 Vidu 提示词指南（2026-12-22 复核）只给四段公式的展开顺序——主体/场景 → 场景描述 → 环境描述 → 艺术风格/媒介（见第 2 项），未公布 token 级权重、靠前更重或加权语法；Vidu 官方 API 文档同样只讲参数与主体调用标记，不讲词序权重。编译口径：按四段序写、主体与动作放最前、风格/媒介收尾，不自创 `(词:1.2)` 类加权写法，不把其他模型的「相机词前置」结论外推为 Vidu 专属权重；画风跑偏时按官方纪律在开头/中段/结尾同向呼应氛围词，而非堆权重符号。

**8. 避坑**
- 音频默认态：viduq4-preview 默认带声（见第 5 项），要无声显式关 `audio=false`；旧端点默认态不固定，交付前逐端点核对（出处：Prompt Architects 声音对照）。
- 台词语言超出英、日、中时口型不支持，应按台词语言改选模型（出处：LUVI 语言对照）。

主要来源：NemoVideo 语法对照、Prompt Architects 声音对照、LUVI 语言对照（均为厂商文档核对型网页；两份 GitHub 调研中 Vidu 无专仓条目，本卡字段覆盖最薄，补源优先级最高）。

---

## 卡五 · Meta Muse Video（Muse 平台内置生成）

> 本卡口径来自 Eric @LiEvancool 2026-12-07 长文的 10 条样本实测（公开文本提炼），并与我方内置后端的既有实测逐条核对；核对结论见 `（本地拆解存档，未随仓发布） 第五节。未注明出处的为两方互证项。

**1. 长度带**
- 按景别分档（复刻场景）：微生理档（近景特写单镜）1,200–3,500 字；强动词档（全身/多镜/拆段）500–1,200 字/段。判据与适用见 references/cinematic-module-replica.md 工序五。
- 非复刻的原创场景无实测分带，未覆盖，按规格 A/B 常规篇幅写、交付后以实测回收为准。

**2. 句式骨架**
- 未覆盖（来源长文未给官方句式）；按本技能规格 A/B 组织即可，Muse 对百分比坐标、秒数切点、显式声音层的执行度经 10 条样本验证可用。

**3. 负面提示处理**
- 无独立负面字段的公开说明，未覆盖；按总则把负面内容折进正文。

**4. 专属句法/标记**
- 未覆盖。

**5. 音频默认态**
- **原生带声**：漏写声音层时模型会自配音乐或怪响——编译时必须显式写声音层（安静片写清底噪、呼吸声与「无配乐」），不许留空。
- **唱不出原曲**：写歌名也不会生成原曲；版权热歌一律生成端用同 BPM 纯节拍占位、成片后剪辑端贴原声（对齐首拍）。
- 中文口播咬字偏弱、长台词口型易飘：对白戏改无声出片 + 后期配音（来源长文实测）。
- 注：我方交付端惯例仍为剥离生成音轨单独验收（生成音频不可核验），与本项不冲突——本项管的是「生成端别让它乱配」，交付端管的是「成片声音另行把关」。

**6. 参考图用法**
- 上传顺序：**图在前、文在后**（来源长文实测）。
- 首帧须过双查：带贴纸/水印的原帧先翻成 80–120 词英文摄影描述、生图端重出干净首帧；截帧避眨眼、糊帧（见 module-replica.md 工序四）。
- 段间续接用上一段末帧作下一段首帧，主体描述逐字复用。

**7. 词序权重**
- 未覆盖。

**8. 避坑（平台硬边界，提交前逐条扫）**
- **文件名纯 ASCII**：参考图文件名含中文（或非 ASCII）会触发上游 HTTP 400、进不了生成队列；一律英文数字加下划线命名。此条与我方「生成/上传文件一律英文名」的全局惯例互证。
- **单段硬顶 10 秒**：超时长原片硬塞一条会被强行快进、吞动作；超 10 秒按切镜点拆段（见第 6 项）。
- **原生上限 720p/24fps**：别把词权花在催 4K/60fps 上；动作节奏照真实秒数写，高清需求走后期超分。720p 上限与我方 720×1280 交付实测互证；24fps 为来源长文口径，我方未单独实测。
- **小包与大镜面**：剧烈动作时手提小包易瞬移变形、大镜面易刷出不同步分身；高能量段落删小包、避大镜面（与资产核对点负项、module-replica.md 适用边界配合）。

主要来源：Eric @LiEvancool 长文《用 Muse 1:1 复刻爆款视频》（X，2026-12-07，10 条样本实测）+ 我方内置后端实测互证。
