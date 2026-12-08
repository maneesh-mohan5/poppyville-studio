# YouTube Video Archive Specification

This archive stores production evidence and release-ready episode packages. It is not itself a publishing system.

## Recommended layout

```text
archive/
  README.md
  episodes/
    PV-001/
      episode.json
      script.md
      captions/
        en.srt
      storyboard/
        shots.json
      assets/
        manifest.json
      audio/
        README.md
      renders/
        README.md
      qc/
        report.json
      release/
        metadata.json
        thumbnail/
          README.md
        rights/
          README.md
      approvals/
        README.md
      upload/
        README.md
```

## Archive rules

- Use stable episode IDs (PV-001, PV-002, ...); never reuse an ID.
- Keep source scripts and generated deliverables separate.
- Store a manifest with filename, media type, byte size, SHA-256, creation time and source/provider reference.
- Keep large binary video/audio/image assets out of ordinary Git history. Store them in approved object storage or a dedicated media archive, then keep metadata and checksums in Git.
- Never commit API keys, OAuth tokens, Google client secrets, account cookies or personal data.
- Store only assets with documented ownership or licence.
- Keep rejected and superseded versions clearly labelled; never silently replace a previously approved release master.
- The approved release master is immutable. Any edit creates a new revision and requires fresh review and approval.

## Git tracking policy

Track in Git:
- Scripts, JSON metadata, captions, storyboards, manifests, QC reports, approval records and rights records.

Do not track by default:
- MP4/MOV masters, raw provider downloads, WAV/MP3 masters, large image sequences, temporary renders or caches.

## YouTube metadata record

Each release metadata record should include:
- episode_id and revision
- title and description
- language
- tags/keywords
- thumbnail reference
- made_for_kids: true (subject to final channel configuration verification)
- privacy_status: private by default
- intended_publish_action: none unless explicitly approved
- owner approval reference and timestamp
- upload video ID and verified URL only after a successful upload

No upload or public release is authorized by the existence of this archive.
