# Changelog

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [1.1.2] - 2026-12-17

- Windows 和 macOS 共用山景首页、侧栏、营业总览和八个业务页面。支持深色、浅色和日出日落自动切换。
- 恢复斜向扫光、背景展开与分层入场。参数配置可选「跟随系统」「开启」「关闭」。销售趋势、库存与补货预警读取本机账本。
- 快速收银和批量收银同步小票；导入、库存编辑、分析及模型设置保留原生工具。
- 修复 API 输入框相互遮挡。业务参数与模型配置分开显示，长表单可滚动，保存按钮固定在下方。

## [1.1.0] - 2026-12-16

- 新增山景启动页和应用图标。首页可直接收银、查看教程、检查更新或导入数据。
- 支持深色、浅色与自动模式。选定城市后在本机估算日出日落，不需要定位权限。小票配色跟随主题。
- 补货预测按商品滚动比较四种模型，使用提前期预测误差调整安全库存。历史不足时沿用指数平滑。
- 购物篮统计直接计数同单商品对，利用倒排索引减少利润计算时的小票扫描。
- DeepSeek 官方接口兼容旧配置中的 `deepseek-chat`，实际调用 `deepseek-flash`。改善余额不足、限流和输出格式异常的提示。
- 新增日常便利店、周末高峰店、低频长尾店三套模拟 CSV。

## [1.0.8] - 2026-12-01

千斯仓储界面完整重做。

### Changed

- 首页改为开放式数据条 + 墨黑 TODAY FLOW + 纸面 FIELD NOTES；
- 侧栏改为黑色书脊 + 纸面导航 + 英文微标签；
- 全局改为纸墨 / 信号青 / 全直角主题；
- 表头改为墨黑底，状态栏改为工程化细线；
- 加入纸纹网格、等高线、QIANSI 水印与红色印章；
- 收银台改为深色小票 + 信号青结账按钮。

### Added

- 新增 `app/ui/widgets/paper_root.py` 纸面背景；
- 新增 `design/qiansi/ui-review.png` 和 `REVIEW.md` UI 复盘。

## [1.0.7] - 2026-12-01

千斯仓储品牌、方向性购物篮、复杂演示数据与 DeepSeek 联网。

### Added

- 软件显示名改为「千斯仓储 / QIANSI」；
- 千斯仓储纸墨 / 信号青主题：全直角、宋体标题、黑色书脊、深色小票面板；
- 购物篮方向性指标：A→B / B→A 置信度、方向差、确信度、q 值；
- 三件套规则、Top-K、按 lift / 置信度 / 增量毛利 / 方向差排序；
- 复杂小票处理：重复 SKU、退货净数量、折扣价、空订单；
- 商超模拟演示数据：102 SKU / 27,450 小票 / 83,794 明细；
- 「一键清空数据」：只清数据库，不删除 data/sample；
- DeepSeek Search / Fetch：分析报告可直接搜索最近联动消息或抓取 URL；
- 新增 6 个 Search / Fetch 测试，总计 90 passed。

### Changed

- 补货日以打开软件当天为基准；
- 示例数据脚本默认不覆盖已有 data/sample，需要 `--force`。

## [1.0.6] - 2026-11-17

新增 SKU 软删除 / 恢复。

### Added

- 「实时库存」每行增加「删除」按钮；
- 删除后商品从库存、收银台、补货页隐藏；
- 历史销售、库存流水、报表保留；
- 重新保存同一个 SKU 会自动恢复；
- 新增删除/恢复测试，总计 79 passed。

### Changed

- `products` 增加 `is_active` 软删除标记，旧数据库自动迁移；
- 商品列表、收银台、补货页默认只显示未删除商品。

## [1.0.5] - 2026-11-17

收银台手动选择商品改进，新增应用内检查更新。

### Added

- 收银台商品列表增加「操作 / 加入」列；
- 选中商品后点「加入选中商品」即可加入小票，双击仍然可用；
- 首页新增「检查更新」：
  - 查询 GitHub 最新 Release；
  - 比较版本号；
  - 下载当前平台 exe / dmg；
  - 下载完成自动打开安装包。
- 新增 `app/core/updater.py` 与 `tests/test_updater.py`，测试总数 78。

### Changed

- 首页提示显示当前版本号。
- 版本号更新到 v1.0.5。

## [1.0.4] - 2026-11-17

新增收银台、首页指南，修正补货日期基准。

### Added

- 新增「收银台」页：
  - 多次扫码/手输加入同一张小票；
  - 同一 SKU 自动合并数量；
  - 点「结账」生成一个 order_id + 多条 transaction_items；
  - 库存不足整单拒绝，不产生半张订单。
- `realtime.checkout_cart()`：购物车整单事务结账。
- 新增「首页」：
  - 商品数 / 库存总量 / 累计订单 / 库存变动统计；
  - 收银台、实时库存、数据导入快捷入口；
  - 「查看精简版使用指南」弹窗。
- 新增 2 个结账测试、2 个补货日期测试，测试总数 73。

### Changed

- 「实时库存」进价/售价/库存输入框改为空白占位提示，不再写死 0.00。
- 补货建议日以打开软件当天为基准；已过期日期落到今天并标记「需补货（已逾期）」。
- 版本号更新到 v1.0.4。

## [1.0.3] - 2026-11-13

新增实时库存 / 收银辅助与中文空白模板。

### Added

- 新增「实时库存」页：
  - 直接填写商品编号、名称、品类、进价、售价、库存并保存；
  - 表格行内「卖出 1」「补货 1」按钮；
  - 顶部扫码/手输框，支持手动 / 条形码 / NFC 来源；
  - 秒级时间戳变动记录，展示变动量、变动后库存、订单号。
- 新增 `inventory_events` 流水表；实时卖出同时写入
  `transactions` / `transaction_items`，分析页面使用最新营业数据。
- 新增 `app/core/templates.py`：小票 / 库存 / 商品档案三张中文空白
  CSV 模板（UTF-8 BOM，Excel 直接打开）。
- 新增 `app/core/realtime.py`：`save_product` / `record_sale` /
  `record_restock` / `record_sale_by_code` / `register_code_resolver`。
- 数据导入页增加三个模板下载按钮。
- 新增 `tests/test_realtime.py`，测试总数 69。

### Changed

- `products` 表增加 `updated_at`，旧数据库启动时自动迁移。
- 状态栏显示库存流水条数。
- 版本号更新到 v1.0.3。

### Extension

- 条形码 / NFC 通过 `register_code_resolver(source, resolver)` 注册解析器，
  后续接硬件时不需要修改库存或 UI 逻辑。

## [1.0.2] - 2026-11-11

新增第三方 OpenAI 兼容 API，作为 Ollama 本地模型的显式可选替代。

### Added

- `app/llm/client.py` 支持两种模型来源：
  - Ollama 本地模型（默认，数据不出本机）
  - 第三方 OpenAI 兼容 API（DeepSeek / 通义千问 / OpenAI / Moonshot 等）
- 第三方 API 适配：
  - `POST {base_url}/chat/completions`，Bearer Key；
  - JSON 任务使用 `response_format`，不支持时自动去掉重试；
  - 支持 `401/403/429/404/超时/连接失败` 分类提示。
- 「参数配置」页新增模型来源、Base URL、API 模型名、API Key、请求超时、
  「测试连接」按钮和隐私提示。
- 支持环境变量 `SMARTWMS_API_KEY` 覆盖数据库中的 Key。
- `pytest` 新增 8 个第三方 API 用例，总数 61。

### Changed

- 状态栏、报告页、健康检查按当前模型来源显示"本地模型"或"第三方 API"。
- 第三方 API 只接收算法层聚合摘要，不上传原始 CSV / 数据库。
- 版本号更新到 v1.0.2。

### Security

- 默认仍为本地 Ollama，不联网；
- 第三方 API 必须由用户显式切换；
- API Key 可保存在本机 SQLite，也可用环境变量避免落盘。

## [1.0.1] - 2026-11-03

打包版本：源码功能与 1.0.0 一致，新增 Windows exe 与 macOS dmg。

### Added

- PyInstaller 打包配置：`packaging/SmartWMS.spec`、`packaging/build_windows.bat`、`packaging/build_macos.sh`
- 跨平台路径模块 `app/paths.py`：打包后数据库写入用户数据目录，示例数据从 `_MEIPASS` 读取
- 应用图标 `assets/icon.png` / `icon.ico` / `icon.icns`
- GitHub Actions `release-packages` 工作流：在 Windows / macOS runner 上构建并上传 Release 资产
- README 直接下载入口

### Changed

- 数据库默认位置：源码运行仍在 `data/app.db`；安装包改为
  `%LOCALAPPDATA%\SmartWMS\app.db` / `~/Library/Application Support/SmartWMS/app.db`
- matplotlib 缓存改为用户数据目录

### Builds

- `SmartWMS-Windows-x64.exe`（Windows 10/11 x64，单文件）
- `SmartWMS-macOS-arm64.dmg`（Apple Silicon）

## [1.0.0] - 2026-11-03

首个完整版本。五个功能页面全部接线，算法 / 数据 / LLM / 界面均有测试或手工验收覆盖。

### Added

- **数据导入（M1）**：CSV/TXT 编码自动识别（UTF-8 / GBK）、列名同义词映射、
  逐行校验、错误行号提示、原始文件只读；一键载入示例数据。
- **购物篮分析（M3）**：手写 Apriori、支持度 / 置信度 / lift、lift 热力图；
  示例数据 7 组埋入关系全部挖出。
- **补货预测（M4）**：指数平滑、需求波动、安全库存、补货点、剩余天数、
  建议补货日与建议量；紧急行标红。
- **畅销 / 滞销（M5）**：ABC × XYZ 交叉分类、周转天数、四档判定。
- **可视化（M6）**：日销量折线图、销售额 TOP10 柱状图、商品关联热力图。
- **本地 LLM（M7/M8）**：Ollama 原生 `/api/chat`、`format=json`、
  `num_predict` 限长、JSON 容错、超时 / 连接失败 / 模型缺失三层降级。
- **五类报告**：经营周报、滞销归因、陈列建议、换季推荐、热点映射。
- **参数配置（M9）**：补货周期、提前期、服务水平、最小支持度、滞销阈值、
  模型档位；落库并在重启后回填。
- **历史报告（M10）**：报告保存与下拉回看。
- **数据备份（M11）**：`VACUUM INTO` 单文件备份。
- **换季趋势（M12）**：同比、环比、趋势斜率、季节指数、换季推荐。
- **热点映射（M13）**：热点文本 → 品类映射，模型不可用时关键词兜底。
- **测试**：53 个 pytest 用例（算法 16 / 数据层 8 / 导入 11 / 季节 7 / LLM 11）。
- **文档**：需求分析、概要设计、用户手册、测试报告、开发复盘、Release Notes。

### Changed

- 界面统一为低饱和"纸张 + 墨绿"主题，统一状态胶囊、表格、图表样式。
- 分析类操作放入 `QThread`，避免 Apriori / LLM 调用阻塞主线程。
- 主窗口增加数据库规模、模型状态、页面间信号联动。
- `README` 重写为 GitHub 落地页，补充架构、算法、性能与截图。

### Fixed

- 修复大数据量下 Apriori 候选计数过慢的问题（改为枚举篮子内子集）。
- 修复重复导入导致明细膨胀的问题（唯一索引 + 幂等写入）。
- 修复 matplotlib 中文字体与 macOS 只读 HOME 缓存问题。
- 修复 SQLite 缺少统计信息时执行计划退化的问题（自动 `ANALYZE`）。

### Known limitations

- M14 客户画像未实现，需要真实会员 ID 与跨月购买记录。
- 暂未提供手动逐行录入（需求 2.4.3 的另一半）。
- 暂未打包 exe / dmg。
- 示例数据日销量波动较大，XYZ 分类多为 Z；文档中已说明。

[1.0.8]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.8
[1.0.7]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.7
[1.0.6]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.6
[1.0.5]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.5
[1.0.4]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.4
[1.0.3]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.3
[1.0.2]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.2
[1.0.1]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.1
[1.0.0]: https://github.com/SBTstudio/Intelligent_Warehousing/releases/tag/v1.0.0
