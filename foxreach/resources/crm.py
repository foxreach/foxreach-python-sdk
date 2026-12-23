from __future__ import annotations

from typing import Any, Dict, List, Optional, TYPE_CHECKING

from .._pagination import AsyncPaginatedResponse, PaginatedResponse, _async_fetch_page, _fetch_page
from ..types import CrmTask, Lead, Pipeline, PipelineStage, PipelineSummary

if TYPE_CHECKING:
    from .._http import AsyncHttpClient, HttpClient


class _Unset:
    def __repr__(self) -> str:
        return "UNSET"


UNSET: Any = _Unset()


def _unwrap(result: Any) -> Any:
    if isinstance(result, dict) and "data" in result:
        return result["data"]
    return result


def _make_lead(data: dict) -> Lead:
    from .leads import _make_lead as make

    return make(data)


def _make_stage(data: dict) -> PipelineStage:
    return PipelineStage(
        id=data.get("id", ""),
        name=data.get("name", ""),
        color=data.get("color", "neutral"),
        kind=data.get("kind", "open"),
        position=data.get("position", 0),
        lead_count=data.get("lead_count", 0),
        total_value=data.get("total_value", 0.0),
        value_by_currency=data.get("value_by_currency") or {},
        created_at=data.get("created_at"),
        updated_at=data.get("updated_at"),
        leads=[_make_lead(l) for l in data.get("leads") or []],
    )


def _make_stages(result: Any) -> List[PipelineStage]:
    entries = _unwrap(result)
    return [_make_stage(e) for e in entries] if isinstance(entries, list) else []


def _make_pipeline(result: Any) -> Pipeline:
    data = _unwrap(result) or {}
    summary = data.get("summary") or {}
    return Pipeline(
        stages=[_make_stage(s) for s in data.get("stages") or []],
        summary=PipelineSummary(
            total_deals=summary.get("total_deals", 0),
            open_count=summary.get("open_count", 0),
            open_value=summary.get("open_value", 0.0),
            won_count=summary.get("won_count", 0),
            won_value=summary.get("won_value", 0.0),
            lost_count=summary.get("lost_count", 0),
            lost_value=summary.get("lost_value", 0.0),
            unstaged_count=summary.get("unstaged_count", 0),
            open_tasks_count=summary.get("open_tasks_count", 0),
            open_value_by_currency=summary.get("open_value_by_currency") or {},
            won_value_by_currency=summary.get("won_value_by_currency") or {},
            lost_value_by_currency=summary.get("lost_value_by_currency") or {},
        ),
    )


def _make_task(data: dict) -> CrmTask:
    return CrmTask(
        id=data.get("id", ""),
        lead_id=data.get("lead_id", ""),
        title=data.get("title", ""),
        due_at=data.get("due_at"),
        completed_at=data.get("completed_at"),
        completed=bool(data.get("completed", False)),
        assigned_user_id=data.get("assigned_user_id"),
        created_by_user_id=data.get("created_by_user_id"),
        created_at=data.get("created_at"),
        updated_at=data.get("updated_at"),
        lead=data.get("lead"),
        assignee=data.get("assignee"),
    )


def _make_tasks(result: Any) -> List[CrmTask]:
    entries = _unwrap(result)
    return [_make_task(e) for e in entries] if isinstance(entries, list) else []


def _set(**fields: Any) -> Dict[str, Any]:
    """Body of the fields that were passed; None is sent (it clears the field)."""
    return {k: v for k, v in fields.items() if v is not UNSET}


def _stage_body(name: Any, color: Any, kind: Any) -> Dict[str, Any]:
    return {k: v for k, v in {"name": name, "color": color, "kind": kind}.items() if v is not None}


def _pipeline_params(
    search: Optional[str], owner_user_id: Optional[str], interest_status: Optional[str], limit_per_stage: Optional[int]
) -> Dict[str, Any]:
    return {
        "search": search,
        "ownerUserId": owner_user_id,
        "interestStatus": interest_status,
        "limitPerStage": limit_per_stage,
    }


def _task_params(
    lead_id: Optional[str],
    status: Optional[str],
    assigned_user_id: Optional[str],
    limit: Optional[int],
    page: Optional[int] = None,
) -> Dict[str, Any]:
    return {"leadId": lead_id, "status": status, "assignedUserId": assigned_user_id, "limit": limit, "page": page}


class CrmStagesResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(self) -> List[PipelineStage]:
        """The pipeline stages in board order, with lead counts and deal totals.
        The default stages are created on the first read."""
        return _make_stages(self._http.request("GET", "/crm/stages"))

    def create(self, name: str, *, color: Optional[str] = None, kind: Optional[str] = None) -> PipelineStage:
        """Add a stage at the end. color: neutral, brand, success, warning, error
        or info. kind: open, won or lost. At most 20 stages, names unique."""
        return _make_stage(_unwrap(self._http.request("POST", "/crm/stages", json_body=_stage_body(name, color, kind))))

    def update(
        self, stage_id: str, *, name: Optional[str] = None, color: Optional[str] = None, kind: Optional[str] = None
    ) -> PipelineStage:
        return _make_stage(
            _unwrap(self._http.request("PATCH", f"/crm/stages/{stage_id}", json_body=_stage_body(name, color, kind)))
        )

    def reorder(self, stage_ids: List[str]) -> List[PipelineStage]:
        """Set the board order. Pass every stage id exactly once, first stage
        first. The stages come back short: no counts or totals."""
        return _make_stages(self._http.request("PUT", "/crm/stages/order", json_body={"stage_ids": stage_ids}))

    def delete(self, stage_id: str, *, move_to_stage_id: Optional[str] = None) -> None:
        """Delete a stage. Its leads move to ``move_to_stage_id``, or leave the
        pipeline when it is omitted. The last stage is refused with a 409."""
        self._http.request("DELETE", f"/crm/stages/{stage_id}", params={"moveToStageId": move_to_stage_id})


class CrmTasksResource:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list(
        self,
        *,
        lead_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> List[CrmTask]:
        """One page of follow-up tasks. status: open, completed or overdue. limit is
        1 to 200 tasks a page (100 by default). ``list_page`` also gives the total."""
        return _make_tasks(
            self._http.request("GET", "/crm/tasks", params=_task_params(lead_id, status, assigned_user_id, limit, page))
        )

    def list_page(
        self,
        *,
        lead_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> PaginatedResponse[CrmTask]:
        """Same as ``list``, with the total in ``meta``. ``auto_paging_iter()``
        goes through every page; read them all before you complete or delete tasks, or
        the next page skips some."""
        return _fetch_page(
            self._http, "/crm/tasks", _task_params(lead_id, status, assigned_user_id, limit, page), _make_task
        )

    def create(
        self, lead_id: str, title: str, *, due_at: Optional[str] = None, assigned_user_id: Optional[str] = None
    ) -> CrmTask:
        """Create a follow-up task on a lead. ``due_at`` is an ISO 8601 date-time.
        ``Lead.next_follow_up_at`` follows the lead's earliest open task, unless a date
        was set on the lead itself: that one stays until it has passed."""
        body: Dict[str, Any] = {"lead_id": lead_id, "title": title}
        if due_at is not None:
            body["due_at"] = due_at
        if assigned_user_id is not None:
            body["assigned_user_id"] = assigned_user_id
        return _make_task(_unwrap(self._http.request("POST", "/crm/tasks", json_body=body)))

    def update(
        self,
        task_id: str,
        *,
        title: Any = UNSET,
        due_at: Any = UNSET,
        completed: Any = UNSET,
        assigned_user_id: Any = UNSET,
    ) -> CrmTask:
        """Change a task. Only the arguments you pass are sent; ``None`` clears
        ``due_at`` or ``assigned_user_id``."""
        body = _set(title=title, due_at=due_at, completed=completed, assigned_user_id=assigned_user_id)
        return _make_task(_unwrap(self._http.request("PATCH", f"/crm/tasks/{task_id}", json_body=body)))

    def complete(self, task_id: str) -> CrmTask:
        """Mark a task done. Same as ``update(task_id, completed=True)``."""
        return self.update(task_id, completed=True)

    def delete(self, task_id: str) -> None:
        self._http.request("DELETE", f"/crm/tasks/{task_id}")


class CrmResource:
    """CRM pipeline: ``stages``, ``tasks``, the ``pipeline()`` board and lead deal fields."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http
        self.stages = CrmStagesResource(http)
        self.tasks = CrmTasksResource(http)

    def pipeline(
        self,
        *,
        search: Optional[str] = None,
        owner_user_id: Optional[str] = None,
        interest_status: Optional[str] = None,
        limit_per_stage: Optional[int] = None,
    ) -> Pipeline:
        """Every stage with up to ``limit_per_stage`` of its leads, plus summary totals."""
        return _make_pipeline(
            self._http.request(
                "GET", "/crm/pipeline",
                params=_pipeline_params(search, owner_user_id, interest_status, limit_per_stage),
            )
        )

    def move_lead(self, lead_id: str, stage_id: Optional[str]) -> Lead:
        """Move a lead to a stage, or out of the pipeline with ``None``."""
        return _make_lead(
            _unwrap(self._http.request("PATCH", f"/leads/{lead_id}", json_body={"pipeline_stage_id": stage_id}))
        )

    def update_lead(
        self,
        lead_id: str,
        *,
        pipeline_stage_id: Any = UNSET,
        deal_value: Any = UNSET,
        deal_currency: Any = UNSET,
        owner_user_id: Any = UNSET,
        next_follow_up_at: Any = UNSET,
    ) -> Lead:
        """Set a lead's CRM fields. Only the arguments you pass are sent; ``None``
        clears that field. ``deal_currency`` is a three-letter ISO code."""
        body = _set(
            pipeline_stage_id=pipeline_stage_id, deal_value=deal_value, deal_currency=deal_currency,
            owner_user_id=owner_user_id, next_follow_up_at=next_follow_up_at,
        )
        return _make_lead(_unwrap(self._http.request("PATCH", f"/leads/{lead_id}", json_body=body)))


class AsyncCrmStagesResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(self) -> List[PipelineStage]:
        """Async variant of `CrmStagesResource.list`."""
        return _make_stages(await self._http.request("GET", "/crm/stages"))

    async def create(self, name: str, *, color: Optional[str] = None, kind: Optional[str] = None) -> PipelineStage:
        return _make_stage(
            _unwrap(await self._http.request("POST", "/crm/stages", json_body=_stage_body(name, color, kind)))
        )

    async def update(
        self, stage_id: str, *, name: Optional[str] = None, color: Optional[str] = None, kind: Optional[str] = None
    ) -> PipelineStage:
        return _make_stage(
            _unwrap(await self._http.request("PATCH", f"/crm/stages/{stage_id}", json_body=_stage_body(name, color, kind)))
        )

    async def reorder(self, stage_ids: List[str]) -> List[PipelineStage]:
        return _make_stages(await self._http.request("PUT", "/crm/stages/order", json_body={"stage_ids": stage_ids}))

    async def delete(self, stage_id: str, *, move_to_stage_id: Optional[str] = None) -> None:
        await self._http.request("DELETE", f"/crm/stages/{stage_id}", params={"moveToStageId": move_to_stage_id})


class AsyncCrmTasksResource:
    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http

    async def list(
        self,
        *,
        lead_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> List[CrmTask]:
        """Async variant of `CrmTasksResource.list`."""
        return _make_tasks(
            await self._http.request(
                "GET", "/crm/tasks", params=_task_params(lead_id, status, assigned_user_id, limit, page)
            )
        )

    async def list_page(
        self,
        *,
        lead_id: Optional[str] = None,
        status: Optional[str] = None,
        assigned_user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> AsyncPaginatedResponse[CrmTask]:
        """Async variant of `CrmTasksResource.list_page`."""
        return await _async_fetch_page(
            self._http, "/crm/tasks", _task_params(lead_id, status, assigned_user_id, limit, page), _make_task
        )

    async def create(
        self, lead_id: str, title: str, *, due_at: Optional[str] = None, assigned_user_id: Optional[str] = None
    ) -> CrmTask:
        body: Dict[str, Any] = {"lead_id": lead_id, "title": title}
        if due_at is not None:
            body["due_at"] = due_at
        if assigned_user_id is not None:
            body["assigned_user_id"] = assigned_user_id
        return _make_task(_unwrap(await self._http.request("POST", "/crm/tasks", json_body=body)))

    async def update(
        self,
        task_id: str,
        *,
        title: Any = UNSET,
        due_at: Any = UNSET,
        completed: Any = UNSET,
        assigned_user_id: Any = UNSET,
    ) -> CrmTask:
        body = _set(title=title, due_at=due_at, completed=completed, assigned_user_id=assigned_user_id)
        return _make_task(_unwrap(await self._http.request("PATCH", f"/crm/tasks/{task_id}", json_body=body)))

    async def complete(self, task_id: str) -> CrmTask:
        return await self.update(task_id, completed=True)

    async def delete(self, task_id: str) -> None:
        await self._http.request("DELETE", f"/crm/tasks/{task_id}")


class AsyncCrmResource:
    """Async variant of `CrmResource`."""

    def __init__(self, http: AsyncHttpClient) -> None:
        self._http = http
        self.stages = AsyncCrmStagesResource(http)
        self.tasks = AsyncCrmTasksResource(http)

    async def pipeline(
        self,
        *,
        search: Optional[str] = None,
        owner_user_id: Optional[str] = None,
        interest_status: Optional[str] = None,
        limit_per_stage: Optional[int] = None,
    ) -> Pipeline:
        return _make_pipeline(
            await self._http.request(
                "GET", "/crm/pipeline",
                params=_pipeline_params(search, owner_user_id, interest_status, limit_per_stage),
            )
        )

    async def move_lead(self, lead_id: str, stage_id: Optional[str]) -> Lead:
        return _make_lead(
            _unwrap(await self._http.request("PATCH", f"/leads/{lead_id}", json_body={"pipeline_stage_id": stage_id}))
        )

    async def update_lead(
        self,
        lead_id: str,
        *,
        pipeline_stage_id: Any = UNSET,
        deal_value: Any = UNSET,
        deal_currency: Any = UNSET,
        owner_user_id: Any = UNSET,
        next_follow_up_at: Any = UNSET,
    ) -> Lead:
        body = _set(
            pipeline_stage_id=pipeline_stage_id, deal_value=deal_value, deal_currency=deal_currency,
            owner_user_id=owner_user_id, next_follow_up_at=next_follow_up_at,
        )
        return _make_lead(_unwrap(await self._http.request("PATCH", f"/leads/{lead_id}", json_body=body)))
