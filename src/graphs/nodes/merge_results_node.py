"""
合并结果节点
将所有处理结果合并为最终输出
"""
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import MergeResultsInput, MergeResultsOutput


def merge_results_node(
    state: MergeResultsInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MergeResultsOutput:
    """
    title: 合并结果
    desc: 将发票解析、金额判断、通知结果合并为最终输出
    integrations: 
    """
    ctx = runtime.context
    
    # 从并行结果中提取多维表格写入结果
    parallel_results = state.parallel_results or {}
    feishu_bitable_written = parallel_results.get("feishu_bitable_written", False)
    
    return MergeResultsOutput(
        structured_results=state.structured_results,
        total_count=len(state.structured_results),
        total_amount=sum(
            r.get("grand_total_numeric", 0) 
            for r in state.structured_results 
            if isinstance(r.get("grand_total_numeric"), (int, float))
        ),
        amount_tag=state.amount_tag,
        feishu_sent=state.feishu_sent,
        feishu_bitable_written=feishu_bitable_written
    )
