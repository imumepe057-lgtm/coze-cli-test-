"""
飞书多维表格写入节点
将发票数据写入飞书多维表格
"""
import logging
import json
from functools import wraps
from typing import Any, Dict, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import FeishuBitableInput, FeishuBitableOutput

logger = logging.getLogger(__name__)

try:
    from cozeloop.decorator import observe
except ImportError:
    # 如果没有cozeloop，使用简单的装饰器
    def observe(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper


@observe
def write_to_feishu_bitable(app_token: str, table_id: str, records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    写入飞书多维表格记录
    """
    import requests
    from coze_workload_identity import Client
    
    client = Client()
    access_token = client.get_integration_credential("integration-feishu-base")
    
    url = f"https://open.larkoffice.com/open-apis/bitable/v1/apps/{app_token}/tables/{table_id}/records/batch_create"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=utf-8"
    }
    
    try:
        resp = requests.post(url, headers=headers, json={"records": records}, timeout=30)
        return resp.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"FeishuBitable API request error: {e}")


def feishu_bitable_node(
    state: FeishuBitableInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeishuBitableOutput:
    """
    title: 写入飞书多维表格
    desc: 将发票数据写入飞书多维表格
    integrations: 飞书多维表格
    """
    ctx = runtime.context
    logger.info("飞书多维表格写入节点开始执行")
    
    try:
        # 获取app_token和table_id配置
        app_token = config.get("metadata", {}).get("feishu_app_token", "")
        table_id = config.get("metadata", {}).get("feishu_table_id", "")
        
        if not app_token or not table_id:
            logger.warning("飞书多维表格配置未提供，跳过写入")
            return FeishuBitableOutput(
                written=False,
                message="飞书多维表格配置未提供(app_token或table_id缺失)"
            )
        
        # 构建记录数据
        records = []
        for result in state.structured_results:
            # 根据实际表结构调整字段映射
            record_fields = {
                "发票号码": result.get("invoice_number", ""),
                "发票类型": result.get("invoice_type", ""),
                "开票日期": result.get("issue_date", ""),
                "买方名称": result.get("buyer", {}).get("name", "") if isinstance(result.get("buyer"), dict) else "",
                "卖方名称": result.get("seller", {}).get("name", "") if isinstance(result.get("seller"), dict) else "",
                "价税合计": str(result.get("grand_total_numeric", "")),
                "金额合计": str(result.get("total_amount", "")),
                "审批标签": state.amount_tag,
                "原始数据": json.dumps(result, ensure_ascii=False)
            }
            records.append({"fields": record_fields})
        
        # 写入数据
        resp = write_to_feishu_bitable(app_token, table_id, records)
        
        if resp.get("code") == 0:
            logger.info(f"飞书多维表格写入成功，共{len(records)}条记录")
            return FeishuBitableOutput(
                written=True,
                message=f"成功写入{len(records)}条记录到飞书多维表格"
            )
        else:
            logger.error(f"飞书多维表格写入失败: {resp}")
            return FeishuBitableOutput(
                written=False,
                message=f"写入失败: {resp.get('msg', '未知错误')}"
            )
            
    except Exception as e:
        logger.error(f"飞书多维表格写入异常: {e}")
        return FeishuBitableOutput(
            written=False,
            message=f"写入异常: {str(e)}"
        )
