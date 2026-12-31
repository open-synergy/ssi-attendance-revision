# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openupgradelib import openupgrade


def _fill_original_dates(env):
    """Snapshot the schedule datetimes on lines of unfinished revisions.

    Lines of finished revisions are left empty because the schedule already
    carries the revised datetimes.

    :param env: Odoo environment
    """
    openupgrade.logged_query(
        env.cr,
        """
        UPDATE attendance_revision_detail AS detail
        SET
            original_date_start = schedule.real_date_start,
            original_date_end = schedule.real_date_end
        FROM
            hr_timesheet_attendance_schedule AS schedule,
            attendance_revision AS revision
        WHERE
            detail.attendance_schedule_id = schedule.id
            AND detail.attendance_revision_id = revision.id
            AND revision.state <> 'done'
            AND detail.original_date_start IS NULL
            AND detail.original_date_end IS NULL
        """,
    )


def _fill_done_detail_watermark(env):
    """Set the watermark of revisions finished before the field existed.

    :param env: Odoo environment
    """
    openupgrade.logged_query(
        env.cr,
        """
        UPDATE attendance_revision AS revision
        SET done_detail_watermark = (
            SELECT MAX(detail.id)
            FROM attendance_revision_detail AS detail
            WHERE detail.attendance_revision_id = revision.id
        )
        WHERE
            revision.state = 'done'
            AND revision.done_detail_watermark IS NULL
        """,
    )


@openupgrade.migrate()
def migrate(env, version):
    """Backfill the values introduced by the stale revision guard.

    :param env: Odoo environment
    :param version: module version installed before the upgrade
    """
    _fill_original_dates(env)
    _fill_done_detail_watermark(env)
