## 千斯仓储 v1.1.0 · 昼夜主题与多模型补货

![千斯仓储启动页](https://raw.githubusercontent.com/SBTstudio/Intelligent_Warehousing/v1.1.0/screenshots/110-home.png)

### 下载与升级

- **Windows 10/11 x64**　下载 `SmartWMS-Windows-x64.exe` 后直接运行。
- **Mac 搭载 Apple 芯片**　打开 `SmartWMS-macOS-arm64.dmg`，将应用拖入「应用程序」。此版本未做 Apple 公证。
- 升级前请退出旧版并备份数据库。沿用原有 SmartWMS 数据目录，无需重新导入。

### 更新内容

- 新增山景启动页和应用图标。首页可直接收银、查看教程、检查更新或导入数据。
- 支持深色、浅色与自动模式。选定城市后在本机估算日出日落，不需要定位权限。小票配色跟随主题。
- 补货预测按商品滚动比较四种模型，使用提前期预测误差调整安全库存。历史不足时沿用指数平滑。
- 购物篮统计直接计数同单商品对，利用倒排索引减少利润计算时的小票扫描。
- DeepSeek 官方接口兼容旧配置中的 `deepseek-chat`，实际调用 `deepseek-flash`。改善余额不足、限流和输出格式异常的提示。
- 新增日常便利店、周末高峰店、低频长尾店三套模拟 CSV。

[使用说明与源码](https://github.com/SBTstudio/Intelligent_Warehousing/tree/v1.1.0#快速开始)
