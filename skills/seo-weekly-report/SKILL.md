---
name: seo-weekly-report
description: Generate a full SEO weekly report from GSC and GA4, optionally Bing, with health checks, manual execution context and evidence-aware interpretation.
metadata:
  version: 1.3.0
  locale: zh-CN
  load-rule: progressive-disclosure
  max-primary-lines: 500
  schemaVersion: 1.0.0
  ssot-portable: references/portable/
---

# SEO 周报 · 通用引擎

**这是什么**：Open Analytics 的完整 SEO 周报入口。GSC 与 GA4 是自动拉数的基本来源，Bing 可选；脚本合并为 `data/seo-report-bundle-{YYYY-MM-DD}.json`，再由 Agent 基于证据生成 Markdown 周报。此 Skill 的数据包和周报写法是唯一维护源；Python `weekly-organic-performance` 只是单周期页面摘要，不是另一套完整周报。

**不是什么**：

- 不是实时看板（WorkBuddy 等读 bundle JSON 另建）
- 不是 Google Ads / 社媒完整归因（见 `references/extensions.md`）
- 不是 GTM/GA4 安装教程（站点需已接好测量）

**渐进式加载**：默认只读本文件。按当前问题读取相关的 `references/portable/{file}.md`；不机械加载全部参考资料。客户配置由外部提供，不把客户事实写进本仓库。

---

## §0 如何使用

### 触发语

```text
按 seo-weekly-report/SKILL.md 执行：
- 项目根：./（本文件夹）
- 报告周结束日：2026-08-23（周日，可选；默认上周日）
- 模式：auto | manual
- 手动块：templates/ 下已填写的四个 txt
- 上周报告（可选）：reports/{project-id}-seo-weekly-{prev}.md
```

### 输入

| 输入 | 必填 | 说明 |
|------|:---:|------|
| `config/project-config.yaml` | ✅ | 站点 ID、GA4 生产 hostname、可选健康阈值、conversionEvents |
| `config/brand-query-registry.yaml` | 品牌拆分时 | 品牌词规则；缺失则不报告品牌份额 |
| `scripts/.env` | auto 模式 | GSC / GA4 / Bing 凭据 |
| `data/seo-report-bundle-*.json` | auto | `npm run fetch-all` 产出 |
| `templates/*.txt` | 推荐 | 内容、外链、观察、项目状态 |
| 上周报告 | 可选 | 环比叙事与延续动作 |
| `backlink-registry.yaml` + Referral bundle | 可选 | 仅在要求外链 Referral 分析时加载 |

### 输出

| # | 交付物 | 路径 |
|---|--------|------|
| 1 | 合并数据包 | `data/seo-report-bundle-{YYYY-MM-DD}.json` |
| 2 | 周报 Markdown | `reports/{project-id}-seo-weekly-{YYYY-MM-DD}.md` |
| 3 | 健康检查摘要 | 写入报告 §1 + 文首 quote |

### 人类每周流程

1. `cd scripts && cp .env.example .env` → 填凭据（首次；仅保存在私有工作区）
2. `cp ../config/*.example.yaml ../config/` → 改名并编辑
3. `npm install && npm run fetch-all`
4. 填写 `templates/` 四个块
5. 将本 SKILL + bundle + 手动块交给 Agent 生成报告；真实报告和 bundle 不进入公开仓库

API 逐步配置见 **`references/portable/api-setup.md`**。

### Agent 执行顺序

```
读 config/project-config.yaml
→ 读 data/seo-report-bundle-*.json（或 manual 模式仅读手动块）
→ 读 healthCheck，决定降级/跳过章节
→ 核对 inputs 中每个来源的 fetchedAt；独立运行 merge 时同周旧原始文件可能仍被读入，不把 bundle 新的 fetchedAt 当作来源新鲜度
→ 读 templates/ 四个块
→ 可选读上周 reports/*.md
→ 按 references/portable/report-template.md 生成 reports/*.md
→ 不编造 bundle 中不存在的数字
```

若 `config/project-config.yaml` 设置了 `ga4.hostname`，所有 GA4 报告必须只统计该生产 hostname，避免 localhost、预览域或其他站点污染周报。

### 可选覆盖

同目录若有 `project-skill-overlay.md`，在读完本文件后读取（语气、基线、额外章节）。**禁止**引用文件夹外路径。

---

## §1 数据包（bundle）

**命名**：`data/seo-report-bundle-{YYYY-MM-DD}.json`（日期 = current 周周日）

**Schema**：`references/portable/report-bundle-schema.md`（`schemaVersion: 1.0.0`）

**校验**：

```bash
python tools/validate_bundle.py data/seo-report-bundle-YYYY-MM-DD.json
python tools/week_period.py --week-end 2026-08-23
```

### 关键块

| 块 | 用途 |
|----|------|
| `gsc` | 搜索点击、品牌/非品牌、top queries/pages |
| `ga4` | 渠道、落地页、Key events、`aiAssistant` |
| `bing` | 第二搜索引擎、 crawl issues |
| `content.weeklyNewPosts` | 来自 `content-catalog.yaml`（可选） |
| `healthCheck` | D0–D5，**必须先读** |
| `extensions` | 预留 Ads / Social / landing×转化（当前为 null） |

---

## §2 健康检查 D0–D5

详表：**`references/portable/health-check.md`**

生成报告前必须处理：

| ID | 失败时 Agent 行为 |
|----|-------------------|
| D0 ≠ api-auto | 文首标注数据来源；partial 则跳过缺失源章节；Bing 缺失不使 GSC+GA4 报告降级 |
| D1 false | **停止生成**，提示修正 `REPORT_WEEK_END` |
| D2 缺维度 | 对应 GSC 小节标注「数据不可用」 |
| D3 无 GA4/Bing | 跳过 §3 或 §5 |
| D4 低于项目阈值 | 文首 ⚠️ 页面对齐率低；§4 交叉解读保守；没有双源数据时为未知 |
| D5 false | 文首 ⚠️ 点击量超出项目自定区间，核对属性与周期；未配置区间时为未知 |

---

## §3 品牌词拆分

规则在 `config/brand-query-registry.yaml`；逻辑说明见 **`references/portable/brand-query-split.md`**。

报告 §2.2 使用 `gsc.branded` / `gsc.nonBranded`，勿用 query 加总冒充 overall（匿名 query 被 GSC 隐藏）。

---

## §4 报告结构与写作

模板：**`references/portable/report-template.md`**

**路径**：`reports/{project.id}-seo-weekly-{period.current.end}.md`

**原则**：

- 中文正文；URL、事件名、渠道英文名保留
- 每个数字可追溯到 bundle 字段或 `templates/` 块
- 当前 GSC overall 由 API 返回的 page 行加总；高流量站或行数截断时可能低估真实总量。核对 GSC 界面整体曲线后再对外称“全站总点击”。品牌词以子串匹配可见 query，短品牌词可能误判，发布前抽检。
- 早期站点 0 点击：写「基数低，看趋势不看绝对值」
- 环比只比较 bundle 中等长、对齐的 current / previous；上期为 0 时写绝对变化，不写百分比

### 手动块映射

| 模板文件 | 报告章节 | 说明 |
|----------|----------|------|
| `templates/content-weekly-block.txt` | §7 | `===CONTENT===` 区间 |
| `templates/backlinks-weekly-block.txt` | §8 | `===BACKLINKS===` |
| `templates/observations-block.txt` | §9 | `===OBSERVATIONS===` |
| `templates/project-status-block.txt` | §9 | `===PROJECT_STATUS===` |

格式见 **`references/portable/manual-blocks.md`**。

---

## §5 指标 glossary

Agent 解释指标时读 **`references/portable/metrics-glossary.md`**（GSC clicks vs GA4 sessions 等）。

---

## §6 可选扩展

扩展按状态加载；不得因存在文档就假装项目已提供对应数据：

| 模块 | 状态与文档 |
|------|------|
| Paid Ads | 未接入；`references/extensions.md` §1 |
| Social | 未接入；§2 |
| 落地页 × 转化 | 未接入；§3 |
| 外链 registry 自动对账 | 分析契约已实现；项目提供 registry 与 Referral 数据时读取 `references/portable/referral-analysis.md` |
| 看板 | 未接入；§5，只读 bundle，本包不建 UI |

未接入模块可提及「待接入」。Referral 模式只有在项目输入齐全时启用，**勿假装已有 API 数据**。

---

## §7 手动模式（无 API）

当凭据未就绪、没有自动数据包时使用手动模式；`merge` 本身不会生成 `manual` 数据包：

1. 人类从各平台 UI 导出摘要，填入 `templates/` 或临时 markdown
2. Agent 仅基于手动块 + 上周报告生成，**跳过**依赖 bundle 数值的表格
3. 文首明确「手动数据周」

---

## §8 脚本命令

在 `scripts/` 目录：

| 命令 | 作用 |
|------|------|
| `npm run fetch-gsc` | `data/gsc-weekly-*.json` |
| `npm run fetch-ga4` | `data/ga4-weekly-*.json` |
| `npm run fetch-bing` | `data/bing-weekly-*.json` |
| `npm run merge` | `data/seo-report-bundle-*.json` |
| `npm run fetch-all` | 上述全部 |

环境变量 `REPORT_WEEK_END=YYYY-MM-DD`（周日）可固定报告周。

---

## §9 发给客户前自检

见 **`references/project-skill-contract.md`** 末尾清单：

- [ ] 无其他仓库路径、无客户名、无内网 URL
- [ ] `.env` 不在包内（仅 `.env.example`）
- [ ] `data/`、`reports/` 已脱敏或清空
- [ ] 本 SKILL + `references/portable/` 可离线运行

---

## §10 文件索引

| 路径 | 读者 |
|------|------|
| `README.md` | 人类概览 |
| `SKILL.md` | Agent 主流程（本文件） |
| `references/portable/api-setup.md` | 人类配 API |
| `references/portable/report-bundle-schema.md` | Agent / 集成 |
| `references/portable/report-template.md` | Agent 成稿 |
| `references/portable/referral-analysis.md` | 可选的外链 Referral 归因与专项报告契约 |
| `references/extensions.md` | 未来 Ads/Social/看板 |
| `config/*.example.yaml` | 复制后改名 |

---

## §11 故障排查

| 现象 | 可能原因 | 处理 |
|------|----------|------|
| GSC 403 / 404 | 服务账号未加 Full 权限；`GSC_SITE_URL` 与属性不一致 | 核对 Search Console 用户列表与 URL 前缀（含尾斜杠） |
| GA4 403 | 服务账号未加 Property Viewer | GA4 Admin → Property access |
| Bing HTTP 401 | API Key 无效或站点未验证 | 重新 Generate API Key |
| `fetch-all` 跳过 Bing | 未设 `BING_API_KEY` | 可选；GSC 与 GA4 齐全时 `d0_dataSource=api-auto` |
| `d1_periodAligned=false` | `REPORT_WEEK_END` 不是周日 | 改为该周周日，如 `2026-08-23` |
| `d4` 过低 | GSC page path 与 GA4 landingPage 不一致 | 检查 trailing slash、多域名；见 landing-page-rules |
| GSC 点击为 0 | 新站 / 属性 URL 错误 / 数据延迟 2–3 天 | 确认属性；早期站点看趋势 |
| merge 找不到文件 | 未跑 fetch 或 `REPORT_WEEK_END` 与文件名后缀不一致 | 统一环境变量后重跑 |
| 品牌词全为非品牌 | 未复制 `brand-query-registry.yaml` | 从 example 复制并填 patterns |
