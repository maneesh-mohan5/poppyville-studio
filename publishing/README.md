# YouTube Publishing

This directory will contain the metadata updater, upload client, validation rules and immutable upload records. The goal is a reliable automated workflow for preparing and transferring approved Poppyville videos—not unattended public publishing.

## Planned capabilities
- Generate titles, descriptions, tags, thumbnails and captions from the approved script and final master.
- Update metadata on existing channel videos when explicitly requested.
- Dry-run metadata and upload operations before external changes.
- Upload the exact approved asset through the official YouTube Data API.
- Private visibility by default; verify processing and the audience setting (not Made for Kids).
- Duplicate protection, resumable upload, bounded retries, structured logs and audit records.
- Separate public-release/scheduling approval from private upload approval.

## Approval boundary
Automation may prepare and validate metadata. It must not upload, schedule, change visibility or publish until the owner explicitly approves the exact final file and requested action. Approval of one file does not approve a later revision or another destination.

## Implementation prerequisites
- Complete source-tree import and baseline verification.
- Confirm channel/account ownership and OAuth setup.
- Review YouTube API quota and policy requirements.
- Define token storage outside Git.
- Implement tests with mocked API responses before live calls.
- Start with dry-run. No live upload until explicitly approved.

No credentials, OAuth tokens or private channel data may be committed. No paid services or spending without explicit approval.
