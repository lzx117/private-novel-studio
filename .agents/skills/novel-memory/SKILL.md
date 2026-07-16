---
name: novel-memory
description: 小说连续性与归档专项技能。仅在总编辑调度或用户明确要求上下文、人物状态、时间线、伏笔、Canon、章节摘要、状态差异、检索或归档时使用。生成上下文包和 Canon 变更提案，仅在作者批准后应用并归档。
---

# 小说记忆与连续性

使用 PyYAML 与本仓库 `studio/scripts/` 中的辅助脚本。

文件是持久记忆；上下文窗口是工作台；检索是找材料的工具。三者职责不能混淆。

## Canon

`canon/` 保存当前正式事实，使用稳定实体 ID。`state/deltas/` 保存每章变化历史。
Canon 是索引，不替代批准正文；两者冲突时停止归档并请求裁决。

不要删除旧事实来“清理记忆”。状态变化写入 delta，并更新 Canon 当前值；版本历史由
delta 和版本控制保留。

## 写前上下文

运行：

```powershell
python studio/scripts/build_context.py projects/<book-id> NNN
```

上下文包优先包含作品配置、审美档案、任务卡、当前状态、上一章摘要、相关人物、
有效伏笔、近期时间线、世界规则和可选检索结果。关键事实必须能追溯到文件。

## 章后提案

正文完成并审稿后，使用 `studio/templates/canon-delta.yaml` 生成
`state/deltas/chapter-NNN.yaml`，记录：

- 新事实；
- 人物、关系和位置变化；
- 时间线事件；
- 伏笔变化；
- 未解决问题；
- 需要作者裁决的冲突。

提案不是 Canon。作者未批准时不得应用。

## 归档

作者批准正文与 delta 后：

1. 把批准变化应用到 Canon。
2. 将 delta 的 `approval.status` 设为 `approved`。
3. 填写 `approved_by`，并设置 `canon_updates_applied: true`。
4. 运行 `archive_chapter.py`。
5. 运行 `validate_project.py`。

归档脚本只提升正文和状态，不替模型判断如何合并复杂 Canon。

## 检索

第一版使用实体、章节、关键词和摘要。只有达到 30 个批准章节、约 15 万字，或召回
测试下降时才评测向量 RAG。检索结果不得自动写入 Canon。

## 禁止

- 不自动捕获聊天内容为 Canon。
- 不归档未批准草稿。
- 不用语义相似替代精确事实核查。
- 不执行第三方 OpenViking 或 OpenClaw 脚本。
