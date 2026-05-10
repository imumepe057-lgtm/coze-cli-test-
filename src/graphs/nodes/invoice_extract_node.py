"""
发票内容提取节点
使用Vision模型识别发票图片，提取结构化信息
"""
import json
import os
import re
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import new_context
from langchain_core.messages import SystemMessage, HumanMessage

from graphs.state import InvoiceExtractInput, InvoiceExtractOutput
from utils.file.file import File


def invoice_extract_node(
    state: InvoiceExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InvoiceExtractOutput:
    """
    title: 发票内容提取
    desc: 使用Vision模型识别发票图片，提取结构化信息
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取大模型配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    model_id = llm_config.get("model", "doubao-seed-1-6-vision-250815")
    
    # 初始化LLM客户端
    llm_ctx = new_context(method="invoke")
    client = LLMClient(ctx=llm_ctx)
    
    structured_results = []
    total_amount = 0.0
    
    # 遍历每个页面提取发票信息
    for page in state.pages:
        file_obj = page.get("file")
        page_num = page.get("page_num", 0)
        
        if not isinstance(file_obj, File):
            continue
        
        # 构建消息内容
        content_blocks = [
            {"type": "text", "text": up}
        ]
        
        # 根据文件类型添加图片或文档
        if file_obj.file_type in ["image"]:
            content_blocks.append({
                "type": "image_url",
                "image_url": {"url": file_obj.url}
            })
        else:
            # 对于PDF等文档，也尝试作为图片处理
            content_blocks.append({
                "type": "image_url",
                "image_url": {"url": file_obj.url}
            })
        
        messages = [
            SystemMessage(content=sp),
            HumanMessage(content=content_blocks)
        ]
        
        try:
            response = client.invoke(
                messages=messages,
                model=model_id,
                temperature=llm_config.get("temperature", 0.1),
                max_completion_tokens=llm_config.get("max_completion_tokens", 8192)
            )
            
            # 提取响应内容
            resp_content = response.content
            if isinstance(resp_content, list):
                text_parts = []
                for item in resp_content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                resp_text = "".join(text_parts)
            else:
                resp_text = str(resp_content)
            
            # 尝试解析JSON
            invoice_data = _parse_invoice_json(resp_text)
            
            # 添加来源信息
            invoice_data["_source_file"] = file_obj.url
            invoice_data["_source_page"] = page_num
            
            structured_results.append(invoice_data)
            
            # 累加金额
            grand_total = invoice_data.get("grand_total_numeric", 0)
            if isinstance(grand_total, (int, float)):
                total_amount += grand_total
                
        except Exception as e:
            # 记录错误但继续处理其他页面
            structured_results.append({
                "invoice_type": "解析失败",
                "invoice_number": "",
                "invoice_code": None,
                "issue_date": "",
                "buyer": {"name": "", "tax_id": ""},
                "seller": {"name": "", "tax_id": ""},
                "items": [],
                "total_amount": 0,
                "total_tax": 0,
                "grand_total": "",
                "grand_total_numeric": 0,
                "remarks": f"解析错误: {str(e)}",
                "_source_file": file_obj.url,
                "_source_page": page_num
            })
    
    return InvoiceExtractOutput(
        structured_results=structured_results,
        total_count=len(structured_results),
        total_amount=total_amount
    )


def _parse_invoice_json(text: str) -> dict:
    """解析发票JSON，处理可能的格式问题"""
    # 尝试直接解析
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # 尝试提取JSON块
    json_patterns = [
        r'```json\s*(.*?)\s*```',
        r'```\s*(.*?)\s*```',
        r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    ]
    
    for pattern in json_patterns:
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            try:
                result = json.loads(match)
                if isinstance(result, dict) and "invoice_type" in result:
                    return result
            except json.JSONDecodeError:
                continue
    
    # 如果都无法解析，返回空结构
    return {
        "invoice_type": "未知",
        "invoice_number": "",
        "invoice_code": None,
        "issue_date": "",
        "buyer": {"name": "", "tax_id": ""},
        "seller": {"name": "", "tax_id": ""},
        "items": [],
        "total_amount": 0,
        "total_tax": 0,
        "grand_total": "",
        "grand_total_numeric": 0,
        "remarks": ""
    }
