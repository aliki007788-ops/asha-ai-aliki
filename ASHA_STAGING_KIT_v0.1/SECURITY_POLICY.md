# SECURITY POLICY — ASHA Staging

## Repository

- Keep the repository Private while the project contains internal design, conversation archives or non-public code.
- Review collaborators and access tokens regularly.
- Enable Secret Scanning / Push Protection if available for the repository/account.
- Never bypass a detected secret without first proving it is a false positive.

## Never commit

- API keys, OAuth tokens, GitHub PATs, SSH private keys, passwords, cookies or session tokens.
- `.env` files containing real values.
- Personal or customer data, private correspondence or unredacted documents.
- Live SQLite databases, database WAL/SHM files or raw database dumps.
- Model weights, caches, virtual environments, compiled binaries or temporary exports unless a reviewed release process explicitly requires them.

## Conversation archive hygiene

Before committing a transcript:
1. Remove credentials, tokens and authentication links.
2. Remove personal identifiers and unrelated third-party private information.
3. Remove customer documents and confidential attachments.
4. Mark redactions as `[REDACTED]`; do not silently change technical findings.
5. Prefer a decision-focused summary when the raw transcript is not needed.

## Memory and deletion

A conversation archive in Git is versioned. Deleting a file in a later commit does not erase previous commits. Do not commit personal memory data or user database contents. If sensitive data is accidentally committed, remove it from history and rotate/revoke exposed credentials; simply deleting the latest file is insufficient.

## Runtime sandboxing

All tools/skills must default to deny, receive least-privilege grants, validate paths after canonicalization, and execute in a sandbox whose filesystem and network permissions match the granted capability. Documentation alone is not proof of enforcement; tests are required.
