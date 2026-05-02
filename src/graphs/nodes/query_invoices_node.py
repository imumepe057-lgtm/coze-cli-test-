"""
查询发票数据节点
"""
import logging
from typing import Optional, List, Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from postgrest.exceptions import APIError
from graphs.state import QueryInvoicesInput, QueryInvoicesOutput
from storage.database.supabase_client import get_supabase_client

logger = logging.getLogger(__name__)


def query_invoices_node(
    state: QueryInvoicesInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> QueryInvoicesOutput:
    """
    title: 查询发票数据
    desc: 从数据库查询历史发票记录
    integrations: Supabase数据库
    """
    ctx = runtime.context
    logger.info("开始查询发票数据")

    try:
        client = get_supabase_client()

        # 构建查询
        query = client.table("invoice_records").select("*")

        # 按发票号码查询
        if state.invoice_number:
            query = query.eq("invoice_number", state.invoice_number)

        # 按买方名称查询
        if state.buyer_name:
            query = query.ilike("buyer_name", f"%{state.buyer_name}%")

        # 按卖方名称查询
        if state.seller_name:
            query = query.ilike("seller_name", f"%{state.seller_name}%")

        # 按日期范围查询
        if state.start_date:
            query = query.gte("issue_date", state.start_date)
        if state.end_date:
            query = query.lte("issue_date", state.end_date)

        # 排序并限制数量
        query = query.order("created_at", desc=True).limit(state.limit)

        # 执行查询
        response = query.execute()

        records = response.data if response.data else []
        logger.info(f"查询到 {len(records)} 条发票记录")

        return QueryInvoicesOutput(
            records=records,
            total_count=len(records)
        )

    except APIError as e:
        error_msg = f"数据库API错误: {e.message}"
        logger.error(error_msg)
        return QueryInvoicesOutput(
            records=[],
            total_count=0
        )
    except Exception as e:
        error_msg = f"查询发票数据失败: {str(e)}"
        logger.error(error_msg)
        return QueryInvoicesOutput(
            records=[],
            total_count=0
        )
