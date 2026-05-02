"""
结果汇总节点
汇总多个发票页面的提取结果
"""
import json
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ResultAggregateInput, ResultAggregateOutput


def result_aggregate_node(
    state: ResultAggregateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ResultAggregateOutput:
    """
    title: 结果汇总
    desc: 将多个发票页面的提取结果进行汇总，统计总数量和总金额
    integrations: 无
    """
    ctx = runtime.context

    aggregated_results = []
    total_amount = 0.0
    total_count = 0

    for result in state.invoice_results:
        # 处理两种可能的格式：
        # 1. 包装格式: {"extracted": true, "invoice_info": {...}}
        # 2. 直接格式: {...发票信息}
        
        invoice = None
        if isinstance(result, dict):
            if "extracted" in result and "invoice_info" in result:
                # 包装格式
                if result.get("extracted") and result.get("invoice_info"):
                    invoice = result["invoice_info"]
            else:
                # 直接格式（可能是发票信息或包含error）
                invoice = result
        
        if invoice is None:
            continue
            
        # 跳过错误记录
        if "error" in invoice and not any(k for k in invoice.keys() if k not in ["error", "_source_file", "_source_page"]):
            continue

        # 添加到结果列表
        aggregated_results.append(invoice)

        # 累加金额
        grand_total = invoice.get("grand_total_numeric", 0)
        if isinstance(grand_total, (int, float)):
            total_amount += grand_total
            total_count += 1
        elif isinstance(grand_total, str):
            # 尝试从字符串提取数字
            try:
                # 移除可能的货币符号和逗号
                clean_amount = grand_total.replace("¥", "").replace(",", "").replace("元", "")
                total_amount += float(clean_amount)
                total_count += 1
            except ValueError:
                pass

    # 生成汇总信息
    summary = {
        "total_invoices": total_count,
        "total_amount": round(total_amount, 2),
        "total_amount_formatted": f"¥{total_amount:,.2f}",
        "processed_files": len(state.invoice_results)
    }

    return ResultAggregateOutput(
        aggregated_results=aggregated_results,
        summary=summary,
        total_count=total_count,
        total_amount=round(total_amount, 2)
    )
