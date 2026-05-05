"""
分支2任务节点 aqvMqaaIC_ZoH57QgC-gR
执行并行分支2的任务逻辑
"""
import logging
from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context


class AqvmaaNodeInput(BaseModel):
    """节点输入"""
    invoice_number: Optional[str] = Field(default=None, description="发票号码")
    seller_name: Optional[str] = Field(default=None, description="卖方名称")


class AqvmaaNodeOutput(BaseModel):
    """节点输出"""
    status: str = Field(default="success", description="执行状态")
    message: str = Field(default="分支2任务执行完成", description="执行消息")
    processed_invoice: str = Field(default="", description="处理的发票号码")


def aqvmaa_node(
    state: AqvmaaNodeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AqvmaaNodeOutput:
    """
    title: 分支2任务
    desc: 并行分支2任务节点，处理发票数据
    integrations: 无
    """
    logger = logging.getLogger(__name__)
    
    invoice_num = state.invoice_number or "未知"
    seller = state.seller_name or "未知"
    
    logger.info(f"分支2开始处理发票: {invoice_num}, 卖方: {seller}")
    
    # 分支2任务逻辑：记录发票处理日志
    processed_msg = f"发票 {invoice_num} 由分支2处理完成，卖方: {seller}"
    
    return AqvmaaNodeOutput(
        status="success", 
        message="分支2任务执行完成",
        processed_invoice=processed_msg
    )
