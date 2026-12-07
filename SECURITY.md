# Security Posture

## Reporting

Report suspected vulnerabilities privately via GitHub Private Security Advisories
on this repository or directly to the steward at `zen@banezglobal.com`. Do not
open a public issue containing exploit details, credentials, or personal data.

## Repository rules

- No secrets, `.env` files, keyrings, databases, dumps, backups, or volumes;
- No real client or constituent data;
- Pull-request workflows use read-only contents permission and never
  `pull_request_target`;
- Fork contributions receive no repository secrets;
- Default-branch merge remains a human-steward judgment; and
- Security controls for an instantiated house or deployed system are local
  responsibilities and must be reviewed before real sensitive data enters.

The clean seed is not a turnkey production security boundary. Access control,
key custody, backup/restore, audit/correction, retention, incident response,
and operator responsibility belong to each deployment.
