# Technical Policies for Cybersecurity Operations

## Access Control Policy

### Authentication Requirements
- All users must have unique credentials
- Multi-factor authentication (MFA) is required for privileged accounts
- Default passwords must be changed before deployment
- Failed login attempts must be logged and trigger alarms after 5 failures

### Authorisation Levels
- **Level 1 (Read-Only)**: View approved information only
- **Level 2 (Standard User)**: Create and modify own work products
- **Level 3 (Privileged)**: Administrative access with approval and logging
- **Level 4 (System)**: Automated service accounts with restricted scope

### Access Reviews
- User access must be reviewed quarterly
- Privileged access must be reviewed monthly
- Orphaned accounts must be disabled within 30 days
- Access logs must be retained for at least 6 months

## Data Classification Policy

Data must be classified into one of four categories:

| Classification | Definition | Examples | Handling Requirements |
|---|---|---|---|
| Public | No harm if disclosed | Published reports, press releases | No special controls |
| Internal | Limited harm | Internal procedures, organisational charts | Access control, no external sharing |
| Confidential | Moderate harm | Personal data, strategic plans | Encryption, access logging, need-to-know |
| Highly Restricted | Severe harm | National security, trade secrets | Strong encryption, strict access control, audit trail |

## Incident Response Policy

### Incident Severity Levels
- **Critical**: Active breach, data exfiltration, or service outage
- **High**: Confirmed compromise of a system or account
- **Medium**: Suspicious activity, policy violation
- **Low**: Minor anomalies, attempted access

### Response Timelines
- Critical: 15 minutes to initial response
- High: 1 hour to initial response
- Medium: 4 hours to initial response
- Low: 24 hours to initial response

### Reporting Requirements
All incidents must be:
1. Documented in the incident tracking system
2. Escalated according to severity level
3. Reported to NCA as per regulatory requirements
4. Reviewed post-incident for lessons learned

## Change Management Policy

- All changes must be logged with reason, scope, and rollback plan
- High-risk changes require approval from the change advisory board
- Emergency changes follow a streamlined process but must be documented within 24 hours
- Changes must be tested in a non-production environment first
- Change records must be retained for audit purposes

## Acceptable Use Policy

- Systems and data must only be used for authorised business purposes
- Personal use of organisational resources must be minimal
- Users must not bypass security controls
- Sharing credentials is prohibited
- Suspicious activity must be reported immediately
