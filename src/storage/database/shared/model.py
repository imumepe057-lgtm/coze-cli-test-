from coze_coding_dev_sdk.database import Base

from typing import Optional
import datetime

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Double, Integer, Numeric, PrimaryKeyConstraint, Table, Text, text, Index, JSON, String
from sqlalchemy.dialects.postgresql import OID
from sqlalchemy.orm import Mapped, mapped_column

class HealthCheck(Base):
    __tablename__ = 'health_check'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='health_check_pkey'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True), server_default=text('now()'))


t_pg_stat_statements = Table(
    'pg_stat_statements', Base.metadata,
    Column('userid', OID),
    Column('dbid', OID),
    Column('toplevel', Boolean),
    Column('queryid', BigInteger),
    Column('query', Text),
    Column('plans', BigInteger),
    Column('total_plan_time', Double(53)),
    Column('min_plan_time', Double(53)),
    Column('max_plan_time', Double(53)),
    Column('mean_plan_time', Double(53)),
    Column('stddev_plan_time', Double(53)),
    Column('calls', BigInteger),
    Column('total_exec_time', Double(53)),
    Column('min_exec_time', Double(53)),
    Column('max_exec_time', Double(53)),
    Column('mean_exec_time', Double(53)),
    Column('stddev_exec_time', Double(53)),
    Column('rows', BigInteger),
    Column('shared_blks_hit', BigInteger),
    Column('shared_blks_read', BigInteger),
    Column('shared_blks_dirtied', BigInteger),
    Column('shared_blks_written', BigInteger),
    Column('local_blks_hit', BigInteger),
    Column('local_blks_read', BigInteger),
    Column('local_blks_dirtied', BigInteger),
    Column('local_blks_written', BigInteger),
    Column('temp_blks_read', BigInteger),
    Column('temp_blks_written', BigInteger),
    Column('shared_blk_read_time', Double(53)),
    Column('shared_blk_write_time', Double(53)),
    Column('local_blk_read_time', Double(53)),
    Column('local_blk_write_time', Double(53)),
    Column('temp_blk_read_time', Double(53)),
    Column('temp_blk_write_time', Double(53)),
    Column('wal_records', BigInteger),
    Column('wal_fpi', BigInteger),
    Column('wal_bytes', Numeric),
    Column('jit_functions', BigInteger),
    Column('jit_generation_time', Double(53)),
    Column('jit_inlining_count', BigInteger),
    Column('jit_inlining_time', Double(53)),
    Column('jit_optimization_count', BigInteger),
    Column('jit_optimization_time', Double(53)),
    Column('jit_emission_count', BigInteger),
    Column('jit_emission_time', Double(53)),
    Column('jit_deform_count', BigInteger),
    Column('jit_deform_time', Double(53)),
    Column('stats_since', DateTime(True)),
    Column('minmax_stats_since', DateTime(True))
)


t_pg_stat_statements_info = Table(
    'pg_stat_statements_info', Base.metadata,
    Column('dealloc', BigInteger),
    Column('stats_reset', DateTime(True))
)


class InvoiceRecord(Base):
    """发票记录表 - 存储发票解析结果"""
    __tablename__ = 'invoice_records'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='invoice_records_pkey'),
        Index('invoice_records_invoice_number_idx', 'invoice_number'),
        Index('invoice_records_issue_date_idx', 'issue_date'),
        Index('invoice_records_buyer_name_idx', 'buyer_name'),
        Index('invoice_records_seller_name_idx', 'seller_name'),
        Index('invoice_records_created_at_idx', 'created_at'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="发票类型")
    invoice_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="发票号码")
    invoice_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="发票代码")
    issue_date: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, comment="开票日期")
    buyer_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="买方名称")
    buyer_tax_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="买方税号")
    seller_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="卖方名称")
    seller_tax_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="卖方税号")
    total_amount: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True, comment="金额合计")
    total_tax: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True, comment="税额合计")
    grand_total: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="价税合计")
    grand_total_numeric: Mapped[Optional[float]] = mapped_column(Numeric(12, 2), nullable=True, comment="价税合计金额")
    remarks: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="备注信息")
    issuer: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="开票人")
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True, comment="原始解析数据")
    source_file: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="来源文件")
    output_format: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, server_default="json", comment="输出格式")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), server_default=text('now()'), nullable=False)
