---
title: 数据健康检查 D0–D5
description: 定义周报数据源、周期、维度与对齐检查
type: spec
date: 2026-10-21
---

# 数据健康检查 D0–D5

报告生成前必须检查。自动化模式读 `healthCheck`；手动模式人工对照。

| ID | 检查项 | 通过标准 | 失败处理 |
|----|--------|----------|----------|
| **D0** | 数据来源 | GSC 与 GA4 均存在则 `api-auto`；任一缺失则 `partial` | 标注缺失来源，跳过依赖章节；Bing 可选 |
| **D1** | 周期对齐 | current/previous 各 7 天 Mon–Sun；与手动块 week 一致 | 暂停生成，修正 `REPORT_WEEK_END` |
| **D2** | GSC 维度 | pages、queries、countries、devices 均有行 | 缺则标注「§X 无法生成」 |
| **D3** | GA4 / Bing | `d3_ga4Present` / `d3_bingPresent` | 无 GA4 跳过行为章节；无 Bing 跳过双引擎章 |
| **D4** | 页面对齐 | 双源存在时计算；仅与项目配置的阈值比较 | 低于项目阈值则警告；无双源时为未知 |
| **D5** | 量级 | 仅在项目配置了可信历史区间且 GSC 存在时判断 | 超出区间则核对周期/属性；未配置时为未知 |

---

## 多源对账要点

| 现象 | 原因 |
|------|------|
| GSC 点击 ≠ GA4 Organic sessions | 定义不同；GA4 含 JS 拦截、采样 |
| query 维度加总 < overall | 匿名 query 过滤及 API 行数限制等；不可假定固定隐藏比例 |
| 当前包的 GSC overall 低于界面总量 | overall 由返回的 page 行加总，可能受 API 行数上限或截断影响；不能在未核对前称为真实全站总量 |
| Bing URL 字段名 Query | 实为 page URL，需 stripDomain 后与 GSC 对齐 |
| 双计 | 页面硬编码 gtag + GTM 同时存在 |

**多源核查**：GSC（搜索侧）、GA4（到站行为）与可选 Bing（第二搜索引擎）使用不同口径；趋势同向是线索，不是数据正确或原因成立的证明。
