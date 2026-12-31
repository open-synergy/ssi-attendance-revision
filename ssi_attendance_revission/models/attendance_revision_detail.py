# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class AttendanceRevisionDetail(models.Model):
    """
    Detail line of an attendance revision document.
    Stores the original and actual (revised) check-in and check-out
    datetime for each attendance schedule being corrected.
    """

    _name = "attendance_revision.detail"
    _description = "Attendance Revision - Detail"
    _order = "attendance_revision_id, attendance_schedule_id"

    attendance_revision_id = fields.Many2one(
        string="# Attendance Revision",
        comodel_name="attendance_revision",
        required=True,
        ondelete="cascade",
        help="The parent attendance revision document that this detail line belongs to.",
    )
    attendance_schedule_id = fields.Many2one(
        string="Attendance Schedule",
        comodel_name="hr.timesheet_attendance_schedule",
        required=True,
        ondelete="restrict",
        help="The attendance schedule entry being revised.",
    )
    schedule_date_start = fields.Datetime(
        string="Schedule Date Start",
        related="attendance_schedule_id.date_start",
        store=False,
        help="Schedule Date Start from the attendance schedule before revision.",
    )
    schedule_date_end = fields.Datetime(
        string="Schedule Date End",
        related="attendance_schedule_id.date_end",
        store=False,
        help="Schedule Date End from the attendance schedule before revision.",
    )
    original_date_start = fields.Datetime(
        string="Original Date Start",
        readonly=True,
        help=(
            "Snapshot of the schedule's real check-in datetime taken when this "
            "line was loaded, before this revision."
        ),
    )
    original_date_end = fields.Datetime(
        string="Original Date End",
        readonly=True,
        help=(
            "Snapshot of the schedule's real check-out datetime taken when this "
            "line was loaded, before this revision."
        ),
    )
    actual_date_start = fields.Datetime(
        string="Actual Date Start",
        help="Revised actual check-in datetime to replace the original schedule.",
    )
    actual_date_end = fields.Datetime(
        string="Actual Date End",
        help="Revised actual check-out datetime to replace the original schedule.",
    )

    def name_get(self):
        """Label a line by its document and scheduled check-in.

        The scheduled check-in is shown in the user's timezone, or ``/``
        when the schedule has none.

        :return: list of ``(id, name)`` tuples
        """
        result = []
        for record in self:
            date_start = "/"
            if record.schedule_date_start:
                date_start = fields.Datetime.context_timestamp(
                    record, record.schedule_date_start
                ).strftime("%Y-%m-%d %H:%M")
            name = "%s - %s" % (record.attendance_revision_id.name or "/", date_start)
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search lines by the number of their revision document.

        An empty ``name`` or a negative operator falls back to ``super``.

        :param name: text typed by the user
        :param args: extra domain restricting the result
        :param operator: comparison operator applied to ``name``
        :param limit: maximum number of records returned
        :param name_get_uid: user used to check access rights
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [("attendance_revision_id.name", operator, name)]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
