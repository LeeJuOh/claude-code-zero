# Use the author's style records

Run each command below as in [records](records.md).

**Before composing.** Before drafting, co-writing or polishing, run `style show`. Apply each entry in `rules` whose `scope` covers this article to the text you write or already change. The current request and the author's manuscript win over a rule. A rule never makes an accurate, natural sentence a defect. Observations are never rules. Say nothing about an empty record. On `records: unreadable`, tell the author once that the style record could not be read. Continue without rules and save no observation.

**Observe.** In an article with an article record, a style change the author makes by hand or asks for is an observation. A factual correction is not. Reuse a `kind` from the latest `style show` when it names the same change. Otherwise make a short slug such as `short-intro`. Save it with `style observe --article ID --kind KIND --note 'what changed'` under the consent rules in [records](records.md). Keep the note to a few words and never copy a manuscript sentence.

**Finished article.** When the author says an article with a record is finished, run `style show --article ID`. After the review report, propose once that the kinds in `repeated` become rules, and ask where each should apply. Only after the author approves, run `style rule --text 'rule' --scope 'where it applies' --kind KIND`.

**Stated preference.** When the author states a preference for future writing, such as keeping blog intros short, run `style rule` at once. Use the author's scope, or `all articles` if they named none. Add `--kind` when the preference matches an observed kind. The author's words are the permission for a rule, so leave consent unchanged.
