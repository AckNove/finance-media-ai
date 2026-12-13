---
name: ak-storyboard
description: 把口播稿和视觉规划变成可直接渲染的分镜表（storyboard.csv），规定镜头切分、时长与切点密度、运镜/转场/安全区、字幕与旁白分离、素材授权与来源挂载。当需要「这条内容怎么分镜」「每镜多长、怎么切」「镜头能不能渲染」时使用；不用于写口播稿（用 ak-scriptwriting）或决定视觉风格（用 ak-visual-storytelling）。
license: Proprietary
version: 1.0.0
---

# ak-storyboard — 镜头与分镜设计

> 定位：分镜是「谁决定片子说什么」和「引擎渲染什么」之间的**契约**。本 Skill 的产物必须能被现有渲染链直接吃下：`backend/app/media/storyboard.py`（CSV 契约 + 校验器，repo 相对路径）。不能渲染的分镜等于没分镜。
> 依据：E6（2019 快剪 18–30 切/分 vs 2026 慢信息图 6.44 切/分）、E4（4h 作的第一章到自述收尾章节节奏）、E7（AK 品牌画幅/合规）、repo 契约（REQUIRED_COLUMNS 16 列、枚举词表、校验错误码）。

## 0. 一句话

输入「口播稿 + 视觉规划 + 素材清单」，输出一张**每一镜都能渲染、每一句旁白都有镜头承载、每一屏数字都有来源**的 storyboard.csv。

## 1. 适用场景 / 不适用

**用**：
- 口播稿已定稿（人工已批），要转成分镜表交给渲染；
- 已有分镜但渲染报错/黑帧/冻结/字幕对不上，需要按契约修表；
- 需要评估「一条 180s / 480s 内容该切多少镜、每镜多长」。

**不用**：
- 还没口播稿 → 先 `ak-scriptwriting`；
- 还没决定视觉风格/素材策略 → 先 `ak-visual-storytelling`；
- 想要"自由创作式动画工程" → `ak-motion-graphics` 给镜头级 MG 脚本，本 Skill 只负责把它落到 storyboard 行。

## 2. 输入要求

| 项 | 必需 | 最低标准 |
|---|---|---|
| 口播稿 | 是 | 已分句编号（S01…），每句 ≤ 45 汉字；标出钩子/立靶/拆解/证据/反转/收束 |
| 视觉规划 | 是 | 每段落有「画面意图 + 资产类型 + 是否信息图」结论，来自 `ak-visual-storytelling` |
| 素材/素材需求清单 | 是 | 每项含 `asset_id/asset_source/license`；无授权素材不得进入分镜 |
| 证据包 | 是 | 带单位数字必需有编号（`[S01]`），渲染后由 `content_qc` 复核 |
| 平台/画幅/时长 | 是 | 主平台（抖音/小红书 180s，B站 480s）；默认 9:16 1080×1920 fps30（`config/brand.yaml`） |

**输入不合格时**：退回上游并列缺口；不允许"先排分镜、后补素材/来源"。

## 3. 执行步骤

1. **镜头切分**：按「一个信息点 = 一个镜头」切；口播句边界必须在镜头边界上，禁止一句话跨切点（除非刻意 jump cut，需在 `notes` 标注）。
   - 时长参考：常规镜头 4–9s；论证/证据段 2.5–6s；高潮段 1.5–4s；收尾/留白 8–20s。
   - 切点密度参考（来自 E6 观察，不是硬标准）：
     - 9:16 短视频 180s：**12–24 切/分**（约 2.5–5s/镜）；
     - B站 480s：**8–16 切/分**（约 3.7–7.5s/镜）；
     - 若做了"慢信息图"路线，允许 6–9 切/分，但每镜必须有**画面内运动**（推拉/动画挂件/数字滚动），否则就是静止 PPT。
2. **给每镜写 `narrative_purpose`**（枚举：开场 / 立靶 / 拆解 / 证据 / 反转 / 收束 / 过渡；与 repo `content_qc.FRAMING_PURPOSES` 对齐：开场/收尾镜头允许不挂来源，其余落数字的镜头必须挂）。
3. **定资产与授权**：`asset_type` 必须取自 `storyboard.py:79 ASSET_TYPES`；`asset_source/license` 必须能回溯到 `source_register.csv` 或素材清单；`license` 非「允许商用」→ 不得使用。
4. **定运镜/转场/安全区**：`camera_motion` 取 `storyboard.py:88` 词表（static/push/pull/pan_left/pan_right/pan_up/pan_down…）；`transition` 取 `storyboard.py:92`（none/dissolve/fade/dip/flash/glitch/push/slide…）；`safety_zone` 取 top/center/bottom。**默认全片 ≤ 3 种转场**，`transition=none` 至少占 50%。
5. **字幕与旁白分离**：`narration` 是口播原文；`subtitle` 是屏幕上那一行（可压缩，但用字重合 ≥70%，否则 `content_qc` 判 "subtitle 不是旁白"）；字幕每屏 ≤ 2 行、每行 ≤ 14 汉字、停留 ≥ 0.8s。
6. **数字镜挂来源**：出现带单位数字（%、亿、元、倍…）的镜头，`source_ids` 必须填证据编号；相邻镜头不得重复同一屏文字（凑时长会被 QC 判 error）。
7. **时间轴与帧对齐**：`start_time/end_time` 为秒，帧数学对齐 fps（30fps → 秒值 ×30 必须是整数）；`shot_id` 从 0 连续、唯一。
8. **机器校验**：用 repo venv 跑校验器（只读方式，不改仓库）：
   ```
   .venv\Scripts\python.exe -X utf8 -c "from pathlib import Path; from backend.app.media.storyboard import parse_storyboard_csv; shots=parse_storyboard_csv(Path(r'<storyboard.csv>')); print(len(shots),'shots ok')"
   ```
   目标：无 `missing_columns/unknown_columns/duplicate_shot/gap` 错误；报错按错误码逐条修。

## 4. 判断标准（带阈值）

| 判据 | 通过 | 存疑 | 不通过 |
|---|---|---|---|
| 字段完整性 | 16 个必需列齐全，无未知列 | 可选列 typo | 缺列/未知列 |
| 时长/切点 | 在平台区间内；无 <1.2s 的碎镜（除高潮跳切） | 单镜 >20s | 全片平均 >12s 且无运动 |
| 句镜对齐 | 切点都落在句边界 | ≤2 处跨句（已标注） | 跨句且无标注 |
| 数字可追溯 | 所有带单位数字挂 `source_ids` | 框景镜头无数字 | 数字无来源 |
| 授权 | license 全是可商用 | 待确认 1 项（须标 P0） | 有不可商用/来源不明 |
| 字幕 | 与旁白重合 ≥70%，≤14 字/行 | 1 屏超限 | 字幕另写一段 |

## 5. 输出格式

文件：`content/jobs/<job_id>/storyboard.csv`（UTF-8）。列顺序固定：

| shot_id | start_time | end_time | narrative_purpose | narration | visual_description | asset_id | asset_type | asset_source | license | animation | camera_motion | transition | subtitle | sound_effect | safety_zone | source_ids |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

另附 `storyboard-notes.md`：镜头统计（镜数/平均时长/切点密度/转场种类/资产类型分布）、每个"待补素材"的清单、与 `ak-visual-storytelling` 的偏差说明。

## 6. 质量验收清单

- [ ] 16 列齐全、`shot_id` 连续、时间轴无空洞、帧对齐
- [ ] 每镜 `narrative_purpose` 属于枚举，开场/收尾镜头符合框景豁免
- [ ] 每镜 `asset_type/camera_motion/transition/safety_zone` 都在代码词表内
- [ ] 每屏数字都有 `source_ids`，且证据包里查得到
- [ ] 字幕来自旁白（重合度达标）、行长/行数/停留达标
- [ ] 素材授权可商用且可回溯；无影视二创/无来源不明素材
- [ ] 转场 ≤3 种、`none` ≥50%；总切点密度在平台区间
- [ ] 校验器 passes，无 error 级校验错误

## 7. 失败处理

| 情况 | 处理 |
|---|---|
| 缺关键素材 | 降级为信息图/示意卡（`asset_type=graphic`），标 P1 待补，不得先用未授权素材占位 |
| 校验器报列错 | 按错误码改表，不删列绕过 |
| 渲染黑帧/冻结/静音超阈值 | 回本 Skill 改时间轴（`QC_THRESHOLDS`: black≤0.45s, freeze≤1.5s, silence≤2.0s） |
| 口播稿边写边改 | 停止排分镜，退回 `ak-scriptwriting` 定稿；分镜必须基于定稿稿 |
| 平台规格冲突 | 以 `config/brand.yaml` 为准；冲突写入 notes 交人工 |

## 8. 禁止事项

- 禁止复制巫师财经的片头版式、影视二创片段、标志性包装；
- 禁止把无法核实授权的素材写进 `asset_source`；禁止 `license` 填 "unknown" 蒙混；
- 禁止把 `narration` 当字幕直接铺满屏；禁止字幕与旁白各写一套；
- 禁止为凑时长重复同一屏文字、拉长静止镜头；
- 禁止跳过机器校验；禁止改校验器规则来"让表通过"；
- 禁止把单条作品的分镜节奏当全部方法（E6 只给区间，不给模板）。

## 9. 与其它 AK Skill 的关系

- 上游：`ak-scriptwriting`（定稿口播稿）、`ak-visual-storytelling`（视觉规划）、`ak-motion-graphics`（MG 镜头脚本）、`ak-evidence-verification`（来源编号）
- 下游：repo 渲染链 `backend/app/video/render.py:678 render_job`、`media/timeline.py:58`、`ak-video-qc`（成片质检）
- 复用点：`backend/app/media/storyboard.py:45 REQUIRED_COLUMNS` / `:79 ASSET_TYPES` / `:88 CAMERA_MOTIONS` / `:92 TRANSITIONS` / `:96 SAFETY_ZONES` / `:311 parse_storyboard_csv`；QC 契约见 `backend/app/video/content_qc.py`（数字/来源/字幕/授权/重复文字 5 类检查）

## 10. 真实案例（可验证）

**案例 1（worked example，基于公开作品量化）**：巫师财经《百亿牧羊案》BV1nVsp6FEH5（662s，71 硬切，9.19s/镜，6.44 切/分；高潮在第 9–10 分钟密集、收尾长镜）——把它的节奏抽象为「慢信息图 + 高潮加密」策略：前 70% 维持 6–8 切/分保证信息密度，最后 20% 提到 15+ 切/分做情绪；换算到 AK 的 180s 短视频 = 前 126s 约 14–17 镜、后 54s 约 10–12 镜。这是**方法迁移**，不是复刻其片头/素材。
**案例 2（待 2026-11 测试回填）**：case-b-industry「全国统一电力市场与电价利润分配」180s 分镜。
- 输入规格：`ak-scriptwriting` 定稿稿 + `ak-visual-storytelling` 规划 + 素材清单
- 回填字段：实际镜数/平均时长/切点密度/校验器输出/QC 结果/发现的问题

## 11. 证据与局限

- 依据：E6 量化（2019 两作 + 2026 一作，硬切统计不含字幕与画面内运动）、E4 章节结构、repo `storyboard.py` 契约与 `content_qc.py` 规则（file:line 如上）。
- 局限：样本 3 条视频；无完播数据，切点密度只是"参考区间"；不同平台压缩算法会改变主观节奏。
- 版本：v1.0.0（2026-11-18）


## V1 增补（2026-12-08）：分镜 9 项必填字段

在原有字段外，每个镜头必须补：	akeaway（观众应理解什么）、type（A/B/C/D/E）、motion+motion_reason、	ransition+
eason、sound（环境/操作/数据/转场/BGM）、source（证据编号或 URL+口径）、why_simpler（为什么不能更简单；写不出则删镜）。
机制镜与数据镜先出 3–5s 动态草稿（可用 	ools/render_visual_test.py 的 s6_mechanism / s7_data23），通过 QC 再进整片。
