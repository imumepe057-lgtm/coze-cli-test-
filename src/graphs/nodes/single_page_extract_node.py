"""
单页发票提取节点（循环子图中使用）
从单页内容中提取发票信息
"""
import os
import json
import logging
from typing import Any, Dict, List
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from jinja2 import Template
from coze_coding_dev_sdk import LLMClient
from graphs.state import SinglePageExtractInput, SinglePageExtractOutput

logger = logging.getLogger(__name__)


def single_page_extract_node(
    state: SinglePageExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SinglePageExtractOutput:
    """
    title: 单页发票提取
    desc: 从单页发票内容中提取结构化信息，支持文本和图片类型
    integrations: 大语言模型
    """
    ctx = runtime.context

    invoice_info = {}
    extracted = False

    try:
        # 从config的metadata读取配置文件路径
        cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
        with open(cfg_file, 'r') as fd:
            _cfg = json.load(fd)

        llm_config = _cfg.get("config", {})
        sp = _cfg.get("sp", "")
        up = _cfg.get("up", "")

        # 根据内容类型构建消息
        if state.content_type == "image" and state.url:
            # 图片类型：使用 Vision 模型
            model = "doubao-seed-1-6-vision-250815"
            
            # 构建 Vision 消息格式
            up_tpl = Template(up)
            user_text = up_tpl.render({"raw_text": ""})
            
            messages = [
                SystemMessage(content=sp),
                HumanMessage(content=[
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": state.url
                        }
                    },
                    {
                        "type": "text",
                        "text": user_text
                    }
                ])
            ]
            
            logger.info(f"[InvoiceExtract] Using Vision model for image: {state.url[:50]}...")
        else:
            # 文本类型：使用普通模型
            model = llm_config.get("model", "doubao-seed-1-8-251228")
            up_tpl = Template(up)
            user_prompt_content = up_tpl.render({"raw_text": state.raw_text or ""})
            messages = [
                SystemMessage(content=sp),
                HumanMessage(content=user_prompt_content)
            ]
            
            logger.info(f"[InvoiceExtract] Using text model for: {state.raw_text[:50] if state.raw_text else 'empty'}...")

        # 调用大语言模型
        client = LLMClient(ctx=ctx)
        response = client.invoke(
            messages=messages,
            model=model,
            temperature=llm_config.get("temperature", 0.1),
            max_completion_tokens=llm_config.get("max_completion_tokens", 8192)
        )

        # 获取响应内容
        content = response.content
        logger.info(f"[InvoiceExtract] Raw response type: {type(content)}, content: {str(content)[:500] if content else 'empty'}")

        # 解析响应内容
        if isinstance(content, str):
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]

            # 预处理：修复常见的JSON格式问题
            # 1. 修复没有引号的税率值如 "13%" -> "13%"
            import re
            # 修复形如 "tax_rate": 13% 的问题（添加引号）
            content = re.sub(r'"(\w+_rate)":\s*(\d+%)', r'"\1": "\2"', content)
            # 修复形如 "tax_rate":13% 的问题
            content = re.sub(r'"(\w+_rate)":(\d+%)', r'"\1":"\2"', content)
            
            try:
                parsed_data = json.loads(content)
                
                # 提取有效的发票信息
                # 情况1: 直接返回发票字段
                valid_keys = ["invoice_number", "invoice_date", "buyer", "seller", 
                             "total_amount", "items", "invoice_type", "tax_amount",
                             "invoice_code", "amount_in_words", "issuer", "remarks"]
                
                has_valid_data = any(key in parsed_data for key in valid_keys)
                
                if has_valid_data:
                    # 过滤掉只包含error的响应
                    if len(parsed_data) == 1 and "error" in parsed_data:
                        invoice_info = {"error": parsed_data.get("error", "Unknown error")}
                        logger.warning(f"[InvoiceExtract] Response only contains error")
                    else:
                        invoice_info = parsed_data
                        extracted = True
                        logger.info(f"[InvoiceExtract] Successfully parsed valid invoice data")
                else:
                    # 情况2: 返回包含 invoice_info 的结构
                    if "invoice_info" in parsed_data and isinstance(parsed_data["invoice_info"], dict):
                        inner_info = parsed_data["invoice_info"]
                        # 检查是否有实际数据
                        has_inner_data = any(key in inner_info for key in valid_keys)
                        if has_inner_data and not (len(inner_info) == 1 and "error" in inner_info):
                            invoice_info = inner_info
                            extracted = True
                            logger.info(f"[InvoiceExtract] Extracted data from invoice_info wrapper")
                        else:
                            invoice_info = {"error": inner_info.get("error", "无法解析发票内容"), "raw_response": content[:500]}
                            logger.warning(f"[InvoiceExtract] invoice_info wrapper has no valid data")
                    else:
                        invoice_info = {"error": "未找到有效的发票字段", "raw_response": content[:500]}
                        logger.warning(f"[InvoiceExtract] No valid invoice fields found")
                        
            except json.JSONDecodeError as e:
                invoice_info = {"error": f"JSON解析失败: {str(e)}", "raw_response": content[:500]}
                logger.error(f"[InvoiceExtract] JSON decode error: {e}")
                
        elif isinstance(content, list):
            # 处理 list[str] 或 list[dict] 格式
            text_parts = []
            for item in content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict):
                    if item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
            
            if text_parts:
                full_text = " ".join(text_parts).strip()
                logger.info(f"[InvoiceExtract] Joined text parts: {full_text[:200]}...")
                
                if full_text.startswith("```json"):
                    full_text = full_text[7:]
                if full_text.startswith("```"):
                    full_text = full_text[3:]
                if full_text.endswith("```"):
                    full_text = full_text[:-3]
                
                try:
                    parsed_data = json.loads(full_text)
                    
                    valid_keys = ["invoice_number", "invoice_date", "buyer", "seller", 
                                 "total_amount", "items", "invoice_type", "tax_amount",
                                 "invoice_code", "amount_in_words", "issuer", "remarks"]
                    
                    has_valid_data = any(key in parsed_data for key in valid_keys)
                    
                    if has_valid_data:
                        if len(parsed_data) == 1 and "error" in parsed_data:
                            invoice_info = {"error": parsed_data.get("error", "Unknown error")}
                        else:
                            invoice_info = parsed_data
                            extracted = True
                    else:
                        invoice_info = {"error": "未找到有效的发票字段", "raw_response": full_text[:500]}
                except json.JSONDecodeError as e:
                    invoice_info = {"error": f"JSON解析失败: {str(e)}", "raw_response": full_text[:500]}
            else:
                invoice_info = {"error": "响应内容为空"}
        else:
            invoice_info = {"error": f"Unexpected content type: {type(content)}"}

    except Exception as e:
        logger.error(f"[InvoiceExtract] Exception: {str(e)}")
        import traceback
        logger.error(f"[InvoiceExtract] Traceback: {traceback.format_exc()}")
        invoice_info = {"error": f"提取失败: {str(e)}"}

    # 添加文件信息
    if extracted and invoice_info:
        invoice_info["_source_file"] = state.file_name
        invoice_info["_source_page"] = state.page_index

    return SinglePageExtractOutput(
        invoice_info=invoice_info,
        extracted=extracted,
        page_index=state.page_index,
        file_name=state.file_name
    )
