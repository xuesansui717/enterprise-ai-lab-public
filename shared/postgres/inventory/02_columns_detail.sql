-- 只读盘点：指定 schema 的字段明细（使用前替换 :target_schema）
SELECT
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = :'target_schema'
ORDER BY table_name, ordinal_position;
