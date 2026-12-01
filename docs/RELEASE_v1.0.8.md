# v1.0.8 — 千斯仓储界面重做（深色纸墨）

> 发布日期：2026-12-01
> 把 v1.0.7 的“纸墨青色”继续推进：开放式数据条、墨黑数据面板、宋体大标题、全直角、纸纹网格与导航微标签。

![千斯仓储首页](https://raw.githubusercontent.com/SBTstudio/Intelligent_Warehousing/main/screenshots/20-home-qiansi.png)

![千斯仓储收银台](https://raw.githubusercontent.com/SBTstudio/Intelligent_Warehousing/main/screenshots/21-cashier-qiansi.png)

## 🔍 参考依据

本次配色按终末地官网 v4 的暗色界面校正：

```text
页面底 #191919
面板   #1F1F22
层     #26262A
细线   #35373C / #3C3C3C
正文   #F2F2F2
次级   #A6A6A6
信号   #FFFA00（官网）→ 千斯仓储用武陵青 #14D0D0
```

深色不再用纯黑：底用暖炭黑，面板/线条/正文分三层灰阶，
信号色只做填充与焦点；背景加入颗粒、细网格、微光和等高线。

## ✨ 本版本重点

### 1. 首页重做

- 去掉四张等宽统计卡，改为开放式数据条；
- 主标题改为宋体「今日营业」；
- 增加墨黑 `TODAY FLOW` 面板；
- 右侧增加纸面 `FIELD NOTES / 运营备忘`；
- 加入 QIANSI 水印、红色「千」印章、颗粒纸纹、细网格、微光晕和低对比等高线。

### 2. 侧栏与导航

- 左侧 54px 黑色书脊，竖排「千斯 / 仓储终端」；
- 纸面导航，每项编号 + 中文 + 英文微标签；
- 当前页用信号青整块标记；
- 底部红色印章。

### 3. 全局主题

- 深色纸墨：`#191919` 底、`#1F1F22` 面板、`#F2F2F2` 正文、`#14D0D0` 信号；
- 纸面青字使用 `#006A6A`，保证对比度；
- 全直角，不使用大圆角；
- 深色下不再用死黑：暖炭黑底 + 灰阶分层；
- 表头改为墨黑底 + 奶油字；
- 状态栏改为工程化细线；
- 字体：宋体标题、DIN 数字、Menlo 微标签。

### 4. 收银台

- 商品列表与深色小票并列；
- 当前小票使用墨黑面板 + 信号青顶部线；
- 结账按钮改为信号青填充 + 墨字；
- 合计使用窄体大数字。

### 5. 页面细节

- 所有功能页继承新的标题区：`QIANSI / WAREHOUSE TERMINAL` 微标签 + 宋体标题 + 信号青短线；
- 设置、实时库存、导入、购物篮、补货、报告统一纸张与墨线；
- 保留原有功能与布局，不改变数据逻辑。

## 📦 下载

| 平台 | 文件 | 说明 |
|---|---|---|
| Windows 10/11 x64 | `SmartWMS-Windows-x64.exe` | 免安装单文件 |
| macOS Apple Silicon | `SmartWMS-macOS-arm64.dmg` | 打开后拖进 Applications |

安装包文件名仍为 `SmartWMS`，应用内显示名为 **千斯仓储 / QIANSI**；数据目录保持 `SmartWMS`，升级不会丢失数据库。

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
- GitHub Actions：Python 3.10 / 3.12 均通过
- Windows / macOS 安装包由 Actions 构建并上传

## ⚠️ 说明

- 这是千斯仓储主题的第一版完整 Qt 落地，后续还会继续调整质感和动效；
- 安装包未做商业代码签名，首次打开有系统提示；
- macOS dmg 为 Apple Silicon（arm64）版本；
- 数据目录和安装包文件名保留 `SmartWMS`。

## 📚 相关链接

- [README](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/README.md)
- [UI 复盘](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/design/qiansi/REVIEW.md)
- [千斯仓储设计规范](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/design/qiansi/SPEC_QIANSI.md)
- [CHANGELOG](https://github.com/SBTstudio/Intelligent_Warehousing/blob/main/CHANGELOG.md)
