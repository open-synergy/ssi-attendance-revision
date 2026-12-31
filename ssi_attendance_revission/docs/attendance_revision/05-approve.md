# Approve Attendance Revision

> **Module:** `ssi_attendance_revission`
>
> **Model:** `attendance_revision`
>
> **Menu:** Human Resource > Timesheets > Attendance Revision
>
> **Actor:** approver on the pending approval level
>
> **State:** `confirm` → `done`
>
> **Requires:** `04-confirm`

## Pre-Condition

- **Record:** Status is **Waiting for Approval**.
- **Record:** No other revision of the same attendance schedule was finished after the
  lines of this document were loaded; otherwise **Approve** is refused and the schedule
  has to be reloaded on the document.
- **Config:** An active `policy.template` grants `approve_ok` to the actor — computed
  dynamically: the user must be registered as an approver on the currently pending
  approval level (see the _Standard_ `policy.template`).
- **Access:** User is registered as an approver on the approval level that is currently
  **pending**. The _Standard_ `approval.template` uses sequential approval with a single
  level, approved by group _Attendance Revision — Validator_.

## Flow

1. Open the **Human Resource > Timesheets > Attendance Revision** menu.
2. Open the record to approve.
3. Click the **Approve** button.
4. Click **OK** on the confirmation dialog.

## Post-Condition

- If all approval levels are fulfilled, status changes to **Done** automatically — there
  is no separate Finish/Done button. With the shipped _Standard_ `approval.template`
  (single level), approving always fulfills the approval and the document goes straight
  to **Done**.
- If there are still pending approval levels, status remains **Waiting for Approval**
  and the next level becomes pending.
