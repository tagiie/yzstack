# yzstack

个人 AI 研发工作流。需要做事时查指南和工具，想回顾判断依据时看笔记。

| 我想做什么 | 从这里开始 | 这里放什么 |
| --- | --- | --- |
| 看下一步做什么 | [行动清单](actions/README.md) | 按 P0、P1 排序的待办与验证任务 |
| 跑一遍开发流程 | [从需求到验收](guides/development-workflow.md) | 各阶段的做法、产物和验收方式 |
| 配置 Java 检查 | [Java 本地静态检查](guides/java-local-checks.md) | 操作命令、适用条件和限制 |
| 回顾学到了什么 | [学习笔记](notes/README.md) | 阅读心得、实践反思和决策依据 |
| 给 Agent 装 Skill | [Skill 目录](skills/README.md) | 可加载的指令、中文对照和许可 |
| 直接运行脚本 | [工具目录](tools/README.md) | 脚本源码和用法入口 |

## 新内容放哪里

以一次代码审查为例，审查指令放在 `skills/`，何时调用写在 `guides/`，还要验证的效果记在 `actions/`。试完后的经验写进 `notes/`。能独立运行的脚本放在 `tools/`。

同一件事只在一个地方维护，其他页面用链接引用。
