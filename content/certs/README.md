# Certificate bunches

Each subfolder is one showcase category. Add certificate records as numbered
`*.json` files; the build script turns them into `src/data/certs.ts`.

## Collapse a bunch behind one master certificate

Add a `_bundle.json` file to the category folder:

```json
{
  "id": "datacamp-github-foundations",
  "label": "GitHub Foundations Track",
  "master": "GitHub-Foundations.pdf"
}
```

- `id` — stable identifier for the bundle (must be unique).
- `label` — text shown under the "View more" tile.
- `master` — the certificate `file` that represents the bunch. It must match
  the `file` value in one of the folder's `*.json` records exactly.

With a bundle file present, the showcase renders only the master certificate
plus a "View more" tile. Clicking the tile reveals the rest of the folder; the
master is always shown first. Folders without `_bundle.json` keep the normal
one-card-per-certificate layout.

To add another bunch later, create a new numbered category folder, add its
certificate JSONs and assets, then drop in a `_bundle.json` naming its master.
No component code changes are needed. If the master file is missing from the
folder, the build warns and falls back to the first certificate.
