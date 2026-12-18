# PostgreSQL 只读探索

## 安全前提

1. 使用公司授权的**只读账号**；权限由 DBA 在数据库侧限制，提示词不是安全边界。
2. 账号只授予目标库 `CONNECT`、目标 schema `USAGE` 与 `SELECT`；禁止 INSERT/UPDATE/DELETE/DDL。
3. 会话级保护（写入 `.env` 或在连接后执行）：

```sql
SET statement_timeout = '15s';
SET idle_in_transaction_session_timeout = '30s';
SET default_transaction_read_only = on;
```

4. 单次查询返回行数建议上限 5000；导出明细只进 `workspace/`，不入 Git。
5. 禁止 `COPY`、`pg_dump`、`dblink`、`pg_sleep`、长事务与跨库写入。
6. 只读账号开通 SQL 由 DBA 执行，示例：

```sql
-- 由 DBA 审核执行，不在本仓库自动运行
CREATE ROLE ai_readonly LOGIN PASSWORD '<由 DBA 设置>';
GRANT CONNECT ON DATABASE <db> TO ai_readonly;
GRANT USAGE ON SCHEMA <schema> TO ai_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA <schema> TO ai_readonly;
ALTER DEFAULT PRIVILEGES IN SCHEMA <schema> GRANT SELECT ON TABLES TO ai_readonly;
```

## 目录

- `inventory/`：schema / 表 / 字段盘点 SQL。
- `queries/`：按业务域或指标沉淀的只读查询。

## 连接约定

- 变量名见根目录 `.env.example`（`PGHOST`、`PGDATABASE`、`PGUSER` 等）。
- 不在命令行参数、日志或对话中输出密码。
- 查询结果记录：库/实例、schema、日期、SQL 文件、行数、异常。
