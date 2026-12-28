# lesiai-data-sample

乐思AI 行业数据包的**脱敏样例包**：100 条合成企业记录，覆盖 E/I/R/S/B 五维字段，零依赖 Python 包 + CLI + JSONL/CSV 数据。

- 免费、可离线使用，适合字段评估、数据管道联调、教学和 Demo
- 100 条记录全部是**合成脱敏数据**：企业名含“示例”，域名统一 `.example` 保留后缀，邮箱/电话均为占位
- 字段口径对齐乐思AI 行业数据包：E 实体、I 行业、R 地域、S 站点/AI 状态、B 业务属性（贸易角色/模式/目标市场/英文站/Export Score 等）
- 完整数据包（按行业 × 地域切片、RMB 定价）在 <https://www.lesiai.cn/data/>；本样例只证明字段和质量口径

## 快速开始

直接从源码目录运行（无需安装）：

```bash
PYTHONPATH=src python -m lesiai_data_sample demo
PYTHONPATH=src python -m lesiai_data_sample list --region 广东 --min-score 70 --has-contact true
PYTHONPATH=src python -m lesiai_data_sample stats --industry 智能制造
PYTHONPATH=src python -m lesiai_data_sample fields
PYTHONPATH=src python -m lesiai_data_sample show sample-001
```

或克隆后安装为命令（源码安装，无需等 PyPI）：

```bash
git clone https://github.com/apollozhg/lesiai-data-sample.git
cd lesiai-data-sample
pip install -e .
lesiai-data-sample demo
lesiai-data-sample list --region 广东 --target-market Europe --format jsonl
```

也可以从 [GitHub Releases](https://github.com/apollozhg/lesiai-data-sample/releases) 下载 wheel 后 `pip install lesiai_data_sample-0.1.0-py3-none-any.whl`。

代码中直接加载：

```python
from lesiai_data_sample import load_sample, filter_rows, summarize

rows = load_sample()
gd = filter_rows(rows, region="广东", min_score=70, has_contact=True)
print(len(gd), summarize(gd)["mean_score"])
```

## 数据文件

- `src/lesiai_data_sample/data/sample_entities.jsonl`：100 行 JSONL（每行一个实体）
- `src/lesiai_data_sample/data/sample_entities.csv`：同数据的 CSV 版本
- `docs/FIELDS.md`：E/I/R/S/B 字段说明与取值
- `scripts/generate_sample.py`：确定性生成脚本（可复现）

## 字段摘要

| 维度 | 字段 |
| --- | --- |
| E | `entity_type`, `entity_type_label`, `name`, `domain` |
| I | `industry`, `category`, `tags` |
| R | `region`, `province`, `city` |
| S | `ai_score`, `grade`, `crawl_score`, `extract_score`, `cite_score`, `has_llms_txt`, `has_jsonld`, `has_faq`, `has_param_table` |
| B | `trade_role`, `trade_mode`, `target_markets`, `has_english_site`, `has_multilang`, `has_inquiry_form`, `has_whatsapp`, `export_score`, `public_email`, `public_phone`, `has_contact` |

## 使用边界

- 禁止把本样例当作真实企业清单或真实统计结论引用。
- 免费版解决“字段长什么样、能怎么筛”；完整数据包解决“真实样本、覆盖率、行业报告与持续更新”，入口：<https://www.lesiai.cn/data/>。

## English

`lesiai-data-sample` is a zero-dependency Python package with 100 synthetic, sanitized China business entity records using the E/I/R/S/B field schema. It ships as JSONL + CSV plus a small CLI (`demo`, `list`, `stats`, `fields`, `show`). All domains use `.example`, and all contacts are placeholders. Full curated datasets and industry reports are available at <https://www.lesiai.cn/data/>.

## Test

```bash
python -m unittest discover -s tests -v
```

MIT License.
