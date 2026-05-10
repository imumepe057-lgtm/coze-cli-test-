"""
发票解析工作流 - 状态定义
包含全局状态、图输入输出、各节点输入输出定义
"""
import os
from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel, Field
from utils.file.file import File


class GlobalState(BaseModel):
    """全局状态定义 - 保存工作流执行过程中的所有状态"""
    # 输入文件
    invoice_files: List[File] = Field(default=[], description="待解析的发票文件列表")
    output_format: str = Field(default="json", description="输出格式(json/csv)")
    
    # 解析结果
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票数据列表")
    total_count: int = Field(default=0, description="发票总数量")
    total_amount: float = Field(default=0.0, description="发票总金额")
    
    # 金额判断结果
    amount_tag: str = Field(default="", description="金额标签(大额待审批/小额免审批)")
    
    # 飞书消息结果
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_message: str = Field(default="", description="飞书消息发送结果描述")
    
    # 多维表格结果
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")
    feishu_bitable_message: str = Field(default="", description="多维表格写入结果描述")
    
    # 并行执行结果
    parallel_results: Dict[str, Any] = Field(default={}, description="并行节点执行结果汇总")


class GraphInput(BaseModel):
    """工作流输入参数"""
    invoice_files: List[File] = Field(..., description="待解析的发票文件列表(支持图片或PDF)")
    output_format: str = Field(default="json", description="输出格式(json/csv)")
    feishu_message_type: str = Field(default="text", description="飞书消息类型(text/post/interactive)")
    webhook_url: Optional[str] = Field(default=None, description="飞书webhook地址(可选)")
    # 飞书多维表格配置
    feishu_app_token: Optional[str] = Field(default=None, description="飞书多维表格App Token")
    feishu_table_id: Optional[str] = Field(default=None, description="飞书多维表格Table ID")


class GraphOutput(BaseModel):
    """工作流输出结果"""
    structured_results: List[Dict[str, Any]] = Field(..., description="结构化发票数据列表")
    total_count: int = Field(..., description="发票总数量")
    total_amount: float = Field(..., description="发票总金额")
    amount_tag: str = Field(..., description="金额标签")
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")


# ============ 节点输入输出定义 ============

class FilePreprocessInput(BaseModel):
    """文件预处理节点输入"""
    invoice_files: List[File] = Field(..., description="待处理的文件列表")


class FilePreprocessOutput(BaseModel):
    """文件预处理节点输出"""
    pages: List[Dict[str, Any]] = Field(default=[], description="处理后的页面列表")


class InvoiceExtractInput(BaseModel):
    """发票内容提取节点输入"""
    pages: List[Dict[str, Any]] = Field(..., description="待提取的页面列表")


class InvoiceExtractOutput(BaseModel):
    """发票内容提取节点输出"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="结构化发票数据列表")
    total_count: int = Field(default=0, description="发票数量")
    total_amount: float = Field(default=0.0, description="发票总金额")


class AmountCheckInput(BaseModel):
    """金额判断节点输入"""
    total_amount: float = Field(..., description="发票总金额")


class AmountCheckOutput(BaseModel):
    """金额判断节点输出"""
    amount_tag: str = Field(..., description="金额标签")


class ParallelNotifyInput(BaseModel):
    """并行通知节点输入"""
    structured_results: List[Dict[str, Any]] = Field(..., description="发票数据列表")
    amount_tag: str = Field(..., description="金额标签")


class ParallelNotifyOutput(BaseModel):
    """并行通知节点输出"""
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_message: str = Field(default="", description="飞书消息结果")
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")
    feishu_bitable_message: str = Field(default="", description="多维表格结果")


class FeishuNotifyInput(BaseModel):
    """飞书最终通知节点输入"""
    structured_results: List[Dict[str, Any]] = Field(..., description="发票数据列表")
    amount_tag: str = Field(..., description="金额标签")
    message_type: str = Field(default="text", description="消息类型")


class FeishuNotifyOutput(BaseModel):
    """飞书最终通知节点输出"""
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_message: str = Field(default="", description="飞书消息结果")


class MergeResultsInput(BaseModel):
    """合并结果节点输入"""
    structured_results: List[Dict[str, Any]] = Field(default=[], description="发票数据列表")
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_message: str = Field(default="", description="飞书消息结果")
    amount_tag: str = Field(default="", description="金额标签")
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")
    feishu_bitable_message: str = Field(default="", description="多维表格写入结果描述")


class MergeResultsOutput(BaseModel):
    """合并结果节点输出"""
    structured_results: List[Dict[str, Any]] = Field(..., description="发票数据列表")
    total_count: int = Field(..., description="发票总数量")
    total_amount: float = Field(..., description="发票总金额")
    amount_tag: str = Field(..., description="金额标签")
    feishu_sent: bool = Field(default=False, description="飞书消息是否发送成功")
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")


class FeishuBitableInput(BaseModel):
    """飞书多维表格写入节点输入
    将发票解析结果写入到飞书多维表格中https://jcnw3g8qo66c.feishu.cn/base/Zx9Wb0vTXaJ1M8sugJScyUUenib?table=tbl0BDJwyILIBF8t&view=vewtVHaBok
    """
    structured_results: List[Dict[str, Any]] = Field(..., description="发票数据列表")
    amount_tag: str = Field(..., description="金额标签")
    app_token: Optional[str] = Field(default=None, description="飞书多维表格App Token")
    table_id: Optional[str] = Field(default=None, description="飞书多维表格Table ID")


class FeishuBitableOutput(BaseModel):
    """飞书多维表格写入节点输出"""
    feishu_bitable_written: bool = Field(default=False, description="多维表格是否写入成功")
    feishu_bitable_message: str = Field(default="", description="多维表格写入结果描述")
