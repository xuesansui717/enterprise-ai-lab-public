# 只读查询库

按 `<域>_<主题>.sql` 命名，例如 `procurement_delivery_delay.sql`。

每个 SQL 文件头部注明：业务问题、目标库/schema、依赖的表、预期输出、最后验证日期。
查询必须显式 `LIMIT`，禁止写操作。
