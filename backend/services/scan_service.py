import asyncio
import uuid

from database import SessionLocal
from models import Scan
from services import aws_cli, claude_analysis
from ws_manager import manager


async def execute_scan(scan_id: uuid.UUID, resource_group: str) -> None:
    """Runs the full scan pipeline for one scan, pushing progress events over the scan's
    WebSocket connection (if one is attached) at each stage. AWS CLI and Claude API calls are
    blocking, so they run in worker threads via `asyncio.to_thread` to avoid blocking the event
    loop that also has to service the WebSocket.
    """
    db = SessionLocal()
    try:
        scan = db.get(Scan, scan_id)
        if scan is None:
            return
        scan.status = "running"
        db.commit()

        await manager.send(
            scan_id,
            {"stage": "fetching", "message": f"Fetching resources in '{resource_group}'..."},
        )
        arns = await asyncio.to_thread(aws_cli.list_group_resources, resource_group)

        await manager.send(
            scan_id,
            {"stage": "enriching", "message": f"Inspecting {len(arns)} resource(s)..."},
        )
        resources = await asyncio.to_thread(aws_cli.enrich_resources, arns)

        await manager.send(
            scan_id,
            {"stage": "analyzing", "message": "Running cost analysis with Claude..."},
        )
        report = await asyncio.to_thread(claude_analysis.analyze_resources, resource_group, resources)

        await manager.send(scan_id, {"stage": "saving", "message": "Saving results..."})
        scan.status = "complete"
        scan.report = report
        db.commit()

        await manager.send(scan_id, {"stage": "complete", "scan_id": str(scan_id)})
    except Exception as exc:  # noqa: BLE001 - surface any failure to the client instead of crashing silently
        scan = db.get(Scan, scan_id)
        if scan is not None:
            scan.status = "failed"
            scan.error = str(exc)
            db.commit()
        await manager.send(scan_id, {"stage": "failed", "message": str(exc)})
    finally:
        db.close()
