"""
发票解析工作流 - 主图编排
DAG结构：文件预处理 -> 发票提取 -> 金额判断 -> (飞书通知 & 多维表格写入) -> 合并结果
"""
import logging
from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from langchain_core.runnables import RunnableConfig

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    FilePreprocessInput,
    AmountCheckInput,
    FeishuNotifyInput,
    FeishuBitableInput,
    MergeResultsInput
)
from graphs.nodes.file_preprocess_node import file_preprocess_node
from graphs.nodes.invoice_extract_node import invoice_extract_node
from graphs.nodes.amount_check_node import amount_check_node
from graphs.nodes.feishu_final_notify_node import feishu_final_notify_node
from graphs.nodes.feishu_bitable_node import feishu_bitable_node
from graphs.nodes.merge_results_node import merge_results_node

logger = logging.getLogger(__name__)

# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
# 文件预处理节点
builder.add_node(
    "file_preprocess",
    file_preprocess_node
)

# 发票内容提取节点（使用Vision模型）
builder.add_node(
    "invoice_extract",
    invoice_extract_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/invoice_extract_llm_cfg.json"
    }
)

# 金额判断节点
builder.add_node(
    "amount_check",
    amount_check_node
)

# 飞书最终通知节点
builder.add_node(
    "feishu_final_notify",
    feishu_final_notify_node
)

# 飞书多维表格写入节点
builder.add_node(
    "feishu_bitable",
    feishu_bitable_node,
    metadata={
        "title": "将发票解析结果写入到飞书多维表格中https://jcnw3g8qo66c.feishu.cn/wiki/A5BNwTa3Ric7JxkAdidc7II5nVg?ai_entrance_source=base_home&conversationId=7638282506418425052&table=tblkXPurRdyHAx4a&view=vew8NWhZ9O",
        "description": "将发票解析结果写入到飞书多维表格中https://jcnw3g8qo66c.feishu.cn/wiki/A5BNwTa3Ric7JxkAdidc7II5nVg?ai_entrance_source=base_home&conversationId=7638282506418425052&table=tblkXPurRdyHAx4a&view=vew8NWhZ9O",
        "app_token": "A5BNwTa3Ric7JxkAdidc7II5nVg",
        "table_id": "tblkXPurRdyHAx4a"
    }
)

# 合并结果节点
builder.add_node(
    "merge_results",
    merge_results_node
)

# 设置入口点
builder.set_entry_point("file_preprocess")

# 添加边
builder.add_edge("file_preprocess", "invoice_extract")
builder.add_edge("invoice_extract", "amount_check")

# 金额判断后并行执行飞书通知和多维表格写入
builder.add_edge("amount_check", "feishu_final_notify")
builder.add_edge("amount_check", "feishu_bitable")

# 合并结果节点
builder.add_edge(["feishu_final_notify", "feishu_bitable"], "merge_results")
builder.add_edge("merge_results", END)

# 编译图
main_graph = builder.compile()

logger.info("发票解析工作流编译完成")
