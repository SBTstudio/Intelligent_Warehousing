# v1.0.7 — 千斯仓储 + 深度分析 + DeepSeek 联网

> 发布日期：2026-12-01
> 新品牌、新界面方向、更深入的购物篮分析、复杂小票演示数据，以及 DeepSeek Search / Fetch。

![千斯仓储](https://raw.githubusercontent.com/SBTstudio/Intelligent_Warehousing/main/screenshots/20-home-qiansi.png)

## ✨ 本版本重点

### 1. 新品牌：千斯仓储

- 软件显示名改为 **千斯仓储 / QIANSI**；
- 侧栏改为黑色书脊 + 纸面导航；
- 全局主题改为奶油纸底、墨黑文字、信号青、全直角；
- 标题使用宋体，数字使用等宽/窄体；
- 内部数据目录仍保留 `SmartWMS`，升级不会丢原有数据库。

### 2. 购物篮分析升级

- 支持度、置信度、提升度的解释；
- **方向性指标**：A→B 置信度、B→A 置信度、方向差；
- 确信度、q 值、共现次数；
- 支持三件套（`A+B → C`）；
- Top-K 截断，可按 lift / 置信度 / 增量毛利 / 方向差排序；
- 利润权重：计算后件商品在前件小票中的实际毛利与增量毛利；
- 复杂小票处理：重复 SKU 合并、退货/负数量按净数量、折扣成交价、空订单过滤。

### 3. 复杂演示数据

`data/sample/` 已替换为商超模拟数据：

- 102 个 SKU；
- 27,450 张小票；
- 83,794 条销售明细；
- 约 183 天。

「数据导入」页新增「一键清空数据」：

- 清空商品、销售、库存、流水、报告；
- 保留参数配置；
- **不会删除 `data/sample` 下的演示 CSV**；
- 清空后可以重新「一键载入示例数据」。

### 4. DeepSeek Search / Fetch

「分析报告」→「热点映射」现在可以直接搜索最近联动消息：

- 输入关键词 → 调用 DeepSeek Search；
- 输入 URL → 调用 DeepSeek Fetch；
- 搜索结果带标题、来源、时间、链接和摘要；
- 生成报告时自动附上来源链接；
- 未配置 DeepSeek / 关闭联网搜索时，自动回退到浏览器搜索。

在「参数配置」中启用：

```text
Base URL: https://api.deepseek.com/v1
模型名:   deepseek-flash
☑ 启用 DeepSeek 联网搜索
```

### 5. 其他

- 应用内检查更新继续可用；
- SKU 软删除 / 恢复；
- 补货日期以打开当天为基准；
- 演示数据生成脚本默认不覆盖现有 `data/sample`，需要 `--force`。

## 📦 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `SmartWMS-Windows-x64.exe` | 免安装单文件 |
| macOS Apple Silicon | `SmartWMS-macOS-arm64.dmg` | 打开后拖进 Applications |

安装包文件名暂时保留 `SmartWMS`，但应用内显示名为 **千斯仓储 / QIANSI**。

### Windows

1. 双击 `SmartWMS-Windows-x64.exe`；
2. SmartScreen 提示时选择「更多信息 → 仍要运行」；
3. 数据保存在 `%LOCALAPPDATA%\SmartWMS\app.db`。

### macOS

1. 双击 dmg，把 App 拖进 `Applications`；
2. 首次打开若提示无法验证开发者，右键 App →「打开」，或执行：

```bash
xattr -dr com.apple.quarantine /Applications/SmartWMS.app
open /Applications/SmartWMS.app
```

3. 数据保存在 `~/Library/Application Support/SmartWMS/app.db`。

## ✅ 验证

- `pytest`：**90 passed**
- 新增方向性购物篮、三件套、利润权重、复杂小票测试；
- 新增 DeepSeek Search / Fetch 测试；
- GitHub Actions：Python 3.10 / 3.12 均通过；
- Windows / macOS 安装包由 Actions 构建并上传。

## ⚠️ 说明

- 千斯仓储主题是第一版 Qt 落地，部分页面仍会继续优化；
- DeepSeek 联网搜索需要第三方 API Key，只发送搜索词 / URL，不发送本地销售数据；
- 安装包未做商业代码签名，首次打开有系统提示；
- macOS dmg 为 Apple Silicon（arm64）版本；
- 数据目录和安装包文件名保留 `SmartWMS`，避免升级丢数据。

## 📚 相关链接

- [README](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/README.md)
- [用户手册](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/docs/用户手册.md)
- [千斯仓储设计规范](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/design/qiansi/SPEC_QIANSI.md)
- [CHANGELOG](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/CHANGELOG.md)
