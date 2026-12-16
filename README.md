<div align="center">

# 千斯仓储

**把收银小票、实时库存和商品关系，变成能直接执行的补货、陈列和经营建议**

基于 PySide6 + SQLite + 本地 Ollama / 第三方 OpenAI 兼容 API 的智能仓储桌面应用

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-6.6%2B-41CD52?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-local%20LLM-111111)
![API](https://img.shields.io/badge/OpenAI-compatible-412991)
![DeepSeek](https://img.shields.io/badge/DeepSeek-Search%20%2F%20Fetch-4D6BFE)
![Tests](https://img.shields.io/badge/tests-103%20passed-brightgreen)
[![Actions](https://github.com/SBTstudio/Intelligent_Warehousing/actions/workflows/tests.yml/badge.svg)](https://github.com/SBTstudio/Intelligent_Warehousing/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/SBTstudio/Intelligent_Warehousing)](https://github.com/SBTstudio/Intelligent_Warehousing/releases/latest)
![License](https://img.shields.io/badge/license-MIT-blue)

[功能](#功能一览) · [截图](#界面预览) · [快速开始](#快速开始) · [算法](#核心算法) · [DeepSeek](#deepseek-联网搜索) · [文档](#文档) · [发布说明](docs/RELEASE_v1.1.2.md)

</div>

![千斯仓储](screenshots/111-home.png)

---

## 直接下载

[查看最新发布说明](https://github.com/SBTstudio/Intelligent_Warehousing/releases/latest) · [版本记录](CHANGELOG.md)

**v1.1.2** Windows 和 macOS 共用本地 Qt WebEngine 界面，保留原生编辑、导入和模型配置工具。点「快速收银」直接开单，点「进入工作台」查看经营数据。右上角可选深色、浅色或自动模式，自动模式按所选城市离线估算日出和日落。


| 平台 | 安装包 | 说明 |
|---|---|---|
| **Windows 10/11 x64** | [SmartWMS-Windows-x64.exe](https://github.com/SBTstudio/Intelligent_Warehousing/releases/latest/download/SmartWMS-Windows-x64.exe) | 免安装单文件 |
| **macOS Apple Silicon** | [SmartWMS-macOS-arm64.dmg](https://github.com/SBTstudio/Intelligent_Warehousing/releases/latest/download/SmartWMS-macOS-arm64.dmg) | 打开后拖进 Applications |

安装包内置演示数据，首次打开进入「导入数据」，点「一键载入示例数据」即可。

> 安装包文件名仍保留 `SmartWMS`，应用内显示名为 **千斯仓储 / QIANSI**；
> 数据目录也继续使用 `SmartWMS`，升级不会丢失原有数据库。

安装包未做商业代码签名，Windows SmartScreen / macOS Gatekeeper 可能提示“未知开发者”：

- Windows：更多信息 → 仍要运行；
- macOS：右键 App → 打开，或执行：

```bash
xattr -dr com.apple.quarantine /Applications/SmartWMS.app
```

---

## 这是什么

千斯仓储是面向社区超市、便利店和小型零售店的桌面仓储系统。

它不只做事后分析，也能在营业过程中当收银机的补充：

- **收银台**：多次扫码 / 手输加入同一张小票，结账生成完整订单；
- **实时库存**：商品建档、卖出、补货、删除 SKU、秒级库存流水；
- **复杂小票**：重复 SKU 合并、退货净数量、折扣成交价、空订单过滤；
- **购物篮分析**：方向性置信度、三件套、Top-K、利润权重、q 值；
- **补货预测**：安全库存、补货点、建议补货日/量；
- **畅销滞销**：ABC × XYZ、周转天数；
- **分析报告**：经营周报、滞销归因、陈列建议、换季推荐、热点映射；
- **DeepSeek 联网**：直接 Search / Fetch 最近联动消息，生成带来源的报告。

默认使用本机 **Ollama**；也可以在「参数配置」里切换到 **DeepSeek / 通义千问 / OpenAI 等 OpenAI 兼容 API**。
模型只负责表达，不负责计算；模型不可用时自动降级为模板报告。

> 默认全部数据留在本机。第三方 API 是显式可选项，只发送聚合摘要；
> 只有点击「搜索最近联动消息」时，才把搜索词 / URL 发送到 DeepSeek。

---

## 功能一览

| 模块 | 能力 |
|---|---|
| **首页** | 今日营业、开放式数据条、墨黑 TODAY FLOW、运营备忘、检查更新 |
| **收银台** | 多商品购物车、同 SKU 合并、整单结账、跟随主题的小票面板 |
| **数据导入** | CSV/TXT 编码识别、中文列名映射、逐行校验、错误行号、中文模板下载 |
| **实时库存** | 商品建档/编辑、卖出 -1、补货 +N、删除/恢复 SKU、库存流水 |
| **购物篮分析** | 支持度 / 置信度 / 提升度、A→B 与 B→A 方向、三件套、Top-K、利润权重 |
| **库存与补货** | 四模型滚动回测、安全库存 SS、补货点 ROP、建议补货日/量、ABC × XYZ |
| **分析报告** | 经营周报、滞销归因、陈列建议、换季推荐、热点映射 |
| **DeepSeek 联网** | Search 最近联动消息、Fetch 网页正文、来源链接 |
| **应用内更新** | 检查 GitHub Release、下载当前平台安装包并打开 |
| **数据管理** | 7 张表、WAL、幂等导入、ANALYZE、备份、一键清空（保留演示 CSV） |

### 三个不妥协的设计

1. **算法层不碰界面**：`app/core/` 不导入 PySide6，可脱离 GUI 跑测试和压测。
2. **数字不由模型算**：LLM 只拿聚合摘要写文字，避免小模型算错小数。
3. **失败可解释**：文件脏、模型没装、API 限流、搜索失败，都有明确提示和降级路径。

---

## 界面预览

### 营业总览 · 展示实际销售与补货预警

![营业总览](screenshots/111-0.png)

### 浅色首页 · 日出日落自动切换

![首页](screenshots/111-day.png)

### 收银台：商品列表与浅色小票

![收银台](screenshots/111-sale.png)

| 实时库存 | 数据导入 |
|---|---|
| ![实时库存](screenshots/111-3.png) | ![数据导入](screenshots/111-2.png) |

| 购物篮分析 | 库存与补货 |
|---|---|
| ![购物篮分析](screenshots/111-4.png) | ![库存与补货](screenshots/111-5.png) |

| 分析报告 | 参数配置 |
|---|---|
| ![分析报告](screenshots/111-6.png) | ![参数配置](screenshots/111-7.png) |

---

### API 配置

打开「参数配置 → 配置 API → 模型与 API」，在模型来源中选择第三方服务。保存按钮固定在下方，较长的表单可以滚动。默认仍使用本地 Ollama。

![第三方服务配置](screenshots/111-api.png)

## 快速开始

### 源码运行

```bash
git clone https://github.com/SBTstudio/Intelligent_Warehousing.git
cd Intelligent_Warehousing

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py
```

Windows 也可以直接双击 `安装环境.bat`，再双击 `run.bat`。

### 第一次使用

1. 打开「数据导入」，点「一键载入示例数据」；
2. 或在「实时库存」手动录入商品；
3. 打开「收银台」，把商品加入小票，点「结账」；
4. 到「购物篮分析」「库存与补货」「分析报告」查看结果。

---

## 使用流程

```text
数据导入 / 商品建档
        │
        ▼
     收银台 ──► 一张小票 / 多商品 / 整单结账
        │
        ├──► 实时库存（卖出、补货、删除、流水）
        │
        ├──► 购物篮分析（方向、三件套、Top-K、利润）
        │
        ├──► 库存与补货（安全库存、ROP、建议补货日）
        │
        └──► 分析报告（Ollama / 第三方 API / DeepSeek 联网）
```

### 中文模板

「数据导入」提供三张 UTF-8 BOM 中文空白模板：

```text
小票模板：订单号,商品编号,商品名称,数量,交易时间,单价
库存模板：商品编号,商品名称,库存数量,进货成本,快照时间
商品档案：商品编号,商品名称,品类,进货成本,零售价格
```

Excel 直接打开不乱码，填好后导回软件即可。

### 一键清空

「数据导入」→「一键清空数据」：

- 清空商品、销售、库存、库存流水、历史报告；
- 保留参数配置；
- **不会删除 `data/sample` 下的演示 CSV**；
- 清空后可以重新载入示例数据。

---

## 核心算法

### 购物篮：支持度 / 置信度 / 提升度

```text
support(A,B)    = 同时含 A、B 的小票数 / 总小票数
confidence(A→B) = 同时含 A、B 的小票数 / 含 A 的小票数
lift(A,B)       = confidence(A→B) / support(B)
```

- **支持度**：组合常不常见，对称；
- **置信度**：买 A 的人有多大比例买 B，有方向；
- **提升度**：比普通人买 B 的概率高多少倍，对称；
- **方向差**：`confidence(A→B) - confidence(B→A)`，判断谁带动谁；
- **确信度**：Conviction；
- **增量毛利**：后件在前件小票中的实际毛利 − 独立基准毛利；
- **q 值**：BH-FDR 多重检验校正。

### 三件套 + Top-K

- `max_len=3` 支持 `A+B → C`；
- Top-K 可按 lift / A→B 置信度 / 增量毛利 / 方向差排序；
- 最小共现次数过滤小样本假规则。

### 复杂小票

`build_basket_profiles()` 会处理：

- 同订单多行、同 SKU 重复行；
- 退货 / 负数量按净数量冲减；
- 折扣成交价；
- 净数量 ≤ 0 的商品不进入篮子；
- 空订单、空 SKU 跳过。

### 补货

按 SKU 比较指数平滑、加权移动平均、周周期 Holt-Winters 与 Croston-SBA。每轮只使用预测日前的历史，以提前期累计需求的均方根误差选模。风险估计取回测误差和历史波动折算值的均方根。训练不足两周或回测起点少于 7 个时，采用指数平滑及历史波动。

[日常便利店](data/sample/steady) · [周末高峰店](data/sample/weekend) · [低频长尾店](data/sample/sparse) 三组独立模拟数据可用于演示。建议在独立测试库中试用。源码运行时可设置环境变量 `QIANSI_DEMO=weekend`，进入数据导入页载入对应示例。

```text
安全库存 SS = 非负服务系数 × 提前期风险估计
补货点 ROP = 提前期预测需求 + SS
建议补货量 = 覆盖（提前期 + 补货周期）的需求 + SS − 现有库存
```

补货日以打开软件当天为基准；算到过去的日期会落到今天并标记「需补货（已逾期）」。

---

## DeepSeek 联网搜索

「参数配置」→ 第三方 API：

```text
Base URL: https://api.deepseek.com/v1
模型名:   deepseek-flash
API Key:  sk-...
☑ 启用 DeepSeek 联网搜索
```

「分析报告」→「热点映射」：

- 输入关键词 → 调用 DeepSeek Search；
- 输入网页 URL → 调用 DeepSeek Fetch；
- 结果填入文本框，点「生成报告」做品类映射；
- 报告末尾附搜索来源链接；
- 未配置 DeepSeek 时自动回退浏览器搜索。

接口：

```text
POST https://api.deepseek.com/v1/tools/search
POST https://api.deepseek.com/v1/tools/fetch
```

只发送搜索词 / URL，不上传本地销售数据。

---

## 项目结构

```text
Intelligent_Warehousing/
├── main.py                    程序入口
├── app/
│   ├── branding.py            千斯仓储品牌名 / 版本
│   ├── version.py
│   ├── core/                  算法层（不依赖 PySide6）
│   │   ├── basket.py          Apriori / 方向性 / 三件套 / Top-K / 利润
│   │   ├── replenish.py       安全库存 / ROP / 补货日
│   │   ├── classify.py        ABC × XYZ
│   │   ├── seasonal.py        同比 / 环比 / 季节指数
│   │   ├── ingest.py          编码 / 列名 / 校验
│   │   ├── templates.py       中文空白模板
│   │   └── realtime.py        收银 / 库存 / 删除 / 扫码接口
│   ├── db/schema.py           SQLite 建表、迁移、备份、清空
│   ├── llm/
│   │   ├── client.py          Ollama / OpenAI 兼容 / DeepSeek
│   │   ├── prompts.py         六套 Prompt
│   │   ├── tasks.py           六类任务 + 模板兜底
│   │   └── web_search.py      DeepSeek Search / Fetch
│   └── ui/                    千斯仓储深色界面
│       ├── main_window.py     黑色书脊 / 纸面导航 / 状态栏
│       ├── theme.py           纸墨 / 信号青 / 全直角
│       ├── page_home.py
│       ├── page_cashier.py
│       ├── page_import.py
│       ├── page_realtime.py
│       ├── page_basket.py
│       ├── page_replenish.py
│       ├── page_report.py
│       ├── page_settings.py
│       └── widgets/paper_root.py 颗粒 / 网格 / 等高线
│
├── data/sample/               102 SKU / 27,450 小票 / 83,794 明细
├── design/qiansi/             千斯仓储设计规范 / UI 复盘
├── tests/                     103 个自动化测试
├── docs/                      需求 / 概要 / 用户手册 / 测试报告 / 发布说明
└── packaging/                 PyInstaller / macOS / Windows
```

---

## 测试

```bash
pytest -q
# 103 passed
```

| 文件 | 用例 | 覆盖 |
|---|---:|---|
| `test_algorithms.py` | 24 | Apriori、方向性、三件套、利润、补货、ABC/XYZ |
| `test_settings_layout.py` | 2 | 小窗口 API 表单布局与模式切换 |
| `test_overview.py` | 2 | 空账本、订单与销售趋势 |
| `test_forecast.py` | 4 | 周期、间歇需求、短序列、零销量补齐 |
| `test_data_layer.py` | 9 | 建表、读写、幂等、配置、清空 |
| `test_ingest.py` | 12 | 编码、列名、脏数据、只读、中文模板 |
| `test_seasonal.py` | 7 | 同比、环比、斜率、季节指数 |
| `test_llm.py` | 22 | 降级、JSON、第三方 API 协议/鉴权/重试 |
| `test_updater.py` | 5 | 版本比较、资产选择、流式下载 |
| `test_realtime.py` | 10 | 建档、卖出、补货、删除/恢复、扫码、时间戳 |
| `test_web_search.py` | 6 | DeepSeek Search / Fetch、鉴权、URL 校验 |

---

## 文档

| 文档 | 内容 |
|---|---|
| [需求分析](docs/需求分析.md) | 需求条目、追踪矩阵、验收标准 |
| [概要设计](docs/概要设计.md) | 架构、数据模型、算法、LLM 调用链 |
| [用户手册](docs/用户手册.md) | 安装、页面操作、数据格式、FAQ |
| [测试报告](docs/测试报告.md) | 测试、性能实测、手工验收 |
| [数据存储设计](docs/数据存储设计说明.md) | 容量、索引、ANALYZE |
| [演示脚本](docs/演示脚本.md) | 5 分钟演示流程 |
| [千斯仓储设计规范](design/qiansi/SPEC_QIANSI.md) | 配色、字体、组件、Qt 落地 |
| [UI 复盘](design/qiansi/REVIEW.md) | 当前界面 vs 设计目标、改进清单 |
| [深色配色记录](design/qiansi/DARK_PALETTE.md) | 官网取色与深色映射 |
| [发布说明 v1.1.2](docs/RELEASE_v1.1.2.md) | 跨平台界面与 API 布局修复 |
| [发布说明 v1.1.0](docs/RELEASE_v1.1.0.md) | 昼夜主题与多模型补货 |
| [发布说明 v1.0.7](docs/RELEASE_v1.0.7.md) | 千斯仓储品牌 + 深度分析 + DeepSeek |
| [CHANGELOG](CHANGELOG.md) | 版本历史 |

---

## 已知限制

- 收银台暂不支持行内临时改价；
- 条形码 / NFC 是接口预留，需要接入硬件解析器；
- DeepSeek 搜索需要第三方 API Key，只发送搜索词 / URL；
- 安装包未做商业代码签名；
- macOS dmg 为 Apple Silicon（arm64）版本；
- 数据目录和安装包文件名保留 `SmartWMS`。

## License

MIT
