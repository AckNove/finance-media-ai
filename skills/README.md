# skills/ — Agent Skills 目录

本目录遵循 [Agent Skills](https://agentskills.io/specification) 开放格式：一个 skill 是一个目录，
目录里至少有一个 `SKILL.md`，开头是 YAML frontmatter（`name`、`description`，可选 `license` 等），
正文是给 Agent 的操作说明。

**不发明新的 Skill 文件格式。** 目录仍遵循开放规范；`registry.yaml` 为运行时增加固定摘要、
来源、版本、任务类型、Agent、依赖和工具权限的机器可读登记。

## 目录结构

```
skills/
├── registry.yaml            # 固定摘要与权限映射
├── ak/                      # AK 自有技能（本仓库原创，随仓库发布）
│   ├── ak-content-orchestrator/SKILL.md   # 12 技能流水线总控（research.plan）
│   ├── ak-topic-research/SKILL.md         # 选题发现与评估（topic.discover）
│   ├── ak-evidence-verification/SKILL.md  # 证据搜集与事实核查（research.extract）
│   ├── ak-industry-research/SKILL.md      # 行业与产业链研究（research.analyze）
│   ├── ak-company-research/SKILL.md       # 企业商业模式与财务（research.analyze）
│   ├── ak-business-analysis/SKILL.md      # 商业逻辑与利润分配（research.analyze）
│   ├── ak-storytelling/SKILL.md           # 财经叙事设计（research.synthesize）
│   ├── ak-scriptwriting/SKILL.md          # 真人口播脚本（content.script）
│   ├── ak-visual-storytelling/SKILL.md    # 视觉叙事规划（content.visual）
│   ├── ak-storyboard/SKILL.md             # 分镜表（content.visual）
│   ├── ak-motion-graphics/SKILL.md        # 商业解释动画规划（content.visual）
│   ├── ak-video-qc/SKILL.md               # 视频质检（content.produce）
│   ├── accessible-explainer/SKILL.md
│   ├── investigative-storytelling/SKILL.md
│   └── ak-signature/SKILL.md
└── vendor/                  # 第三方技能（原样复用，不改写内容）
    └── anthropic/
        ├── pdf/             # Anthropic document-skills · pdf
        ├── xlsx/            # Anthropic document-skills · xlsx
        ├── THIRD_PARTY_NOTICES.md
        └── PROVENANCE.md    # 来源 / 许可证 / commit / 依赖 / 安全边界
```

## 两类技能的边界

| 类型 | 目录 | 谁写的 | 能不能改 |
| --- | --- | --- | --- |
| 自有 | `skills/ak/` | AK 团队 | 可以改，改完要更新本文件的说明 |
| 第三方 | `skills/vendor/` | 上游项目 | **不改内容**；需要改造就在自己的代码里包一层，并保留原许可证 |

## 与 AK Research Hub 的关系

- **Skill 负责"怎么做"**（方法、结构、判据），**Tool 负责"能做"**（真实 I/O）。
- 技能目录本身不执行任何东西；它由 Agent（或人）在写研究笔记 / 写脚本 / 做分镜时读取并遵守。
- 工具侧的落点是 `backend/app/capabilities/tools.py` 的 `ToolRegistry`，与技能目录解耦。
- `backend/app/skills/registry.py` 负责发现、校验和按任务加载 Skill；解析类工具通过
  `ApprovedSources` 再验一次 job 白名单与哈希。加载/工具调用只写状态审计日志，
  不记录输入或凭据。Skill 本身不是模型执行器；真实 Agent 执行仍需后续接入。

## 使用纪律

1. 写脚本前必须先读 `skills/ak/ak-signature/SKILL.md`（风格与合规是硬约束）。
2. 解释复杂机制时读 `skills/ak/accessible-explainer/SKILL.md`。
3. 做深度研究与故事结构时读 `skills/ak/investigative-storytelling/SKILL.md`。
4. 处理 PDF / Excel 文件读 `skills/vendor/anthropic/{pdf,xlsx}/SKILL.md`，但**优先走**
   `backend/app/capabilities/adapters/markitdown_adapter.py` 的统一入口，避免每个脚本各写一套解析。
5. 第三方技能的许可证与来源见 `skills/vendor/anthropic/PROVENANCE.md`；新增第三方技能必须同格式登记。

## AK 内容生产 12 技能（v1.0.0，2026-11 接入）

按《巫师财经内容方法论蒸馏与 AK财经 原创 Skill 构建》任务书落地，12 个技能已登记进
`registry.yaml`（sha256 固定），装载顺序即内容生产链：

`ak-content-orchestrator` → `ak-topic-research` → `ak-evidence-verification` →
`ak-industry-research` → `ak-company-research` → `ak-business-analysis` →
`ak-storytelling` → `ak-scriptwriting` → `ak-visual-storytelling` →
`ak-storyboard` → `ak-motion-graphics` → `ak-video-qc`

- 每个技能都是 11 节硬结构：用途 / 适用与不适用 / 输入要求 / 执行步骤 / 判断阈值 /
  输出格式 / 验收清单 / 失败处理 / 禁止事项 / 上下游关系 / 证据与局限。
- 技能只写"怎么做"与闸门，不替代 `backend/app/execution/` 运行时；真实执行仍走
  Agent + ToolRegistry，人工闸门（事实核查 / 口播稿 / 终审）不因技能存在而取消。
- 分镜 16 列、QC 阈值、镜头密度等数字与 `backend/app/media/storyboard.py`、
  `backend/app/video/render.py`、`backend/app/video/content_qc.py` 契约逐项对齐；
  改代码契约时要同步改对应技能文本，否则校验会不一致。
- 与现有 3 个 AK 技能的分工：`ak-signature` 是全局风格与合规红线，任何脚本仍须先读；
  `accessible-explainer`、`investigative-storytelling` 是解释与调查叙事的能力基座，
  新 12 技能在其上编排，不重复实现其内容。
