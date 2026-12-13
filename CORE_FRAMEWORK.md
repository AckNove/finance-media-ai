# CORE_FRAMEWORK.md — 仓库保留范围（2026-12-13 清理后）

本仓库现在只保留 **AK财经内容生产框架**：研究/证据/脚本 → 分镜/素材 → 渲染/混音 → QC/交付 的代码与配置。
历史成片、实验工程、第三方仓库内容已移出仓库（隔离区可回滚）。

## 保留

| 目录 | 作用 |
| --- | --- |
| `backend/` | 内容生产平台核心（ORM/API/任务运行时/证据链/渲染调度） |
| `skills/ak/` | 13 个 AK 核心 skill（business-analysis … video-qc）+ accessible-explainer / investigative-storytelling |
| `docs/` | 品牌、内容策略、研究库、交付报告 |
| `config/`、`prompts/`、`agents/` | 运行配置、提示词、Agent 协议 |
| `data/finance_media.db` | 受保护的真实开发库（只读复核） |
| `tests/` | 回归与权限一致性测试 |
| `web/`、`video_engine/`、`scripts/` | 工作台入口、视频引擎、运维脚本 |
| `tools/ffmpeg`（文档） | 外部工具说明 |
| 根文件 | `README / AGENTS / PROJECT_STATE / DECISION_LOG / TASK_BACKLOG / KNOWN_ISSUES / pyproject / requirements` |

## 已移出仓库（隔离区）

`D:\finance-media-ai_quarantine_20261213\`

- `content/`：12 个历史任务、22.7GB 成片/素材/中间产物
- `akv5/`、`aknext/`、`aknext_v2/`、`aknext_v3/`、`akv5_ws/`：实验工程与第三方接入试验
- `skills/vendor/`：第三方 skill 原文
- `models/`、`logs/`

## 回滚方式

- 单文件：`git checkout <commit> -- <path>`（历史提交仍在）
- 整目录：从隔离区移回，或 `git revert` 本次清理提交

## 运行

```powershell
cd D:\finance-media-ai
.\.venv\Scripts\python -m pytest -q          # 回归
.\.venv\Scripts\python -m backend.scripts.run_api   # 工作台 API（如有）
```

> 注意：远端仓库 **HEAD 已干净**，但 Git 历史仍保留被删除文件的旧版本。若要“连历史一起清空”，需要 orphan 分支强推或新建仓库（需单独确认）。
