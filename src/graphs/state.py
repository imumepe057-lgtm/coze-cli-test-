"""
发票解析工作流状态定义
定义全局状态、图输入输出、节点输入输出
"""
import os
import json
from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel, Field
from utils.file.file import File


class GraphInput(BaseModel):
    """工作流输入"""
    invoice_files: List[File] = Field(..., description="发票文件列表，支持PDF或图片格式")
    output_format: Literal["json", "table", "both"] = Field(default="json", description="输出格式：json/table/both")
    feishu_message_type: Literal["none", "text", "post", "interactive"] = Field(default="none", description="飞书消息类型：none不发送/text文本消息/post富文本消息/interactive卡片消息")


class GraphOutput(BaseModel):
    """工作流输出"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    summary: Dict[str, Any] = Field(default={}, description="发票汇总信息")
    total_count: int = Field(default=0, description="发票总数量")
    total_amount: float = Field(default=0.0, description="发票总金额")


class PDFParseInput(BaseModel):
    """PDF解析节点输入"""
    invoice_file: File = Field(..., description="发票文件")


class PDFParseOutput(BaseModel):
    """PDF解析节点输出"""
    page_contents: List[Dict[str, Any]] = Field(default=[], description="每页解析内容列表")
    page_count: int = Field(default=0, description="页数")
    raw_text: str = Field(default="", description="原始文本内容")
    file_name: str = Field(default="", description="文件名")


class InvoiceExtractInput(BaseModel):
    """发票信息提取节点输入"""
    page_contents: List[Dict[str, Any]] = Field(..., description="PDF页面解析内容")
    raw_text: str = Field(..., description="原始文本")
    page_index: int = Field(default=0, description="当前页索引")
    file_name: str = Field(default="", description="文件名")


class InvoiceExtractOutput(BaseModel):
    """发票信息提取节点输出"""
    invoice_info: Dict[str, Any] = Field(default={}, description="提取的发票信息")
    page_index: int = Field(default=0, description="页索引")
    extracted: bool = Field(default=False, description="是否成功提取")


class PageProcessInput(BaseModel):
    """单页处理节点输入"""
    page_content: Dict[str, Any] = Field(..., description="页面内容")
    page_index: int = Field(default=0, description="页索引")
    raw_text: str = Field(default="", description="原始文本")
    file_name: str = Field(default="", description="文件名")


class PageProcessOutput(BaseModel):
    """单页处理节点输出"""
    invoice_info: Dict[str, Any] = Field(default={}, description="提取的发票信息")
    page_index: int = Field(default=0, description="页索引")
    extracted: bool = Field(default=False, description="是否成功提取")


class ResultAggregateInput(BaseModel):
    """结果汇总节点输入"""
    invoice_results: List[Dict[str, Any]] = Field(default=[], description="所有发票提取结果")


class ResultAggregateOutput(BaseModel):
    """结果汇总节点输出"""
    aggregated_results: List[Dict[str, Any]] = Field(default=[], description="汇总后的发票列表")
    summary: Dict[str, Any] = Field(default={}, description="汇总统计信息")
    total_count: int = Field(default=0, description="发票总数量")
    total_amount: float = Field(default=0.0, description="发票总金额")


class ResultFormatInput(BaseModel):
    """结果格式化节点输入"""
    aggregated_results: List[Dict[str, Any]] = Field(default=[], description="汇总后的发票列表")
    summary: Dict[str, Any] = Field(default={}, description="汇总统计信息")
    output_format: Literal["json", "table", "both"] = Field(default="json", description="输出格式")


class ResultFormatOutput(BaseModel):
    """结果格式化节点输出"""
    json_output: str = Field(default="", description="JSON格式输出")
    table_output: str = Field(default="", description="表格格式输出")
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化结果列表")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    total_count: int = Field(default=0, description="发票总数量")
    total_amount: float = Field(default=0.0, description="发票总金额")


class ShouldContinueLoopInput(BaseModel):
    """循环继续条件输入"""
    processed_count: int = Field(default=0, description="已处理页数")
    total_pages: int = Field(default=0, description="总页数")


class SinglePageExtractInput(BaseModel):
    """单页发票提取输入"""
    raw_text: str = Field(default="", description="页面原始文本")
    content_type: str = Field(default="text", description="内容类型：text/image")
    url: str = Field(default="", description="内容URL（图片时使用）")
    page_index: int = Field(default=0, description="页索引")
    file_name: str = Field(default="", description="文件名")


class SinglePageExtractOutput(BaseModel):
    """单页发票提取输出"""
    invoice_info: Dict[str, Any] = Field(default={}, description="提取的发票信息")
    page_index: int = Field(default=0, description="页索引")
    extracted: bool = Field(default=False, description="是否成功提取")


class SaveInvoiceInput(BaseModel):
    """保存发票数据到数据库节点输入"""
    invoice_data: Dict[str, Any] = Field(..., description="发票结构化数据")
    source_file: str = Field(default="", description="来源文件")
    output_format: str = Field(default="json", description="输出格式")
    amount_tag: str = Field(default="", description="金额审批标签")


class SaveInvoiceOutput(BaseModel):
    """保存发票数据到数据库节点输出"""
    saved: bool = Field(default=False, description="是否保存成功")
    record_id: Optional[int] = Field(default=None, description="数据库记录ID")
    message: str = Field(default="", description="操作结果消息")


class SaveToDatabaseInput(BaseModel):
    """批量保存发票数据到数据库节点输入"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    source_files: List[str] = Field(default=[], description="来源文件列表")
    output_format: str = Field(default="json", description="输出格式")
    amount_tag: str = Field(default="", description="金额标签：大额待审批/小额免审批")


class SaveToDatabaseOutput(BaseModel):
    """批量保存发票数据到数据库节点输出"""
    saved_count: int = Field(default=0, description="保存成功数量")
    saved: bool = Field(default=False, description="是否保存成功")
    message: str = Field(default="", description="操作结果消息")


class QueryInvoicesInput(BaseModel):
    """查询发票数据节点输入"""
    invoice_number: Optional[str] = Field(default=None, description="发票号码")
    buyer_name: Optional[str] = Field(default=None, description="买方名称")
    seller_name: Optional[str] = Field(default=None, description="卖方名称")
    start_date: Optional[str] = Field(default=None, description="开始日期")
    end_date: Optional[str] = Field(default=None, description="结束日期")
    limit: int = Field(default=100, description="查询数量限制")


class QueryInvoicesOutput(BaseModel):
    """查询发票数据节点输出"""
    records: List[Dict[str, Any]] = Field(default=[], description="查询到的发票记录")
    total_count: int = Field(default=0, description="记录总数")


class FeishuMessageInput(BaseModel):
    """飞书消息发送节点输入"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    summary: Dict[str, Any] = Field(default={}, description="汇总信息")
    message_type: Literal["text", "post", "interactive"] = Field(default="text", description="消息类型：text/post/interactive")


class FeishuMessageOutput(BaseModel):
    """飞书消息发送节点输出"""
    sent: bool = Field(default=False, description="是否发送成功")
    message: str = Field(default="", description="发送结果消息")


class AmountCheckInput(BaseModel):
    """金额判断节点输入"""
    grand_total_numeric: float = Field(default=0.0, description="价税合计金额")


class AmountCheckOutput(BaseModel):
    """金额判断节点输出"""
    amount_tag: str = Field(default="", description="金额标签：大额待审批/小额免审批")


class AddTagInput(BaseModel):
    """添加标签节点输入"""
    amount_tag: str = Field(default="", description="金额标签")


class AddTagOutput(BaseModel):
    """添加标签节点输出"""
    amount_tag: str = Field(default="", description="金额标签：大额待审批/小额免审批")


class FeishuBitableInput(BaseModel):
    """飞书多维表格写入节点输入"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    summary: Dict[str, Any] = Field(default={}, description="发票汇总信息")
    amount_tag: str = Field(default="", description="金额标签")


class FeishuBitableOutput(BaseModel):
    """飞书多维表格写入节点输出"""
    written: bool = Field(default=False, description="是否写入成功")
    message: str = Field(default="", description="写入结果消息")


class MergeResultsInput(BaseModel):
    """合并结果节点输入"""
    feishu_written: bool = Field(default=False, description="飞书写入是否成功")
    feishu_message: str = Field(default="", description="飞书写入结果消息")
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    summary: Dict[str, Any] = Field(default={}, description="发票汇总信息")
    amount_tag: str = Field(default="", description="金额标签")


class MergeResultsOutput(BaseModel):
    """合并结果节点输出"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票结果列表")
    summary: Dict[str, Any] = Field(default={}, description="发票汇总信息")
    amount_tag: str = Field(default="", description="金额标签")
    parallel_results: Dict[str, Any] = Field(default={}, description="并行任务执行结果")
