"""
飞书消息发送节点
支持发送文本消息、富文本消息和交互式卡片
"""
import logging
import json
from typing import Literal

import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import FeishuMessageInput, FeishuMessageOutput

logger = logging.getLogger(__name__)


def get_webhook_url() -> str:
    """获取飞书webhook URL"""
    from coze_workload_identity import Client
    client = Client()
    credential = client.get_integration_credential("integration-feishu-message")
    return json.loads(credential)["webhook_url"]


def format_invoice_summary(structured_results: list, summary: dict) -> str:
    """格式化发票汇总信息"""
    if not structured_results:
        return "暂无发票数据"

    lines = []
    lines.append("📄 发票解析完成！\n")
    lines.append(f"共解析 {len(structured_results)} 张发票\n")

    for i, result in enumerate(structured_results, 1):
        invoice_type = result.get("invoice_type", "未知")
        invoice_number = result.get("invoice_number", "无")
        buyer_name = result.get("buyer", {}).get("name", "未知") if isinstance(result.get("buyer"), dict) else "未知"
        grand_total = result.get("grand_total_numeric", 0)
        lines.append(f"{i}. {invoice_type}")
        lines.append(f"   发票号: {invoice_number}")
        lines.append(f"   买方: {buyer_name}")
        lines.append(f"   价税合计: ¥{grand_total}")
        lines.append("")

    lines.append(f"💰 总金额: ¥{summary.get('total_amount', 0)}")
    return "\n".join(lines)


def format_rich_text_content(structured_results: list, summary: dict) -> list:
    """格式化富文本内容"""
    content = []

    # 标题
    content.append([{"tag": "text", "text": "📄 发票解析完成！"}])
    content.append([{"tag": "text", "text": f"共解析 {len(structured_results)} 张发票\n"}])

    # 每张发票
    for i, result in enumerate(structured_results, 1):
        invoice_type = result.get("invoice_type", "未知")
        invoice_number = result.get("invoice_number", "无")
        buyer_name = result.get("buyer", {}).get("name", "未知") if isinstance(result.get("buyer"), dict) else "未知"
        seller_name = result.get("seller", {}).get("name", "未知") if isinstance(result.get("seller"), dict) else "未知"
        grand_total = result.get("grand_total_numeric", 0)

        content.append([
            {"tag": "text", "text": f"--- 第{i}张发票 ---"}
        ])
        content.append([
            {"tag": "text", "text": f"类型: {invoice_type}"}
        ])
        content.append([
            {"tag": "text", "text": f"发票号: {invoice_number}"}
        ])
        content.append([
            {"tag": "text", "text": f"买方: {buyer_name}"}
        ])
        content.append([
            {"tag": "text", "text": f"卖方: {seller_name}"}
        ])
        content.append([
            {"tag": "text", "text": f"价税合计: ¥{grand_total}"}
        ])

    # 总金额
    content.append([
        {"tag": "strong", "text": f"\n💰 总金额: ¥{summary.get('total_amount', 0)}"}
    ])

    return content


def send_feishu_message(message_type: Literal["text", "post", "interactive"],
                       structured_results: list,
                       summary: dict) -> tuple[bool, str]:
    """
    发送飞书消息

    Args:
        message_type: 消息类型
        structured_results: 结构化发票结果
        summary: 汇总信息

    Returns:
        (是否成功, 消息)
    """
    webhook_url = get_webhook_url()

    try:
        if message_type == "text":
            # 文本消息
            content = format_invoice_summary(structured_results, summary)
            payload = {
                "msg_type": "text",
                "content": {"text": content}
            }

        elif message_type == "post":
            # 富文本消息
            content = format_rich_text_content(structured_results, summary)
            payload = {
                "msg_type": "post",
                "content": {
                    "post": {
                        "zh_cn": {
                            "title": "📄 发票解析完成",
                            "content": content
                        }
                    }
                }
            }

        elif message_type == "interactive":
            # 交互式卡片
            content = format_invoice_summary(structured_results, summary)
            payload = {
                "msg_type": "interactive",
                "card": {
                    "header": {
                        "title": {
                            "tag": "plain_text",
                            "content": "📄 发票解析完成"
                        },
                        "template": "blue"
                    },
                    "elements": [
                        {
                            "tag": "div",
                            "text": {
                                "tag": "lark_md",
                                "content": content
                            }
                        }
                    ]
                }
            }

        else:
            return False, f"不支持的消息类型: {message_type}"

        response = requests.post(webhook_url, json=payload, timeout=10)
        result = response.json()

        if result.get("code") == 0 or result.get("StatusCode") == 0:
            return True, "消息发送成功"
        else:
            return False, f"发送失败: {result}"

    except Exception as e:
        logger.error(f"飞书消息发送失败: {e}")
        return False, f"发送异常: {str(e)}"


def feishu_message_node(
    state: FeishuMessageInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeishuMessageOutput:
    """
    title: 飞书消息发送
    desc: 将发票解析结果发送到飞书群，支持文本、富文本和卡片消息
    integrations: 飞书消息
    """
    ctx = runtime.context

    message_type = state.message_type
    logger.info(f"飞书消息节点开始执行，消息类型: {message_type}")

    # 如果选择不发送飞书消息
    if message_type == "none" or not message_type:
        return FeishuMessageOutput(sent=False, message="未配置发送飞书消息")

    # 发送消息
    sent, msg = send_feishu_message(
        message_type=message_type,
        structured_results=state.structured_results,
        summary=state.summary
    )

    logger.info(f"飞书消息发送结果: {msg}")
    return FeishuMessageOutput(sent=sent, message=msg)
