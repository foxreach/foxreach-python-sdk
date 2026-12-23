# Changelog

## [0.8.0] - 2026-12-23

### Read before you update

- Bulk lead calls (`leads.bulk_*`, `lead_lists.add_leads` / `remove_leads`) raise a `ValueError`, before any request, for a `filter` that sets no key other than `tagMatch` / `labelMatch`. The API answers such a filter, and any filter key it does not know, with `422`; it used to select every lead.
- `EmailAccountCreate(warmup_enabled=, warmup_daily_limit=, warmup_ramp_up_days=)` and `EmailAccountUpdate(warmup_ramp_up_days=)` give a `FutureWarning` and are no longer sent (see Deprecated). They are not dataclass fields any more, so `dataclasses.asdict()` leaves them out.
- Values that were always empty in 0.7.0 are now filled in (see Fixed): `total_cents`, `platform` and `mailboxes` of a managed inbox order, `domain` of a managed mailbox, `count` of a lead tag, `last_count` of a saved search and the three counters of `leads.bulk_import`. Check code that relied on 0 or `None` there.
- The CRM methods answer `404` (`NotFoundError`) in a workspace where the feature is switched off.

### Deprecated

- `EmailAccountCreate(warmup_enabled=, warmup_daily_limit=, warmup_ramp_up_days=)` and `EmailAccountUpdate(warmup_ramp_up_days=)`: the API never applied them. They are still accepted, and the warning names the call to use: `email_accounts.enable_warmup(account_id)`, `email_accounts.update(account_id, EmailAccountUpdate(warmup_daily_limit=...))` or `workspace.update_defaults(warmup_ramp_up_days=...)`.
- `send_only_if_no_reply` on sequence steps: it has no effect, a reply always ends the sequence for that lead. Still accepted.
- Fields the API never sends, kept so code that reads them still runs: `LeadFinderSavedSearch.last_count` (now the same number as the new `last_total`), `CampaignAnalytics.daily_stats` (always empty; use `analytics.campaign_daily(campaign_id)["daily"]`) and `TrackingDomain.cf_hostname_id`, `created_by` and `updated_at` (always None).

### Fixed

- `leads.list_tags()` gave every tag a `count` of 0. A managed inbox order had no `platform`, a `total_cents` of 0 and an empty `mailboxes`, and a mailbox had no `domain`. All now carry what the API sends.
- `leads.bulk_import(..., tag_existing=True, fill_blank_fields=True)`: `tagged_existing`, `filled_existing` and `left_existing` were always 0. They now carry the API's counts.
- The types carry what the API sends: `Thread.body_preview` on `inbox.list_threads()` (`body`, `body_plain` and `account_id` come from `inbox.get()` and `inbox.update()` only), `CampaignAnalytics.id`, `name`, `status` and `total_leads`, `Campaign.sending_start_minute`, `sending_end_minute`, `queued_today` and `context`, `LeadFinderSavedSearch.last_total`, `kind`, `last_run_at` and `alert_enabled`, `LeadFinderList.updated_at`, and `TrackingDomain.ssl_status`, `verified_at` and `last_checked_at`.
- The docstrings of `campaigns.get_approval` and `email_accounts.warmup_detail` name the keys as you get them, in snake_case.

### Added

- `campaigns.decide_approval(..., copy_hash=...)` (sync and async): pass `copy_hash` from `get_approval` to approve only the copy you reviewed; the API answers `409 copy_changed` if it was edited since.
- `campaigns.sequences.write_with_ai(campaign_id, AiSequenceRequest(...))` (sync and async): writes a 2 to 4 step plain-text cold sequence into a draft campaign in the background and returns an `AiSequenceJob`; poll `jobs.get(job_id)`. Costs 1 AI credit, charged only when the steps are written.
- `campaigns.list(search=...)`, and `sending_start_minute` / `sending_end_minute` on campaign create and update.
- `email_accounts.enable_warmup(account_id, current_per_day=N)` and `bulk_enable_warmup(..., current_per_day=N)`: already warmed up, the ramp starts on the day matching N warmup emails a day instead of day 0. `EmailAccountUpdate.warmup_current_per_day` does the same with `warmup_enabled=True`. `warmup_start["action"]` can now be `preset`.
- `ReconnectRequest` takes `smtp_host`, `smtp_port`, `imap_host` and `imap_port`: new mail servers for an account, tested and saved with the password.
- `EmailAccount.needs_reconnect`: True while a Microsoft mailbox is still connected through FoxReach's previous Microsoft app. It keeps working; reconnecting it with Sign in with Microsoft moves it.
- `leads.export(owner_user_id=...)` (sync and async) exports only leads assigned to one workspace member; `unassigned` exports leads with no owner. `leads.list(owner_user_id="unassigned")` lists them.
- `Thread.attachments`: the name, type and size of the files on a reply.
- `workspace.infra_issues()` (sync and async): sending problems across many inboxes of the workspace, with what is wrong and how to fix it. The list is empty while the feature is switched off.
- `Subscription.lifetime_source`: `appsumo`, `direct` or `None`.
- `ManagedOrder.under_review`: True while the FoxReach team checks the order.
- `client.crm` (sync and async): the CRM pipeline. `crm.stages.list()`, `create(name, color=, kind=)`, `update(stage_id, ...)`, `reorder(stage_ids)` and `delete(stage_id, move_to_stage_id=)`; `crm.pipeline(search=, owner_user_id=, interest_status=, limit_per_stage=)` returns a `Pipeline` (every stage with its leads, plus a `PipelineSummary` of open, won and lost counts and values, unstaged leads and open tasks). Money totals come per currency in `PipelineStage.value_by_currency` and `PipelineSummary.open_value_by_currency`, `won_value_by_currency` and `lost_value_by_currency` (currency codes keep their case); `total_value`, `open_value`, `won_value` and `lost_value` add raw amounts across currencies. `crm.tasks.list(lead_id=, status=, assigned_user_id=, limit=, page=)`, `list_page(...)` (the page with the total in `meta`; `auto_paging_iter()` goes through every task), `create(lead_id, title, due_at=, assigned_user_id=)`, `update(task_id, ...)`, `complete(task_id)` and `delete(task_id)`; `crm.move_lead(lead_id, stage_id)` and `crm.update_lead(lead_id, ...)`, where `None` clears a field. New types `PipelineStage`, `Pipeline`, `PipelineSummary` and `CrmTask`.
- `Lead.pipeline_stage_id`, `pipeline_stage` (id, name, color, kind, position), `deal_value`, `deal_currency`, `stage_updated_at` and `next_follow_up_at`. `LeadUpdate` accepts `pipeline_stage_id`, `deal_value`, `deal_currency`, `owner_user_id` and `next_follow_up_at`. `leads.list(pipeline_stage_id=...)` and `leads.export(pipeline_stage_id=...)` take one stage, or `none` for leads in no stage.
- `LeadStageChangedPayload.from_payload(event.payload)` for the new `lead.stage_changed` webhook event.

### Changed

- `EmailAccount.daily_limit` falls back to 15 (it was 50) when a response leaves it out, the API's own default.

### New in the API, in 0.7.0 as well

These come through in the dicts both versions return.

- `email_accounts.warmup_detail`: `warmup_paused`, warmup is on but paused for now; it restarts by itself.
- `managed_inboxes.quote_order`: `due_today_cents`, what the first payment takes, the domains plus the first month of mailboxes.
- `campaigns.get_approval` and every approval response: `copy_hash`.
- `campaigns.export` documents, which `campaigns.import_campaign` reads: `bounce_breaker_threshold_pct`, the bounce rate at which the campaign pauses itself.
- `workspace.remove_member()`, `agency.remove_team_member()` and `agency.update_team_member()`: `unassigned_leads` and `unassigned_tasks`, the leads and open tasks the person had in the workspaces they lost, now assigned to nobody.

## [0.7.0] - 2026-12-04

Covers all 274 operations of the public API v1 (0.6.0 covered 203).

### Changed

- `email_accounts.move(account_ids, target_workspace_id)` (sync and async) moves accounts between an agency workspace and its client workspaces. Needs the `admin` scope.
- `leads.merge(primary_lead_id, secondary_lead_id)` (sync and async) merges one lead into another and deletes the secondary.
- `client.lead_lists` (sync and async): `list`, `get`, `create`, `update`, `delete`, `add_leads`, `remove_leads` and `verification_stats`. Lead lists are lead tags, the same rows as `client.tags` with `type="lead"`.
- `leads.bulk_assign(owner_user_id, lead_ids=... | filter=...)` (sync and async) assigns many leads to a workspace member, or clears the owner with `None`. `leads.list(owner_user_id=...)` filters by owner and `Lead.owner_user_id` is the assignee (not the creator).
- Tracking domains: a workspace can have several (up to 20, one per parent domain). Each email uses the active one under its sender's domain, others the workspace default. New field `TrackingDomain.is_default` marks the default (the oldest-verified active domain). `tracking_domains.add` no longer fails because a domain already exists; it fails (409) on a second domain for the same parent domain or past 20.
- `EmailAccount.warmup_start` on the result of `enable_warmup` and of `update(..., warmup_enabled=True)`: `action` (`unchanged`, `started`, `resumed`, `restarted`), `day` and `step_back`. None on every other call.
- `email_accounts.enable_warmup(id, restart=False)` (sync and async): an account that warmed before now resumes its ramp where it stopped (half the progress after more than 30 days without warmup sends), and enabling an account that is already warming changes nothing. Pass `restart=True` to start over at day 0, which every call did before. `EmailAccountUpdate.restart` does the same with `warmup_enabled=True`. `warmup_detail(id)` includes `warmup_resume` (`day`, `total_days`, `step_back`) or None.
- Open rate is now opens over the emails that carried the open pixel. Step 1 without first-step tracking and plain-text emails carry none, so they no longer pull the rate down. `VariantStats.open_rate` is `None` (not `0.0`) for a variant that was never tracked, and `VariantStats.opened` counts opens on tracked emails only. New fields: `Campaign.total_open_tracked` and `Campaign.open_rate`, `CampaignAnalytics.tracked_sent` and `open_rate`, `OverviewStats.tracked_sent` and `open_rate`, `VariantStats.tracked_sent`.

- `campaigns.send_test_email` fills the variables as `lead_id`, or as the campaign's first lead when it is omitted, and returns `filled_from_lead_id`. The lead is not emailed and its campaign status no longer changes (before, a `lead_id` marked that lead as sent, and leaving it out sent every variable blank).

### Added

- `lead_labels.test(body, subject=None, from_email=None)` (sync and async): the reply categorizer's built-in category for pasted text. Costs 1 AI credit once it answers.
- `campaigns.list(tag_id=...)` and `email_accounts.list(tag_id=...)` (sync and async): only resources carrying one tag.
- `client.tags` (sync and async): `list`, `get`, `create`, `update`, `delete`, `assign`, `unassign` and `mappings` for lead, campaign and email account tags by id. Warmup tags are unchanged.
- `campaigns.export(campaign_id)` and `campaigns.import_campaign(document, name=None)` (sync and async): move a campaign's settings, steps and A/B variants between workspaces. No leads or accounts travel.
- `campaigns.sending_status(campaign_id)` (sync and async): why a campaign is or is not sending right now, with a list of blocking reasons.
- `verification.get(email)` (sync and async): the last stored verification result for an address, without spending a credit.
- `events.summary()` and `events.summary_by_date()` (sync and async): event counts by type and delivery counts by status, at most 90 days.
- `events.get(event_id)` (sync and async): one stored event from the workspace log.
- `workspaces.create(name)` and `workspaces.delete(workspace_id, confirm=True)` (sync and async). Both need the admin scope; delete is refused while the workspace has a live paid subscription.
- `agency.list_team()`, `invite_team_member()`, `update_team_member()`, `remove_team_member()` (sync and async). Writes need a key with the admin scope created by the agency owner.
- `inbox.unread_count()` (sync and async): the unread reply count, same as `inbox.stats()['unread']`.
- `analytics.campaigns(campaign_ids)` (sync and async): stats for up to 50 campaigns in one call.
- `campaigns.list(lead_email=)` keeps campaigns that contain a lead with that email; `campaigns.count()` returns total, active and per-status counts (sync and async).
- `campaigns.export_leads(campaign_id, status=, search=, tags=, tag_match=)` (sync and async): the campaign's leads as CSV text, up to 100,000 rows.
- `billing.subscription()` (sync and async): the workspace's plan, subscription status, billing period, queued downgrade, trial and usage, as a `Subscription`. Read only, never holds a Stripe id. New `billing` resource on both clients.
- `email_accounts.health_bulk(ids)` (sync and async): health for up to 100 accounts in one call, as a dict with `accounts` (each the health record plus its `id`) and `not_found`.
- `email_accounts.bulk_enable_warmup(ids, restart=)`, `bulk_disable_warmup(ids)`, `bulk_pause_sending(ids, reason=)` and `bulk_resume_sending(ids)` (sync and async): up to 100 accounts per call, one at a time with the single-account rules. They return `BulkAccountsResult` (`results` of `BulkAccountResult(id, ok, error)`, `succeeded`, `failed`); some ids can fail while the rest change.
- `workspace.member(member_id)` (sync and async): one workspace member by the id `members()` returns.
- `lead_labels.get(label_id)` (sync and async): one lead label by id.
- `block_list.get(entry_id)`, `block_list.update_note(entry_id, note)` (`None` clears it) and `block_list.clear(confirm=True)` (sync and async): `clear` removes every entry, returns the count, and has no undo.
- `webhooks.get(webhook_id)` (sync and async): one webhook by id, never with its secret.
- Copy approval (sync and async): `campaigns.get_approval(campaign_id)`, `request_approval(campaign_id)` and `decide_approval(campaign_id, decision, note=None)` return the state dict (`required`, `status`, `up_to_date`, `decided_by`, `decided_at`, `note`); `agency.set_client_copy_approval(client_id, required)` turns the requirement on or off for a client workspace. Where it is on, `campaigns.start` and `resume` fail with 409 `copy_approval_required` until the current copy is approved.
- `agency.list_inbox(page=1, page_size=25, workspace_id=None, category=None, unread=None)` (sync and async): replies across every client workspace of an Agency account, newest first, as a paginated response of dicts with `workspace_name`. Warmup and unrelated mail are left out and nothing is marked read. Requires read scope on an Agency key.
- `agency.list_team_invites()` and `agency.cancel_team_invite(email)` (sync and async). `agency.invite_team_member` now gives an existing FoxReach account the client workspaces at once (`status: "added"`) and emails an invite to anyone else (`status: "invited"`) instead of refusing an unknown email; `list_team()` adds `workspace_role`. Team writes need a key with the admin scope created by the agency owner.
- `leads.bulk_import(..., tag_existing=, fill_blank_fields=)` (sync and async): `tag_existing=True` adds each item's tags to the lead that already exists and is active (the tags it has stay), `fill_blank_fields=True` copies the item's values into that lead's empty fields without overwriting anything. `BulkImportResult` gains `tagged_existing`, `filled_existing` and `left_existing` (always 0 in 0.7.0, fixed in 0.8.0). Both default to off, as before.
- `leads.list(..., tag_match=)` and `leads.export(..., tag_match=)` (sync and async): `any` returns leads with at least one of the `tags`, `all` leads with every one. `list` defaults to `any` and `export` to `all`, as before. The bulk `filter` dict also takes `tagMatch`.
- `leads.list(..., label_match=)`: `label_id` can be several ids comma separated, `any` (default) or `all` of them. `leads.export` takes `status`, `provider`, `interest_status`, `label_id` and `label_match`, like the list. `campaigns.list_leads(tags=, tag_match=)`.
- `email_accounts.campaigns(id)` (sync and async): the campaigns an account is assigned to (`id`, `name`, `status`). `email_accounts.warmup_detail(id)` now includes `last7_days`: per-day warmup `sent`, `spam`, `received` and `rescued` for the past seven days, plus `totals` (`sent`, `sent_spam`, `received`, `rescued`) and the `timezone` used.
- `lead_fields` (sync and async): `list()`, `create(key, type=, options=)`, `update(key, new_key=, type=, options=, position=)` and `delete(key)` for workspace lead custom fields (types text, number, date, url, select). A rename or delete applies to every lead; `delete` returns how many leads changed. New `LeadField` type.
- `Me.plan` carries `trial` (`kind`, `plan`, `interval`, `state`, `ends_at`, or `None`) while an admin-offered plan trial is running; `plan["name"]` is then the trial plan. No code change: `Me.plan` is the raw dict.
- `email_accounts.recheck(id)` (sync and async): check an account with a connection error again now.
- `campaigns.move_leads(campaign_id, to_campaign_id, lead_ids)` (sync and async): move up to 5,000 leads from a campaign that is not active into another campaign. Returns `moved`, `already_in_target`, `blocked`, `not_in_source`.
- `email_accounts.microsoft_oauth_start(login_hint=None)` (sync and async): get the Microsoft sign-in URL for connecting a Microsoft 365 or Outlook.com mailbox.
- `email_accounts.pause_sending(id, reason=None)` and `resume_sending(id)` (sync and async): stop or restart campaign email from one account. `EmailAccount` gains `sending_paused_at` and `sending_paused_reason`.
- `agency.set_client_send_cap(client_id, monthly_send_cap)` (sync and async): cap the campaign emails a client workspace may send per month, `None` removes the cap. Needs a key created by the agency owner.
- `notifications` (sync and async): `list`, `category_counts`, `unread_count`, `mark_read` and `mark_all_read` for the in-app notification feed.
- `managed_inboxes.list_prewarmed_domains()` and `quote_prewarmed(data)` (sync and async): pre-warmed domains for sale and a price quote. Read only; buying stays in the app.
- Cursor pagination on `leads.list`, `inbox.list_threads`, `campaigns.list_leads` and `jobs.list` (sync and async): pass `cursor=""` to start, and `has_next_page()`, `next_page()` and `auto_paging_iter()` follow `meta.next_cursor`. `PaginationMeta` gains `next_cursor` and `cursor_mode`. Page mode is unchanged.
- `track_opens`, `track_opens_first_step` and `track_clicks` on `CampaignCreate`, `CampaignUpdate` and `Campaign`.
- `EmailAccount.issue` and `EmailAccount.last_error`: what is wrong with one account and how to fix it.
- `ManagedInboxConfig.co_promo`: the price and the places left of the .co domain offer, when it runs.

## [0.6.0] - 2026-11-04

Covers all 203 operations of the public API v1 (0.5.0 covered 90).

### Added

- `leads.bulk_delete`, `bulk_delete_impact`, `bulk_tag`, `bulk_untag`, `bulk_verify`, `export`, `download_export` and `variables` (sync and async): bulk lead actions by `lead_ids` or `filter` (each returns a `Job`), a CSV export job with a download, and the merge-tag list. `bulk_delete` is irreversible for campaign membership; `bulk_verify` spends verification credits.
- `workspace` resource (`get`, `update`, `members`, `invite`, `update_member_role`, `remove_member`, `invites`, `revoke_invite`, `resend_invite`, `defaults`, `update_defaults`) and `api_keys` resource (`list`, `create`, `revoke`), sync and async. Team changes and API key management need a key with the new opt-in `admin` scope.
- `webhooks.test(id)`, `webhooks.deliveries(id, status=...)` and the `events` resource (`events.list(type, start_date, end_date)`), sync and async: `POST /webhooks/{id}/test`, `GET /webhooks/{id}/deliveries`, `GET /events`.
- `inbox.mark_read`, `mark_all_read`, `bulk_update`, `bulk_delete`, `list_notes`, `add_note`, `delete_note`, `list_sent` (sync and async): `/inbox/threads/{id}/mark-read`, `/inbox/mark-all-read`, `/inbox/threads/bulk-update`, `/inbox/threads/bulk-delete`, `/inbox/threads/{id}/notes`, `/inbox/notes/{id}`, `/inbox/sent`. Bulk calls take up to 100 ids.
- `agency` resource (sync and async): `overview`, `list_clients`, `create_client`, `rename_client`, `delete_client`, `get_branding`, `update_branding` against `/agency/*`. Agency keys only; changes need a key created by the agency owner.
- `audit_log.list(...)`: `GET /audit-log`, one page of who or what changed state, filtered by source, actor, time, campaign or account; pass `meta.next_cursor` as `cursor` for the next page.
- `analytics`: `account`, `report`, `export_report` (CSV text), `leaderboard`, `activity`, `campaign_daily`, `campaign_steps`.
- `lead_finder`: `create_list`, `get_list`, `rename_list`, `delete_list`, `list_items`, `add_items`, `remove_items`, `reveal_list` (spends reveal credits), `add_list_to_leads`, `export_list`, `create_saved_search`, `get_saved_search`, `update_saved_search`, `delete_saved_search`, `run_saved_search` (free).
- `warmup`: `create_tag`, `update_tag`, `delete_tag`, `assign_tag`, `unassign_tag`.
- `email_accounts`: `test_connection` (SMTP and IMAP probe, public mail hosts only) and `check_domain_auth`.
- `templates`: `publish`, `unpublish`, `clone`.
These methods return the API's `data` as a plain dict or list (keys in snake_case).

- `FoxReach(workspace_id=...)` and `AsyncFoxReach(workspace_id=...)`: act as a client workspace of an Agency key (sends `X-Workspace-Id`).
- `workspaces.list()` (sync and async): `GET /workspaces`, the workspaces the key can act as.
- `client.me()` (sync and async): `GET /me`, the calling key, its workspace, the plan and limits, the rate limit and the credit balances. Returns `Me`.
- `jobs.list(type=..., status=...)` and `jobs.get(job_id)` (sync and async): `GET /jobs` and `GET /jobs/{job_id}`, the status, progress and result counters of background jobs (lead imports, verification runs). Returns `Job`.
- `block_list` resource (sync and async): `list`, `add`, `bulk_add`, `remove`, `bulk_remove`, `export` against `/block-list`. Types `BlockListEntry` and `BlockListBulkResult`.
- `leads.bulk_import()` result gains `blocked` and `blocked_emails`: rows skipped because the address or domain is on the block list. `campaigns.add_leads()` returns `blocked` alongside `added` and `skipped`.

- `campaigns.duplicate`, `share`, `unshare`, `preview`, `send_test_email`, `bulk_remove_leads`, `activity`, `cohorts`, `cohort_detail` and `lead_emails` (sync and async). `send_test_email` sends one real email; `bulk_remove_leads` takes up to 5,000 ids on a campaign that is not active.
- A/B variants on sequence steps: `campaigns.sequences.list_variants`, `create_variant`, `update_variant`, `delete_variant` and `variant_stats` (sync and async), with the types `SequenceVariant`, `VariantCreate`, `VariantUpdate` and `VariantStats`. Variants cannot be added while the campaign is active.
- `inbox.drafts` (sync and async): `list`, `get`, `update`, `send`, `regenerate`, `dismiss` for AI reply drafts. `send` sends the stored draft as a real email.
- `lead_labels` resource (sync and async): `list`, `create`, `update`, `delete`, `assign`, `unassign`. Type `LeadLabel`; `Lead` gains `labels`, `interest_status`, `interest_status_source` and `interest_status_updated_at`.
- `leads.set_interest_status(lead_id, status)` (sync and async): set or clear the interest status by hand; `LeadUpdate` gains `interest_status`.
- `copy.judge` (free) and `copy.rewrite` (1 AI credit) (sync and async): `POST /copy/judge` and `POST /copy/rewrite`.
- `webhooks.resume(id)` (sync and async): turn a webhook that was paused after 10 failed deliveries in a row back on. `Webhook` gains `paused_at` and `paused_reason`; `Webhook`, `WebhookCreate` and `WebhookUpdate` gain `reply_categories`.

## [0.5.0] - 2026-11-03

### Added

- `leads.list(provider=...)` (sync and async): filter leads by the recipient's mail provider (`google`, `microsoft`, `zoho`, `yahoo`, `godaddy`, `other`, `gateway`, `unresolved`) against `GET /leads?provider=`. `gateway` means the mail goes through a security gateway such as Proofpoint or Mimecast.
- `leads.providers()` (sync and async): `GET /leads/providers`, the count of live leads per mail provider, the gateway count, the total and the share already checked.
- `campaigns.get_esp_mix(campaign_id)` (sync and async): `GET /campaigns/{id}/esp-mix`, the split of a campaign's mailboxes and leads across Google, Microsoft and other providers.

## [0.4.2] - 2026-10-21

### Added

- `leads.list(email=...)` (sync and async): exact, case-insensitive email match against `GET /leads?email=`. `%` and `_` are literal, unlike `search`, which matches substrings.
- `inbox.get(reply_id, mark_read=False)` (sync and async): sends `markRead=true` only when `mark_read=True`.
- `SequenceCreate` / `SequenceUpdate`: `name`, `delay_hours`, `send_only_if_no_reply`, `send_as_html`, matching the backend `SequenceCreateRequest` / `SequenceUpdateRequest`.
- `Sequence`: `name`, `delay_hours`, `send_only_if_no_reply`, `send_as_html` are now read from the response.

### Changed

- Reading a thread no longer marks it read. `GET /inbox/threads/{id}` stopped marking threads read by default; `inbox.get()` now does the same and only marks a thread read when you pass `mark_read=True`. Code that relied on `get()` to clear the unread flag must pass `mark_read=True` or call `inbox.update(..., ThreadUpdate(is_read=True))`.
- `SequenceCreate.subject` is now required. The API rejects a sequence step without a subject (422), so the SDK no longer lets you build one.
- `SequenceCreate.step_number`, `SequenceCreate.template_type` and `SequenceUpdate.step_number` are removed. The API never accepted them: the step number is assigned by the server and sequences have no template type, so both were silently dropped. Passing them now raises `TypeError`.
- Templates use `category` (the API field) instead of `template_type`: `TemplateCreate.category`, `TemplateUpdate.category` and `Template.category`. Before this, `template_type` was sent as `templateType`, which the API ignored, so every template was stored as `email`; and `Template.template_type` was read from a key the API never returns, so it always said `email`.
- `Sequence.template_type` is removed (the API never returned it).

### Fixed

- Version sources agree: `pyproject.toml` and `foxreach/_version.py` both say 0.4.2, and a test asserts it (`tests/test_request_shapes.py::test_pyproject_version_matches_dunder_version`).

## [0.4.1] - 2026-10-21

### Fixed

- `AsyncInboxResource.categorize_stats`: parameter was `sequence_id: str` with key `sequenceId`; corrected to `sequence_step: int` with key `sequenceStep` to match the backend `GET /inbox/categorize-stats` query parameter. The wrong parameter was silently dropped by the backend, so filters were never applied.
- `_keys_to_camel` and `_keys_to_snake` in `_http.py` no longer recurse into values under `custom_fields`/`customFields` keys. Previously, a user custom field like `{"company_size": 50}` was silently renamed to `{"companySize": 50}` on the wire, and received as `{"company_size": 50}` on parse -- losing the original key. User-controlled keys inside `customFields` are now preserved as-is in both directions.

## [0.4.0] - 2026-10-21

### Added
- Full coverage of all public REST v1 endpoints
- New resources: `warmup`, `lead_finder`, `managed_inboxes`, `tracking_domains`
- New methods on `email_accounts`: `create`, `update`, `reconnect`, `enable_warmup`, `disable_warmup`, `health`, `warmup_detail`, `google_oauth_start`
- New method on `leads`: `list_tags`
- New method on `inbox`: `delete`
- New types: `EmailAccountCreate`, `EmailAccountUpdate`, `ReconnectRequest`, `HealthPayload`, `WarmupPoolEntry`, `WarmupStats`, `WarmupLog`, `WarmupTag`, `TrackingDomain`, `TrackingDomainCreate`, `ManagedInboxConfig`, `ManagedOrder`, `ManagedMailbox`, `LeadFinderCredits`, `RevealBatch`, `LeadFinderList`, `LeadFinderSavedSearch`, `LeadTag`
- Nullable health fields: `healthScore` (`Optional[int]`), `averageHealthScore` (`Optional[float]`), `healthBasis`, `healthMeasuredAccounts` — null until 20 warmup sends are measured
- Both sync (`FoxReach`) and async (`AsyncFoxReach`) clients expose all new resources

### Fixed
- Single version source: `__version__` in `foxreach/__init__.py` now drives both `pyproject.toml` and the User-Agent header; `_http.py` imports `__version__` instead of hardcoding `"0.1.0"`
- Version bumped from inconsistent 0.1.0/0.2.0/0.3.0 to unified 0.4.0

### Notes
- PyPI publishing is pending; not yet published to pypi.org
