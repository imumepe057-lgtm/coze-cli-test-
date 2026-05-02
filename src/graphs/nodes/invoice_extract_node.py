"""
发票信息提取节点
使用大语言模型从PDF解析的内容中提取发票结构化信息
"""
import os
import json
import re
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from jinja2 import Template
from graphs.state import InvoiceExtractInput, InvoiceExtractOutput


def invoice_extract_node(
    state: InvoiceExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InvoiceExtractOutput:
    """
    title: 发票信息提取
    desc: 使用大语言模型从PDF解析内容中提取发票结构化信息
    integrations: 大语言模型
    """
    ctx = runtime.context

    # 从config的metadata读取配置文件路径
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r') as fd:
        _cfg = json.load(fd)

    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")

    # 使用jinja2模板渲染提示词
    up_tpl = Template(up)
    user_prompt_content = up_tpl.render({"raw_text": state.raw_text})

    # 构建消息
    from langchain_core.messages import SystemMessage, HumanMessage
    from coze_coding_dev_sdk import LLMClient

    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt_content)
    ]

    # 调用大语言模型
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.1),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192)
    )

    # 解析响应内容
    invoice_info = {}
    extracted = False

    try:
        # 处理响应内容
        content = response.content
        if isinstance(content, str):
            # 尝试提取JSON
            content = content.strip()
            # 移除可能的markdown代码块标记
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]

            invoice_data = json.loads(content.strip())
            if "error" not in invoice_data:
                invoice_info = invoice_data
                extracted = True
            else:
                # 返回错误信息
                invoice_info = {"error": invoice_data.get("error", "Unknown error")}
        elif isinstance(content, list):
            # 处理列表类型响应
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    try:
                        text = item.get("text", "")
                        if text.startswith("```json"):
                            text = text[7:]
                        if text.endswith("```"):
                            text = text[:-3]
                        invoice_data = json.loads(text.strip())
                        if "error" not in invoice_data:
                            invoice_info = invoice_data
                            extracted = True
                            break
                    except json.JSONDecodeError:
                        continue
    except Exception as e:
        invoice_info = {"error": f"解析失败: {str(e)}"}

    return InvoiceExtractOutput(
        invoice_info=invoice_info,
        page_index=state.page_index,
        extracted=extracted
    )
