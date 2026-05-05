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
    ResultFormatOutput,
    SaveInvoiceInput,
    SaveInvoiceOutput,
    SaveToDatabaseInput,
    SaveToDatabaseOutput,
    FeishuMessageInput,
    FeishuMessageOutput,
    AmountCheckInput,
    AddTagInput,
    FeishuBitableInput
)
from graphs.nodes.pdf_parse_node import pdf_parse_node
from graphs.nodes.single_page_extract_node import single_page_extract_node
from graphs.nodes.result_aggregate_node import result_aggregate_node
from graphs.nodes.result_format_node import result_format_node
from graphs.nodes.save_invoice_node import save_invoice_node
from graphs.nodes.feishu_message_node import feishu_message_node
from graphs.nodes.amount_check_node import amount_check_node, should_approve_large_amount
from graphs.nodes.add_tag_node import add_large_amount_tag_node, add_small_amount_tag_node
from graphs.nodes.feishu_bitable_node import feishu_bitable_node
from graphs.nodes.merge_results_node import merge_parallel_results_node
from graphs.nodes.placeholder_node1 import yhxzjp_node, YhxzjpNodeInput, YhxzjpNodeOutput
from graphs.nodes.placeholder_node2 import aqvmaa_node, AqvmaaNodeInput, AqvmaaNodeOutput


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


class SendFeishuMessageInput(BaseModel):
    """发送飞书消息节点输入"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化结果")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    message_type: str = Field(default="none", description="飞书消息类型")


class SendFeishuMessageOutput(BaseModel):
    """发送飞书消息节点输出"""
    feishu_sent: bool = Field(default=False, description="是否发送成功")
    feishu_message: str = Field(default="", description="发送结果消息")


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


# 保存发票数据到数据库节点
def save_to_database_node(
    state: SaveToDatabaseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SaveToDatabaseOutput:
    """
    title: 保存发票数据到数据库
    desc: 将解析后的发票结构化数据批量保存到Supabase数据库
    integrations: Supabase数据库
    """
    ctx = runtime.context

    saved_count = 0
    total_results = state.structured_results if state.structured_results else []
    source_files = state.source_files if state.source_files else []

    for idx, invoice_data in enumerate(total_results):
        # 获取对应的源文件
        source_file = ""
        if idx < len(source_files):
            source_file = source_files[idx]
        elif len(source_files) == 1:
            source_file = source_files[0]

        # 调用保存节点
        save_input = SaveInvoiceInput(
            invoice_data=invoice_data,
            source_file=source_file,
            output_format=state.output_format,
            amount_tag=state.amount_tag
        )
        save_output = save_invoice_node(save_input, config, runtime)

        if save_output.saved:
            saved_count += 1

    return SaveToDatabaseOutput(
        saved_count=saved_count,
        saved=saved_count > 0,
        message=f"成功保存 {saved_count} 条发票记录到数据库"
    )


def send_feishu_message_node(
    state: SendFeishuMessageInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SendFeishuMessageOutput:
    """
    title: 发送飞书消息
    desc: 将发票解析结果发送到飞书群，支持文本、富文本和卡片消息
    integrations: 飞书消息
    """
    ctx = runtime.context

    message_type = state.message_type

    # 如果选择不发送飞书消息
    if message_type == "none" or not message_type:
        return SendFeishuMessageOutput(
            feishu_sent=False,
            feishu_message="未配置发送飞书消息"
        )

    # 调用飞书消息节点
    feishu_input = FeishuMessageInput(
        structured_results=state.structured_results,
        summary=state.summary,
        message_type=message_type
    )
    feishu_output = feishu_message_node(feishu_input, config, runtime)

    return SendFeishuMessageOutput(
        feishu_sent=feishu_output.sent,
        feishu_message=feishu_output.message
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
    # 提取源文件URL列表
    source_files = [f.url if hasattr(f, 'url') else str(f) for f in (input_data.invoice_files or [])]

    return GlobalState(
        invoice_files=input_data.invoice_files,
        output_format=input_data.output_format,
        feishu_message_type=getattr(input_data, 'feishu_message_type', 'none'),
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
        source_files=source_files,
        total_count=0,
        total_amount=0.0,
        amount_tag=""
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
    # 金额判断条件分支节点
    builder.add_node("amount_check", amount_check_node, metadata={"type": "condition"})
    builder.add_node("large_amount_tag", add_large_amount_tag_node, metadata={"type": "task"})
    builder.add_node("small_amount_tag", add_small_amount_tag_node, metadata={"type": "task"})
    builder.add_node("process_pages", process_page_loop_node, metadata={"type": "looparray", "llm_cfg": "config/invoice_extract_llm_cfg.json"})
    builder.add_node("update_results", update_results_node, metadata={"type": "task"})
    builder.add_node("aggregate_all", aggregate_all_results_node, metadata={"type": "task"})
    builder.add_node("format_output", format_final_results_node, metadata={"type": "task"})
    # 并行分支：飞书消息 + 飞书多维表格
    builder.add_node("send_feishu_message", send_feishu_message_node, metadata={"type": "task"})
    builder.add_node("write_feishu_bitable", feishu_bitable_node, metadata={"type": "task", "feishu_app_token": "", "feishu_table_id": ""})
    builder.add_node("merge_parallel_results", merge_parallel_results_node, metadata={"type": "task"})
    builder.add_node("save_to_database", save_to_database_node, metadata={"type": "task"})

    # 添加新并行节点
    builder.add_node("yhxzjp_node", yhxzjp_node, metadata={"type": "task"})
    builder.add_node("aqvmaa_node", aqvmaa_node, metadata={"type": "task"})

    # 设置入口点
    builder.set_entry_point("init_file")

    # 添加边
    builder.add_edge("init_file", "parse_file")
    # 直接进入多页处理流程（移除原来的金额判断条件分支）
    builder.add_edge("parse_file", "process_pages")
    builder.add_edge("process_pages", "update_results")
    builder.add_edge("update_results", "aggregate_all")
    builder.add_edge("aggregate_all", "format_output")
    
    # 金额判断条件分支（移到 format_output 之后）
    builder.add_edge("format_output", "amount_check")
    builder.add_conditional_edges(
        source="amount_check",
        path=should_approve_large_amount,
        path_map={
            "large_amount_tag": "large_amount_tag",
            "small_amount_tag": "small_amount_tag"
        }
    )
    builder.add_edge("large_amount_tag", "send_feishu_message")
    builder.add_edge("large_amount_tag", "write_feishu_bitable")
    builder.add_edge("small_amount_tag", "send_feishu_message")
    builder.add_edge("small_amount_tag", "write_feishu_bitable")
    
    # 新的并行节点：在原并行节点后添加
    builder.add_edge("send_feishu_message", "yhxzjp_node")
    builder.add_edge("write_feishu_bitable", "aqvmaa_node")
    
    # 合并新的并行结果到merge_parallel_results
    builder.add_edge(["yhxzjp_node", "aqvmaa_node"], "merge_parallel_results")
    
    # 原并行分支合并后进入新的并行
    # builder.add_edge(["send_feishu_message", "write_feishu_bitable"], "yhxzjp_node")
    # builder.add_edge(["send_feishu_message", "write_feishu_bitable"], "aqvmaa_node")
    # builder.add_edge(["yhxzjp_node", "aqvmaa_node"], "merge_parallel_results")
    builder.add_edge("merge_parallel_results", "save_to_database")
    builder.add_edge("save_to_database", END)

    return builder.compile()


# 实例化主图
main_graph = create_main_graph()
