"""
This module provides common response schemas.
"""

# pylint: disable=unsupported-binary-operation

from datetime import datetime
from typing import TypeVar, Generic
from pydantic import BaseModel
from fastapi.responses import JSONResponse

T = TypeVar("T", bound=BaseModel)


def generate_json_response(
    response_model: BaseModel, status_code: int = 200, exclude_none: bool = True
) -> JSONResponse:
    """Generate a JSON response with proper HTTP status code."""
    content = response_model.model_dump(exclude_none=exclude_none)
    serialize_datetime_fields(content)
    return JSONResponse(content=content, status_code=status_code)


def serialize_datetime_fields(data: dict) -> dict:
    """Recursively convert datetime fields to ISO format strings."""
    for key, value in data.items():
        if isinstance(value, datetime):
            data[key] = value.isoformat()
        elif isinstance(value, dict):
            serialize_datetime_fields(value)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    serialize_datetime_fields(item)
    return data


class CommonResponse(BaseModel, Generic[T]):
    """Standard API response envelope (success only)."""

    status: str
    message: str
    data: T | None = None
    meta: dict | None = None

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True
        json_encoders = {datetime: lambda v: v.isoformat()}

    @classmethod
    def create(cls, data: T, meta: dict | None = None) -> JSONResponse:
        response = cls(
            status="success", message="Successfully created", data=data, meta=meta
        )
        return generate_json_response(response, status_code=201)

    @classmethod
    def update(cls, data: T, meta: dict | None = None) -> JSONResponse:
        response = cls(
            status="success", message="Successfully updated", data=data, meta=meta
        )
        return generate_json_response(response, status_code=200)

    @classmethod
    def delete(cls, data: T, meta: dict | None = None) -> JSONResponse:
        response = cls(
            status="success", message="Successfully deleted", data=data, meta=meta
        )
        return generate_json_response(response, status_code=200)

    @classmethod
    def fetch(cls, data: T, meta: dict | None = None) -> JSONResponse:
        response = cls(
            status="success", message="Successfully fetched", data=data, meta=meta
        )
        return generate_json_response(response, exclude_none=False)

    @classmethod
    def success(
        cls,
        message: str,
        data: T,
        meta: dict | None = None,
        status_code: int = 200,
    ) -> JSONResponse:
        response = cls(status="success", message=message, data=data, meta=meta)
        return generate_json_response(response, status_code=status_code)


class RawResponse(BaseModel, Generic[T]):
    data: T

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True
        json_encoders = {datetime: lambda v: v.isoformat()}

    @classmethod
    def raw(cls, data: T) -> JSONResponse:
        response = cls(data=data)
        return generate_json_response(response, exclude_none=False)
