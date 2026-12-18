# 定时任务与自动化

## 规则

- 同一数据域只保留一个 writer，避免重叠写。
- 任务必须有健康检查与失败告警方式。
- 状态区分：已部署（timer/service 存在且启用）与 生产已验证（产出读回合理）。
- 新增任务登记到 `registry/jobs.yml`；删除或停用需记录原因。

## 既有任务（外部系统，登记引用）

- `company-bots-purchase-urge-scan.timer`
- `company-bots-production-risk-scan.timer`
- `company-bots-sheet-sync.service`（oneshot）
- `company-bots-supervisor-daily.timer`
- `company-bots-usage-dashboard-sync.timer`
- 物流发货同步（含珩远 T6 CAPTCHA 人工恢复环节）

详细状态以 `registry/jobs.yml` 与生产巡检为准。
