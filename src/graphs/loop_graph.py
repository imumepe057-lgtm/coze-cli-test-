"""
循环子图：处理多页PDF发票
遍历每一页，提取发票信息
"""
from typing import List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel


# 子图内部状态
class LoopState(BaseModel):
    """循环子图内部状态"""
    pages: List[Dict[str, Any]] = []
    current_page: int = 0
    extracted_results: List[Dict[str, Any]] = []
    total_amount: float = 0.0


# 条件判断：是否继续循环
def should_continue_page_loop(state: Dict[str, Any]) -> str:
    """
    title: 是否继续循环
    desc: 判断是否需要继续处理下一页
    """
    current_page = state.get("current_page", 0)
    pages = state.get("pages", [])
    
    if current_page < len(pages):
        return "continue_loop"
    else:
        return "end_loop"


# 创建简化的子图
def create_page_loop_subgraph():
    """创建页面循环子图"""
    
    builder = StateGraph(LoopState)
    
    # 添加节点
    builder.add_node("check_page", lambda state: state)
    builder.add_node("process_page", lambda state: state)
    builder.add_node("finalize", lambda state: state)
    
    # 设置入口点
    builder.set_entry_point("check_page")
    
    # 添加条件边
    builder.add_conditional_edges(
        source="check_page",
        path=should_continue_page_loop,
        path_map={
            "continue_loop": "process_page",
            "end_loop": "finalize"
        }
    )
    
    builder.add_edge("process_page", "check_page")
    builder.add_edge("finalize", END)
    
    return builder.compile()


# 预编译的子图实例
page_loop_subgraph = create_page_loop_subgraph()
