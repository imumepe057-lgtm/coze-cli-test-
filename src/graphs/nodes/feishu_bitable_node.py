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
    title: 将发票解析结果写入到飞书多维表格中 https://jcnw3g8qo66c.feishu.cn/base/EzcWbnhkTa7IyYsmAsYcFLs8nLg?table=tbla5l0PMveEy08G&view=vewpczXRo6
    desc: 将发票解析结果写入到飞书多维表格中 https://jcnw3g8qo66c.feishu.cn/base/EzcWbnhkTa7IyYsmAsYcFLs8nLg?table=tbla5l0PMveEy08G&view=vewpczXRo6
    integrations: 飞书多维表格
    """
    ctx = runtime.context
    logger.info("飞书多维表格写入节点开始执行")
    
    # 从节点metadata获取默认配置
    metadata = config.get('metadata', {})
    default_app_token = metadata.get('app_token', 'Vm6ZbNNPuaNE2TsVlrccUzgonJg')
    default_table_id = metadata.get('table_id', 'tblwiRZEQtazAROZ')
    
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
        
        # 汇总发票信息到文本字段
        invoice_type = invoice.get("invoice_type", "")
        invoice_number = invoice.get("invoice_number", "")
        total_amount = invoice.get("grand_total_numeric", 0)
        grand_total = invoice.get("grand_total", "")
        issue_date = invoice.get("issue_date", "")
        seller = invoice.get("seller", {})
        seller_name = seller.get("name", "") if seller else ""
        seller_tax_id = seller.get("tax_id", "") if seller else ""
        buyer = invoice.get("buyer", {})
        buyer_name = buyer.get("name", "") if buyer else ""
        buyer_tax_id = buyer.get("tax_id", "") if buyer else ""
        remarks = invoice.get("remarks", "") or ""
        
        # 将所有信息汇总到文本字段
        text_content = f"""发票类型: {invoice_type}
发票号码: {invoice_number}
发票金额: {grand_total} ({total_amount}元)
开票日期: {issue_date}
供应商: {seller_name}
供应商税号: {seller_tax_id}
买方: {buyer_name}
买方税号: {buyer_tax_id}
审批状态: {amount_tag}
备注: {remarks}"""
        
        record_fields["文本"] = text_content
        
        # 新增的单独字段
        record_fields["A发票类型"] = invoice_type
        record_fields["A发票号码"] = invoice_number
        record_fields["A发票金额"] = f"{grand_total} ({total_amount}元)"
        record_fields["A发票日期"] = issue_date
        record_fields["A供应商"] = seller_name
        record_fields["A购买方纳税人识别号"] = buyer_tax_id
        record_fields["A销售方名称"] = seller_name
        record_fields["A销售方纳税人识别号"] = seller_tax_id
        record_fields["审批状态"] = amount_tag
        record_fields["备注"] = remarks
        
        # 提取项目名称和电机编码
        if remarks:
            # 尝试从备注中提取项目名称
            if "项目名称:" in remarks:
                project_start = remarks.find("项目名称:") + 5
                project_end = remarks.find("\n", project_start) if "\n" in remarks[project_start:] else len(remarks)
                project_name = remarks[project_start:project_end].strip()
                record_fields["项目名称"] = project_name
                
                # 尝试提取电机编码
                if "电机编码:" in remarks:
                    motor_start = remarks.find("电机编码:") + 5
                    motor_end = remarks.find("\n", motor_start) if "\n" in remarks[motor_start:] else len(remarks)
                    motor_code = remarks[motor_start:motor_end].strip()
                    record_fields["项目名称:23113961 电机编码"] = motor_code
        
        records.append({"fields": record_fields})
    
    return records
