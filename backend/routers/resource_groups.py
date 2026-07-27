from fastapi import APIRouter, Depends, HTTPException, status

from models import User
from schemas import ResourceGroupResponse
from security import get_current_user
from services.aws_cli import AwsCliError, list_resource_groups

router = APIRouter(prefix="/api/resource-groups", tags=["resource-groups"])


@router.get("", response_model=list[ResourceGroupResponse])
def get_resource_groups(_: User = Depends(get_current_user)) -> list[ResourceGroupResponse]:
    """Lists AWS Resource Groups reachable with the backend's configured AWS CLI credentials."""
    try:
        groups = list_resource_groups()
    except AwsCliError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to list AWS Resource Groups: {exc.stderr.strip()}",
        ) from exc
    return groups
