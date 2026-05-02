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
