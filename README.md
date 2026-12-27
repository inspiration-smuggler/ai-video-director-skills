# AI 视频导演与文旅宣传片技能

> 把想法拍成片：导演提示词、文旅固定模板、短剧与批量生产全流程

作者：[inspiration-smuggler](https://github.com/inspiration-smuggler)

一个融合型 AI Agent 技能（Skill）：把电影导演方法与视频生产流水线合并为一份 `SKILL.md`——导演层决定「怎么拍」，预检层保证「一次成片」，模板层把文旅片做成换城市只换内容的固定版式，角色层管换角与真人一致性，生产层管短剧、口播与批量短视频。过长的模板全文、参数表、案例与脚本放在 `references/`，正文在对应模块处引用。

## 能干什么

- **写可直接生成的提示词**：图像七步拼装、视频九栏模板（多段生产）/四段式（单镜），含三图分工、连续性圣经、镜头账本、八项验收门，最后按目标模型编译成它的官方句式。
- **先有戏再有镜头**：一句话戏剧、节拍图、调度、分镜表、导演风格参数，治成片「呆、假、漂移」。
- **生成前预检**：翻车点清单、小样先验、逐帧验片纪律，返工拦在开全量之前。
- **文旅宣传片固定模板**：圆弧（36 镜硬切、弧顶锁 50.5%）、《框中城》（框景锁位）、《一笔点亮》（光点轨迹锁位），含生图母版、锁位自检与代码合成脚本。
- **换角重演**：本地拆段打包、五视图定妆、试片过闸、单段返修，预算锁定。
- **真人角色一致性**：身份卡 + 六层组装 + 十项真实感锚点。
- **生产流水线**：AI 短剧/漫剧、人物故事口播、批量短视频，各含交付检查清单与避坑。

## 包含哪些模块（10 个）

| # | 模块 | 用途 |
|---|---|---|
| 1 | 电影感导演提示词 | 五步导演流程、九栏/四段式、三图分工、连续性圣经、镜头账本、审美把关、打斗/复刻等题材模块、按模型编译 |
| 2 | 视频导演（戏剧先行） | 节拍图、调度、分镜表、身份三区间、导演风格参数、QC |
| 3 | 视频一次成片预检 | 生成前过关清单、逐帧验片、交付后更新问题库 |
| 4 | 圆弧城市宣传片 | 36 镜硬切固定模板、锁弧自检、鼓点切点、代码合成 |
| 5 | 《框中城》/《一笔点亮》 | 框景锁位与光点轨迹两套竖屏文旅模板、生图母版、自检脚本 |
| 6 | 换角重演管线 | 拆段打包、五视图定妆、试片过闸、单段返修、版权分级 |
| 7 | 真人角色提示词 | 身份卡、六层组装、真实感锚点、漂移排障 |
| 8 | AI 短剧漫剧生产 | 剧本→定妆锁定→镜头表→逐镜生成→合成→单集成本 |
| 9 | 人物故事口播 | 事实核查、两种文案结构、配音对齐、Audio-First 分镜、剪映运镜参数 |
| 10 | 批量短视频生产 | 选题池、60 秒脚本、逐句素材、多平台适配、数据复盘 |

`references/` 内含：题材模块与案例（打斗/舞蹈/对话/产品/情感/追逐/复刻、玄幻特效词库、模型适配档案、三份案例）、文旅生图模板与分镜/排镜规则，以及三组本地脚本（圆弧锁弧/切点/合成、框中城/一笔点亮合成与自检、换角打包；需 Python 3 + Pillow + numpy + ffmpeg）。

## 安装方法

1. 克隆本仓库：`git clone https://github.com/inspiration-smuggler/ai-video-director-skills.git`
2. 把仓库根目录的 `SKILL.md` 与 `references/` 一起放进你的 Agent 技能目录（保持相对结构，`references/` 与 `SKILL.md` 同级），即可作为一个技能被触发调用；
3. 没有 Agent 的，把 `SKILL.md` 全文（及任务需要的 `references/` 文件）发给任意大模型（Muse / 豆包 / Gemini 等）并说明任务，同样生效；脚本类环节在有 Python 环境处本地运行。

## 许可

本仓库采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hans)（知识共享 署名-非商业性使用 4.0 国际）许可，全文见 [LICENSE](LICENSE)。

- **可以**：下载、学习、个人使用；二次修改后署名分享（须注明作者 inspiration-smuggler 及原仓库链接，并说明所做修改）。
- **不可以商用**：不得将本仓库内容用于商业目的，包括但不限于付费上架、打包售卖、作为商业产品/服务的组成部分或为其引流获利。商用须事先取得作者书面授权。
- 个别方法论源自公开项目再原创重写，文内已标注来源与授权边界，请保留标注。

Licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). You may download, study, use it for personal purposes, and share adaptations with attribution. **Commercial use is prohibited** — including paid listing, resale, or use in commercial products/services — without prior written permission from the author.

### 附加条款 / Additional Terms

以下条款是对 CC BY-NC 4.0 许可的补充说明，用于明确「非商业性使用」的范围与署名方式；如与许可正文有冲突，以许可正文为准。

1. **商用定义从宽**：任何直接或间接以营利为目的的使用均属商用、为本许可所禁止，包括但不限于：付费上架技能市场、打包或拆分售卖、作为付费产品/课程/服务的一部分、通过 SaaS 或托管服务调用、企业或组织内部用于商业项目、以及免费分发但靠广告/带货/返佣等方式引流变现。
2. **禁止换皮**：改名、翻译、改写、摘取部分内容后再分发，仍受本许可约束，不得以此绕过非商业限制。
3. **署名要求**：分享或改编须保留作者名 inspiration-smuggler 与原仓库链接 https://github.com/inspiration-smuggler/ai-video-director-skills ，标明所做改动，且不得暗示作者为其背书。
4. **权利保留**：作者保留全部权利，可自行商用本仓库内容并另行授权他人；本许可不授予任何商标权。
5. **商用授权**：商用须事先取得作者书面授权，请通过本仓库的 GitHub Issue 联系。
6. **违规终止**：违反本许可或上述条款，许可自动终止。
7. **免责**：本仓库内容按现状提供，不作任何明示或默示担保。

The following terms supplement the CC BY-NC 4.0 license by clarifying the scope of "NonCommercial" use and the manner of attribution; in case of conflict, the license text prevails.

1. **Broad definition of commercial use**: Any use directly or indirectly for commercial advantage or monetary compensation is prohibited, including but not limited to: paid listing on skill marketplaces, selling the work in whole or in part, incorporating it into paid products/courses/services, invoking it via SaaS or hosted services, internal use by a company or organization for commercial projects, and free distribution monetized through advertising, affiliate sales, or commissions.
2. **No circumvention by rebranding**: Renaming, translating, rewriting, or excerpting parts of the work for redistribution remains subject to this license and may not be used to evade the NonCommercial restriction.
3. **Attribution**: Sharing or adapting must credit the author inspiration-smuggler with a link to https://github.com/inspiration-smuggler/ai-video-director-skills , indicate changes made, and must not imply endorsement by the author.
4. **Rights reserved**: The author reserves all rights, including commercial use and separate licensing; no trademark rights are granted.
5. **Commercial licensing**: Commercial use requires prior written permission from the author; contact via a GitHub Issue in this repository.
6. **Termination**: Violation of the license or these terms automatically terminates your rights.
7. **Disclaimer**: The work is provided "as is", without warranty of any kind.

## 更新日志

- **2026-12-27**：许可变更 MIT → CC BY-NC 4.0（可下载使用、署名分享，禁止商用，商用须作者书面授权）。
