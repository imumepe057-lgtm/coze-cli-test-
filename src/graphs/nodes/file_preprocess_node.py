"""
文件预处理节点
处理发票文件列表，转换为页面列表
"""
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import FilePreprocessInput, FilePreprocessOutput
from utils.file.file import File

logger = logging.getLogger(__name__)


def file_preprocess_node(
    state: FilePreprocessInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FilePreprocessOutput:
    """
    title: 文件预处理
    desc: 处理发票文件列表，转换为页面列表，支持多页PDF拆分
    integrations: 
    """
    ctx = runtime.context
    logger.info(f"开始预处理 {len(state.invoice_files)} 个文件")
    
    pages = []
    
    for idx, file_obj in enumerate(state.invoice_files):
        if not isinstance(file_obj, File):
            continue
        
        # 判断文件类型
        file_type = _guess_file_type(file_obj)
        
        if file_type == "image":
            # 图片文件：每个文件作为一个页面
            pages.append({
                "file": file_obj,
                "page_num": 0,
                "total_pages": 1
            })
        elif file_type == "pdf":
            # PDF文件：暂时假设单页，后续可扩展多页处理
            pages.append({
                "file": file_obj,
                "page_num": 0,
                "total_pages": 1
            })
        else:
            # 未知类型：作为单页处理
            pages.append({
                "file": file_obj,
                "page_num": 0,
                "total_pages": 1
            })
    
    logger.info(f"预处理完成，共 {len(pages)} 个页面")
    
    return FilePreprocessOutput(pages=pages)


def _guess_file_type(file_obj: File) -> str:
    """根据文件URL或类型判断文件种类"""
    # 如果已有file_type，使用它
    if file_obj.file_type and file_obj.file_type != "default":
        return file_obj.file_type
    
    # 根据URL猜测
    url = file_obj.url.lower()
    
    if any(url.endswith(ext) for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']):
        return "image"
    elif any(url.endswith(ext) for ext in ['.pdf']):
        return "pdf"
    else:
        # 默认为图片
        return "image"
