"""
飞书多维表格写入节点
将发票解析结果写入到飞书多维表格中
"""
import logging
from typing import Any, Dict, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import FeishuBitableInput, FeishuBitableOutput

logger = logging.getLogger(__name__)


def feishu_bitable_node(
    state: FeishuBitableInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeishuBitableOutput:
    """
    title: 将发票解析结果写入到飞书多维表格中https://jcnw3g8qo66c.feishu.cn/wiki/A5BNwTa3Ric7JxkAdidc7II5nVg?ai_entrance_source=base_home&conversationId=7638282506418425052&table=tblkXPurRdyHAx4a&view=vew8NWhZ9O
    desc: 将发票解析结果写入到飞书多维表格中https://jcnw3g8qo66c.feishu.cn/wiki/A5BNwTa3Ric7JxkAdidc7II5nVg?ai_entrance_source=base_home&conversationId=7638282506418425052&table=tblkXPurRdyHAx4a&view=vew8NWhZ9O
    integrations: 飞书多维表格
    """
    ctx = runtime.context
    logger.info("飞书多维表格写入节点开始执行")
    
    # 从节点metadata获取默认配置
    metadata = config.get('metadata', {})
    default_app_token = metadata.get('app_token', 'Zx9Wb0vTXaJ1M8sugJScyUUenib')
    default_table_id = metadata.get('table_id', 'tbl0BDJwyILIBF8t')
    
    # 优先使用state中的值，否则使用metadata中的默认值
    app_token = state.app_token or default_app_token
    table_id = state.table_id or default_table_id
    
    # 检查配置
    if not app_token or not table_id:
        logger.warning("飞书多维表格配置未提供(app_token或table_id缺失)")
        return FeishuBitableOutput(
            feishu_bitable_written=False,
            feishu_bitable_message="飞书多维表格配置未提供(app_token或table_id缺失)"
        )
    
    try:
        # 导入飞书多维表格客户端
        from coze_workload_identity import Client
        from cozeloop.decorator import observe
        import requests
        
        # 获取access_token
        client = Client()
        access_token = client.get_integration_credential("integration-feishu-base")
        
        if not access_token:
            return FeishuBitableOutput(
                feishu_bitable_written=False,
                feishu_bitable_message="无法获取飞书访问令牌"
            )
        
        # 构建请求头
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=utf-8"
        }
        
        # 将发票数据转换为记录格式
        records = _convert_invoice_to_records(state.structured_results, state.amount_tag)
        
        # 调用飞书API批量写入记录
        url = f"https://open.larkoffice.com/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_create"
        
        response = requests.post(
            url,
            headers=headers,
            json={"records": records},
            timeout=30
        )
        
        result = response.json()
        logger.info(f"飞书多维表格写入响应: {result}")
        
        if result.get("code") == 0:
            created_count = len(result.get("data", {}).get("records", []))
            return FeishuBitableOutput(
                feishu_bitable_written=True,
                feishu_bitable_message=f"成功写入{created_count}条记录"
            )
        else:
            return FeishuBitableOutput(
                feishu_bitable_written=False,
                feishu_bitable_message=f"写入失败: {result.get('msg', '未知错误')}"
            )
            
    except Exception as e:
        logger.error(f"飞书多维表格写入异常: {str(e)}")
        return FeishuBitableOutput(
            feishu_bitable_written=False,
            feishu_bitable_message=f"写入异常: {str(e)}"
        )


def _convert_invoice_to_records(structured_results: List[Dict[str, Any]], amount_tag: str) -> List[Dict[str, Any]]:
    """将发票数据结构转换为飞书多维表格记录格式"""
    records = []
    
    for invoice in structured_results:
        record_fields = {}
        
        # 发票基本信息
        record_fields["发票类型"] = invoice.get("invoice_type", "")
        record_fields["发票号码"] = invoice.get("invoice_number", "")
        record_fields["发票代码"] = invoice.get("invoice_code", "") or ""
        
        # 开票日期
        record_fields["开票日期"] = invoice.get("issue_date", "")
        
        # 买方信息
        buyer = invoice.get("buyer", {})
        record_fields["购买方名称"] = buyer.get("name", "") or ""
        record_fields["购买方税号"] = buyer.get("tax_id", "") or ""
        
        # 卖方信息
        seller = invoice.get("seller", {})
        record_fields["销售方名称"] = seller.get("name", "") or ""
        record_fields["销售方税号"] = seller.get("tax_id", "") or ""
        
        # 金额信息
        record_fields["总金额"] = invoice.get("total_amount", 0)
        record_fields["总税额"] = invoice.get("total_tax", 0)
        record_fields["价税合计"] = invoice.get("grand_total_numeric", 0)
        record_fields["价税合计大写"] = invoice.get("grand_total", "")
        
        # 审批状态
        record_fields["审批状态"] = amount_tag
        
        # 备注
        record_fields["备注"] = invoice.get("remarks", "") or ""
        
        # 开票人
        record_fields["开票人"] = invoice.get("issuer", "") or ""
        
        # 商品明细（JSON字符串形式）
        items = invoice.get("items", [])
        if items:
            item_names = [item.get("name", "") for item in items if item.get("name")]
            record_fields["商品明细"] = ", ".join(item_names) if item_names else ""
        else:
            record_fields["商品明细"] = ""
        
        records.append({"fields": record_fields})
    
    return records
