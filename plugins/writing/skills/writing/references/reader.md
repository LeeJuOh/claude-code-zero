# Have a fresh reader read the article

A reader is a subagent started with this tool's own subagent feature on the model this conversation uses. A subagent that inherits this conversation is not a reader. Never start one by running another program. Give any name or label the tool asks for without naming the topic. Send each message below exactly as written with only its placeholders filled in. Never add the conversation, article record, sources, goal, the author's explanations, earlier findings or the reason for a fix.

1. If the text exists only in chat, save an exact copy to a new temporary file outside the author's project. A copy that cannot be saved or opened counts as a reader that cannot start.
2. Start a reader with the first message. Wait for its answer. Keep its one-sentence reading word for word.
3. Only then write three to five open questions the intended reader would bring. Never put an answer, a guess to confirm or a fact the manuscript does not state in a question. Send the second message to the same reader if the tool can continue it. Otherwise start a new reader with only the second message.
4. Check each stuck place and each answer against the manuscript and sources. A stuck place stands when the manuscript alone does not give what the reader needed, even if the author or the sources do. If the sources contradict a reader's claim about a fact, say so instead of passing it on as a problem.
5. Report the reader's one-sentence reading first, quoted as given, even when the reader found no problem. Then give each finding with its place and what needs clarification. After a review-only request, leave the manuscript untouched and stop.
6. If fixes were requested too, check and save them by [Polish](edit.md). A request to fix what stopped the reader permits clarifying those places with facts the sources or the author state, never with a reader's guess. That request approves a flagged pair only when its flag comes from such an added fact. If neither states the missing fact, leave the place and report it. If a fix changed a stuck place, repeat steps 2 to 5 once on the revised file with a new reader and the same questions. Change nothing after that reading. If a problem remains, tell the author and stop. A typo-only fix gets no second reader.

If a reader cannot start, fails or is denied, do that step yourself using only what the manuscript states. Say plainly that an independent reader did not read it. Never present your own check as a reader's reaction. Never ask the author to open a new conversation. After a denial, start no other reader. Continue with the next step.

## First message

```text
Read only the file at <absolute manuscript path>. Open no other file or page, and change nothing. Answer in the language of the file, in two parts.
1. The main point of the text, in one sentence.
2. Each place where you got stuck, such as an unclear sentence, a missing step or something the text assumes you know. Quote the words and say what stopped you. If nothing stopped you, say so.
```

## Second message

```text
Answer each question below from the file at <absolute manuscript path> alone. Open no other file or page, and change nothing. Answer in the language of the file. For each question, give your answer and quote the words it rests on. If the file does not answer a question, say so.

<questions, one per line>
```
