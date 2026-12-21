# Check the original before changing anything

Read the [language guidance](language.md). Compare the requested passage with its sources. For proposed edits, judge each pair against its original. Accept identical text and faithful simplifications.

**Review only.** Point to the specific problem, why the reader might stumble, and what needs clarification. An ambiguous claim is not necessarily false. Stay within the supplied evidence. Do not supply a substitute sentence, code patch or rewritten paragraph unless requested. Leave files alone.

**Polish.** First identify an actual sentence defect. If the text is accurate and natural, say so briefly and stop. Even a one-sentence document can be complete. Fix typos, grammar, redundancy and awkward transitions in the requested range.

The manuscript is the author's account. A fact absent from the notes may still be true. Changing an absolute claim to a relative one, narrowing a claim to the available evidence, or turning a possibility into a past event changes meaning. Keep those claims exactly as written and report gaps separately. Only explicit authorization permits changes of meaning or structure.

Before saving an edit or accepting a proposed change involving quantities, identifiers, code or conditions, run `python3 -I <writing-skill-directory>/scripts/check.py 'original' 'revision'` from the current directory. For multiple pairs, append each pair to that same command. It prints one JSON line per pair. Quote each argument as literal data. Inspect flagged changes in order. Even without a flag, check which time and subject each value describes and whether the conditions still hold. Keep the original if uncertain.

For pasted text, return the revision in chat. Save a named file only by adding `--save 'path'` before the pairs in that command, never by editing the file. Copy each original exactly from the file, with enough text to occur once. Act on each line's `result`. On `changed`, read the passage again. If the author edited it, keep their version and suggest any remaining fix separately. If the original repeats or overlaps another pair, rerun with a longer original or one merged pair. On `flagged`, the file keeps the original, so report the change and ask. After the author approves, rerun the identical command with `--approve N` added, N being the pair's position. On `already`, say nothing changed. Reply in the language of the author's request, not the language of the command output. Show the revision first, then only useful before-and-after examples with brief reasons. Skip explanations for typos.
