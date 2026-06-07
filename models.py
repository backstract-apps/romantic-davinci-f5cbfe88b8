from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AlertNotifications(Base):
    __tablename__ = "alert_notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    alert_type = Column(String)
    reference_type = Column(String, nullable=True)
    reference_id = Column(Integer, nullable=True)
    message = Column(String)
    is_read = Column(Integer, nullable=True)
    triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class BudgetLimits(Base):
    __tablename__ = "budget_limits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    category_id = Column(Integer)
    period = Column(String, nullable=True)
    limit_amount = Column(Float)
    alert_threshold = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String)
    name_hi = Column(String, nullable=True)
    type = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    color = Column(String, nullable=True)
    is_custom = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InventoryItems(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    sku = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    current_stock = Column(Float, nullable=True)
    reorder_level = Column(Float, nullable=True)
    unit_price = Column(Float, nullable=True)
    selling_price = Column(Float, nullable=True)
    is_synced = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    user_type = Column(String, nullable=True)
    language = Column(String, nullable=True)
    theme = Column(String, nullable=True)
    phone_number = Column(String, nullable=True)
    pin_hash = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ReportSnapshots(Base):
    __tablename__ = "report_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    report_type = Column(String)
    period_start_dt = Column(DateTime, server_default=text_sql("now()"))
    period_end_dt = Column(DateTime, server_default=text_sql("now()"))
    total_income = Column(Float, nullable=True)
    total_expense = Column(Float, nullable=True)
    total_savings = Column(Float, nullable=True)
    net_profit_loss = Column(Float, nullable=True)
    export_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockMovements(Base):
    __tablename__ = "stock_movements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    inventory_item_id = Column(Integer)
    user_id = Column(Integer)
    movement_type = Column(String)
    quantity = Column(Float)
    note = Column(String, nullable=True)
    movement_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_synced = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SyncLogs(Base):
    __tablename__ = "sync_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    entity_type = Column(String)
    entity_id = Column(Integer)
    sync_status = Column(String)
    conflict_data = Column(String, nullable=True)
    synced_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Transactions(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    category_id = Column(Integer, nullable=True)
    type = Column(String)
    amount = Column(Float)
    note = Column(String, nullable=True)
    receipt_url = Column(String, nullable=True)
    transaction_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_synced = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSecurity(Base):
    __tablename__ = "user_security"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    otp_secret = Column(String, nullable=True)
    biometric_enabled = Column(Integer, nullable=True)
    pin_enabled = Column(Integer, nullable=True)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    last_otp_sent_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


