"""
并行分支合并节点
合并飞书消息和飞书多维表格的执行结果
"""
import logging
import json
from typing import Any, Dict, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import MergeResultsInput, MergeResultsOutput

logger = logging.getLogger(__name__)


def merge_parallel_results_node(
    state: MergeResultsInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MergeResultsOutput:
    """
    title: 合并并行结果
    desc: 合并飞书消息和飞书多维表格的执行结果
    integrations: 无
    """
    ctx = runtime.context
    logger.info("并行分支合并节点开始执行")
    
    # 记录并行任务执行结果
    parallel_results = {
        "feishu_bitable_written": state.feishu_written,
        "feishu_bitable_message": state.feishu_message,
        "amount_tag": state.amount_tag
    }
    
    logger.info(f"并行任务执行完成: {json.dumps(parallel_results, ensure_ascii=False)}")
    
    # 返回合并后的结果
    return MergeResultsOutput(
        structured_results=state.structured_results,
        summary=state.summary,
        amount_tag=state.amount_tag,
        parallel_results=parallel_results
    )
