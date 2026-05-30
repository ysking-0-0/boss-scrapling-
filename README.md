# Boss-Scrapling

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Base-Scrapling-orange.svg" alt="Scrapling">
</p>

<p align="center">
  <b>🔍 BOSS直聘招聘信息抓取工具</b><br>
  基于 <a href="https://github.com/D4Vinci/Scrapling">Scrapling</a> 的高性能反检测爬虫框架<br>
  自动绕过 Cloudflare · 支持扫码登录 · 提取薪资/福利/JD
</p>

---

## 📖 简介

**Boss-Scrapling** 是一个基于 Scrapling 的 BOSS直聘（zhipin.com）招聘信息抓取工具。它能自动绕过 Cloudflare Turnstile 验证，通过 Cookie 注入或扫码登录获取登录态，然后批量提取指定岗位的**薪资、福利（含双休判断）、技能要求、工作描述**等完整信息。

### ✨ 特性

- 🛡️ **反检测**：基于 Scrapling StealthyFetcher，自动绕过 Cloudflare Turnstile
- 🔐 **双登录方式**：Cookie 注入（推荐）或扫码登录
- 💰 **完整数据**：薪资、福利、双休判断、JD、技能标签、公司信息
- 🎯 **智能过滤**：自动过滤离线 Boss 和无关岗位
- 📊 **多格式输出**：JSON + Markdown 表格
- 🐍 **纯 Python**：只需 Python 3.10+，安装即用

---

## 🚀 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/ysking-0-0/boss-scrapling-.git
cd boss-scrapling-

# 安装依赖
pip install -r requirements.txt

# 安装 Chromium 浏览器（首次使用需要）
python -m playwright install chromium
python -m patchright install chromium
```

### 30 秒上手

```python
from boss_scraper import BossScraper

# 使用 Cookie 登录（推荐）
scraper = BossScraper(cookies="boss_cookies.json")

# 搜索岗位
jobs = scraper.search(
    keywords=["AI应用开发工程师"],
    cities=["深圳", "广州", "南宁"],
)

# 输出结果
scraper.to_markdown(jobs, "jobs.md")
scraper.to_json(jobs, "jobs.json")
```

---

## 🔐 获取 Cookie（重要！）

BOSS直聘需要登录才能看到薪资信息。本项目支持两种登录方式：

### 方式一：EditThisCookie 插件导出（推荐）

1. 在 Chrome 浏览器中安装 [EditThisCookie](https://chromewebstore.google.com/detail/editthiscookie/fngmhnnpilhplaeedifhccceomclgfbg) 插件
2. 打开 [BOSS直聘](https://www.zhipin.com) 并**登录你的账号**
3. 点击浏览器右上角的 EditThisCookie 图标（饼干图标）
4. 点击 **导出(Export)** 按钮
5. 将复制的内容保存为 `boss_cookies.json`

> ⚠️ **温馨提示**：建议使用小号登录获取 Cookie，防止账号冻结造成损失。

```json
// boss_cookies.json 格式示例
[
  {
    "name": "zp_at",
    "value": "Vb8cjRr8LWIpfgOeJ8tl4Nmkh55TzDpRY0-nXvdxD8s~",
    "domain": ".zhipin.com",
    "path": "/"
  },
  {
    "name": "wt2",
    "value": "DtE2q5czjcgnIalisEmZKgwlTSGRKQCA9rlg29U8JfWxvDepEGSdbTXx_o3bV0tZ...",
    "domain": ".zhipin.com",
    "path": "/"
  },
  {
    "name": "__zp_stoken__",
    "value": "4157gSkHDksK9w7PDiTwzwoBKSiVLSklKQTVIS0pBejo1PTZCNUofc8K1wrlvM2jDkjTDgEsk...",
    "domain": ".zhipin.com",
    "path": "/"
  }
]
```

### 方式二：扫码登录

如果无法获取 Cookie，工具会自动生成登录二维码：

```bash
python -m boss_scraper login --qrcode
```

运行后会：
1. 自动打开 BOSS直聘 登录页
2. 截取微信扫码二维码保存为 `boss_qrcode.png`
3. 等待你用 BOSS直聘 APP 扫码
4. 检测到登录成功后自动保存 Cookie 到 `boss_cookies.json`

> 💡 扫码登录不需要手动导出 Cookie，工具会自动提取。

---

## 📋 使用方式

### 命令行

```bash
# 搜索岗位
python -m boss_scraper search \
  --keywords "AI应用开发工程师,Python后端" \
  --cities "深圳,广州" \
  --cookies boss_cookies.json \
  --output jobs_result

# 仅扫码登录（获取 Cookie）
python -m boss_scraper login --qrcode
```

### Python API

```python
from boss_scraper import BossScraper

# 初始化
scraper = BossScraper(
    cookies="boss_cookies.json",  # Cookie 文件路径
    headless=True,                # 无头模式
)

# 搜索职位
jobs = scraper.search(
    keywords=["AI应用开发工程师"],  # 支持多个关键词
    cities={"深圳": "101280600",    # 城市名: 城市代码
            "广州": "101280100",
            "南宁": "101300100"},
    fetch_details=True,            # 是否获取详情（福利+JD）
    delay=5,                       # 请求间隔（秒）
)

# 输出
scraper.to_json(jobs, "output.json")
scraper.to_markdown(jobs, "output.md")

# 打印摘要
for job in jobs:
    print(f"{job['title']} | {job['company']} | {job['salary']} | {job.get('weekend', '?')}")
```

### 输出字段

| 字段 | 说明 | 来源 |
|------|------|------|
| `title` | 岗位名称 | 搜索 API |
| `company` | 公司名称 | 搜索 API |
| `company_scale` | 公司规模 | 搜索 API |
| `company_stage` | 融资阶段 | 搜索 API |
| `salary` | 薪资 | 搜索 API（需登录） |
| `experience` | 经验要求 | 搜索 API |
| `education` | 学历要求 | 搜索 API |
| `skills` | 技能标签 | 搜索 API |
| `welfare` | 福利列表 | 详情页 JSON-LD |
| `weekend` | 双休判断 | 福利中自动检测 |
| `job_description` | 工作描述 | 详情页 HTML |
| `district` | 所在区域 | 搜索 API |
| `boss_name` | 招聘者 | 搜索 API |
| `url` | 岗位链接 | 自动生成 |

---

## 🏗️ 项目结构

```
boss-scrapling-/
├── boss_scraper/          # 核心模块
│   ├── __init__.py        # 主入口 BossScraper
│   ├── login.py           # 登录模块（Cookie/扫码）
│   ├── scraper.py         # 抓取引擎
│   └── utils.py           # 工具函数
├── examples/              # 使用示例
│   └── quick_start.py
├── requirements.txt       # 依赖
├── .gitignore
└── README.md
```

---

## ⚙️ 技术原理

### 为什么能绕过 Cloudflare？

基于 [Scrapling](https://github.com/D4Vinci/Scrapling) 的 `StealthyFetcher`，它使用 **Patchright**（Playwright 反检测分支）启动真实 Chromium 浏览器，叠加 60+ 个反检测 Chromium 启动参数，包括：

- `--disable-blink-features=AutomationControlled` 消除 `navigator.webdriver`
- `--fingerprinting-canvas-image-data-noise` 给 Canvas 指纹加噪
- `--webrtc-ip-handling-policy=disable_non_proxied_udp` 防止 WebRTC 泄露 IP
- 自动生成真实 UserAgent、语言、时区

### 数据获取流程

```
1. StealthySession + Cookie → 搜索页面
   ↓ (capture_xhr 拦截搜索 API)
2. 搜索 API 返回: 公司/薪资/技能/经验/学历/Boss在线状态
   ↓ (过滤: boss_online=True)
3. 逐个打开详情页
   ↓ (解析 HTML)
4. JSON-LD → 福利字段
5. job-sec-text → 工作描述（岗位职责+任职要求）
```

### 为什么短信登录不可用？

BOSS直聘在发送短信前要求通过**极验(GeeTest)滑块验证码**，该验证码无法自动化求解。因此本项目仅支持 **Cookie注入** 和 **扫码登录** 两种认证方式。

---

## 🔧 常见问题

### Cookie 过期了怎么办？

重新用 EditThisCookie 导出，或运行 `python -m boss_scraper login --qrcode` 重新扫码。

### 搜索返回空结果？

1. 检查 Cookie 是否过期（URL 中出现 `_security_check` 说明 Cookie 可能失效）
2. 检查城市代码是否正确
3. 尝试减少搜索关键词，用更通用的词

### 被封号了怎么办？

- **建议使用小号**获取 Cookie
- 遵守请求间隔（≥ 5 秒），不要频繁请求
- 单次抓取不要超过 2 页搜索结果

---

## ⚠️ 免责声明

1. 本工具仅供**学习研究**使用，请勿用于商业用途
2. 使用本工具产生的任何法律纠纷和个人损失与作者无关
3. 请遵守 BOSS直聘 的用户协议和 robots.txt
4. 建议使用**小号**登录获取 Cookie，防止主账号被冻结
5. 请合理控制请求频率，不要对服务器造成压力

---

## 📄 License

MIT License

---

<p align="center">
  <sub>Built with ❤️ using <a href="https://github.com/D4Vinci/Scrapling">Scrapling</a></sub>
</p>
