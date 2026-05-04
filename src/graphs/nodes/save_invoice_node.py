"""
保存发票数据到数据库节点
"""
import os
import json
import logging
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from postgrest.exceptions import APIError
from graphs.state import SaveInvoiceInput, SaveInvoiceOutput
from storage.database.supabase_client import get_supabase_client

logger = logging.getLogger(__name__)


def save_invoice_node(
    state: SaveInvoiceInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SaveInvoiceOutput:
    """
    title: 保存发票数据到数据库
    desc: 将解析后的发票结构化数据保存到Supabase数据库
    integrations: Supabase数据库
    """
    ctx = runtime.context
    logger.info("开始保存发票数据到数据库")

    try:
        client = get_supabase_client()

        # 从发票数据中提取字段
        invoice = state.invoice_data
        buyer = invoice.get("buyer", {})
        seller = invoice.get("seller", {})
        items = invoice.get("items", [])

        # 将数值字段转为文本字符串
        def to_str(value):
            if value is None:
                return None
            if isinstance(value, (int, float)):
                return str(value)
            return str(value)

        # 构建数据库记录（所有字段为文本类型）
        record = {
            "invoice_type": to_str(invoice.get("invoice_type")),
            "invoice_number": to_str(invoice.get("invoice_number")),
            "invoice_code": to_str(invoice.get("invoice_code")),
            "issue_date": to_str(invoice.get("issue_date")),
            "buyer_name": to_str(buyer.get("name")),
            "buyer_tax_id": to_str(buyer.get("tax_id")),
            "seller_name": to_str(seller.get("name")),
            "seller_tax_id": to_str(seller.get("tax_id")),
            "total_amount": to_str(invoice.get("total_amount")),
            "total_tax": to_str(invoice.get("total_tax")),
            "grand_total": to_str(invoice.get("grand_total")),
            "grand_total_numeric": to_str(invoice.get("grand_total_numeric")),
            "remarks": to_str(invoice.get("remarks")),
            "issuer": to_str(invoice.get("issuer")),
            # raw_data 转为JSON字符串存储
            "raw_data": json.dumps({
                "buyer": buyer,
                "seller": seller,
                "items": items
            }, ensure_ascii=False),
            "source_file": to_str(state.source_file),
            "output_format": to_str(state.output_format),
            "approval_tag": to_str(state.amount_tag)  # 审批标签
        }

        logger.info(f"准备插入数据库记录: invoice_number={record.get('invoice_number')}")

        # 插入数据库
        response = client.table("invoice_records").insert(record).execute()

        # response.data 类型推断问题，使用类型转换
        data_list = list(response.data) if response.data else []
        if data_list and len(data_list) > 0:
            first_record = dict(data_list[0])
            record_id = first_record.get("id")
            logger.info(f"发票数据保存成功, record_id={record_id}")
            return SaveInvoiceOutput(
                saved=True,
                record_id=record_id,
                message="发票数据保存成功"
            )
        else:
            logger.warning("发票数据插入后无返回数据")
            return SaveInvoiceOutput(
                saved=False,
                record_id=None,
                message="发票数据插入后无返回"
            )

    except APIError as e:
        error_msg = f"数据库API错误: {e.message}"
        logger.error(error_msg)
        return SaveInvoiceOutput(
            saved=False,
            record_id=None,
            message=error_msg
        )
    except Exception as e:
        error_msg = f"保存发票数据失败: {str(e)}"
        logger.error(error_msg)
        return SaveInvoiceOutput(
            saved=False,
            record_id=None,
            message=error_msg
        )
