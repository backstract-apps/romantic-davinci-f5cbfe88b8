from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AlertNotifications(BaseModel):
    user_id: int
    alert_type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    message: str
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None


class ReadAlertNotifications(BaseModel):
    user_id: int
    alert_type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    message: str
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class BudgetLimits(BaseModel):
    user_id: int
    category_id: int
    period: Optional[str]=None
    limit_amount: float
    alert_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBudgetLimits(BaseModel):
    user_id: int
    category_id: int
    period: Optional[str]=None
    limit_amount: float
    alert_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Categories(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    name_hi: Optional[str]=None
    type: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    name_hi: Optional[str]=None
    type: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InventoryItems(BaseModel):
    user_id: int
    name: str
    sku: Optional[str]=None
    unit: Optional[str]=None
    current_stock: Optional[float]=None
    reorder_level: Optional[float]=None
    unit_price: Optional[float]=None
    selling_price: Optional[float]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInventoryItems(BaseModel):
    user_id: int
    name: str
    sku: Optional[str]=None
    unit: Optional[str]=None
    current_stock: Optional[float]=None
    reorder_level: Optional[float]=None
    unit_price: Optional[float]=None
    selling_price: Optional[float]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    user_type: Optional[str]=None
    language: Optional[str]=None
    theme: Optional[str]=None
    phone_number: Optional[str]=None
    pin_hash: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    user_type: Optional[str]=None
    language: Optional[str]=None
    theme: Optional[str]=None
    phone_number: Optional[str]=None
    pin_hash: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReportSnapshots(BaseModel):
    user_id: int
    report_type: str
    period_start_dt: Any
    period_end_dt: Any
    total_income: Optional[float]=None
    total_expense: Optional[float]=None
    total_savings: Optional[float]=None
    net_profit_loss: Optional[float]=None
    export_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReportSnapshots(BaseModel):
    user_id: int
    report_type: str
    period_start_dt: Any
    period_end_dt: Any
    total_income: Optional[float]=None
    total_expense: Optional[float]=None
    total_savings: Optional[float]=None
    net_profit_loss: Optional[float]=None
    export_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockMovements(BaseModel):
    inventory_item_id: int
    user_id: int
    movement_type: str
    quantity: float
    note: Optional[str]=None
    movement_date_dt: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStockMovements(BaseModel):
    inventory_item_id: int
    user_id: int
    movement_type: str
    quantity: float
    note: Optional[str]=None
    movement_date_dt: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SyncLogs(BaseModel):
    user_id: int
    entity_type: str
    entity_id: int
    sync_status: str
    conflict_data: Optional[str]=None
    synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSyncLogs(BaseModel):
    user_id: int
    entity_type: str
    entity_id: int
    sync_status: str
    conflict_data: Optional[str]=None
    synced_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Transactions(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    type: str
    amount: float
    note: Optional[str]=None
    receipt_url: Optional[str]=None
    transaction_date_dt: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTransactions(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    type: str
    amount: float
    note: Optional[str]=None
    receipt_url: Optional[str]=None
    transaction_date_dt: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSecurity(BaseModel):
    user_id: int
    otp_secret: Optional[str]=None
    biometric_enabled: Optional[Union[int, float]]=None
    pin_enabled: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    last_otp_sent_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserSecurity(BaseModel):
    user_id: int
    otp_secret: Optional[str]=None
    biometric_enabled: Optional[Union[int, float]]=None
    pin_enabled: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    last_otp_sent_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostSyncLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    sync_status: str = Field(..., max_length=20)
    conflict_data: Optional[str]=None
    synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSyncLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=50)
    entity_id: Union[int, float] = Field(...)
    sync_status: str = Field(..., max_length=20)
    conflict_data: Optional[str]=None
    synced_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    user_type: Optional[str]=None
    language: Optional[str]=None
    theme: Optional[str]=None
    phone_number: Optional[str]=None
    pin_hash: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    user_type: Optional[str]=None
    language: Optional[str]=None
    theme: Optional[str]=None
    phone_number: Optional[str]=None
    pin_hash: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventoryItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    sku: Optional[str]=None
    unit: Optional[str]=None
    current_stock: Optional[Any]=None
    reorder_level: Optional[Any]=None
    unit_price: Optional[Any]=None
    selling_price: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    sku: Optional[str]=None
    unit: Optional[str]=None
    current_stock: Optional[Any]=None
    reorder_level: Optional[Any]=None
    unit_price: Optional[Any]=None
    selling_price: Optional[Any]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTransactions(BaseModel):
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=20)
    amount: Any = Field(...)
    note: Optional[str]=None
    receipt_url: Optional[str]=None
    transaction_date_dt: Optional[str]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    type: str = Field(..., max_length=20)
    amount: Any = Field(...)
    note: Optional[str]=None
    receipt_url: Optional[str]=None
    transaction_date_dt: Optional[str]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    name_hi: Optional[str]=None
    type: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    name_hi: Optional[str]=None
    type: Optional[str]=None
    icon: Optional[str]=None
    color: Optional[str]=None
    is_custom: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReportSnapshots(BaseModel):
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=30)
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    total_income: Optional[Any]=None
    total_expense: Optional[Any]=None
    total_savings: Optional[Any]=None
    net_profit_loss: Optional[Any]=None
    export_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReportSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=30)
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    total_income: Optional[Any]=None
    total_expense: Optional[Any]=None
    total_savings: Optional[Any]=None
    net_profit_loss: Optional[Any]=None
    export_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAlertNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=30)
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStockMovements(BaseModel):
    inventory_item_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    movement_type: str = Field(..., max_length=20)
    quantity: Any = Field(...)
    note: Optional[str]=None
    movement_date_dt: Optional[str]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockMovementsId(BaseModel):
    id: str = Field(..., max_length=100)
    inventory_item_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    movement_type: str = Field(..., max_length=20)
    quantity: Any = Field(...)
    note: Optional[str]=None
    movement_date_dt: Optional[str]=None
    is_synced: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAlertNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    alert_type: str = Field(..., max_length=30)
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSecurity(BaseModel):
    user_id: Union[int, float] = Field(...)
    otp_secret: Optional[str]=None
    biometric_enabled: Optional[Union[int, float]]=None
    pin_enabled: Optional[Union[int, float]]=None
    last_login_dt: Optional[str]=None
    last_otp_sent_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBudgetLimits(BaseModel):
    user_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    period: Optional[str]=None
    limit_amount: Any = Field(...)
    alert_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBudgetLimitsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)
    period: Optional[str]=None
    limit_amount: Any = Field(...)
    alert_threshold: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSecurityId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    otp_secret: Optional[str]=None
    biometric_enabled: Optional[Union[int, float]]=None
    pin_enabled: Optional[Union[int, float]]=None
    last_login_dt: Optional[str]=None
    last_otp_sent_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSyncLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_sync_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSyncLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sync_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockMovementsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_movements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_report_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_report_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBudgetLimitsIdQueryParams(BaseModel):
    """Query parameter validation for get_budget_limits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAlertNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_alert_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockMovementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_movements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_alert_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSecurityIdQueryParams(BaseModel):
    """Query parameter validation for get_user_security_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBudgetLimitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_budget_limits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSecurityIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_security_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
