"""Shared interaction-trust wording helpers for action/permission messaging."""


def _fallback_tr(key, default=None, **kwargs):
    # When no localizer is wired up, format the default template with the
    # caller's kwargs. The previous lambda dropped kwargs and returned the
    # raw '{action} is unavailable. {detail}' to the user.
    template = default if default is not None else key
    if kwargs:
        try:
            return template.format(**kwargs)
        except (KeyError, IndexError):
            return template
    return template


def policy_reason_text(reason, tr):
    """Localise policy messages at the UI boundary, preserving canonical policy values."""
    from ui_infra.localization import STATUS_KEY_BY_CODE
    if not reason or not tr:
        return reason
    if reason.startswith('Action ') and ' is not allowed in status ' in reason:
        code = reason.rsplit(' is not allowed in status ', 1)[1].rstrip('.')
        status = tr(STATUS_KEY_BY_CODE.get(code, ''), default=code)
        return tr('governance.reason.status', default='The current status is {status}.', status=status)
    if reason.startswith('Action ') and ' requires role in ' in reason:
        return tr('governance.reason.role', default=reason)
    if reason.startswith(('Publish is assigned to validator actor ', 'Request changes is assigned to validator actor ')):
        return tr('governance.reason.assignment', default=reason)
    if reason.startswith('Publish requires assigned reviewer'):
        return tr('governance.reason.metadata', default=reason)
    key = {
        'Restricted item requires matching access group.': 'group',
        'Draft can only be edited by owner/editor.': 'owner',
        'Only the owning editor can create a new version.': 'owner',
        'Draft delete requires owner/editor authority.': 'owner',
        'Retire is restricted to governance authority.': 'retire',
    }.get(reason)
    return tr('governance.reason.' + key, default=reason) if key else reason


def action_unavailable_text(action, reason, tr=None):
    _tr = tr or _fallback_tr
    detail = (policy_reason_text(reason, tr) or _tr('common.msg.action_unavailable', default='This action is currently unavailable.')).strip()
    return _tr('common.msg.action_unavailable_with_name', default='{action} is unavailable. {detail}', action=action, detail=detail)


def stale_action_text(action, tr=None):
    _tr = tr or _fallback_tr
    return _tr(
        'common.msg.stale_action',
        default='{action} is no longer available because this item changed. Refresh and try again.',
        action=action,
    )


def item_missing_text(kind, entity_id, tr=None):
    _tr = tr or _fallback_tr
    return _tr(
        'common.msg.item_missing',
        default='{kind} #{entity_id} is no longer available. Refresh and try again.',
        kind=kind,
        entity_id=entity_id,
    )


def access_denied_text(reason, tr=None):
    _tr = tr or _fallback_tr
    detail = (policy_reason_text(reason, tr) or _tr('common.msg.access_denied_detail', default='You do not have access to this item.')).strip()
    return _tr('common.msg.access_denied', default='Access denied. {detail}', detail=detail)
