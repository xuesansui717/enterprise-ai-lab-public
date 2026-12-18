# 飞书连接与交付

## 基本约定

- 应用凭证走环境变量（`FEISHU_APP_ID` / `FEISHU_APP_SECRET`），不写代码、不进对话。
- 区分应用身份与用户身份；写 Base/Sheets 前确认目标应用权限。
- 交付终态以 Base/Sheets **读回**为准，不以接口返回成功为准。

## 读回检查

- 单元格/对象类型（文本、日期、数字、图片、下拉）。
- 日期与整数显示格式。
- 下拉选项校验是否生效。
- 写入后抽样读回关键字段，再标记“生产已验证”。

## 异常处理

- 遇到 `TLS handshake timeout` / `connection reset by peer`：串行重试，重试前重新 list，避免重复写。
- 卡片回调需确认事件订阅、监听进程与真实按钮回写，三者不能互相替代。
- CAPTCHA/滑块由人完成；Agent 只负责检测、暂停与交接。

## 资产

- 现有 company-bots 的飞书能力在外部仓库，登记于 `registry/projects.yml`。
- 新增公共飞书客户端放本目录，并在 `registry/tools.yml` 登记。
