# Agent Skills

[首页](../README.md) · [尚待适配或验证的 Skill](../actions/README.md)

每个 Skill 独占一个目录。安装时保留目录内的配套文件。

## code-review · 提交前审查

[英文入口](code-review/SKILL.md) · [中文对照](code-review/SKILL.zh-CN.md) · [许可证](code-review/LICENSE) · [Matt 原版](https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md)

审查 Git 或 SVN 工作副本中的未提交改动。默认按需求审查，也可指定 Ticket。对照本地 `ai-resource/` 文档，分别报告规范、需求和正确性问题。只写审查报告，修复和提交由调用方决定。

默认加载 `SKILL.md`。如需中文版，将中文对照复制为安装目录中的 `SKILL.md`，两种语言选一份即可。


## interrogate · 轻量反例审查

[英文入口](interrogate/SKILL.md) · [中文对照](interrogate/SKILL.zh-CN.md) · [设计参考 Poteto Interrogate](https://github.com/poteto/plugins/blob/main/pstack/skills/interrogate/SKILL.md)

高风险改动完成常规审查和修复后，新开会话，可手动换一个模型。输入 `/interrogate` 审查当前需求，或用 `/interrogate TICKET-003` 指定单票。不要附上第一轮报告。

单模型最多检查三个关键假设，结果只在对话中展示。默认加载英文版，使用中文时把中文文件复制为安装目录中的 `SKILL.md`。

## yz-test-plan · 开发前测试计划

[英文入口](yz-test-plan/SKILL.md) · [中文对照](yz-test-plan/SKILL.zh-CN.md)

根据需求、Spec 或 Ticket 生成 Given / When / Then 用例表，按 UT、CT、E2E 分层，标出优先级、TDD 候选和验收覆盖缺口。仅设计测试计划。

## yz-test-plan-review · 测试计划审查

[英文入口](yz-test-plan-review/SKILL.md) · [中文对照](yz-test-plan-review/SKILL.zh-CN.md)

首次生成或重大修改后，先根据需求独立推导场景，再对照完整计划检查断言、覆盖与可执行性。默认按风险选择 Simple（单人）或 Complex（双人独立审查），支持手动指定。只返回审查结论。
