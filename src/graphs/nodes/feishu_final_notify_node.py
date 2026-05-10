"""
飞书最终通知节点
使用用户提供的webhook URL发送发票解析结果
"""
import json
import logging
from typing import Any, Dict
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import FeishuNotifyInput, FeishuNotifyOutput


logger = logging.getLogger(__name__)

# 用户提供的飞书webhook URL
FEISHU_WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/e6cd20f6-a45a-439c-b054-b93078b489ad"


def feishu_final_notify_node(
    state: FeishuNotifyInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeishuNotifyOutput:
    """
    title: 将发票解析结果发送到飞书群https://open.feishu.cn/open-apis/bot/v2/hook/e6cd20f6-a45a-439c-b054-b93078b489ad
    desc: 将发票解析结果发送到飞书群https://open.feishu.cn/open-apis/bot/v2/hook/e6cd20f6-a45a-439c-b054-b93078b489ad
    integrations: 
    """
    ctx = runtime.context
    logger.info("飞书最终通知节点开始执行")
    
    try:
        # 构建消息内容
        message_type = state.message_type or "text"
        
        # 构建文本消息
        if message_type == "text":
            payload = _build_text_message(state.structured_results, state.amount_tag)
        elif message_type == "interactive":
            payload = _build_interactive_message(state.structured_results, state.amount_tag)
        else:
            payload = _build_post_message(state.structured_results, state.amount_tag)
        
        # 发送请求
        response = requests.post(
            FEISHU_WEBHOOK_URL,
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=10
        )
        
        result = response.json()
        logger.info(f"飞书消息发送响应: {result}")
        
        if result.get("code") == 0 or result.get("StatusCode") == 0:
            return FeishuNotifyOutput(
                feishu_sent=True,
                feishu_message="飞书消息发送成功"
            )
        else:
            return FeishuNotifyOutput(
                feishu_sent=False,
                feishu_message=f"飞书消息发送失败: {result.get('msg', '未知错误')}"
            )
            
    except Exception as e:
        logger.error(f"飞书消息发送异常: {str(e)}")
        return FeishuNotifyOutput(
            feishu_sent=False,
            feishu_message=f"飞书消息发送异常: {str(e)}"
        )


def _build_text_message(structured_results: list, amount_tag: str) -> Dict[str, Any]:
    """构建文本消息"""
    total_count = len(structured_results)
    total_amount = sum(r.get("grand_total_numeric", 0) for r in structured_results if isinstance(r.get("grand_total_numeric"), (int, float)))
    
    lines = [
        f"📄 发票解析完成",
        f"━━━━━━━━━━━━━━━",
        f"发票数量: {total_count} 张",
        f"总金额: ¥{total_amount:,.2f}",
        f"审批状态: {amount_tag}",
        f"━━━━━━━━━━━━━━━"
    ]
    
    for i, result in enumerate(structured_results, 1):
        invoice_type = result.get("invoice_type", "未知")
        invoice_number = result.get("invoice_number", "无")
        buyer_name = result.get("buyer", {}).get("name", "无") or "无"
        grand_total = result.get("grand_total_numeric", 0)
        issue_date = result.get("issue_date", "无")
        
        lines.append(f"【{i}】{invoice_type}")
        lines.append(f"  发票号: {invoice_number}")
        lines.append(f"  购买方: {buyer_name}")
        lines.append(f"  金额: ¥{grand_total:,.2f}")
        lines.append(f"  日期: {issue_date}")
    
    return {
        "msg_type": "text",
        "content": {
            "text": "\n".join(lines)
        }
    }


def _build_post_message(structured_results: list, amount_tag: str) -> Dict[str, Any]:
    """构建富文本消息"""
    total_count = len(structured_results)
    total_amount = sum(r.get("grand_total_numeric", 0) for r in structured_results if isinstance(r.get("grand_total_numeric"), (int, float)))
    
    post_content = {
        "zh_cn": {
            "title": "📄 发票解析完成通知",
            "content": [
                [{"tag": "text", "text": "━━━━━━━━━━━━━━━"}],
                [{"tag": "text", "text": f"发票数量: {total_count} 张"}],
                [{"tag": "text", "text": f"总金额: ¥{total_amount:,.2f}"}],
                [{"tag": "text", "text": f"审批状态: {amount_tag}"}],
                [{"tag": "text", "text": "━━━━━━━━━━━━━━━"}]
            ]
        }
    }
    
    # 添加每张发票的详情
    for i, result in enumerate(structured_results, 1):
        invoice_type = result.get("invoice_type", "未知")
        invoice_number = result.get("invoice_number", "无")
        buyer_name = result.get("buyer", {}).get("name", "无") or "无"
        grand_total = result.get("grand_total_numeric", 0)
        issue_date = result.get("issue_date", "无")
        
        post_content["zh_cn"]["content"].extend([
            [{"tag": "text", "text": f"【发票 {i}】{invoice_type}"}],
            [{"tag": "text", "text": f"发票号: {invoice_number}"}],
            [{"tag": "text", "text": f"购买方: {buyer_name}"}],
            [{"tag": "text", "text": f"金额: ¥{grand_total:,.2f}"}],
            [{"tag": "text", "text": f"日期: {issue_date}"}],
            [{"tag": "text", "text": "━━━━━━━━━━━━━━━"}]
        ])
    
    return {
        "msg_type": "post",
        "content": post_content
    }


def _build_interactive_message(structured_results: list, amount_tag: str) -> Dict[str, Any]:
    """构建卡片消息"""
    total_count = len(structured_results)
    total_amount = sum(r.get("grand_total_numeric", 0) for r in structured_results if isinstance(r.get("grand_total_numeric"), (int, float)))
    
    elements = [
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": "**━━━━━━━━━━━━━━━**"
            }
        },
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"**📄 发票解析完成**"
            }
        },
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"• **发票数量**: {total_count} 张\n• **总金额**: ¥{total_amount:,.2f}\n• **审批状态**: {amount_tag}"
            }
        },
        {
            "tag": "hr"
        }
    ]
    
    # 添加每张发票的详情
    for i, result in enumerate(structured_results, 1):
        invoice_type = result.get("invoice_type", "未知")
        invoice_number = result.get("invoice_number", "无")
        buyer_name = result.get("buyer", {}).get("name", "无") or "无"
        grand_total = result.get("grand_total_numeric", 0)
        issue_date = result.get("issue_date", "无")
        seller_name = result.get("seller", {}).get("name", "无") or "无"
        
        elements.append({
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"**【发票 {i}】{invoice_type}**"
            }
        })
        elements.append({
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"• 发票号: `{invoice_number}`\n• 购买方: {buyer_name}\n• 销售方: {seller_name}\n• 金额: **¥{grand_total:,.2f}**\n• 日期: {issue_date}"
            }
        })
        
        if i < len(structured_results):
            elements.append({"tag": "hr"})
    
    elements.append({
        "tag": "div",
        "text": {
            "tag": "lark_md",
            "content": "**━━━━━━━━━━━━━━━**"
        }
    })
    
    return {
        "msg_type": "interactive",
        "card": {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "📄 发票解析通知"
                },
                "template": "blue" if amount_tag == "小额免审批" else "orange"
            },
            "elements": elements
        }
    }
