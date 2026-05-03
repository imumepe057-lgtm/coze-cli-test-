## 项目概述
- **名称**: 发票PDF批量解析与结构化输出工作流
- **功能**: 支持上传发票类PDF文件，自动提取发票关键信息（发票抬头、金额、发票代码、日期、明细项等），支持多页PDF批量解析，生成JSON或表格格式的结构化输出，数据自动存储到数据库

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| parse_file | `graphs/graph.py` | task | 解析发票文件（PDF或图片），提取每页内容 | - |
| process_pages | `graphs/graph.py` | looparray | 循环处理发票每一页，提取发票信息 | `config/invoice_extract_llm_cfg.json` |
| aggregate_all | `graphs/graph.py` | task | 聚合所有发票文件的提取结果 | - |
| format_output | `graphs/graph.py` | task | 将汇总结果格式化为JSON和表格输出 | - |
| save_to_database | `graphs/graph.py` | task | 将发票数据保存到Supabase数据库 | - |
| pdf_parse_node | `graphs/nodes/pdf_parse_node.py` | task | PDF解析节点实现 | - |
| single_page_extract_node | `graphs/nodes/single_page_extract_node.py` | agent | 单页发票提取（调用LLM） | `config/invoice_extract_llm_cfg.json` |
| result_aggregate_node | `graphs/nodes/result_aggregate_node.py` | task | 结果汇总节点实现 | - |
| result_format_node | `graphs/nodes/result_format_node.py` | task | 结果格式化节点实现 | - |
| save_invoice_node | `graphs/nodes/save_invoice_node.py` | task | 保存发票数据到数据库 | - |
| query_invoices_node | `graphs/nodes/query_invoices_node.py` | task | 从数据库查询发票记录 | - |
| feishu_message_node | `graphs/nodes/feishu_message_node.py` | task | 发送飞书消息通知 | - |
| send_feishu_message | `graphs/graph.py` | task | 飞书消息发送入口节点 | - |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| page_loop_subgraph | `graphs/loop_graph.py` | 多页PDF循环处理子图 | process_pages |

## 数据库表结构
### invoice_records 表（所有字段均为文本类型）
| 字段 | 类型 | 说明 |
|-----|------|-----|
| id | int | 主键 |
| invoice_type | text | 发票类型 |
| invoice_number | text | 发票号码 |
| invoice_code | text | 发票代码 |
| issue_date | text | 开票日期 |
| buyer_name | text | 买方名称 |
| buyer_tax_id | text | 买方税号 |
| seller_name | text | 卖方名称 |
| seller_tax_id | text | 卖方税号 |
| total_amount | text | 金额合计 |
| total_tax | text | 税额合计 |
| grand_total | text | 价税合计 |
| grand_total_numeric | text | 价税合计金额 |
| remarks | text | 备注信息 |
| issuer | text | 开票人 |
| raw_data | text | 原始解析数据(JSON字符串) |
| source_file | text | 来源文件 |
| output_format | text | 输出格式 |
| created_at | timestamptz | 创建时间 |

## 技能使用
- 节点`process_pages`和`single_page_extract_node`使用技能**大语言模型**
- 节点`parse_file`使用技能**fetch-url**
- 节点`save_invoice_node`和`query_invoices_node`使用技能**Supabase数据库**
- 节点`feishu_message_node`使用技能**飞书消息**

## 工作流输入输出
### 输入
```json
{
  "invoice_files": [
    {"url": "https://example.com/invoice.pdf", "file_type": "document"}
  ],
  "output_format": "json",  // 可选: json, table, both
  "feishu_message_type": "none"  // 可选: none不发送, text文本消息, post富文本消息, interactive卡片消息
}
```

### 输出
```json
{
  "structured_results": [...],
  "summary": {
    "total_invoices": 1,
    "total_amount": 799.00
  },
  "total_count": 1,
  "total_amount": 799.00
}
```
