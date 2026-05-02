"""
循环子图：处理多页PDF发票
遍历每一页，提取发票信息
"""
from typing import List, Dict, Any
from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import (
    PDFParseOutput,
    SinglePageExtractInput,
    SinglePageExtractOutput,
    ResultAggregateInput,
    ResultAggregateOutput
)
from graphs.nodes.single_page_extract_node import single_page_extract_node
from graphs.nodes.result_aggregate_node import result_aggregate_node


# 子图内部状态
class LoopState(BaseModel):
    """循环子图内部状态"""
    page_contents: List[Dict[str, Any]] = []
    raw_text: str = ""
    file_name: str = ""
    current_page: int = 0
    total_pages: int = 0
    extracted_results: List[Dict[str, Any]] = []


# 条件判断：是否继续循环
def should_continue_page_loop(state: Dict[str, Any]) -> str:
    """
    title: 是否继续循环
    desc: 判断是否需要继续处理下一页
    """
    current_page = state.get("current_page", 0)
    total_pages = state.get("total_pages", 0)

    if current_page < total_pages:
        return "extract_page"
    else:
        return "aggregate_results"


# 提取单页发票信息
def extract_single_page_node(
    state: Dict[str, Any],
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> Dict[str, Any]:
    """
    子图中提取单页发票的节点
    """
    ctx = runtime.context

    page_contents = state.get("page_contents", [])
    raw_text = state.get("raw_text", "")
    file_name = state.get("file_name", "")
    current_page = state.get("current_page", 0)

    # 获取当前页的内容信息
    page_content = page_contents[current_page] if current_page < len(page_contents) else {}
    content_type = page_content.get("type", "text")
    content_url = page_content.get("url", "")

    # 构建输入
    page_input = SinglePageExtractInput(
        raw_text=raw_text,
        content_type=content_type,
        url=content_url,
        page_index=current_page,
        file_name=file_name
    )

    # 确保config中包含llm_cfg配置
    metadata = dict(config.get("metadata", {}))
    if 'llm_cfg' not in metadata:
        metadata['llm_cfg'] = 'config/invoice_extract_llm_cfg.json'
    
    # 构建新的config
    new_config = dict(config)
    new_config['metadata'] = metadata
    
    # 调用单页提取节点
    page_output = single_page_extract_node(page_input, new_config, runtime)

    # 更新结果
    extracted_results = state.get("extracted_results", [])
    extracted_results.append({
        "invoice_info": page_output.invoice_info,
        "page_index": page_output.page_index,
        "extracted": page_output.extracted,
        "file_name": file_name
    })

    # 更新状态
    return {
        **state,
        "current_page": current_page + 1,
        "extracted_results": extracted_results
    }


# 汇总结果
def aggregate_results_node(
    state: Dict[str, Any],
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> Dict[str, Any]:
    """
    子图中汇总结果的节点
    """
    ctx = runtime.context

    extracted_results = state.get("extracted_results", [])

    # 构建输入
    aggregate_input = ResultAggregateInput(invoice_results=extracted_results)

    # 调用汇总节点
    aggregate_output = result_aggregate_node(aggregate_input, config, runtime)

    return {
        **state,
        "aggregated_results": aggregate_output.aggregated_results,
        "summary": aggregate_output.summary
    }


# 创建循环子图
def create_page_loop_subgraph():
    """
    创建多页处理循环子图
    """
    builder = StateGraph(LoopState)

    # 添加节点
    builder.add_node("extract_page", extract_single_page_node)
    builder.add_node("aggregate_results", aggregate_results_node)

    # 设置入口点
    builder.set_entry_point("extract_page")

    # 添加条件边
    builder.add_conditional_edges(
        source="extract_page",
        path=should_continue_page_loop,
        path_map={
            "extract_page": "extract_page",
            "aggregate_results": "aggregate_results"
        }
    )

    # 添加边
    builder.add_edge("aggregate_results", END)

    return builder.compile()


# 实例化子图
page_loop_subgraph = create_page_loop_subgraph()
