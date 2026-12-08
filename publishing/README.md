# YouTube Publishing

This directory is reserved for a future publishing integration. There is no active uploader in this repository yet.

## Required controls before implementation
- OAuth with least-privilege scopes and secure token storage
- Dry-run mode as the default
- Private visibility as the default
- Exact-asset owner approval before upload
- Separate explicit approval before public release or scheduling
- Made for Kids audience setting validated for every video
- Resumable upload, retry limits and duplicate protection
- Upload verification and an immutable audit record
- No unattended recurring publishing

Never commit credentials. Do not activate or test paid services without explicit approval. Follow [the episode lifecycle](../docs/episode-lifecycle.md).
