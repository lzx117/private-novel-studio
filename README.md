# Private Novel Studio

一个由作者掌舵、AI 智能体协作的中文长篇小说工作室。套件包含总编辑、策划、执笔、
记忆、审稿和调研六个 Skills，以及文件化 Canon、动态上下文、人工确认门禁和归档工具。

## 安装

需要 Git、Python 3.10+ 和可读取仓库级 `.agents/skills/` 的智能体环境。

```powershell
git clone <YOUR_REPOSITORY_URL> private-novel-studio
cd private-novel-studio
python -m pip install -r requirements.txt
```

在仓库根目录启动智能体，然后说：

```text
使用 $novel-studio，帮我创建一部新小说，并先完成新书访谈。
```

也可以先创建作品骨架：

```powershell
python studio/scripts/init_project.py my-novel --title "作品名" --genre "题材"
```

## 工作方式

章节流程为：

```text
规划 -> 批准任务卡 -> 构建上下文 -> 起草 -> 审稿 -> 批准正文 -> 批准 Canon -> 归档
```

只有 `novel-studio` 默认隐式触发；五个专项技能由它按需调度。未经作者批准，草稿不会
更新 Canon，未批准章节也不会进入正式正文或检索索引。

详细设计见 [架构说明](docs/architecture.md)，具体操作见 [使用指南](docs/user-guide.md)。

## 验证

```powershell
python -m unittest discover -s studio/tests -v
python studio/scripts/validate_project.py --workspace .
```

## 隐私与来源

- `projects/*` 默认被 Git 忽略，防止小说正文、Canon 和作者审美资料意外上传。
- 仓库不包含任何示例小说或私人作品数据。
- 第三方源码不进入运行时；设计来源与许可证审计记录在
  [第三方来源说明](docs/third-party-sources.md)。
- 第一版使用结构化文件和关键词检索，达到长篇阈值后再评测混合 RAG。
