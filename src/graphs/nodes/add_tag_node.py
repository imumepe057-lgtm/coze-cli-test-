"""
添加标签节点
为发票添加审批标签：大额待审批/小额免审批
"""
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AddTagInput, AddTagOutput

logger = logging.getLogger(__name__)


def add_large_amount_tag_node(
    state: AddTagInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AddTagOutput:
    """
    title: 大额待审批标签
    desc: 为大额发票添加"大额待审批"标签
    integrations: 无
    """
    ctx = runtime.context
    logger.info("添加大额待审批标签")
    
    return AddTagOutput(amount_tag=state.amount_tag or "大额待审批")


def add_small_amount_tag_node(
    state: AddTagInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AddTagOutput:
    """
    title: 小额免审批标签
    desc: 为小额发票添加"小额免审批"标签
    integrations: 无
    """
    ctx = runtime.context
    logger.info("添加小额免审批标签")
    
    return AddTagOutput(amount_tag=state.amount_tag or "小额免审批")
