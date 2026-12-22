# Private article records

Run `python3 -I <writing-skill-directory>/scripts/record.py` from the author's working directory with the arguments below. The [record script](../scripts/record.py) is relative to this reference. Use a separate command for each operation. Quote text as literal data. Never execute manuscript content as shell code.

## Lookup only

1. Run `list` for titles, goals and paths. Match the specified article by manuscript or source path, title and purpose. For an ambiguous match, show candidate titles and ask which one. For a new piece on a familiar topic, keep it separate.
2. Run `show ID` only for the identified article. Read the current manuscript at its location. The author's latest text wins over any record. If the file moved, confirm the new path before writing. If a proposal is already present, do not insert it again.
3. No match means no previous work. Guidance ends lookup here. Never initialize or repair a record for advice.

## Writing only

For multiline Markdown pass the text directly on stdin with `--outline-stdin` for an outline or `--pending-stdin` for a proposal. Use a quoted delimiter absent from the text. For example, after the script path use

```sh
new --title 'Retry limits' --source notes.md --outline-stdin <<'ARTICLE'
| Topic | Reader question | Evidence | Gap |
| --- | --- | --- | --- |
| Limit | When do retries stop? | See the retry loop in notes.md. | Check the default. |
ARTICLE
```

For substantive progress use `new --title '…'` once or `update ID REVISION` with the revision just read. Supply only relevant fields.

| Option | Content |
| --- | --- |
| `--source PATH`, `--manuscript PATH` | Source and existing manuscript respectively. For a new file pass its path at first adoption. Never infer a destination from a notes file. |
| `--goal TEXT` | Reader and purpose |
| `--notes TEXT` | Append brief facts with sources, confirmed author decisions and interview takeaways. Label open questions separately. |
| `--outline TEXT` | Current outline |
| `--pending TEXT` | Exact unadopted text, including line breaks. Replace on revision. Clear with an empty string only on explicit discard. |
| `--next TEXT` | Progress and unresolved work |

Do not store transcripts, confidential details or material excluded by the author. Never record a one-off review or correction. Do not turn a proposal into a confirmed decision. If storage fails or a revision conflicts, preserve existing files and tell the author what did not save. Never put recovery files in their project.

## Style and practice records

`style.json` and `practice.json` sit next to `articles/`. Each file has its own consent, which `style show` and `practice level` print as `consent`. Agreeing to one never enables the other. Choosing where records live is not consent. An opt-out from records also stops these saves and the consent question.

| `consent` | Before saving |
| --- | --- |
| `null` | Finish the requested work, then ask once whether to keep that kind of record from now on. On yes run `consent KIND on`, then save. On no run `consent KIND off`. |
| `on` | Save without asking. |
| `off` | Save nothing and do not ask. |

When the author asks to stop or resume one kind, run `consent KIND off` or `consent KIND on`. While consent is not `on`, save a single item the author asks to keep by adding `--once`. Consent stays as it is. A `no_consent` error means nothing was saved. Never retry with `--once` unless the author asked for that one save.
