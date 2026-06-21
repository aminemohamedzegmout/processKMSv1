ROLE_LEVEL = {
    'Viewer': 0,
    'Editor': 1,
    'Reviewer': 2,
    'Admin': 3,
}

CLASSIFICATIONS = ['Public', 'Internal', 'Confidential', 'Restricted']


def role_at_least(role, needed):
    return ROLE_LEVEL.get(role or 'Viewer', 0) >= ROLE_LEVEL.get(needed, 0)


def can_read_asset(role, classification, user_group_ids=None, access_group_id=None):
    user_group_ids = user_group_ids or set()
    classification = classification or 'Internal'
    if classification in ('Public', 'Internal'):
        return True
    if classification == 'Restricted' and not role_at_least(role, 'Reviewer'):
        return False
    return bool(access_group_id and access_group_id in user_group_ids)


def can_edit_asset(role, classification, user_group_ids=None, access_group_id=None):
    if role_at_least(role, 'Admin'):
        return True
    if not role_at_least(role, 'Editor'):
        return False
    if classification in ('Public', 'Internal'):
        return True
    return bool(access_group_id and access_group_id in (user_group_ids or set()))


def can_publish(role):
    return role_at_least(role, 'Reviewer')


def can_delete(role):
    return role_at_least(role, 'Admin')
