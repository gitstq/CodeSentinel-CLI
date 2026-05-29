<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Zero_Dependencies-✓-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-23_Passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-1.0.0-orange.svg" alt="Version">
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> ·
  <a href="#繁體中文">繁體中文</a> ·
  <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

# 🛡️ CodeSentinel-CLI

> **AI 编码时代的代码质量守护引擎** — 零依赖、轻量级终端代码质量分析工具

## 🎉 项目介绍

CodeSentinel-CLI 是一款专为 AI 编码时代打造的**零依赖终端代码质量守护引擎**。在 AI 辅助编程日益普及的今天，代码质量管控变得前所未有的重要。CodeSentinel-CLI 能够从**复杂度分析、安全漏洞扫描、AI 生成代码检测、代码异味识别、最佳实践检查**五大维度对代码进行全面体检，帮助开发者在 AI 加速开发的同时，确保代码质量不打折。

### 💡 灵感来源

随着 GitHub Copilot、ChatGPT、Claude 等 AI 编程工具的爆发式增长，AI 生成的代码正在大量涌入项目代码库。这些代码虽然能快速实现功能，但往往存在**过度注释、模板化结构、安全隐患、复杂度失控**等问题。CodeSentinel-CLI 正是为了解决这一痛点而生——让 AI 成为你的加速器，而非质量隐患。

### 🌟 自研差异化亮点

- **🚫 零外部依赖** — 仅使用 Python 标准库，无需 pip install，下载即用
- **🤖 AI 代码检测** — 业界首创的 AI 生成代码特征识别引擎
- **📊 五维评分体系** — 复杂度 / 安全 / AI检测 / 异味 / 实践，加权综合评分
- **🌍 多语言支持** — 原生支持 Python、JavaScript、TypeScript、Java、Go、Rust 等 15+ 语言
- **🎨 终端可视化** — 彩色输出、进度条、评分等级，终端体验一流

## ✨ 核心特性

| 维度 | 功能 | 说明 |
|------|------|------|
| 🔍 **复杂度分析** | 圈复杂度 / 认知复杂度 / 嵌套深度 / 函数长度 / 参数数量 | 精准定位复杂度热点函数 |
| 🛡️ **安全扫描** | 硬编码密钥 / SQL注入 / 不安全函数 / eval检测 / 调试代码 | 一键发现潜在安全漏洞 |
| 🤖 **AI 代码检测** | AI风格注释 / 模板模式 / 过度文档 / 统一结构 | 识别 AI 生成代码特征 |
| 🧹 **代码异味** | 过长行 / 魔法数字 / TODO/FIXME / 空块 / 命名问题 / 重复代码 | 全面清扫代码异味 |
| 📊 **最佳实践** | 文档覆盖率 / 异常处理 / 命名规范 / 文件组织 / 文件头检查 | 确保代码符合工程规范 |

## 🚀 快速开始

### 环境要求

- **Python 3.8+**（无需安装任何第三方库）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodeSentinel-CLI.git
cd CodeSentinel-CLI
```

### 使用方法

```bash
# 扫描单个文件
python run.py scan path/to/your/file.py

# 扫描整个项目
python run.py scan ./my_project

# 紧凑模式输出
python run.py scan ./my_project --format compact

# 仅扫描安全问题
python run.py scan ./my_project --type security

# 仅显示低分文件（低于70分）
python run.py scan ./my_project --min-score 70

# 排除目录
python run.py scan ./my_project --exclude "node_modules,vendor,dist"

# 生成详细报告
python run.py report ./my_project --format markdown -o report.md

# JSON 格式输出（便于 CI/CD 集成）
python run.py scan ./my_project --format json

# 查看配置
python run.py config --show
```

## 📖 详细使用指南

### 扫描命令

```bash
python run.py scan <path> [选项]
```

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `path` | 要扫描的文件或目录路径 | 必填 |
| `-f, --format` | 输出格式：`compact` / `detailed` / `json` | `detailed` |
| `-t, --type` | 分析类型：`all` / `complexity` / `security` / `ai-detect` / `smell` / `practice` | `all` |
| `--min-score` | 最低分数阈值（0-100），仅显示低于此分数的文件 | `0` |
| `--no-color` | 禁用彩色输出 | 关闭 |
| `-e, --exclude` | 排除的目录/文件模式（逗号分隔） | 无 |

### 报告命令

```bash
python run.py report <path> [选项]
```

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-o, --output` | 报告输出文件路径 | 标准输出 |
| `--format` | 报告格式：`text` / `markdown` / `json` | `text` |

### 配置命令

```bash
# 查看当前配置
python run.py config --show

# 修改配置
python run.py config --set analysis.max_cyclomatic_complexity 15

# 重置为默认配置
python run.py config --reset
```

### 评分等级

| 分数 | 等级 | 说明 |
|------|------|------|
| 90-100 | 🟢 **A (优秀)** | 代码质量优秀，可放心使用 |
| 80-89 | 🟢 **B (良好)** | 代码质量良好，少量改进空间 |
| 70-79 | 🟡 **C (一般)** | 存在明显问题，建议优化 |
| 60-69 | 🟠 **D (较差)** | 问题较多，需要重点改进 |
| 0-59 | 🔴 **F (差)** | 严重质量问题，必须修复 |

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖哲学** — 不引入任何第三方库，确保在任何 Python 环境下都能运行
2. **五维一体** — 从多个互补维度评估代码质量，避免单一指标的盲区
3. **AI 时代适配** — 专门针对 AI 生成代码的特征进行检测，填补行业空白
4. **开发者友好** — 彩色终端输出、清晰的评分体系、可操作的改进建议

### 后续迭代计划

- [ ] **v1.1** — 增加 SARIF 格式输出，支持 GitHub Code Scanning 集成
- [ ] **v1.2** — 增加 HTML 报告生成，支持可视化图表
- [ ] **v1.3** — 增加 Git 历史分析，追踪代码质量趋势
- [ ] **v2.0** — 增加 CI/CD 插件（GitHub Actions / GitLab CI）
- [ ] **v2.1** — 增加 LLM API 集成，提供智能修复建议

## 📦 打包与部署

本项目为纯 Python CLI 工具，无需打包即可使用：

```bash
# 直接运行
python run.py scan ./your_project

# 或安装为命令行工具
pip install .
codesentinel scan ./your_project
```

### 兼容环境

| 环境 | 支持情况 |
|------|----------|
| Python 3.8+ | ✅ 完全支持 |
| Windows / macOS / Linux | ✅ 跨平台 |
| CI/CD Pipeline | ✅ 通过 JSON 输出集成 |

## 🤝 贡献指南

欢迎参与 CodeSentinel-CLI 的开发！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<a id="繁體中文"></a>

# 🛡️ CodeSentinel-CLI

> **AI 編碼時代的程式碼品質守護引擎** — 零依賴、輕量級終端程式碼品質分析工具

## 🎉 專案介紹

CodeSentinel-CLI 是一款專為 AI 編碼時代打造的**零依賴終端程式碼品質守護引擎**。在 AI 輔助程式設計日益普及的今天，程式碼品質管控變得前所未有的重要。CodeSentinel-CLI 能夠從**複雜度分析、安全漏洞掃描、AI 生成程式碼檢測、程式碼異味識別、最佳實踐檢查**五大維度對程式碼進行全面體檢，幫助開發者在 AI 加速開發的同時，確保程式碼品質不打折。

### 💡 靈感來源

隨著 GitHub Copilot、ChatGPT、Claude 等 AI 程式設計工具的爆發式增長，AI 生成的程式碼正在大量湧入專案程式碼庫。這些程式碼雖然能快速實現功能，但往往存在**過度註解、模板化結構、安全隱患、複雜度失控**等問題。CodeSentinel-CLI 正是為了解決這一痛點而生——讓 AI 成為你的加速器，而非品質隱患。

### 🌟 自研差異化亮點

- **🚫 零外部依賴** — 僅使用 Python 標準庫，無需 pip install，下載即用
- **🤖 AI 程式碼檢測** — 業界首創的 AI 生成程式碼特徵識別引擎
- **📊 五維評分體系** — 複雜度 / 安全 / AI檢測 / 異味 / 實踐，加權綜合評分
- **🌍 多語言支援** — 原生支援 Python、JavaScript、TypeScript、Java、Go、Rust 等 15+ 語言
- **🎨 終端視覺化** — 彩色輸出、進度條、評分等級，終端體驗一流

## ✨ 核心特性

| 維度 | 功能 | 說明 |
|------|------|------|
| 🔍 **複雜度分析** | 圈複雜度 / 認知複雜度 / 巢狀深度 / 函式長度 / 參數數量 | 精準定位複雜度熱點函式 |
| 🛡️ **安全掃描** | 硬編碼密鑰 / SQL注入 / 不安全函式 / eval檢測 / 偵錯程式碼 | 一鍵發現潛在安全漏洞 |
| 🤖 **AI 程式碼檢測** | AI風格註解 / 模板模式 / 過度文件 / 統一結構 | 識別 AI 生成程式碼特徵 |
| 🧹 **程式碼異味** | 過長行 / 魔法數字 / TODO/FIXME / 空塊 / 命名問題 / 重複程式碼 | 全面清掃程式碼異味 |
| 📊 **最佳實踐** | 文件覆蓋率 / 異常處理 / 命名規範 / 檔案組織 / 檔案頭檢查 | 確保程式碼符合工程規範 |

## 🚀 快速開始

### 環境要求

- **Python 3.8+**（無需安裝任何第三方庫）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/CodeSentinel-CLI.git
cd CodeSentinel-CLI
```

### 使用方法

```bash
# 掃描單個檔案
python run.py scan path/to/your/file.py

# 掃描整個專案
python run.py scan ./my_project

# 緊湊模式輸出
python run.py scan ./my_project --format compact

# 僅掃描安全問題
python run.py scan ./my_project --type security

# 生成詳細報告
python run.py report ./my_project --format markdown -o report.md

# JSON 格式輸出（便於 CI/CD 整合）
python run.py scan ./my_project --format json
```

## 📖 詳細使用指南

### 掃描命令

```bash
python run.py scan <path> [選項]
```

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `path` | 要掃描的檔案或目錄路徑 | 必填 |
| `-f, --format` | 輸出格式：`compact` / `detailed` / `json` | `detailed` |
| `-t, --type` | 分析類型：`all` / `complexity` / `security` / `ai-detect` / `smell` / `practice` | `all` |
| `--min-score` | 最低分數閾值（0-100），僅顯示低於此分數的檔案 | `0` |
| `--no-color` | 停用彩色輸出 | 關閉 |
| `-e, --exclude` | 排除的目錄/檔案模式（逗號分隔） | 無 |

### 評分等級

| 分數 | 等級 | 說明 |
|------|------|------|
| 90-100 | 🟢 **A (優秀)** | 程式碼品質優秀，可放心使用 |
| 80-89 | 🟢 **B (良好)** | 程式碼品質良好，少量改進空間 |
| 70-79 | 🟡 **C (一般)** | 存在明顯問題，建議優化 |
| 60-69 | 🟠 **D (較差)** | 問題較多，需要重點改進 |
| 0-59 | 🔴 **F (差)** | 嚴重品質問題，必須修復 |

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴哲學** — 不引入任何第三方庫，確保在任何 Python 環境下都能運行
2. **五維一體** — 從多個互補維度評估程式碼品質，避免單一指標的盲區
3. **AI 時代適配** — 專門針對 AI 生成程式碼的特徵進行檢測，填補行業空白
4. **開發者友善** — 彩色終端輸出、清晰的評分體系、可操作的改進建議

### 後續迭代計劃

- [ ] **v1.1** — 增加 SARIF 格式輸出，支援 GitHub Code Scanning 整合
- [ ] **v1.2** — 增加 HTML 報告生成，支援視覺化圖表
- [ ] **v1.3** — 增加 Git 歷史分析，追蹤程式碼品質趨勢
- [ ] **v2.0** — 增加 CI/CD 插件（GitHub Actions / GitLab CI）

## 📦 打包與部署

```bash
# 直接運行
python run.py scan ./your_project

# 或安裝為命令列工具
pip install .
codesentinel scan ./your_project
```

## 🤝 貢獻指南

歡迎參與 CodeSentinel-CLI 的開發！請參閱 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<a id="english"></a>

# 🛡️ CodeSentinel-CLI

> **The Code Quality Guardian for the AI Coding Era** — A zero-dependency, lightweight terminal code quality analysis tool

## 🎉 About

CodeSentinel-CLI is a **zero-dependency terminal code quality guardian engine** built for the AI coding era. With AI-assisted programming becoming ubiquitous, code quality control has never been more critical. CodeSentinel-CLI performs comprehensive code health checks across **five dimensions**: complexity analysis, security scanning, AI-generated code detection, code smell identification, and best practice checking — helping developers maintain code quality while leveraging AI acceleration.

### 💡 Inspiration

With the explosive growth of AI coding tools like GitHub Copilot, ChatGPT, and Claude, AI-generated code is flooding project codebases at an unprecedented rate. While these tools accelerate development, the generated code often suffers from **over-documentation, template-like structures, security blind spots, and complexity creep**. CodeSentinel-CLI was born to address this exact pain point — making AI your accelerator, not your liability.

### 🌟 Key Differentiators

- **🚫 Zero Dependencies** — Built entirely with Python standard library, no pip install needed
- **🤖 AI Code Detection** — Industry-first AI-generated code pattern recognition engine
- **📊 5-Dimension Scoring** — Complexity / Security / AI Detection / Smell / Practice with weighted scoring
- **🌍 Multi-Language Support** — Native support for 15+ languages including Python, JS, TS, Java, Go, Rust
- **🎨 Rich Terminal UI** — Colored output, progress bars, grade system, premium terminal experience

## ✨ Core Features

| Dimension | Capabilities | Description |
|-----------|-------------|-------------|
| 🔍 **Complexity** | Cyclomatic / Cognitive / Nesting depth / Function length / Parameter count | Pinpoint complexity hotspots |
| 🛡️ **Security** | Hardcoded secrets / SQL injection / Unsafe functions / eval detection / Debug code | Discover security vulnerabilities |
| 🤖 **AI Detection** | AI-style comments / Template patterns / Over-documentation / Uniform structure | Identify AI-generated code patterns |
| 🧹 **Code Smells** | Long lines / Magic numbers / TODOs / Empty blocks / Naming issues / Duplication | Clean up code smells comprehensively |
| 📊 **Best Practices** | Doc coverage / Exception handling / Naming conventions / File organization | Ensure engineering standards compliance |

## 🚀 Quick Start

### Requirements

- **Python 3.8+** (no third-party libraries required)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/CodeSentinel-CLI.git
cd CodeSentinel-CLI
```

### Usage

```bash
# Scan a single file
python run.py scan path/to/your/file.py

# Scan an entire project
python run.py scan ./my_project

# Compact output
python run.py scan ./my_project --format compact

# Security-only scan
python run.py scan ./my_project --type security

# Generate a detailed report
python run.py report ./my_project --format markdown -o report.md

# JSON output (for CI/CD integration)
python run.py scan ./my_project --format json

# View configuration
python run.py config --show
```

## 📖 Detailed Guide

### Scan Command

```bash
python run.py scan <path> [options]
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path` | File or directory path to scan | Required |
| `-f, --format` | Output format: `compact` / `detailed` / `json` | `detailed` |
| `-t, --type` | Analysis type: `all` / `complexity` / `security` / `ai-detect` / `smell` / `practice` | `all` |
| `--min-score` | Minimum score threshold (0-100) | `0` |
| `--no-color` | Disable colored output | Off |
| `-e, --exclude` | Exclude patterns (comma-separated) | None |

### Scoring Grades

| Score | Grade | Description |
|-------|-------|-------------|
| 90-100 | 🟢 **A (Excellent)** | Outstanding code quality |
| 80-89 | 🟢 **B (Good)** | Good quality with minor improvements |
| 70-79 | 🟡 **C (Fair)** | Notable issues, optimization recommended |
| 60-69 | 🟠 **D (Poor)** | Multiple issues need attention |
| 0-59 | 🔴 **F (Failing)** | Critical quality issues, must fix |

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependency** — No third-party libraries, runs on any Python environment
2. **Multi-Dimensional** — Evaluate code quality from complementary perspectives
3. **AI-Era Ready** — Specifically designed to detect AI-generated code patterns
4. **Developer Friendly** — Rich terminal UI, clear scoring, actionable recommendations

### Roadmap

- [ ] **v1.1** — SARIF format output, GitHub Code Scanning integration
- [ ] **v1.2** — HTML report generation with visual charts
- [ ] **v1.3** — Git history analysis, quality trend tracking
- [ ] **v2.0** — CI/CD plugins (GitHub Actions / GitLab CI)
- [ ] **v2.1** — LLM API integration for intelligent fix suggestions

## 📦 Installation & Deployment

```bash
# Run directly
python run.py scan ./your_project

# Or install as a CLI tool
pip install .
codesentinel scan ./your_project
```

### Compatibility

| Environment | Support |
|-------------|---------|
| Python 3.8+ | ✅ Full support |
| Windows / macOS / Linux | ✅ Cross-platform |
| CI/CD Pipeline | ✅ Via JSON output |

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Commit Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test-related changes

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq">CodeSentinel Team</a>
</p>
