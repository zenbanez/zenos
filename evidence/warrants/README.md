# Warrant Trails

ZenOS implements the open **Warrants `v0.3` specification** (`https://github.com/zenbanez/warrants`).

Each issuer owns its append-only files. Start each new independent work stream
in its own segment, with a fresh random 12-character lowercase hex suffix:

`evidence/warrants/<issuer>/YYYY/MM/WS-XXXX-D-NNN-<12-hex>.jsonl`

Never share a segment between concurrent writers. Existing monthly
`evidence/warrants/<issuer>/YYYY/MM.jsonl` trails remain valid in place. Do not
move, rewrite, or delete them. Follow parent IDs across the issuer's files,
not by filename order. A segment name or parent link does not grant authority.

Minimum fields are `version`, `warrant_id`, `agent`, `action`, `target`,
`content_hash`, `from`, and `issued_at`. IDs use random suffixes. A root
commission warrant has `from: null` and binds its content hash to the exact
governing intent bytes.

Never copy a warrant trail from another house. New instances create their own
roots and relationships.
