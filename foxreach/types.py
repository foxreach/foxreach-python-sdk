from __future__ import annotations

import warnings
from dataclasses import InitVar, dataclass, field
from typing import Any, Dict, List, Optional


def _warn_ignored(keyword: str, use: str) -> None:
    """A keyword earlier versions accepted and the API never applied. Warned, not
    refused, so an upgrade does not break code that passes it."""
    warnings.warn(
        f"{keyword} has no effect here: the API ignores it, so it is not sent. Use {use} instead.",
        FutureWarning, stacklevel=4,  # helper, __post_init__, __init__, caller
    )


# ---------------------------------------------------------------------------
# Leads
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Lead:
    id: str
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    status: str = "active"
    source: Optional[str] = None
    owner_user_id: Optional[str] = None
    interest_status: Optional[str] = None
    interest_status_source: Optional[str] = None
    interest_status_updated_at: Optional[str] = None
    # CRM pipeline: the stage the lead sits in (None when unstaged), the deal
    # value and currency, when it last changed stage and the next follow-up.
    pipeline_stage_id: Optional[str] = None
    # Brief of that stage (id, name, color, kind, position), or None.
    pipeline_stage: Optional[Dict[str, Any]] = None
    deal_value: Optional[float] = None
    deal_currency: Optional[str] = None
    stage_updated_at: Optional[str] = None
    next_follow_up_at: Optional[str] = None
    labels: List["LeadLabel"] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class LeadLabel:
    id: str
    name: str
    color: str = "neutral"
    meaning: str = "neutral"
    created_at: Optional[str] = None


@dataclass
class LeadField:
    """A workspace lead custom field (a typed key of Lead.custom_fields)."""
    key: str
    type: str = "text"
    options: List[str] = field(default_factory=list)
    id: Optional[str] = None
    position: Optional[int] = None
    defined: bool = False
    lead_count: int = 0


@dataclass
class LeadCreate:
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None


@dataclass
class LeadUpdate:
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    website: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None
    notes: Optional[str] = None
    interest_status: Optional[str] = None
    # CRM fields. None leaves a field as it is; to clear one, use
    # crm.update_lead(lead_id, field=None) or crm.move_lead(lead_id, None).
    pipeline_stage_id: Optional[str] = None
    deal_value: Optional[float] = None
    deal_currency: Optional[str] = None
    owner_user_id: Optional[str] = None
    next_follow_up_at: Optional[str] = None


@dataclass
class LeadListParams:
    page: int = 1
    page_size: int = 50
    search: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[str] = None


# ---------------------------------------------------------------------------
# Campaigns
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Campaign:
    id: str
    name: str
    status: str = "draft"
    timezone: str = "UTC"
    sending_days: List[int] = field(default_factory=lambda: [1, 2, 3, 4, 5])
    sending_start_hour: int = 9
    sending_end_hour: int = 17
    daily_limit: int = 50
    esp_matching: bool = False
    track_opens: bool = False
    track_opens_first_step: bool = False
    track_clicks: bool = False
    sent_today: int = 0
    total_leads: int = 0
    total_sent: int = 0
    total_delivered: int = 0
    total_bounced: int = 0
    total_replied: int = 0
    # Opens on emails sent with the open pixel.
    total_opened: int = 0
    # Emails sent with the open pixel; open_rate is total_opened over them,
    # None when no email carried the pixel.
    total_open_tracked: int = 0
    open_rate: Optional[float] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    # 0-59, with sending_start_hour and sending_end_hour.
    sending_start_minute: int = 0
    sending_end_minute: int = 0
    # Emails waiting in the send queue. Counted by campaigns.list() and get().
    queued_today: int = 0
    # Background the AI reply drafts use for this campaign.
    context: Optional[str] = None


@dataclass
class CampaignCreate:
    name: str
    timezone: str = "UTC"
    sending_days: Optional[List[int]] = None
    sending_start_hour: Optional[int] = None
    sending_end_hour: Optional[int] = None
    daily_limit: Optional[int] = None
    esp_matching: Optional[bool] = None
    track_opens: Optional[bool] = None
    track_opens_first_step: Optional[bool] = None
    track_clicks: Optional[bool] = None
    # 0-59. Days are 0=Sunday..6=Saturday, hours 0-23.
    sending_start_minute: Optional[int] = None
    sending_end_minute: Optional[int] = None


@dataclass
class CampaignUpdate:
    name: Optional[str] = None
    timezone: Optional[str] = None
    sending_days: Optional[List[int]] = None
    sending_start_hour: Optional[int] = None
    sending_end_hour: Optional[int] = None
    daily_limit: Optional[int] = None
    esp_matching: Optional[bool] = None
    track_opens: Optional[bool] = None
    track_opens_first_step: Optional[bool] = None
    track_clicks: Optional[bool] = None
    # 0-59. Days are 0=Sunday..6=Saturday, hours 0-23.
    sending_start_minute: Optional[int] = None
    sending_end_minute: Optional[int] = None


# ---------------------------------------------------------------------------
# Sequences
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Sequence:
    id: str
    campaign_id: str
    step_number: int = 1
    name: Optional[str] = None
    subject: Optional[str] = None
    body: str = ""
    delay_days: int = 0
    delay_hours: int = 0
    # Has no effect: a reply always ends the sequence for that lead.
    send_only_if_no_reply: bool = True
    send_as_html: bool = False
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class SequenceCreate:
    """Body of POST /campaigns/{id}/sequences.

    ``subject`` and ``body`` are required by the API. The step number is
    assigned by the server (next free step), so it cannot be set here.
    Fields left as ``None`` are omitted and take the server default.
    """

    body: str
    subject: str
    name: Optional[str] = None
    delay_days: int = 1
    delay_hours: Optional[int] = None
    # Has no effect: a reply always ends the sequence for that lead.
    send_only_if_no_reply: Optional[bool] = None
    send_as_html: Optional[bool] = None


@dataclass
class AiSequenceRequest:
    """Body of POST /campaigns/{id}/sequences/ai-write.

    ``audience`` and ``offer`` left as ``None`` are filled from the workspace
    owner's onboarding answers. ``steps`` is 2 to 4. ``replace=True``
    overwrites the emails a draft already has.
    """

    audience: Optional[str] = None
    offer: Optional[str] = None
    angle: Optional[str] = None
    steps: int = 3
    replace: bool = False


@dataclass(frozen=True)
class AiSequenceJob:
    """The queued writing job. Poll ``client.jobs.get(job_id)`` until its
    status is ``completed`` or ``failed``; ``result`` then carries ``steps``
    and ``credits_used``."""

    job_id: str
    campaign_id: str
    status: str
    steps: Optional[int] = None
    credits_used: int = 0
    error: Optional[str] = None
    error_code: Optional[str] = None


@dataclass
class SequenceUpdate:
    name: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    delay_days: Optional[int] = None
    delay_hours: Optional[int] = None
    # Has no effect: a reply always ends the sequence for that lead.
    send_only_if_no_reply: Optional[bool] = None
    send_as_html: Optional[bool] = None


@dataclass(frozen=True)
class SequenceVariant:
    """One A/B variant of a sequence step."""

    id: str
    sequence_id: str
    label: str
    subject: str = ""
    body: str = ""
    weight: int = 1
    send_as_html: bool = False
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class VariantCreate:
    """Body of POST /campaigns/{id}/sequences/{sid}/variants."""

    subject: str
    body: str
    label: str = "A"
    weight: int = 1
    send_as_html: bool = False


@dataclass
class VariantUpdate:
    label: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    weight: Optional[int] = None
    send_as_html: Optional[bool] = None


@dataclass(frozen=True)
class VariantStats:
    """Per-variant results of one step. Rates are percentages."""

    variant_id: str
    label: str
    sent: int = 0
    # Sends of this variant that carried the open pixel; open_rate divides by
    # it and is None when the variant was never tracked.
    tracked_sent: int = 0
    opened: int = 0
    replied: int = 0
    bounced: int = 0
    open_rate: Optional[float] = None
    reply_rate: float = 0.0


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Template:
    id: str
    name: str
    subject: Optional[str] = None
    body: str = ""
    category: str = "email"
    send_as_html: bool = False
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class TemplateCreate:
    """Body of POST /templates. ``category`` is omitted when ``None`` and the
    server stores ``"email"``; other values include ``"reply_macro"``."""

    name: str
    body: str
    subject: Optional[str] = None
    category: Optional[str] = None
    send_as_html: bool = False


@dataclass
class TemplateUpdate:
    name: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    category: Optional[str] = None
    send_as_html: Optional[bool] = None


# ---------------------------------------------------------------------------
# Email Accounts
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EmailAccount:
    id: str
    email: str
    display_name: Optional[str] = None
    provider: Optional[str] = None
    daily_limit: int = 15
    sent_today: int = 0
    is_active: bool = True
    warmup_enabled: bool = False
    health_score: Optional[float] = None
    bounce_rate: Optional[float] = None
    reply_rate: Optional[float] = None
    connection_status: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    # Campaign sending paused (email_accounts.pause_sending); None = sending.
    sending_paused_at: Optional[str] = None
    sending_paused_reason: Optional[str] = None
    # True while a Microsoft mailbox is still on FoxReach's previous Microsoft
    # app. It works; reconnecting with Sign in with Microsoft moves it.
    needs_reconnect: bool = False
    # Only on the result of a warmup turn-on (enable_warmup, update with
    # warmup_enabled=True): {"action": "unchanged"|"started"|"resumed"|
    # "restarted"|"preset", "day": int, "step_back": bool}. None otherwise.
    warmup_start: Optional[Dict[str, Any]] = None
    # The provider's raw error text from the last failed check, or None.
    last_error: Optional[str] = None
    # What is wrong, in plain words; None when healthy. Keys: kind, severity
    # ("error"|"warning"), stopped, fixer ("you"|"admin"|"provider"|"nobody"),
    # title, message, action, action_label, technical (the raw text).
    issue: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Inbox / Threads
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Thread:
    id: str
    from_email: Optional[str] = None
    to_email: Optional[str] = None
    subject: Optional[str] = None
    # body, body_plain and account_id: only on get() and update(). They are
    # None on list_threads(), which sends body_preview instead.
    body: Optional[str] = None
    body_plain: Optional[str] = None
    category: Optional[str] = None
    is_read: bool = False
    is_starred: bool = False
    campaign_id: Optional[str] = None
    lead_id: Optional[str] = None
    account_id: Optional[str] = None
    received_at: Optional[str] = None
    # Files on the reply: [{index, name, type, size}], not the content. None for
    # older replies nobody has opened since this was added.
    attachments: Optional[List[Dict[str, Any]]] = None
    # First 200 characters of the plain-text body. Only on list_threads().
    body_preview: Optional[str] = None


@dataclass
class ThreadUpdate:
    category: Optional[str] = None
    is_read: Optional[bool] = None
    is_starred: Optional[bool] = None


@dataclass
class ThreadListParams:
    page: int = 1
    page_size: int = 50
    category: Optional[str] = None
    is_read: Optional[bool] = None
    is_starred: Optional[bool] = None
    account_id: Optional[str] = None
    campaign_id: Optional[str] = None
    search: Optional[str] = None


# ---------------------------------------------------------------------------
# Analytics
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class OverviewStats:
    total_accounts: int = 0
    active_accounts: int = 0
    total_campaigns: int = 0
    active_campaigns: int = 0
    total_leads: int = 0
    total_sent: int = 0
    total_replies: int = 0
    reply_rate: float = 0.0
    # Emails sent with the open pixel across the workspace's campaigns; open_rate
    # is opens over them, None when no email carried the pixel.
    tracked_sent: int = 0
    open_rate: Optional[float] = None
    # Average Health Score over accounts that have one; None when none are measured yet.
    account_health_avg: Optional[float] = None


@dataclass(frozen=True)
class DailyStat:
    date: str = ""
    sent: int = 0
    delivered: int = 0
    bounced: int = 0
    replied: int = 0
    opened: int = 0


@dataclass(frozen=True)
class CampaignAnalytics:
    sent: int = 0
    delivered: int = 0
    bounced: int = 0
    replied: int = 0
    opened: int = 0
    # Emails sent with the open pixel; open_rate is opened over them, None
    # when no email carried the pixel.
    tracked_sent: int = 0
    open_rate: Optional[float] = None
    reply_rate: float = 0.0
    bounce_rate: float = 0.0
    # Deprecated: always empty, the API does not send it here. Use
    # analytics.campaign_daily(campaign_id)["daily"].
    daily_stats: List[DailyStat] = field(default_factory=list)
    id: str = ""
    name: str = ""
    status: str = ""
    total_leads: int = 0


# ---------------------------------------------------------------------------
# Webhook Events
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WebhookEvent:
    id: str
    type: str
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[str] = None


@dataclass(frozen=True)
class LeadStageChangedPayload:
    """Payload data of a ``lead.stage_changed`` webhook event. Build it from
    the event's camelCase payload with ``LeadStageChangedPayload.from_payload``."""
    lead_id: str
    email: str
    previous_stage_id: Optional[str] = None
    previous_stage_name: Optional[str] = None
    stage_id: Optional[str] = None
    stage_name: Optional[str] = None
    stage_kind: Optional[str] = None
    deal_value: Optional[float] = None
    deal_currency: Optional[str] = None
    owner_user_id: Optional[str] = None
    actor: str = ""
    reason: Optional[str] = None

    @classmethod
    def from_payload(cls, data: Dict[str, Any]) -> "LeadStageChangedPayload":
        def get(camel: str, snake: str) -> Any:
            return data[camel] if camel in data else data.get(snake)

        return cls(
            lead_id=get("leadId", "lead_id") or "",
            email=data.get("email") or "",
            previous_stage_id=get("previousStageId", "previous_stage_id"),
            previous_stage_name=get("previousStageName", "previous_stage_name"),
            stage_id=get("stageId", "stage_id"),
            stage_name=get("stageName", "stage_name"),
            stage_kind=get("stageKind", "stage_kind"),
            deal_value=get("dealValue", "deal_value"),
            deal_currency=get("dealCurrency", "deal_currency"),
            owner_user_id=get("ownerUserId", "owner_user_id"),
            actor=data.get("actor") or "",
            reason=data.get("reason"),
        )


# ---------------------------------------------------------------------------
# Webhooks
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Webhook:
    id: str
    url: str
    is_active: bool = True
    events: List[str] = field(default_factory=list)
    secret: Optional[str] = None
    last_delivered_at: Optional[str] = None
    consecutive_failures: int = 0
    reply_categories: Optional[List[str]] = None
    paused_at: Optional[str] = None
    paused_reason: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class WebhookCreate:
    url: str
    events: List[str]
    is_active: bool = True
    reply_categories: Optional[List[str]] = None


@dataclass
class WebhookUpdate:
    url: Optional[str] = None
    events: Optional[List[str]] = None
    is_active: Optional[bool] = None
    reply_categories: Optional[List[str]] = None


# ---------------------------------------------------------------------------
# Pagination Meta
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PaginationMeta:
    page: int = 1
    page_size: int = 50
    total: int = 0
    total_pages: int = 0
    # Cursor mode (pass cursor="" to a list that supports it): the next page's
    # cursor, None on the last page. total/total_pages are not computed then.
    next_cursor: Optional[str] = None
    cursor_mode: bool = False


# ---------------------------------------------------------------------------
# Email Account Create / Update / Reconnect
# ---------------------------------------------------------------------------

@dataclass
class EmailAccountCreate:
    email: str
    password: str
    smtp_host: str
    smtp_port: int
    imap_host: str
    imap_port: int
    provider: str = "other"
    display_name: Optional[str] = None
    timezone: Optional[str] = None
    # Campaign emails per day. Unset means the server default of 15, the
    # recommended limit; a highly warmed inbox can go up to 30.
    daily_limit: Optional[int] = None
    # Not part of the create call: accepted with a warning and never sent.
    warmup_enabled: InitVar[Optional[bool]] = None
    warmup_daily_limit: InitVar[Optional[int]] = None
    warmup_ramp_up_days: InitVar[Optional[int]] = None

    def __post_init__(self, warmup_enabled, warmup_daily_limit, warmup_ramp_up_days) -> None:
        if warmup_enabled:  # False is what a new account gets anyway
            _warn_ignored("warmup_enabled", "email_accounts.enable_warmup(account_id) after create")
        if warmup_daily_limit is not None:
            _warn_ignored("warmup_daily_limit",
                          "email_accounts.update(account_id, EmailAccountUpdate(warmup_daily_limit=...)) after create")
        if warmup_ramp_up_days is not None:
            _warn_ignored("warmup_ramp_up_days", "workspace.update_defaults(warmup_ramp_up_days=...) before create")


@dataclass
class EmailAccountUpdate:
    display_name: Optional[str] = None
    daily_limit: Optional[int] = None
    timezone: Optional[str] = None
    warmup_enabled: Optional[bool] = None
    # With warmup_enabled=True: start the ramp over at day 0 instead of resuming it.
    restart: Optional[bool] = None
    # With warmup_enabled=True: already warmed up. Warmup emails per day the
    # mailbox sends now (1 to warmup_daily_limit); the ramp starts on that day.
    warmup_current_per_day: Optional[int] = None
    # 1 to 50, the same on every plan. A warming account keeps today's volume.
    warmup_daily_limit: Optional[int] = None
    # Not part of the update call: accepted with a warning and never sent.
    warmup_ramp_up_days: InitVar[Optional[int]] = None
    is_active: Optional[bool] = None

    def __post_init__(self, warmup_ramp_up_days) -> None:
        if warmup_ramp_up_days is not None:
            _warn_ignored("warmup_ramp_up_days",
                          "workspace.update_defaults(warmup_ramp_up_days=...), which applies to new accounts,")


@dataclass
class ReconnectRequest:
    password: str
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    imap_host: Optional[str] = None
    imap_port: Optional[int] = None


# ---------------------------------------------------------------------------
# Health Payload
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HealthPayload:
    health_score: Optional[int] = None
    health_basis: Optional[Dict[str, Any]] = None
    bounce_7d: Optional[Dict[str, Any]] = None
    warmup_enabled: Optional[bool] = None
    warmup_progress: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Warmup
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WarmupPoolEntry:
    account_id: str = ""
    email: str = ""
    display_name: Optional[str] = None
    health_score: Optional[int] = None
    health_basis: Optional[Dict[str, Any]] = None
    warmup_enabled: bool = False
    warmup_progress: Optional[Dict[str, Any]] = None
    pool_stats: Optional[Dict[str, Any]] = None
    tags: List[Dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class WarmupStats:
    total_accounts: int = 0
    active_warmup_accounts: int = 0
    total_sent: int = 0
    total_replied: int = 0
    average_health_score: Optional[float] = None
    health_measured_accounts: int = 0


@dataclass(frozen=True)
class WarmupLog:
    id: str = ""
    sender_email: str = ""
    receiver_email: str = ""
    subject: Optional[str] = None
    status: Optional[str] = None
    replied_at: Optional[str] = None
    created_at: Optional[str] = None


@dataclass(frozen=True)
class WarmupTag:
    id: str = ""
    name: str = ""
    color: Optional[str] = None


# ---------------------------------------------------------------------------
# Tracking Domains
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TrackingDomain:
    id: str = ""
    domain: str = ""
    status: str = "pending"
    cname_target: Optional[str] = None
    # Deprecated, always None: cf_hostname_id, created_by and updated_at. The
    # API does not send them.
    cf_hostname_id: Optional[str] = None
    failure_reason: Optional[str] = None
    created_by: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    # The workspace default: used by senders whose domain has no tracking
    # domain of its own (the oldest-verified active one).
    is_default: bool = False
    ssl_status: Optional[str] = None
    verified_at: Optional[str] = None
    last_checked_at: Optional[str] = None


@dataclass
class TrackingDomainCreate:
    domain: str


# ---------------------------------------------------------------------------
# Block list
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BlockListEntry:
    id: str = ""
    kind: str = "email"  # email | domain
    value: str = ""
    source: str = "manual"  # manual | import | unsubscribe | api
    note: Optional[str] = None
    created_by: Optional[str] = None
    created_at: Optional[str] = None


@dataclass(frozen=True)
class BlockListBulkResult:
    created: int = 0
    duplicates: int = 0
    invalid: int = 0
    invalid_details: List[Dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class Subscription:
    """The workspace's plan and usage (``billing.subscription()``). Never holds a Stripe id."""
    plan: str = "free"
    status: str = "active"
    billing_interval: Optional[str] = None
    current_period_end: Optional[str] = None
    cancel_at_period_end: bool = False
    pending_plan: Optional[str] = None
    pending_plan_effective_at: Optional[str] = None
    grace_ends_at: Optional[str] = None
    lifetime_grant: bool = False
    lifetime_source: Optional[str] = None
    has_billing_account: bool = False
    trial: Optional[Dict[str, Any]] = None
    usage: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class BulkAccountResult:
    id: str
    ok: bool
    error: Optional[str] = None


@dataclass(frozen=True)
class BulkAccountsResult:
    results: List[BulkAccountResult] = field(default_factory=list)
    succeeded: int = 0
    failed: int = 0


# ---------------------------------------------------------------------------
# Managed Inboxes
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ManagedInboxConfig:
    platforms: List[Dict[str, Any]] = field(default_factory=list)
    max_mailboxes_per_domain: int = 0
    max_domains_per_order: int = 0
    registration_years: int = 1
    default_daily_limit: int = 0
    co_promo: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class ManagedOrder:
    id: str = ""
    status: str = ""
    platform: Optional[str] = None
    #: The domains' first year plus one month of mailboxes.
    total_cents: int = 0
    domains: List[Dict[str, Any]] = field(default_factory=list)
    #: Every mailbox of the order, across its domains.
    mailboxes: List[Dict[str, Any]] = field(default_factory=list)
    created_at: Optional[str] = None
    #: Our team is checking this order and emails the customer.
    under_review: bool = False


@dataclass(frozen=True)
class ManagedMailbox:
    id: str = ""
    email: str = ""
    domain: Optional[str] = None
    platform: Optional[str] = None
    order_id: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Lead Finder
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LeadFinderCredits:
    balance: int = 0
    expires_at: Optional[str] = None
    monthly_included: int = 0
    allowed_countries: List[str] = field(default_factory=list)
    blocked_countries: List[str] = field(default_factory=list)
    coverage: Optional[str] = None
    credits_per_pack: int = 0
    price_per_pack_cents: int = 0
    search_pages_used_today: int = 0
    search_pages_allowed_today: int = 0
    search_pages_per_reveal: int = 0


@dataclass(frozen=True)
class RevealBatch:
    batch_id: str = ""
    reveals: List[Dict[str, Any]] = field(default_factory=list)
    pending: int = 0
    found: int = 0
    not_found: int = 0
    errors: int = 0
    balance: int = 0


@dataclass(frozen=True)
class LeadFinderList:
    id: str = ""
    name: str = ""
    kind: Optional[str] = None
    item_count: int = 0
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass(frozen=True)
class LeadFinderSavedSearch:
    id: str = ""
    name: str = ""
    filters: Optional[Dict[str, Any]] = None
    # Deprecated: the same number as last_total.
    last_count: Optional[int] = None
    created_at: Optional[str] = None
    kind: Optional[str] = None  # people | companies
    last_run_at: Optional[str] = None
    # Matches at the last run; None when it never ran.
    last_total: Optional[int] = None
    alert_enabled: bool = False


# ---------------------------------------------------------------------------
# Lead Tags
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LeadTag:
    name: str = ""
    count: int = 0


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------


@dataclass
class Job:
    id: str
    type: str
    status: str
    progress: int = 0
    total_items: int = 0
    completed_items: int = 0
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    created_at: Optional[str] = None


# ---------------------------------------------------------------------------
# Me
# ---------------------------------------------------------------------------


@dataclass
class Me:
    """The calling API key, its workspace, plan, per-class rate limits and credits.

    The nested dicts use snake_case keys like the rest of the SDK
    (``plan["limits"]["monthly_email_limit"]``, ``credits["lead_finder"]["balance"]``).
    """

    key: Dict[str, Any] = field(default_factory=dict)
    workspace: Dict[str, Any] = field(default_factory=dict)
    plan: Dict[str, Any] = field(default_factory=dict)
    rate_limit: Dict[str, Any] = field(default_factory=dict)
    credits: Dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# CRM pipeline
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PipelineStage:
    """A CRM pipeline stage. ``kind`` is open, won or lost; ``color`` is one of
    neutral, brand, success, warning, error or info."""
    id: str
    name: str
    color: str = "neutral"
    kind: str = "open"
    position: int = 0
    lead_count: int = 0
    # Raw sum of deal values across every currency; use value_by_currency.
    total_value: float = 0.0
    # Deal value totals per ISO currency code, for example {"USD": 4800.0}.
    value_by_currency: Dict[str, float] = field(default_factory=dict)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    # Only on crm.pipeline(): the stage's leads, at most limit_per_stage.
    leads: List[Lead] = field(default_factory=list)


@dataclass(frozen=True)
class PipelineSummary:
    total_deals: int = 0
    open_count: int = 0
    open_value: float = 0.0
    won_count: int = 0
    won_value: float = 0.0
    lost_count: int = 0
    lost_value: float = 0.0
    unstaged_count: int = 0
    open_tasks_count: int = 0
    # Per ISO currency code. The *_value fields above add raw amounts across
    # currencies; prefer these.
    open_value_by_currency: Dict[str, float] = field(default_factory=dict)
    won_value_by_currency: Dict[str, float] = field(default_factory=dict)
    lost_value_by_currency: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class Pipeline:
    stages: List[PipelineStage] = field(default_factory=list)
    summary: PipelineSummary = field(default_factory=PipelineSummary)


@dataclass(frozen=True)
class CrmTask:
    """A follow-up task on a lead. ``lead`` and ``assignee`` are short dicts
    (lead: id, email, first_name, last_name, company; assignee: id, name,
    email, avatar_url) when the API includes them."""
    id: str
    lead_id: str
    title: str
    due_at: Optional[str] = None
    completed_at: Optional[str] = None
    completed: bool = False
    assigned_user_id: Optional[str] = None
    created_by_user_id: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    lead: Optional[Dict[str, Any]] = None
    assignee: Optional[Dict[str, Any]] = None
