"""Timeline/evidence/export composition service."""

from data.evidence_repo import (
    build_feedback_promotion_dossier,
    build_framework_implementation_summary,
    build_unified_governance_snapshot,
    build_strategy_evidence,
    fetch_item_evidence,
    fetch_item_timeline,
    write_governance_snapshot,
    write_feedback_promotion_dossier,
    write_item_evidence,
    write_queue_evidence,
    write_framework_implementation_summary,
    write_strategy_evidence,
    write_unified_governance_snapshot,
)


def load_item_timeline(entity_type, entity_id, limit=400):
    return fetch_item_timeline(entity_type, entity_id, limit=limit)


def build_item_evidence_payload(entity_type, entity_id, actor_id=None):
    return fetch_item_evidence(entity_type, entity_id, actor_id=actor_id)


def export_item_evidence_file(entity_type, entity_id, output_path, actor_id=None, format='markdown'):
    return write_item_evidence(entity_type, entity_id, output_path, actor_id=actor_id, format=format)


def export_queue_evidence_file(queue_type, output_path, actor_id=None):
    return write_queue_evidence(queue_type, output_path, actor_id=actor_id)


def export_governance_snapshot_file(output_path, actor_id=None):
    return write_governance_snapshot(output_path, actor_id=actor_id)


def build_strategy_evidence_payload(strategy_id):
    return build_strategy_evidence(strategy_id)


def export_strategy_evidence_file(strategy_id, output_path):
    return write_strategy_evidence(strategy_id, output_path)


def build_feedback_promotion_dossier_payload(feedback_entry_id=None, promotion_id=None):
    return build_feedback_promotion_dossier(feedback_entry_id=feedback_entry_id, promotion_id=promotion_id)


def export_feedback_promotion_dossier_file(output_path, feedback_entry_id=None, promotion_id=None):
    return write_feedback_promotion_dossier(output_path, feedback_entry_id=feedback_entry_id, promotion_id=promotion_id)


def build_unified_governance_snapshot_payload(actor_id=None):
    return build_unified_governance_snapshot(actor_id=actor_id)


def export_unified_governance_snapshot_file(output_path, actor_id=None):
    return write_unified_governance_snapshot(output_path, actor_id=actor_id)


def build_framework_implementation_summary_payload(actor_id=None):
    return build_framework_implementation_summary(actor_id=actor_id)


def export_framework_implementation_summary_file(output_path, actor_id=None):
    return write_framework_implementation_summary(output_path, actor_id=actor_id)
