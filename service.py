from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_inventory_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InventoryItems)

    inventory_items_all = query.all()
    inventory_items_all = (
        [new_data.to_dict() for new_data in inventory_items_all]
        if inventory_items_all
        else inventory_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_all": inventory_items_all},
    }
    return res


async def get_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.Transactions)

    transactions_all = query.all()
    transactions_all = (
        [new_data.to_dict() for new_data in transactions_all]
        if transactions_all
        else transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_all": transactions_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhYmhpeG9wNjM0QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjZlNGIwNDkyMzEzNTQ5YjA5NzMzNzJlM2UxYTkxNWE0IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkFiaGluYXZndXB0YSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTQ1OTc2OSwgImV4cGlyeV90aW1lIjogMTc4MTQ1OTc2OX16HiLS86qQUqaUPktopIWm5RvyJzCE7j7EpQ6gP-bhdDh0h0FP-BExfqIXY7qtOxQjthVXYeNTiZ0tF9nxoMYJ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e7fbb3d1927945b3968739f20d73b431",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_sync_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SyncLogs)

    sync_logs_all = query.all()
    sync_logs_all = (
        [new_data.to_dict() for new_data in sync_logs_all]
        if sync_logs_all
        else sync_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_all": sync_logs_all},
    }
    return res


async def get_sync_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))

    sync_logs_one = query.first()

    sync_logs_one = (
        (
            sync_logs_one.to_dict()
            if hasattr(sync_logs_one, "to_dict")
            else vars(sync_logs_one)
        )
        if sync_logs_one
        else sync_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_one": sync_logs_one},
    }
    return res


async def post_sync_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSyncLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    sync_status: str = raw_data.sync_status
    conflict_data: str = raw_data.conflict_data
    synced_at_dt: str = convert_to_datetime(raw_data.synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "sync_status": sync_status,
        "synced_at_dt": synced_at_dt,
        "conflict_data": conflict_data,
        "created_at_dt": created_at_dt,
    }
    new_sync_logs = models.SyncLogs(**record_to_be_added)
    db.add(new_sync_logs)
    db.commit()
    db.refresh(new_sync_logs)
    sync_logs_inserted_record = new_sync_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_inserted_record": sync_logs_inserted_record},
    }
    return res


async def put_sync_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSyncLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    sync_status: str = raw_data.sync_status
    conflict_data: str = raw_data.conflict_data
    synced_at_dt: str = convert_to_datetime(raw_data.synced_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))
    sync_logs_edited_record = query.first()

    if sync_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "sync_status": sync_status,
            "synced_at_dt": synced_at_dt,
            "conflict_data": conflict_data,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(sync_logs_edited_record, key, value)

        db.commit()

        db.refresh(sync_logs_edited_record)

        sync_logs_edited_record = (
            sync_logs_edited_record.to_dict()
            if hasattr(sync_logs_edited_record, "to_dict")
            else vars(sync_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_edited_record": sync_logs_edited_record},
    }
    return res


async def delete_sync_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SyncLogs)
    query = query.filter(and_(models.SyncLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sync_logs_deleted = record_to_delete.to_dict()
    else:
        sync_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sync_logs_deleted": sync_logs_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    user_type: str = raw_data.user_type
    language: str = raw_data.language
    theme: str = raw_data.theme
    phone_number: str = raw_data.phone_number
    pin_hash: str = raw_data.pin_hash
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "theme": theme,
        "user_id": user_id,
        "language": language,
        "pin_hash": pin_hash,
        "user_type": user_type,
        "phone_number": phone_number,
        "updated_at_dt": updated_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    user_type: str = raw_data.user_type
    language: str = raw_data.language
    theme: str = raw_data.theme
    phone_number: str = raw_data.phone_number
    pin_hash: str = raw_data.pin_hash
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "theme": theme,
            "user_id": user_id,
            "language": language,
            "pin_hash": pin_hash,
            "user_type": user_type,
            "phone_number": phone_number,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dg4dyrPAgBX0FHXcskP3-bFDh2o374010N-A8D9Q2Jo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    inventory_items_one = query.first()

    inventory_items_one = (
        (
            inventory_items_one.to_dict()
            if hasattr(inventory_items_one, "to_dict")
            else vars(inventory_items_one)
        )
        if inventory_items_one
        else inventory_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_one": inventory_items_one},
    }
    return res


async def post_inventory_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventoryItems,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    sku: str = raw_data.sku
    unit: str = raw_data.unit
    current_stock: float = raw_data.current_stock
    reorder_level: float = raw_data.reorder_level
    unit_price: float = raw_data.unit_price
    selling_price: float = raw_data.selling_price
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "name": name,
        "unit": unit,
        "user_id": user_id,
        "is_synced": is_synced,
        "unit_price": unit_price,
        "created_at_dt": created_at_dt,
        "current_stock": current_stock,
        "reorder_level": reorder_level,
        "selling_price": selling_price,
        "updated_at_dt": updated_at_dt,
    }
    new_inventory_items = models.InventoryItems(**record_to_be_added)
    db.add(new_inventory_items)
    db.commit()
    db.refresh(new_inventory_items)
    inventory_items_inserted_record = new_inventory_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_inserted_record": inventory_items_inserted_record},
    }
    return res


async def put_inventory_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    sku: str = raw_data.sku
    unit: str = raw_data.unit
    current_stock: float = raw_data.current_stock
    reorder_level: float = raw_data.reorder_level
    unit_price: float = raw_data.unit_price
    selling_price: float = raw_data.selling_price
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))
    inventory_items_edited_record = query.first()

    if inventory_items_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "name": name,
            "unit": unit,
            "user_id": user_id,
            "is_synced": is_synced,
            "unit_price": unit_price,
            "created_at_dt": created_at_dt,
            "current_stock": current_stock,
            "reorder_level": reorder_level,
            "selling_price": selling_price,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(inventory_items_edited_record, key, value)

        db.commit()

        db.refresh(inventory_items_edited_record)

        inventory_items_edited_record = (
            inventory_items_edited_record.to_dict()
            if hasattr(inventory_items_edited_record, "to_dict")
            else vars(inventory_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_edited_record": inventory_items_edited_record},
    }
    return res


async def delete_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_items_deleted = record_to_delete.to_dict()
    else:
        inventory_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_deleted": inventory_items_deleted},
    }
    return res


async def get_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    transactions_one = query.first()

    transactions_one = (
        (
            transactions_one.to_dict()
            if hasattr(transactions_one, "to_dict")
            else vars(transactions_one)
        )
        if transactions_one
        else transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_one": transactions_one},
    }
    return res


async def post_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    note: str = raw_data.note
    receipt_url: str = raw_data.receipt_url
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "note": note,
        "type": type,
        "amount": amount,
        "user_id": user_id,
        "is_synced": is_synced,
        "category_id": category_id,
        "receipt_url": receipt_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "transaction_date_dt": transaction_date_dt,
    }
    new_transactions = models.Transactions(**record_to_be_added)
    db.add(new_transactions)
    db.commit()
    db.refresh(new_transactions)
    transactions_inserted_record = new_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_inserted_record": transactions_inserted_record},
    }
    return res


async def put_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    type: str = raw_data.type
    amount: float = raw_data.amount
    note: str = raw_data.note
    receipt_url: str = raw_data.receipt_url
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))
    transactions_edited_record = query.first()

    if transactions_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "type": type,
            "amount": amount,
            "user_id": user_id,
            "is_synced": is_synced,
            "category_id": category_id,
            "receipt_url": receipt_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "transaction_date_dt": transaction_date_dt,
        }.items():
            setattr(transactions_edited_record, key, value)

        db.commit()

        db.refresh(transactions_edited_record)

        transactions_edited_record = (
            transactions_edited_record.to_dict()
            if hasattr(transactions_edited_record, "to_dict")
            else vars(transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_edited_record": transactions_edited_record},
    }
    return res


async def delete_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Transactions)
    query = query.filter(and_(models.Transactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        transactions_deleted = record_to_delete.to_dict()
    else:
        transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"transactions_deleted": transactions_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    name_hi: str = raw_data.name_hi
    type: str = raw_data.type
    icon: str = raw_data.icon
    color: str = raw_data.color
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "name": name,
        "type": type,
        "color": color,
        "name_hi": name_hi,
        "user_id": user_id,
        "is_custom": is_custom,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    name_hi: str = raw_data.name_hi
    type: str = raw_data.type
    icon: str = raw_data.icon
    color: str = raw_data.color
    is_custom: Union[int, float] = raw_data.is_custom
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "type": type,
            "color": color,
            "name_hi": name_hi,
            "user_id": user_id,
            "is_custom": is_custom,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_stock_movements(
    request: Request,
    db: Session,
):

    query = db.query(models.StockMovements)

    stock_movements_all = query.all()
    stock_movements_all = (
        [new_data.to_dict() for new_data in stock_movements_all]
        if stock_movements_all
        else stock_movements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_movements_all": stock_movements_all},
    }
    return res


async def get_report_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.ReportSnapshots)

    report_snapshots_all = query.all()
    report_snapshots_all = (
        [new_data.to_dict() for new_data in report_snapshots_all]
        if report_snapshots_all
        else report_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_snapshots_all": report_snapshots_all},
    }
    return res


async def get_stock_movements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockMovements)
    query = query.filter(and_(models.StockMovements.id == id))

    stock_movements_one = query.first()

    stock_movements_one = (
        (
            stock_movements_one.to_dict()
            if hasattr(stock_movements_one, "to_dict")
            else vars(stock_movements_one)
        )
        if stock_movements_one
        else stock_movements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_movements_one": stock_movements_one},
    }
    return res


async def get_report_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportSnapshots)
    query = query.filter(and_(models.ReportSnapshots.id == id))

    report_snapshots_one = query.first()

    report_snapshots_one = (
        (
            report_snapshots_one.to_dict()
            if hasattr(report_snapshots_one, "to_dict")
            else vars(report_snapshots_one)
        )
        if report_snapshots_one
        else report_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_snapshots_one": report_snapshots_one},
    }
    return res


async def post_report_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostReportSnapshots,
):
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    total_income: float = raw_data.total_income
    total_expense: float = raw_data.total_expense
    total_savings: float = raw_data.total_savings
    net_profit_loss: float = raw_data.net_profit_loss
    export_url: str = raw_data.export_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "export_url": export_url,
        "report_type": report_type,
        "total_income": total_income,
        "created_at_dt": created_at_dt,
        "period_end_dt": period_end_dt,
        "total_expense": total_expense,
        "total_savings": total_savings,
        "net_profit_loss": net_profit_loss,
        "period_start_dt": period_start_dt,
    }
    new_report_snapshots = models.ReportSnapshots(**record_to_be_added)
    db.add(new_report_snapshots)
    db.commit()
    db.refresh(new_report_snapshots)
    report_snapshots_inserted_record = new_report_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_snapshots_inserted_record": report_snapshots_inserted_record},
    }
    return res


async def put_report_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportSnapshotsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    total_income: float = raw_data.total_income
    total_expense: float = raw_data.total_expense
    total_savings: float = raw_data.total_savings
    net_profit_loss: float = raw_data.net_profit_loss
    export_url: str = raw_data.export_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReportSnapshots)
    query = query.filter(and_(models.ReportSnapshots.id == id))
    report_snapshots_edited_record = query.first()

    if report_snapshots_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "export_url": export_url,
            "report_type": report_type,
            "total_income": total_income,
            "created_at_dt": created_at_dt,
            "period_end_dt": period_end_dt,
            "total_expense": total_expense,
            "total_savings": total_savings,
            "net_profit_loss": net_profit_loss,
            "period_start_dt": period_start_dt,
        }.items():
            setattr(report_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(report_snapshots_edited_record)

        report_snapshots_edited_record = (
            report_snapshots_edited_record.to_dict()
            if hasattr(report_snapshots_edited_record, "to_dict")
            else vars(report_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_snapshots_edited_record": report_snapshots_edited_record},
    }
    return res


async def delete_report_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReportSnapshots)
    query = query.filter(and_(models.ReportSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        report_snapshots_deleted = record_to_delete.to_dict()
    else:
        report_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"report_snapshots_deleted": report_snapshots_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """dg4dyrPAgBX0FHXcskP3-bFDh2o374010N-A8D9Q2Jo="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_budget_limits(
    request: Request,
    db: Session,
):

    query = db.query(models.BudgetLimits)

    budget_limits_all = query.all()
    budget_limits_all = (
        [new_data.to_dict() for new_data in budget_limits_all]
        if budget_limits_all
        else budget_limits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"budget_limits_all": budget_limits_all},
    }
    return res


async def get_budget_limits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BudgetLimits)
    query = query.filter(and_(models.BudgetLimits.id == id))

    budget_limits_one = query.first()

    budget_limits_one = (
        (
            budget_limits_one.to_dict()
            if hasattr(budget_limits_one, "to_dict")
            else vars(budget_limits_one)
        )
        if budget_limits_one
        else budget_limits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"budget_limits_one": budget_limits_one},
    }
    return res


async def get_alert_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.AlertNotifications)

    alert_notifications_all = query.all()
    alert_notifications_all = (
        [new_data.to_dict() for new_data in alert_notifications_all]
        if alert_notifications_all
        else alert_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_notifications_all": alert_notifications_all},
    }
    return res


async def get_alert_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertNotifications)
    query = query.filter(and_(models.AlertNotifications.id == id))

    alert_notifications_one = query.first()

    alert_notifications_one = (
        (
            alert_notifications_one.to_dict()
            if hasattr(alert_notifications_one, "to_dict")
            else vars(alert_notifications_one)
        )
        if alert_notifications_one
        else alert_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_notifications_one": alert_notifications_one},
    }
    return res


async def post_alert_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlertNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    alert_type: str = raw_data.alert_type
    reference_type: str = raw_data.reference_type
    reference_id: Union[int, float] = raw_data.reference_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "alert_type": alert_type,
        "reference_id": reference_id,
        "reference_type": reference_type,
        "triggered_at_dt": triggered_at_dt,
    }
    new_alert_notifications = models.AlertNotifications(**record_to_be_added)
    db.add(new_alert_notifications)
    db.commit()
    db.refresh(new_alert_notifications)
    alert_notifications_inserted_record = new_alert_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "alert_notifications_inserted_record": alert_notifications_inserted_record
        },
    }
    return res


async def post_stock_movements(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockMovements,
):
    inventory_item_id: Union[int, float] = raw_data.inventory_item_id
    user_id: Union[int, float] = raw_data.user_id
    movement_type: str = raw_data.movement_type
    quantity: float = raw_data.quantity
    note: str = raw_data.note
    movement_date_dt: str = convert_to_datetime(raw_data.movement_date_dt)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "note": note,
        "user_id": user_id,
        "quantity": quantity,
        "is_synced": is_synced,
        "created_at_dt": created_at_dt,
        "movement_type": movement_type,
        "movement_date_dt": movement_date_dt,
        "inventory_item_id": inventory_item_id,
    }
    new_stock_movements = models.StockMovements(**record_to_be_added)
    db.add(new_stock_movements)
    db.commit()
    db.refresh(new_stock_movements)
    stock_movements_inserted_record = new_stock_movements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_movements_inserted_record": stock_movements_inserted_record},
    }
    return res


async def put_stock_movements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockMovementsId,
):
    id: str = raw_data.id
    inventory_item_id: Union[int, float] = raw_data.inventory_item_id
    user_id: Union[int, float] = raw_data.user_id
    movement_type: str = raw_data.movement_type
    quantity: float = raw_data.quantity
    note: str = raw_data.note
    movement_date_dt: str = convert_to_datetime(raw_data.movement_date_dt)
    is_synced: Union[int, float] = raw_data.is_synced
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockMovements)
    query = query.filter(and_(models.StockMovements.id == id))
    stock_movements_edited_record = query.first()

    if stock_movements_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "user_id": user_id,
            "quantity": quantity,
            "is_synced": is_synced,
            "created_at_dt": created_at_dt,
            "movement_type": movement_type,
            "movement_date_dt": movement_date_dt,
            "inventory_item_id": inventory_item_id,
        }.items():
            setattr(stock_movements_edited_record, key, value)

        db.commit()

        db.refresh(stock_movements_edited_record)

        stock_movements_edited_record = (
            stock_movements_edited_record.to_dict()
            if hasattr(stock_movements_edited_record, "to_dict")
            else vars(stock_movements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_movements_edited_record": stock_movements_edited_record},
    }
    return res


async def delete_stock_movements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockMovements)
    query = query.filter(and_(models.StockMovements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_movements_deleted = record_to_delete.to_dict()
    else:
        stock_movements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_movements_deleted": stock_movements_deleted},
    }
    return res


async def put_alert_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    alert_type: str = raw_data.alert_type
    reference_type: str = raw_data.reference_type
    reference_id: Union[int, float] = raw_data.reference_id
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    query = db.query(models.AlertNotifications)
    query = query.filter(and_(models.AlertNotifications.id == id))
    alert_notifications_edited_record = query.first()

    if alert_notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "alert_type": alert_type,
            "reference_id": reference_id,
            "reference_type": reference_type,
            "triggered_at_dt": triggered_at_dt,
        }.items():
            setattr(alert_notifications_edited_record, key, value)

        db.commit()

        db.refresh(alert_notifications_edited_record)

        alert_notifications_edited_record = (
            alert_notifications_edited_record.to_dict()
            if hasattr(alert_notifications_edited_record, "to_dict")
            else vars(alert_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "alert_notifications_edited_record": alert_notifications_edited_record
        },
    }
    return res


async def delete_alert_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AlertNotifications)
    query = query.filter(and_(models.AlertNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alert_notifications_deleted = record_to_delete.to_dict()
    else:
        alert_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_notifications_deleted": alert_notifications_deleted},
    }
    return res


async def get_user_security(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSecurity)

    user_security_all = query.all()
    user_security_all = (
        [new_data.to_dict() for new_data in user_security_all]
        if user_security_all
        else user_security_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_security_all": user_security_all},
    }
    return res


async def get_user_security_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSecurity)
    query = query.filter(and_(models.UserSecurity.id == id))

    user_security_one = query.first()

    user_security_one = (
        (
            user_security_one.to_dict()
            if hasattr(user_security_one, "to_dict")
            else vars(user_security_one)
        )
        if user_security_one
        else user_security_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_security_one": user_security_one},
    }
    return res


async def post_user_security(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSecurity,
):
    user_id: Union[int, float] = raw_data.user_id
    otp_secret: str = raw_data.otp_secret
    biometric_enabled: Union[int, float] = raw_data.biometric_enabled
    pin_enabled: Union[int, float] = raw_data.pin_enabled
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    last_otp_sent_dt: str = convert_to_datetime(raw_data.last_otp_sent_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "otp_secret": otp_secret,
        "pin_enabled": pin_enabled,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "updated_at_dt": updated_at_dt,
        "last_otp_sent_dt": last_otp_sent_dt,
        "biometric_enabled": biometric_enabled,
    }
    new_user_security = models.UserSecurity(**record_to_be_added)
    db.add(new_user_security)
    db.commit()
    db.refresh(new_user_security)
    user_security_inserted_record = new_user_security.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_security_inserted_record": user_security_inserted_record},
    }
    return res


async def post_budget_limits(
    request: Request,
    db: Session,
    raw_data: schemas.PostBudgetLimits,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    period: str = raw_data.period
    limit_amount: float = raw_data.limit_amount
    alert_threshold: Union[int, float] = raw_data.alert_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "period": period,
        "user_id": user_id,
        "category_id": category_id,
        "limit_amount": limit_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "alert_threshold": alert_threshold,
    }
    new_budget_limits = models.BudgetLimits(**record_to_be_added)
    db.add(new_budget_limits)
    db.commit()
    db.refresh(new_budget_limits)
    budget_limits_inserted_record = new_budget_limits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"budget_limits_inserted_record": budget_limits_inserted_record},
    }
    return res


async def put_budget_limits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBudgetLimitsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    period: str = raw_data.period
    limit_amount: float = raw_data.limit_amount
    alert_threshold: Union[int, float] = raw_data.alert_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BudgetLimits)
    query = query.filter(and_(models.BudgetLimits.id == id))
    budget_limits_edited_record = query.first()

    if budget_limits_edited_record:
        for key, value in {
            "id": id,
            "period": period,
            "user_id": user_id,
            "category_id": category_id,
            "limit_amount": limit_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "alert_threshold": alert_threshold,
        }.items():
            setattr(budget_limits_edited_record, key, value)

        db.commit()

        db.refresh(budget_limits_edited_record)

        budget_limits_edited_record = (
            budget_limits_edited_record.to_dict()
            if hasattr(budget_limits_edited_record, "to_dict")
            else vars(budget_limits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"budget_limits_edited_record": budget_limits_edited_record},
    }
    return res


async def delete_budget_limits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BudgetLimits)
    query = query.filter(and_(models.BudgetLimits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        budget_limits_deleted = record_to_delete.to_dict()
    else:
        budget_limits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"budget_limits_deleted": budget_limits_deleted},
    }
    return res


async def put_user_security_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSecurityId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    otp_secret: str = raw_data.otp_secret
    biometric_enabled: Union[int, float] = raw_data.biometric_enabled
    pin_enabled: Union[int, float] = raw_data.pin_enabled
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    last_otp_sent_dt: str = convert_to_datetime(raw_data.last_otp_sent_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSecurity)
    query = query.filter(and_(models.UserSecurity.id == id))
    user_security_edited_record = query.first()

    if user_security_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "otp_secret": otp_secret,
            "pin_enabled": pin_enabled,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "updated_at_dt": updated_at_dt,
            "last_otp_sent_dt": last_otp_sent_dt,
            "biometric_enabled": biometric_enabled,
        }.items():
            setattr(user_security_edited_record, key, value)

        db.commit()

        db.refresh(user_security_edited_record)

        user_security_edited_record = (
            user_security_edited_record.to_dict()
            if hasattr(user_security_edited_record, "to_dict")
            else vars(user_security_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_security_edited_record": user_security_edited_record},
    }
    return res


async def delete_user_security_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSecurity)
    query = query.filter(and_(models.UserSecurity.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_security_deleted = record_to_delete.to_dict()
    else:
        user_security_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_security_deleted": user_security_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """dg4dyrPAgBX0FHXcskP3-bFDh2o374010N-A8D9Q2Jo=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
