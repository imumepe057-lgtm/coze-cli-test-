"""
分支1任务节点 yhXZJiPgLK7YhmOnbCcYU
执行并行分支1的任务逻辑
"""
import logging
from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context


class YhxzjpNodeInput(BaseModel):
    """节点输入"""
    invoice_number: Optional[str] = Field(default=None, description="发票号码")
    buyer_name: Optional[str] = Field(default=None, description="买方名称")


class YhxzjpNodeOutput(BaseModel):
    """节点输出"""
    status: str = Field(default="success", description="执行状态")
    message: str = Field(default="分支1任务执行完成", description="执行消息")
    processed_invoice: str = Field(default="", description="处理的发票号码")


def yhxzjp_node(
    state: YhxzjpNodeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> YhxzjpNodeOutput:
    """
    title: 分支1任务
    desc: 并行分支1任务节点，处理发票数据
    integrations: 无
    """
    logger = logging.getLogger(__name__)
    
    invoice_num = state.invoice_number or "未知"
    buyer = state.buyer_name or "未知"
    
    logger.info(f"分支1开始处理发票: {invoice_num}, 买方: {buyer}")
    
    # 分支1任务逻辑：记录发票处理日志
    processed_msg = f"发票 {invoice_num} 由分支1处理完成，买方: {buyer}"
    
    return YhxzjpNodeOutput(
        status="success", 
        message="分支1任务执行完成",
        processed_invoice=processed_msg
    )
