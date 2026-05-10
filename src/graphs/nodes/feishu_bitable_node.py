"""
飞书多维表格写入节点
将发票解析结果写入到飞书多维表格中
"""
import logging
from datetime import datetime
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
    title: 将发票解析结果写入到飞书多维表格中 https://jcnw3g8qo66c.feishu.cn/base/IGuybGHuta8FpJsKQikc3ZFBnCh?table=tbl81PiQYU7tJ3yM&view=vewDnkfZ7t
    desc: 将发票解析结果写入到飞书多维表格中 https://jcnw3g8qo66c.feishu.cn/base/IGuybGHuta8FpJsKQikc3ZFBnCh?table=tbl81PiQYU7tJ3yM&view=vewDnkfZ7t
    integrations: 飞书多维表格
    """
    ctx = runtime.context
    logger.info("飞书多维表格写入节点开始执行")
    
    # 从节点metadata获取默认配置
    metadata = config.get('metadata', {})
    default_app_token = metadata.get('app_token', 'IGuybGHuta8FpJsKQikc3ZFBnCh')
    default_table_id = metadata.get('table_id', 'tbl81PiQYU7tJ3yM')
    
    # 优先使用state中的值，否则使用metadata中的默认值
    app_token = state.app_token or default_app_token
    table_id = state.table_id or default_table_id
    
    # 检查配置
    if not app_token:
        logger.warning("飞书多维表格app_token未提供")
        return FeishuBitableOutput(
            feishu_bitable_written=False,
            feishu_bitable_message="飞书多维表格app_token未提供，请检查配置"
        )
    
    if not table_id:
        logger.warning("飞书多维表格table_id未提供")
        return FeishuBitableOutput(
            feishu_bitable_written=False,
            feishu_bitable_message="飞书多维表格table_id未提供，请提供完整的URL包含table参数，例如：https://xxx.feishu.cn/base/xxx?table=tblxxx"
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
        
        # 文本字段：存放完整的发票信息摘要
        seller = invoice.get("seller", {})
        buyer = invoice.get("buyer", {})
        remarks = invoice.get("remarks", "") or ""
        total = invoice.get("grand_total", "") or ""
        
        text_content = f"""发票号码: {invoice.get('invoice_number', '')}
类型: {invoice.get('invoice_type', '')}
金额: {total} ({invoice.get('grand_total_numeric', 0)}元)
供应商: {seller.get('name', '')}
买方: {buyer.get('name', '')}
备注: {remarks}""".strip()
        record_fields["文本"] = text_content
        
        # 单选字段：存放审批状态
        record_fields["单选"] = amount_tag
        
        # 日期字段：存放开票日期
        issue_date_str = invoice.get("issue_date", "")
        if issue_date_str:
            try:
                dt = datetime.strptime(issue_date_str, "%Y-%m-%d")
                record_fields["日期"] = int(dt.timestamp() * 1000)
            except:
                record_fields["日期"] = None
        else:
            record_fields["日期"] = None
        
        records.append({"fields": record_fields})
    
    return records
