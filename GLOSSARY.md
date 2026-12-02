# Cadence

A personal productivity management system for tracking tasks, prioritizing deadlines, and measuring completion and effort trends over time.

## Language

**Task**:
A single tracked unit of work with a unique identifier, title, category, base priority, due date, effort estimate, and completion status.
_Avoid_: Item, todo, entry, record

**Category**:
One of the five fixed personal and academic domains (`Academic`, `Coding`, `Project`, `Personal`, `Health`) used to classify a Task.
_Avoid_: Tag, label, bucket, group

**Base Priority**:
The user-assigned urgency tier (`Low`, `Medium`, `High`, `Critical`) stored on a Task.
_Avoid_: Importance, weight, severity

**Effective Priority**:
The live attention tier derived from a Task's Base Priority and the remaining time until its due date.
_Avoid_: Computed priority, final priority

**Status**:
The persisted lifecycle stage of a Task: `Pending`, `In Progress`, or `Completed`.
_Avoid_: State, stage, progress

**Overdue**:
A derived condition for any incomplete Task whose due date is strictly earlier than today.
_Avoid_: Expired, missed

**On-Time Completion**:
A Completed Task whose completion date is on or before its due date.
_Avoid_: Timely task, punctual

**Late Completion**:
A Completed Task whose completion date is strictly after its due date.
_Avoid_: Delayed task

**Estimated Effort**:
The planned time required to finish a Task, expressed in positive whole minutes.
_Avoid_: Duration, planned hours

**Actual Effort**:
The real time logged when a Task is completed, expressed in positive whole minutes.
_Avoid_: Logged hours, time spent

**Estimation Accuracy**:
The closeness between Estimated Effort and Actual Effort across Completed Tasks, indicating how accurately work duration was planned.
_Avoid_: Time ratio, efficiency score

**Productivity Summary**:
The aggregated overview of completion rates, timeliness, logged effort, category and priority breakdowns, and textual insights.
_Avoid_: Dashboard, stats dump
