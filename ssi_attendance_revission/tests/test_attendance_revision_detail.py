# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestAttendanceRevisionDetail(YamlTransactionCase):
    """Cover the display name and name search of revision detail lines."""

    def _create_line(self):
        """Build a revision with loaded lines and return the first one.

        :return: ``attendance_revision.detail`` record
        """
        env = self.env(context=dict(self.env.context, bypass_policy_check=True))
        employee = env["hr.employee"].create({"name": "Test Employee Label"})
        timesheet = env["hr.timesheet"].create(
            {
                "employee_id": employee.id,
                "date_start": "2024-01-01",
                "date_end": "2024-01-07",
                "working_schedule_id": env.ref("resource.resource_calendar_std").id,
            }
        )
        timesheet.action_open()
        timesheet.action_compute_schedule()
        revision_type = env["attendance_revision_type"].create(
            {
                "name": "Test Type Label",
                "code": "TTLBL1",
                "reason_selection_method": "domain",
                "reason_domain": "[]",
            }
        )
        revision = env["attendance_revision"].create(
            {
                "employee_id": employee.id,
                "type_id": revision_type.id,
                "timesheet_id": timesheet.id,
                "date": "2024-01-03",
            }
        )
        revision.write({"name": "AR-TEST-LABEL"})
        revision.action_reload_schedule()
        return revision.detail_ids[0]

    def test_name_get_and_name_search(self):
        """Label a line by its document and find it by document number.

        P1 (L-01): asserts the return values of ``name_get`` and
        ``name_search``.
        """
        line = self._create_line()
        Detail = self.env["attendance_revision.detail"]

        label = line.name_get()[0][1]
        self.assertTrue(label.startswith("AR-TEST-LABEL - "))

        found = [res[0] for res in Detail.name_search("AR-TEST-LABEL")]
        self.assertIn(line.id, found)

        self.assertFalse(Detail.name_search("zz-no-such-revision-zz"))
