# MCP 候选能力清单

> 第一阶段只做梳理，不实现。更新日期：2026-11-27。

| 候选能力 | 类型 | 底层依赖 | 风险 | 备注 |
| --- | --- | --- | --- | --- |
| pg-readonly-query | 只读 | PostgreSQL | 低 | schema 白名单、超时、行数上限 |
| feishu-base-read | 只读 | 飞书 | 低 | Base/Sheets 读回，供验收复用 |
| purchase-progress-preview | 写（预览→确认→回写） | company-bots | 中 | 沿用 owner-scoped 预览/确认 |
| knowledge-search | 只读 | Hermes 小智 | 低 | 企业知识检索 |
| logistics-track-refresh | 写（受限） | 物流发货 | 中 | 含 CAPTCHA 人工交接 |
| lingxing-read | 只读 | 领星 ERP | 待评估 | 接入方式未确认，暂不实现 |

## 优先级建议

先做 `pg-readonly-query` 与 `feishu-base-read`，因为研究、验收都依赖它们；写能力等业务验收流程稳定后再做。
