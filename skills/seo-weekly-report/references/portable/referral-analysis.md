---
title: Referral 外链归因与专项报告
description: 定义可选的外链登记表与 Referral 匹配规则
type: spec
date: 2026-10-21
---

# Referral 外链归因与专项报告

仅在项目提供 `backlink-registry.yaml`，并要求分析已追踪外链的 Referral 表现时读取本文件。普通 SEO 周报不加载。

## 1. SSOT 边界

| 信息 | 单一维护源 |
|---|---|
| 通用归因顺序、健康检查、报告结构 | 本文件 |
| 项目域名、排除域、事件名、外链状态与目标页 | 项目的 `backlink-registry.yaml` |
| 项目页面分类 | 项目配置或分类器 |
| 当周数值 | `referral-bundle-YYYY-MM-DD.json` 或当周 GA4 导出 |

不得把示例阈值、历史报告或项目说明反向写成产品事实。

## 2. 输入与模式

自动模式至少需要：

- `backlink-registry.yaml`：读取 `status: live` 的记录；
- `referral-bundle-YYYY-MM-DD.json`：本周与上周两个等长周期；
- 项目页面分类规则；
- 上周报告和当周外链变更可选。

手动降级模式使用 GA4 导出的 Referral `Session source / medium`、`Landing page × Session source`、可选的 `Page referrer × Landing page` 与事件数据。缺少哪类数据，就跳过依赖它的结论并标注精度限制。

## 3. 归因规则

按以下优先级匹配，禁止重复计数：

1. `pageReferrer` 的域名和文章 path 精确匹配 registry URL；
2. `sessionSource` 匹配 registry domain；
3. 明确配置的 UTM source/medium/campaign 匹配。

同域存在多篇文章且只有域名级数据时，只能报告域名级总量，标注 `DOMAIN_LEVEL_AMBIGUOUS`；不得把总量完整复制给每篇文章。自有域、支付域和 registry 中的排除域不计入外链 Referral。

## 4. 数据健康

生成分析前检查：

| 检查 | 失败处理 |
|---|---|
| 当前与对比周期等长且对齐 | 停止环比计算 |
| registry 至少一条 live 记录 | 不生成单链分析 |
| GA4 Referral 数据存在 | 标明零数据或属性/周期待核查 |
| `pageReferrer` 覆盖率 | 覆盖不足时降级为域名级归因 |
| 量级与历史基线合理 | 标注属性、hostname 或筛选器风险 |

必须区分“真实零流量”和“无法归因”。Referral 为零时依次检查：链接是否仍存在、目标域是否正确、重定向是否丢失 referrer、GA4 属性/hostname 是否正确、排除规则是否误伤，以及是否需要补 UTM。

## 5. 分析维度

- 全站 Referral 与已追踪外链 Referral 的规模和占比；
- 单链 sessions、users、engagement、落地页和事件；
- 实际落地页与 registry `targetUrl` 的匹配度；
- 按主题簇、批次与落地页类型聚合；
- registry 之外的新 Referral 来源；
- 发布后零流量、环比骤降、低目标页匹配和域名级歧义。

阈值应优先来自项目配置或历史基线。没有项目阈值时，可将以下值作为待验证的初始告警，而不是行业基准：发布满 7 天仍为 0 sessions、周环比下降超过 40%、目标页匹配率低于 20%、`pageReferrer` 覆盖率低于 40%。

## 6. 输出方式

用户要求专项报告时输出：

1. 数据健康与归因精度；
2. 核心看板；
3. 单链效果；
4. 落地页与目标页匹配；
5. 转化事件（有数据才写）；
6. 主题簇与批次；
7. 异常、新来源和下一步动作。

用户要求全站 SEO 周报时，将 Referral 作为独立小节并保持篇幅服从主要搜索结论；不要复制一份完整专项报告。

所有数字必须能追溯到当周 bundle 或导出。建议必须明确对应异常、机会或缺失数据，不能只罗列指标。

## 7. Bundle 最小字段

自动化实现可提供以下块；字段缺失时按实际数据降级：

- `period`
- `referralOverview`
- `trackedBacklinksOverview`
- `backlinks[]`
- `landingPageSummary[]`
- `topicClusterSummary[]`
- `unmatchedReferralSources[]`
- `healthCheck`

`backlinks[]` 至少应保留 registry ID、URL、domain、targetUrl、publishedAt、matchMethod、current、previous、landingPages、events 和 alerts，确保报告可以追溯到单链。
