import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class ResourceGroupResponse(BaseModel):
    name: str
    description: str | None = None


class ScanCreateRequest(BaseModel):
    resource_group: str


class Finding(BaseModel):
    resource_id: str
    resource_type: str
    resource_name: str
    issue_type: Literal["over_provisioned", "unused", "misconfigured", "storage_logging"]
    severity: Literal["low", "medium", "high"]
    description: str
    estimated_monthly_savings_usd: float | None = None
    suggested_fix: str
    fix_command: str | None = None


class ScanSummary(BaseModel):
    resource_count: int
    estimated_monthly_savings_usd: float


class ScanReport(BaseModel):
    summary: ScanSummary
    findings: list[Finding]


class ScanResponse(BaseModel):
    id: uuid.UUID
    resource_group: str
    status: Literal["pending", "running", "complete", "failed"]
    error: str | None = None
    report: ScanReport | None = None
    created_at: datetime

    class Config:
        from_attributes = True
