---
name: ak-content-orchestrator
description: AK 内容生产的总统筹：把 12 个 AK Skill 与 finance-media-ai 现有模块串成一条从选题到成片的可执行 SOP，明确每环节输入/输出/验收/失败回退、三处人工闸门、成本与模型护栏，以及用户只做四件事（定选题、审研究、审口播稿、录真人、终审）的分工。当需要「这条内容下一步做什么」「整条链路怎么跑」「谁负责哪一步」时使用；不用于具体研究/脚本/分镜执行（用对应专 Skill）。
license: Proprietary
version: 1.0.0
---

# ak-content-orchestrator — 内容生产流程统筹

> 定位：AK 的**生产线总控**。它不替你做研究，只保证：每一步有人（Agent/工具/人）负责、有输入、有产物、有验收、失败能回退，且不重复建设现有系统。
> 依据：用户任务书 §10.5 目标工作流与 §10.7 最终验收；audit 现有底座（`execution/runtime.py:1107` 租约/断点续跑、`execution/orchestrator.py`、`config/pipelines.yaml` 3 流水线+闸门、`config/agent_routing.yaml` default_deny/10 task_type、`skills/registry.py` Skill 注入、`video/handoff.py:315`、`api/router.py:90-121` run/pause/resume/workspace）；E7 品牌约束。

## 0. 一句话

输入一个财经/商业选题，输出一份**可执行的生产计划**（阶段表 + 每阶段责任方 + 产物路径 + 验收判据 + 人工闸门 + 失败回退），并按阶段推进到成片与终审。

## 1. 适用场景 / 不适用

**用**：
- 新选题立项，要确定"从哪开始、跑到哪、谁签字"；
- 链路卡住，要定位"现在在第几步、下一步是什么、回退到哪"；
- 要评估"这条内容要花多少模型调用/时间/素材"。

**不用**：
- 具体做选题评估/研究/脚本/分镜 → 用专 Skill；
- 想搭新的 Agent 平台/工作台 → 明确禁止（用户任务书：不开发复杂 Agent 管理平台）。

## 2. 输入要求

| 项 | 必需 | 说明 |
|---|---|---|
| 选题（一句话 + 目标观众） | 是 | 可来自 `ak-topic-research` 候选池 |
| 平台与时长 | 是 | 主抖音/小红书 180s；B站 480s；9:16 1080×1920 fps30 |
| 资源边界 | 是 | 模型配额、素材可得性、真人出镜/配音方式、交付时间 |
| 现有资产清单 | 是 | repo 已具备的模块状态（见 audit/capability-status.md），避免重复建 |
| 证据包（进入研究后） | 是 | 由 `ak-evidence-verification` 产出 |

## 3. 执行步骤（阶段表：每一步都有 skill + repo 模块 + 产物 + 闸门）

| # | 阶段 | 主责 Skill | 现有模块（file:line） | 产物 | 验收 | 人工闸门 |
|---|---|---|---|---|---|---|
| 1 | 选题评估 | ak-topic-research | research/topic_suggestions.py:1,117；source_quality.py:273 | `01-topic.md` 评分卡 | ≥6/10 且三项过滤通过 | 选题方向需用户点头（可批量） |
| 2 | 研究计划 | ak-content-orchestrator | research/planning.py:148 | `plan.md` 子任务清单 | 每个子问题有来源策略 | — |
| 3 | 资料采集 | ak-evidence-verification | web_search/fetch_url；research/source_quality.py | `sources.jsonl` + 快照 hash | 一手优先、交叉验证 ≥2 源 | — |
| 4 | 行业/公司研究 | ak-industry-research / ak-company-research | research/frameworks.py:131,161,194；planning.py:148 | `03-research.md` | 产业链闭环/收入成本可解释 | — |
| 5 | 证据核查与分层 | ak-evidence-verification | research/verify.py:21；semantic.py；corroborate.py:59；draft_gate.py:103 | `02-evidence.md`（事实/推断/判断/预测） | 100% 事实挂编号；冲突有结论 | **闸门 A：事实核查确认（人）** |
| 6 | 商业逻辑与观点 | ak-business-analysis | research/analysis.py:97；persistence.py:238 | `04-analysis.md`（核心矛盾+利润分配+反方证据） | 机制三段论闭环；反方证据 ≥1 | 观点方向需用户确认 |
| 7 | 研究稿 | ak-content-orchestrator 汇总 | report 生成（现有脚本/API） | `05-research-report.md` | 可读、可追溯、无未标推断 | **用户审研究稿** |
| 8 | 叙事设计 | ak-storytelling | skills/ak/investigative-storytelling；video/outline.py | `05-narrative.md` | 五幕/信息释放节奏达标 | — |
| 9 | 口播脚本 | ak-scriptwriting | content/stages.py:143,231,249；executor.py:1416 | `06-script.md` | 8s 钩子/每30s新信息/合规 | **闸门 B：口播稿确认（人）** |
| 10 | 视觉规划 | ak-visual-storytelling | media/storyboard.py:1；video/outline.py:490 | `07-visual.md` | 每段落有画面意图+素材需求 | — |
| 11 | 素材采集登记 | ak-visual-storytelling + 现有素材模块 | media/manifest.py；source_register.csv | `assets.csv`（源/授权/hash） | 全部可商用、可追溯 | — |
| 12 | MG 动画脚本 | ak-motion-graphics | video/cards.py:98；chart_shots.py:105；kinetic.py:472；chain.py:167 | `08-graphics.yaml` | 数据锚定、组件可渲染 | — |
| 13 | 分镜 | ak-storyboard | media/storyboard.py:45-96；parse_storyboard_csv | `storyboard.csv` | 校验器 PASS、切点密度在区间 | — |
| 14 | 真人录音/配音 | （人/现有音频链） | video/voiceover.py；align_voiceover.py；voiceover_film.py | `audio/vo.wav` | 与脚本逐句对齐 | **用户录真人** |
| 15 | 渲染合成 | ak-storyboard 下游 | video/render.py:678；media/timeline.py:58；OpenKatana | `final.mp4` | 无渲染错误、时长/画幅正确 | — |
| 16 | 质量检查 | ak-video-qc | video/content_qc.py；render.py:57 QC_THRESHOLDS；asset_audit.py | `qc-report.md` | 五类检查、无红线、≥80 分 | **闸门 C：用户终审** |
| 17 | 发布与复盘 | ak-content-orchestrator | 发布模块（现状见 audit，未真实使用） | 发布记录 + 复盘 | 回填实际反馈 | 用户发布 |

**推进规则**：
- 每个阶段产物必须先落盘（`content/jobs/<job_id>/`）再进下一阶段；**不允许口头通过**；
- 任意阶段 FAIL → 回退到该阶段上游最近一个有验收的产物处，修完重跑本阶段（失败回退表见第 7 节）；
- 三处人工闸门（A 事实核查、B 口播稿、C 终审）**不可跳过、不可 Agent 自批**；
- 每阶段记录：开始/结束时间、模型调用次数与 token、产物 sha256、验收人。

## 4. 判断标准（带阈值）

| 判据 | 通过 | 不通过 |
|---|---|---|
| 阶段产物完整 | 每阶段都有文件+验收记录 | 任一步"跳过/口头通过" |
| 证据闭环 | 事实 100% 挂编号，推断单独标注 | 出现无源事实句 |
| 人工闸门 | 3 处都有签字记录 | 任一缺失 |
| 成本护栏 | 单条 180s 内容模型调用 ≤ 预算上限（默认 ¥3，按实际模型价折算） | 超支未报备 |
| 系统复用 | 不新建素材库/研究引擎/渲染引擎；新代码只是 Skill/接线 | 重复建设 |
| 可复现 | 同输入重跑产出同结构产物 | 依赖未记录的手工步骤 |

## 5. 输出格式

`content/jobs/<job_id>/runbook.md`：

```markdown
# Runbook <job_id>
- 选题：…  平台/时长：…  目标发布：…
- 资源：模型=deepseek-flash（实际调用记录见 model_calls）；素材来源=…；真人出镜=…
## 阶段状态表（17 行：状态=待办/进行中/通过/失败/阻塞，产物路径，验收人，时间）
## 闸门记录（A/B/C：时间、谁、结论、修改要求）
## 成本记录（调用次数/token/费用，按阶段）
## 风险与阻塞（BLOCKED 项 + 原因 + 降级方案）
```

## 6. 质量验收清单

- [ ] 17 个阶段全部有产物与状态
- [ ] 3 处人工闸门有记录
- [ ] 所有事实可回溯、冲突有处理结论
- [ ] 模型调用为真实 deepseek-flash 调用（有 model_calls 证据），无 Mock
- [ ] 素材授权全部可商用、可追溯
- [ ] 没有新建第二套系统/重复模块
- [ ] 失败与回退都有记录
- [ ] 最终成片为可播放 mp4（或 BLOCKED 有明确阻断原因）

## 7. 失败处理

| 阶段失败 | 回退到 | 动作 |
|---|---|---|
| 选题评分 <6 | 停止 | 换选题或补维度后重评 |
| 采集不足 | 阶段 2 | 扩来源策略（换关键词/换数据库/换权威源） |
| 证据无法支撑核心结论 | 阶段 5 或换角度 | 降级结论或换研究路径；不得编证据 |
| 脚本不过闸门 B | 阶段 9 | 按人工意见重写，最多 2 轮 |
| 素材授权缺失 | 阶段 11 | 换可商用素材或降级为信息图；不得先用后补 |
| 渲染失败 | 阶段 13/15 | 按 render 错误码修分镜/素材/时间轴 |
| QC 不过 | 对应阶段 | P0 全修后复审；红线命中不得发布 |
| 模型 API 不可用/额度不足 | 停止该阶段 | 标 BLOCKED，写明确原因，不换模型不 Mock |

## 8. 禁止事项

- 禁止跳过人工闸门、禁止 Agent 自批；
- 禁止为赶交付跳过作品分析/证据核查（用户明令）；
- 禁止为叙事张力造事实、造冲突、造悬念；
- 禁止重复建设素材库/数据库/研究引擎/渲染引擎，禁止为数量加无用 Agent；
- 禁止把未验证能力写成"已完成"；拿不到就标 BLOCKED；
- 禁止用未授权素材；禁止绕过平台限制采集；
- 禁止把巫师财经的单条作品表现当整套方法。

## 9. 与其它 AK Skill 的关系

- 统领全部 11 个技能（见阶段表）；本 Skill 只做编排，不替代执行。
- 现有系统接入：`execution/runtime.py:1107`（租约/断点续跑）、`execution/orchestrator.py`、`config/pipelines.yaml`（3 流水线+闸门）、`config/agent_routing.yaml`（default_deny/10 task_type）、`skills/registry.py`（Skill 注入）、`video/handoff.py:315`、`api/router.py:90-100,112-121`。
- 待扩：12 Skill 组合编排语义（现 10 个 task_type 是固定研究/制作链）；建议用 `research.plan → research.* → content.script → content.visual → content.produce` 承载，不新增 task_type（避免与三处一致校验冲突）。

## 10. 真实案例（可验证）

**案例 1（worked example，repo 真实链路）**：audit 显示 V5.x 真实跑通「真实搜索→真实抓取→证据链入库→报告草稿」与研究/脚本/分镜/渲染/QC 链路，且 2026-11-17 生产任务 `skills/registry.py` 887 次真实 loaded；本 Skill 的 17 阶段表即按这些真实模块 file:line 编排（不是凭 README）。
**案例 2（待 2026-11 测试回填）**：用 case-a/b/c 各跑一遍阶段 1–16，回填 `runbook.md` 实际状态。
- 回填字段：每阶段耗时/token/产物路径/闸门结论/BLOCKED 项

## 11. 证据与局限

- 依据：用户任务书 §10.5/§10.7；audit/capability-status.md、reuse-map.md；E7 品牌与合规。
- 局限：编排语义（12 Skill 串联）现有系统未覆盖，需接线；发布/内容日历模块存在但未真实使用（audit S2/S5）；成本上限为估算值。
- 版本：v1.0.0（2026-11-18）


## V1 增补（2026-12-08）：视觉生产流水线闸门

研究（可截图清单：URL+框选句+证据编号）→ 脚本（单句 ≤20 字）→ 视觉策划（选 A–E + takeaway）→ 分镜（9 项）→ 素材（真实优先，缺口列代码生成清单）→ 动画草稿（机制/数据单镜 3–5s）→ 整片渲染 → QC 10 维（三项否决）→ 发布。
未过 Visual Type 校准与 QC 否决线的镜头不得进入渲染；每次修改保留旧版。
