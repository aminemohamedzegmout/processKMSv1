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


def action_unavailable_text(action, reason, tr=None):
    _tr = tr or _fallback_tr
    detail = (reason or _tr('common.msg.action_unavailable', default='This action is currently unavailable.')).strip()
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
    detail = (reason or _tr('common.msg.access_denied_detail', default='You do not have access to this item.')).strip()
    return _tr('common.msg.access_denied', default='Access denied. {detail}', detail=detail)
