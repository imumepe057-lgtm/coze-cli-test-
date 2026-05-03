"""
PDF解析节点
使用fetch-url技能或直接使用多模态模型解析PDF文件内容
"""
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import PDFParseInput, PDFParseOutput
from utils.file.file import File


def pdf_parse_node(
    state: PDFParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> PDFParseOutput:
    """
    title: 解析单个发票文件（PDF或图片），提取每一页的内容
    desc: 解析PDF发票文件，提取每一页的文字内容和原始文本
    integrations: fetch-url
    """
    ctx = runtime.context
    file = state.invoice_file

    try:
        # 获取文件URL
        file_url = file.url
        file_name = os.path.basename(file_url) if file_url else "unknown.pdf"

        page_contents = []
        raw_text = ""

        # 检查是否为PDF文件
        if file_url.lower().endswith('.pdf'):
            # 使用fetch-url解析PDF
            from coze_coding_dev_sdk.fetch import FetchClient

            fetch_ctx = Context()
            fetch_client = FetchClient(ctx=fetch_ctx)

            fetch_response = fetch_client.fetch(url=file_url)

            if fetch_response.status_code == 0:
                # 提取文本内容
                for item in fetch_response.content:
                    if item.type == "text":
                        raw_text += item.text + "\n"
                        page_contents.append({
                            "type": "text",
                            "text": item.text,
                            "page": len(page_contents) + 1
                        })
            else:
                # 如果fetch失败，尝试直接读取
                raw_text = f"无法解析PDF文件: {file_url}"
        else:
            # 对于图片文件，记录为图片类型
            raw_text = f"[图片文件] {file_url}"
            page_contents.append({
                "type": "image",
                "url": file_url,
                "page": 1
            })

        return PDFParseOutput(
            page_contents=page_contents,
            page_count=len(page_contents),
            raw_text=raw_text,
            file_name=file_name
        )

    except Exception as e:
        return PDFParseOutput(
            page_contents=[],
            page_count=0,
            raw_text=f"解析错误: {str(e)}",
            file_name=state.invoice_file.url or "unknown"
        )
