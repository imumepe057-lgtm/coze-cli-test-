# 发票解析工作流

## 项目概述
- **名称**: 发票PDF批量解析工作流
- **功能**: 批量解析发票图片/PDF，提取结构化信息，支持飞书消息推送和飞书多维表格写入

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| file_preprocess | `nodes/file_preprocess_node.py` | task | 预处理发票文件列表 | - |
| invoice_extract | `nodes/invoice_extract_node.py` | agent | Vision模型提取发票信息 | `config/invoice_extract_llm_cfg.json` |
| amount_check | `nodes/amount_check_node.py` | task | 金额判断(>5000大额/≤5000小额) | - |
| feishu_final_notify | `nodes/feishu_final_notify_node.py` | task | 飞书消息推送(卡片/文本/富文本) | - |
| feishu_bitable | `nodes/feishu_bitable_node.py` | task | 写入飞书多维表格https://jcnw3g8qo66c.feishu.cn/wiki/A5BNwTa3Ric7JxkAdidc7II5nVg?ai_entrance_source=base_home&conversationId=7638282506418425052&table=tblkXPurRdyHAx4a&view=vew8NWhZ9O | 内置配置 |
| merge_results | `nodes/merge_results_node.py` | task | 合并最终输出结果 | - |

**类型说明**: task(任务节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 工作流结构
```
start -> file_preprocess -> invoice_extract -> amount_check -> (feishu_final_notify & feishu_bitable) -> merge_results -> end
```

## 技能使用
- 节点`invoice_extract`使用技能LLM（Vision模型）
- 节点`feishu_bitable`使用技能飞书多维表格

## 配置说明
- 大模型配置: `config/invoice_extract_llm_cfg.json`
- 飞书Webhook URL: 内置于 `feishu_final_notify_node.py`
- 飞书多维表格: 通过入参 `feishu_app_token` 和 `feishu_table_id` 配置
