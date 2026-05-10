# 发票解析工作流

## 项目概述
- **名称**: 发票PDF批量解析工作流
- **功能**: 批量解析发票图片/PDF，提取结构化信息，支持飞书消息推送

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| file_preprocess | `nodes/file_preprocess_node.py` | task | 预处理发票文件列表 | - |
| invoice_extract | `nodes/invoice_extract_node.py` | agent | Vision模型提取发票信息 | `config/invoice_extract_llm_cfg.json` |
| amount_check | `nodes/amount_check_node.py` | task | 金额判断(>5000大额/≤5000小额) | - |
| feishu_final_notify | `nodes/feishu_final_notify_node.py` | task | 飞书消息推送(卡片/文本/富文本) | - |
| merge_results | `nodes/merge_results_node.py` | task | 合并最终输出结果 | - |

**类型说明**: task(任务节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 技能使用
- 节点`invoice_extract`使用技能LLM（Vision模型）

## 配置说明
- 大模型配置: `config/invoice_extract_llm_cfg.json`
- 飞书Webhook URL: 内置于 `feishu_final_notify_node.py`
