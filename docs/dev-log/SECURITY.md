# AeroSync AI Security Plan

Security is a core requirement because AeroSync handles fitness activity data and OAuth credentials.

## Current Security Controls

- API credentials are stored outside source code.
- Runtime secrets are loaded through environment variables / `.env` on the development server.
- `.gitignore` excludes `.env`, database files, virtual environments, logs, and token-related files.
- Personal SQLite databases must not be committed to GitHub.
- The Gemini API key and Strava credentials should never appear in source code, documentation, screenshots, or commit history.

## Credential Hygiene

If a secret is accidentally exposed in a terminal recording, screenshot, GitHub commit, or chat transcript, treat it as compromised and rotate it immediately.

For Strava, rotate the client secret or relevant token when exposure occurs. For Gemini, revoke or rotate the affected API key.

## Current Security Limitations

The MVP is not yet a production multi-user service.

It currently lacks:

- User authentication
- Per-user authorization
- Encrypted credential storage
- Production secret-management infrastructure
- Rate limiting
- Audit logging
- Formal data-deletion workflows
- Multi-tenant database isolation
- Production-grade webhook verification and replay protection

These must be addressed before accepting real customer data.

## Future Requirements

A production deployment should include:

- Secure OAuth token storage
- Encryption at rest where appropriate
- HTTPS everywhere
- Strong authentication and authorization
- Per-user data isolation
- Rate limiting and abuse protection
- Input validation
- Webhook signature/verification handling according to each provider's requirements
- Database backups and tested recovery procedures
- Data export and deletion capabilities
- Security logging without logging sensitive credentials

## Privacy Principle

Fitness data belongs to the athlete.

AeroSync should minimize data collection, avoid unnecessary sharing, and never treat personal fitness information as a commodity.

## Public Repository Rule

Never commit:

```text
.env
*.db
refresh tokens
API keys
client secrets
personal fitness exports
private customer data
```

The public repository should contain code, documentation, tests, and sanitized example data only.
