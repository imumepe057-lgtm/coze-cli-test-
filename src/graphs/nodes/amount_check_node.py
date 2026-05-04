"""
金额判断节点
根据发票金额判断是"大额待审批"还是"小额免审批"
"""
import logging
from typing import Literal
from pydantic import Field
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AmountCheckInput, AmountCheckOutput

logger = logging.getLogger(__name__)


def amount_check_node(
    state: AmountCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AmountCheckOutput:
    """
    title: 金额判断
    desc: 根据发票金额判断标签，金额>5000为"大额待审批"，否则为"小额免审批"
    integrations: 无
    """
    ctx = runtime.context
    logger.info(f"金额判断节点开始执行，当前金额: {state.grand_total_numeric}")
    
    try:
        # 金额阈值5000
        threshold = 5000.0
        
        if state.grand_total_numeric > threshold:
            amount_tag = "大额待审批"
        else:
            amount_tag = "小额免审批"
        
        logger.info(f"金额判断结果: {amount_tag}")
        
        return AmountCheckOutput(amount_tag=amount_tag)
        
    except Exception as e:
        logger.error(f"金额判断异常: {e}")
        return AmountCheckOutput(amount_tag="小额免审批")  # 默认小额


def should_approve_large_amount(state: AmountCheckInput) -> Literal["large_amount_tag", "small_amount_tag"]:
    """
    title: 判断金额分支
    desc: 判断发票金额是否大于5000
    """
    if state.grand_total_numeric > 5000.0:
        return "large_amount_tag"
    else:
        return "small_amount_tag"
