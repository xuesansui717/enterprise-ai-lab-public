# 企业 MCP 能力

把数据访问与业务系统操作封装为标准 MCP 工具，供 Codex / WorkBuddy / Hermes 复用。

## 阶段约定

- 第一阶段只做候选清单（`candidates.md`），不实现、不部署。
- 每个候选注明：能力、底层依赖、只读 or 写、风险等级。
- 写操作必须内置预览 → 确认 → 回写 → 读回。
- 落地后登记到 `registry/mcp.yml`，并补验收案例到 `evals/`。
