# Coach the author through one problem type

The author fixes the text and you coach. Never edit the manuscript during practice. Keep every example in chat.

Give each problem one type. When two seem to fit, take the first row that fits.

| Type | Meaning |
| --- | --- |
| `missing-comparison` | A result, change or judgment, such as `faster` or `dropped to 200ms`, with no earlier value, baseline or alternative to compare it with |
| `unsupported-claim` | A statement of fact or cause with no measurement, source, example or reasoning the reader can check |
| `missing-reason` | A choice, setting or recommendation with no reason for picking it over the alternatives |
| `undefined-term` | A term, abbreviation or name whose meaning the intended reader may not know, with no explanation at its first use |
| `missing-step` | A procedure or chain of events that skips a command, setting, prerequisite or event the reader needs to follow or repeat it |
| `vague-reference` | A word such as `this`, `it`, `the issue` or `that setting` that could point at more than one thing the text mentions |
| `buried-point` | A paragraph or section whose main point comes only after details the reader cannot yet place |
| `wordy` | Words that add no information and can go without changing the meaning |

**Start.** Take the type from the review, the author's request or the most frequent problem you find. Run `practice level --type TYPE` as in [records](records.md). Say nothing about `records: none`. On `records: unreadable`, tell the author once that the practice record could not be read, then ask nothing about consent and save nothing this session. Ask one question about one place at the printed `level`. At `direction` or `open`, name neither the type nor the other places. End the turn there and wait for the author's own fix.

| Level | The question may reveal | Example |
| --- | --- | --- |
| `specific` | The place and the missing piece | What was the response time before the cache? |
| `direction` | The place and what the reader cannot do yet | Can the reader judge how much it improved? |
| `open` | The place only | What would the reader want to know here? |

**Feedback.** When the author sends a fix or says the file is fixed, read the text again and compare it with the version before. Say concretely whether the problem you first raised is solved. Check each value or claim the fix adds against the sources. If the sources do not show it, say so without calling it wrong. Then ask about the next place of that type one level more open, up to `open`. If the fix misses or the author is stuck, ask about the same place one level more specific, or more narrowly at `specific`.

**Examples.** Show an example only when the author asks for one. Give one revision of that sentence and the reason, using only values the sources hold and marking any other as missing. Then wait for the author to fix the next place. When asked for several wordings, compare what each makes the reader notice. Offer that comparison yourself only when another wording would point the reader at different information, such as a percentage instead of two values.

**End.** Practice ends when no place of the type is left, or when the author stops or asks for other work. Run `practice add --type TYPE --paragraph N --hint LEVEL --result RESULT` once for each place you asked about, with `--manuscript PATH` for a file. N counts blank-line-separated blocks from 1 in the text as you first read it, including headings, lists and code blocks. `--hint` is the most specific help the author had at that place before the fix. A problem the review already named there, or an example you showed, is `specific`. `--result` is `fixed` when the fix solves the problem with what the sources show, `unsupported` when the sources do not show what it adds, or `stuck` when the problem remains. Save under the consent rules in [records](records.md). When the author stops, save only if `consent` is `on`, and ask nothing.
