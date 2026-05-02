"""
结果格式化节点
将汇总后的发票结果格式化为JSON或表格输出
"""
import json
from typing import List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ResultFormatInput, ResultFormatOutput


def result_format_node(
    state: ResultFormatInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ResultFormatOutput:
    """
    title: 结果格式化
    desc: 将发票结果格式化为JSON或表格格式
    integrations: 无
    """
    ctx = runtime.context

    # 生成JSON输出
    json_output = json.dumps({
        "invoices": state.aggregated_results,
        "summary": state.summary,
        "total_count": len(state.aggregated_results),
        "total_amount": state.summary.get("total_amount", 0)
    }, ensure_ascii=False, indent=2)

    # 生成表格输出
    table_output = generate_table_output(state.aggregated_results)

    return ResultFormatOutput(
        json_output=json_output,
        table_output=table_output,
        structured_results=state.aggregated_results,
        summary=state.summary,
        total_count=len(state.aggregated_results),
        total_amount=state.summary.get("total_amount", 0)
    )


def generate_table_output(invoices: List[Dict[str, Any]]) -> str:
    """生成表格格式输出"""
    if not invoices:
        return "无发票数据"

    # 表头
    headers = ["序号", "发票号码", "开票日期", "购买方", "销售方", "价税合计", "发票类型"]

    # 构建表格行
    rows = []
    for idx, invoice in enumerate(invoices, 1):
        row = [
            str(idx),
            invoice.get("invoice_number", "-"),
            invoice.get("issue_date", "-"),
            invoice.get("buyer", {}).get("name", "-") if isinstance(invoice.get("buyer"), dict) else str(invoice.get("buyer", "-")),
            invoice.get("seller", {}).get("name", "-") if isinstance(invoice.get("seller"), dict) else str(invoice.get("seller", "-")),
            f"¥{invoice.get('grand_total_numeric', 0):,.2f}" if isinstance(invoice.get("grand_total_numeric"), (int, float)) else str(invoice.get("grand_total_numeric", "-")),
            invoice.get("invoice_type", "-")
        ]
        rows.append(row)

    # 计算列宽
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # 生成表格
    def format_row(row_data):
        return "| " + " | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row_data)) + " |"

    def format_separator():
        return "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    table_lines = [
        format_separator(),
        format_row(headers),
        format_separator()
    ]

    for row in rows:
        table_lines.append(format_row(row))

    table_lines.append(format_separator())

    # 添加汇总行
    total_amount = sum(
        invoice.get("grand_total_numeric", 0) if isinstance(invoice.get("grand_total_numeric"), (int, float)) else 0
        for invoice in invoices
    )
    table_lines.append("")
    table_lines.append(f"总计: {len(invoices)} 张发票, 价税合计: ¥{total_amount:,.2f}")

    return "\n".join(table_lines)
