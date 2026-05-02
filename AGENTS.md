## 项目概述
- **名称**: 发票PDF批量解析与结构化输出工作流
- **功能**: 支持上传发票类PDF文件，自动提取发票关键信息（发票抬头、金额、发票代码、日期、明细项等），支持多页PDF批量解析，生成JSON或表格格式的结构化输出

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| parse_file | `graphs/graph.py` | task | 解析发票文件（PDF或图片），提取每页内容 | - |
| process_pages | `graphs/graph.py` | looparray | 循环处理发票每一页，提取发票信息 | `config/invoice_extract_llm_cfg.json` |
| aggregate_all | `graphs/graph.py` | task | 聚合所有发票文件的提取结果 | - |
| format_output | `graphs/graph.py` | task | 将汇总结果格式化为JSON和表格输出 | - |
| pdf_parse_node | `graphs/nodes/pdf_parse_node.py` | task | PDF解析节点实现 | - |
| single_page_extract_node | `graphs/nodes/single_page_extract_node.py` | agent | 单页发票提取（调用LLM） | `config/invoice_extract_llm_cfg.json` |
| result_aggregate_node | `graphs/nodes/result_aggregate_node.py` | task | 结果汇总节点实现 | - |
| result_format_node | `graphs/nodes/result_format_node.py` | task | 结果格式化节点实现 | - |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| page_loop_subgraph | `graphs/loop_graph.py` | 多页PDF循环处理子图 | process_pages |

## 技能使用
- 节点`process_pages`和`single_page_extract_node`使用技能**大语言模型**
- 节点`parse_file`使用技能**fetch-url**

## 工作流输入输出
### 输入
```json
{
  "invoice_files": [
    {"url": "https://example.com/invoice.pdf", "file_type": "document"}
  ],
  "output_format": "json"  // 可选: json, table, both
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
