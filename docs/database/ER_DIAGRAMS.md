# Relationship diagrams

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Selected relationships only. Labels name child FK columns. Parent end indicates optionality, child end indicates multiplicity.

## Domain overview

~~~mermaid
erDiagram
  incidents ||--o{ incident_reports : incident_id
  reports ||--o{ incident_reports : report_id
  incidents ||--o{ victims : incident_id
  incidents ||--o{ dispatch_decisions : incident_id
  dispatch_decisions ||--o{ assignments : decision_id
  victims ||--o{ handovers : victim_id
  assignments ||--o{ handovers : assignment_id
  incidents ||--o{ messages : incident_id
~~~

## Identity and security

~~~mermaid
erDiagram
  organizations ||--o{ memberships : org_id
  users ||--o{ memberships : user_id
  organizations |o--o{ audit_events : org_id
  users |o--o{ audit_events : actor_id
  organizations |o--o{ security_events : org_id
  users |o--o{ security_events : actor_id
~~~

## Reporting and location

~~~mermaid
erDiagram
  reports ||--o{ report_addenda : report_id
  report_receipts |o--o{ report_addenda : receipt_id
  reports ||--o{ attachments : report_id
  reports ||--o{ location_observations : report_id
  location_observations ||--o{ location_resolutions : observation_id
  reports ||--o{ report_receipts : report_id
~~~

## Incident reconciliation

~~~mermaid
erDiagram
  incidents ||--o{ incident_reports : incident_id
  reports ||--o{ incident_reports : report_id
  reports ||--o{ match_candidates : report_id
  incidents ||--o{ match_candidates : incident_id
  incidents ||--o{ incident_events : incident_id
  incident_reports |o--o{ incident_events : link_id
  incidents ||--o{ hazard_observations : incident_id
  reports |o--o{ hazard_observations : report_id
  hazard_observations |o--o{ hazard_observations : supersedes_id
  incidents ||--o{ victims : incident_id
  victims ||--o{ victim_observations : victim_id
~~~

## Resource and dispatch

~~~mermaid
erDiagram
  incidents ||--o{ dispatch_decisions : incident_id
  resources ||--o{ resource_status_events : resource_id
  assignments |o--o{ resource_status_events : assignment_id
  resources ||--o{ assignments : resource_id
  dispatch_decisions ||--o{ assignments : decision_id
~~~

## Hospital and handover

~~~mermaid
erDiagram
  hospitals ||--o{ hospital_capabilities : hospital_id
  hospitals ||--o{ readiness_snapshots : hospital_id
  victims ||--o{ handovers : victim_id
  assignments ||--o{ handovers : assignment_id
  hospitals ||--o{ handovers : hospital_id
  handovers ||--o{ handover_versions : handover_id
  messages |o--o| handover_versions : message_id
  handover_versions ||--o| handover_acknowledgements : version_id
~~~

## Communications and outbox

~~~mermaid
erDiagram
  outbox_events ||--o{ messages : source_event_id
  messages ||--o{ delivery_attempts : message_id
  messages ||--o| message_acknowledgements : message_id
  outbox_events ||--o{ consumer_receipts : event_id
~~~

## AI assistance

~~~mermaid
erDiagram
  users |o--o{ reports : reporter_id
  reports ||--o{ attachments : report_id
  reports ||--o{ ai_jobs : report_id
  attachments |o--o{ ai_jobs : attachment_id
  ai_jobs ||--o{ ai_suggestions : job_id
  users |o--o{ ai_suggestions : reviewer_id
~~~

## Volunteer coordination

~~~mermaid
erDiagram
  volunteer_profiles ||--o{ qualifications : profile_id
  volunteer_profiles ||--o{ volunteer_tasks : profile_id
  incidents ||--o{ volunteer_tasks : incident_id
  dispatch_decisions ||--o{ volunteer_tasks : decision_id
  messages |o--o{ volunteer_tasks : message_id
  incidents ||--o{ dispatch_decisions : incident_id
  incidents ||--o{ messages : incident_id
~~~

## Simulation

~~~mermaid
erDiagram
  scenario_definitions ||--o{ simulation_runs : scenario_id
  users ||--o{ simulation_runs : operator_id
  simulation_runs ||--o{ simulation_results : run_id
~~~

## Facility authorization

~~~mermaid
erDiagram
  hospitals ||--o{ hospital_access_grants : hospital_id
  memberships ||--o{ hospital_access_grants : membership_id
  users ||--o{ hospital_access_grants : granted_by_id
  users |o--o{ hospital_access_grants : revoked_by_id
~~~
