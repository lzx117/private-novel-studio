# 使用指南

## 开新书

1. 运行 `init_project.py` 创建作品目录。
2. 与 `$novel-studio` 完成新书访谈。
3. 提供喜欢和不喜欢的样文及批注，批准 `style-profile.md`。
4. 批准人物、世界规则和总纲后再规划章节。

## 写一章

1. 与总编辑选择章节方向。
2. 批准 `outline/chapter-briefs/chapter-NNN.yaml`。
3. 生成 `state/context-packets/chapter-NNN.md`。
4. 将正文写入 `manuscript/drafts/chapter-NNN.md`。
5. 将审稿写入 `reviews/chapter-NNN.md`。
6. 将状态变化提案写入 `state/deltas/chapter-NNN.yaml`。
7. 批准正文和 Canon 变化后归档。

## 归档

确认 Canon 已按批准的 delta 更新，并在 delta 中设置：

```yaml
approval:
  status: approved
canon_updates_applied: true
```

然后运行：

```powershell
python studio/scripts/archive_chapter.py projects/<book-id> NNN --approved-by "作者"
```

## 修改已批准章节

不要直接覆盖 `manuscript/approved/`。复制到 drafts，创建新审稿与 delta，重新走
确认和归档流程。若改动影响后续章节，先由 `novel-planner` 生成影响报告。

