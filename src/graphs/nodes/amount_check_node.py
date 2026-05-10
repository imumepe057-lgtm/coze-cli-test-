"""
金额判断节点
根据发票总金额判断属于"大额待审批"还是"小额免审批"
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import AmountCheckInput, AmountCheckOutput


def amount_check_node(
    state: AmountCheckInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AmountCheckOutput:
    """
    title: 金额判断
    desc: 根据发票总金额判断属于"大额待审批"还是"小额免审批"
    integrations: 
    """
    ctx = runtime.context
    
    # 阈值设定：5000元
    threshold = 5000.0
    
    if state.total_amount > threshold:
        amount_tag = "大额待审批"
    else:
        amount_tag = "小额免审批"
    
    return AmountCheckOutput(amount_tag=amount_tag)
