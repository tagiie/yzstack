# 可执行工具

[首页](../README.md)

| 脚本 | 用途 | 如何运行 |
| --- | --- | --- |
| [java_changed.py](java_changed.py) | 按 Git / Gerrit 工作区改动行筛选 Java 静态检查报告 | [环境准备、新老项目命令与局限](../guides/java-local-checks.md) |
| [java_changed_svn.py](java_changed_svn.py) | 按 SVN 本地 BASE 与工作副本差异筛选 Java 静态检查报告 | [预览、运行和排障](../guides/java-local-checks.md) |

按版本管理工具任选一个脚本，单文件即可运行。先加 `--list-only` 预览，去掉该选项后执行增量检查。全量检查用 `--all`。
