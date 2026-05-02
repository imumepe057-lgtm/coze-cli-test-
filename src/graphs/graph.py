"""
发票解析工作流主图
编排所有节点，处理发票PDF批量解析与结构化输出
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from langchain_core.runnables import RunnableConfig
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import (
    GraphInput,
    GraphOutput,
    PDFParseInput,
    PDFParseOutput,
    SinglePageExtractInput,
    SinglePageExtractOutput,
    ResultAggregateInput,
    ResultAggregateOutput,
    ResultFormatInput,
    ResultFormatOutput
)
from graphs.nodes.pdf_parse_node import pdf_parse_node
from graphs.nodes.single_page_extract_node import single_page_extract_node
from graphs.nodes.result_aggregate_node import result_aggregate_node
from graphs.nodes.result_format_node import result_format_node


# 节点输入输出定义 - 每个节点独立的输入输出类型
class InitFileInput(BaseModel):
    """初始化文件节点输入"""
    invoice_files: List[Any] = Field(default=[], description="发票文件列表")
    current_file_index: int = Field(default=0, description="当前文件索引")


class InitFileOutput(BaseModel):
    """初始化文件节点输出"""
    invoice_file: Any = Field(..., description="当前要解析的发票文件")
    total_files: int = Field(default=0, description="总文件数")


class ParseFileInput(BaseModel):
    """解析文件节点输入"""
    invoice_file: Any = Field(..., description="当前要解析的发票文件")


class ParseFileOutput(BaseModel):
    """解析文件节点输出"""
    page_contents: List[Dict[str, Any]] = Field(default=[], description="页面内容列表")
    raw_text: str = Field(default="", description="原始文本")
    file_name: str = Field(default="", description="文件名")


class ProcessPagesInput(BaseModel):
    """处理页面节点输入"""
    page_contents: List[Dict[str, Any]] = Field(default=[], description="页面内容列表")
    raw_text: str = Field(default="", description="原始文本")
    file_name: str = Field(default="", description="文件名")


class ProcessPagesOutput(BaseModel):
    """处理页面节点输出"""
    extracted_results: List[Dict[str, Any]] = Field(default=[], description="提取结果列表")


class UpdateResultsInput(BaseModel):
    """更新结果节点输入"""
    extracted_results: List[Dict[str, Any]] = Field(default=[], description="提取结果列表")
    all_results: List[Dict[str, Any]] = Field(default=[], description="所有已有结果")


class UpdateResultsOutput(BaseModel):
    """更新结果节点输出"""
    all_results: List[Dict[str, Any]] = Field(default=[], description="更新后的所有结果")


class AggregateInput(BaseModel):
    """聚合节点输入"""
    all_results: List[Dict[str, Any]] = Field(default=[], description="所有提取结果")


class AggregateOutput(BaseModel):
    """聚合节点输出"""
    aggregated_results: List[Dict[str, Any]] = Field(default=[], description="聚合结果")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    total_count: int = Field(default=0, description="发票数量")
    total_amount: float = Field(default=0.0, description="总金额")


class FormatInput(BaseModel):
    """格式化节点输入"""
    aggregated_results: List[Dict[str, Any]] = Field(default=[], description="聚合结果")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    output_format: str = Field(default="json", description="输出格式")


class FormatOutput(BaseModel):
    """格式化节点输出"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化结果")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    total_count: int = Field(default=0, description="发票数量")
    total_amount: float = Field(default=0.0, description="总金额")


# 初始化文件节点 - 提取当前要处理的文件
def init_file_node(
    state: InitFileInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InitFileOutput:
    """
    title: 初始化文件提取
    desc: 从文件列表中提取当前要处理的文件
    """
    ctx = runtime.context

    invoice_files = list(state.invoice_files) if state.invoice_files else []
    current_index = state.current_file_index

    if current_index < len(invoice_files):
        current_file = invoice_files[current_index]
    else:
        current_file = None

    return InitFileOutput(
        invoice_file=current_file,
        total_files=len(invoice_files)
    )


# 解析单个发票文件节点
def parse_invoice_node(
    state: ParseFileInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ParseFileOutput:
    """
    title: 发票文件解析
    desc: 解析单个发票文件（PDF或图片），提取每一页的内容
    integrations: fetch-url
    """
    ctx = runtime.context

    # 调用PDF解析节点
    parse_input = PDFParseInput(invoice_file=state.invoice_file)
    parse_output = pdf_parse_node(parse_input, config, runtime)

    return ParseFileOutput(
        page_contents=parse_output.page_contents,
        raw_text=parse_output.raw_text,
        file_name=parse_output.file_name
    )


# 循环处理发票页面节点
def process_page_loop_node(
    state: ProcessPagesInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProcessPagesOutput:
    """
    title: 多页循环处理
    desc: 循环处理发票的每一页，提取发票信息
    integrations: 大语言模型
    """
    ctx = runtime.context

    extracted_results = []
    current_page = 0

    # 遍历每一页
    while current_page < len(state.page_contents):
        # 获取当前页的内容信息
        page_content = state.page_contents[current_page]
        content_type = page_content.get("type", "text")
        content_url = page_content.get("url", "")
        
        # 调用单页提取节点，传递页面内容信息
        input_obj = SinglePageExtractInput(
            raw_text=state.raw_text,
            content_type=content_type,
            url=content_url,
            page_index=current_page,
            file_name=state.file_name
        )
        output_obj = single_page_extract_node(input_obj, config, runtime)

        # 添加结果
        extracted_results.append({
            "invoice_info": output_obj.invoice_info,
            "page_index": output_obj.page_index,
            "extracted": output_obj.extracted,
            "file_name": state.file_name
        })

        current_page += 1

    return ProcessPagesOutput(extracted_results=extracted_results)


# 更新全局状态节点
def update_results_node(
    state: UpdateResultsInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> UpdateResultsOutput:
    """
    title: 更新提取结果
    desc: 将当前文件的提取结果添加到总结果中
    """
    ctx = runtime.context
    
    # 从全局状态获取已有结果
    all_results = []
    if hasattr(state, 'all_results') and state.all_results:
        all_results = list(state.all_results)
    
    # 添加新结果
    for item in state.extracted_results:
        if isinstance(item, dict) and item.get("extracted") and item.get("invoice_info"):
            all_results.append(item["invoice_info"])

    return UpdateResultsOutput(all_results=all_results)


# 聚合所有文件结果节点
def aggregate_all_results_node(
    state: AggregateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AggregateOutput:
    """
    title: 聚合全部结果
    desc: 将所有发票文件的提取结果进行聚合汇总
    integrations: 无
    """
    ctx = runtime.context

    # 调用汇总节点
    aggregate_input = ResultAggregateInput(invoice_results=state.all_results)
    aggregate_output = result_aggregate_node(aggregate_input, config, runtime)

    return AggregateOutput(
        aggregated_results=aggregate_output.aggregated_results,
        summary=aggregate_output.summary,
        total_count=aggregate_output.total_count,
        total_amount=aggregate_output.total_amount
    )


# 格式化最终结果节点
def format_final_results_node(
    state: FormatInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FormatOutput:
    """
    title: 格式化输出结果
    desc: 将汇总结果格式化为JSON和表格输出
    integrations: 无
    """
    ctx = runtime.context

    # 调用格式化节点
    format_input = ResultFormatInput(
        aggregated_results=state.aggregated_results,
        summary=state.summary,
        output_format=state.output_format
    )
    format_output = result_format_node(format_input, config, runtime)

    return FormatOutput(
        structured_results=format_output.structured_results,
        summary=format_output.summary,
        total_count=format_output.total_count,
        total_amount=format_output.total_amount
    )


# 全局状态定义 - 使用TypedDict以支持部分更新
class GlobalState(dict):
    """全局状态定义 - 继承dict以支持LangGraph的部分更新"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            raise AttributeError(f"'GlobalState' object has no attribute '{key}'")
    
    def __setattr__(self, key, value):
        self[key] = value


def create_initial_state(input_data: GraphInput) -> GlobalState:
    """创建初始状态"""
    return GlobalState(
        invoice_files=input_data.invoice_files,
        output_format=input_data.output_format,
        current_file_index=0,
        total_files=len(input_data.invoice_files) if input_data.invoice_files else 0,
        page_contents=[],
        raw_text="",
        file_name="",
        invoice_file=None,
        extracted_results=[],
        all_results=[],
        aggregated_results=[],
        summary={},
        structured_results=[],
        total_count=0,
        total_amount=0.0
    )


# 创建主图
def create_main_graph():
    """
    创建发票解析工作流主图
    """
    builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

    # 添加节点
    builder.add_node("init_file", init_file_node, metadata={"type": "task"})
    builder.add_node("parse_file", parse_invoice_node, metadata={"type": "task"})
    builder.add_node("process_pages", process_page_loop_node, metadata={"type": "looparray", "llm_cfg": "config/invoice_extract_llm_cfg.json"})
    builder.add_node("update_results", update_results_node, metadata={"type": "task"})
    builder.add_node("aggregate_all", aggregate_all_results_node, metadata={"type": "task"})
    builder.add_node("format_output", format_final_results_node, metadata={"type": "task"})

    # 设置入口点
    builder.set_entry_point("init_file")

    # 添加边
    builder.add_edge("init_file", "parse_file")
    builder.add_edge("parse_file", "process_pages")
    builder.add_edge("process_pages", "update_results")
    builder.add_edge("update_results", "aggregate_all")
    builder.add_edge("aggregate_all", "format_output")
    builder.add_edge("format_output", END)

    return builder.compile()


# 实例化主图
main_graph = create_main_graph()
