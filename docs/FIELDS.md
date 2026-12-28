# 字段说明 · lesiai-data-sample

本样例包含 100 条**合成数据**，用于演示乐思AI 行业数据包的五维口径（E/I/R/S/B）与字段结构。所有企业名、域名、邮箱和电话均为占位内容，其中域名统一使用保留后缀 `.example`。

## 五维口径

| 维度 | 含义 | 字段 |
| --- | --- | --- |
| E | 实体类型（Entity） | `entity_type`, `entity_type_label`, `name`, `domain` |
| I | 行业与品类（Industry） | `industry`, `category`, `tags` |
| R | 地域（Region） | `region`, `province`, `city` |
| S | 站点/AI 状态（Score & Signals） | `ai_score`, `grade`, `crawl_score`, `extract_score`, `cite_score`, `has_llms_txt`, `has_jsonld`, `has_faq`, `has_param_table` |
| B | 业务属性（Business） | `trade_role`, `trade_mode`, `target_markets`, `has_english_site`, `has_multilang`, `has_inquiry_form`, `has_whatsapp`, `export_score`, `public_email`, `public_phone`, `has_contact` |

其他字段：`id`、`sample`（固定为 `true`）、`source`、`confidence`、`collected_at`。

## 取值说明

- `entity_type`：`exporter_factory`（出口制造企业）、`trading_company`（贸易公司）、`service_provider`（服务商）、`domestic_manufacturer`（内贸制造企业）
- `trade_role`：`manufacturer`、`trading_company`、`service_provider`
- `trade_mode`：`export`、`both`、`domestic`
- `grade`：`ai_score` 的等级映射：`A` ≥ 80，`B` ≥ 60，`C` ≥ 40，其余为 `D`
- `has_contact`：是否存在可公开的商务联系方式（样例中为占位邮箱/电话）
- `target_markets`：字符串数组，例如 `["Europe", "North America"]`

## 使用边界

- 本样例可免费用于字段评估、数据管道联调与 Demo。
- 不代表真实企业数量、真实评分分布或真实联系方式。
- 完整行业数据包只提供聚合统计与符合口径的公开商务信息，按行业 × 地域切片，在 <https://www.lesiai.cn/data/> 获取。
