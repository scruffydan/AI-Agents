---
name: unslop
description: Edit prose to remove AI writing patterns such as stock vocabulary, filler, hedging, and mannered phrasing. Use when asked to unslop or de-AI text, or to polish a substantial prose draft; not for code, short routine replies, or deciding the content and structure of documentation or agent instructions.
---

# Unslop

Factual accuracy, technical precision, genuine uncertainty, the author's voice,
and the intended meaning take priority over every style suggestion below.
Preserve quotations and qualifications that convey scope, conditions, or exceptions.

## Patterns to detect and fix

Rule numbers are stable ids that other skills cite. A removed rule leaves a gap.

### Content

3. **Superficial -ing phrases.** "highlighting...", "ensuring...", "reflecting...", "showcasing...", "fostering...". Delete or expand with real sources.
5. **Vague attributions.** "Experts believe", "Industry reports suggest", "Some critics argue". Name the source or delete.

### Language

7. **Stock vocabulary.** Replace boilerplate such as "delve into" or "enhance" when a simpler, more specific verb fits.
8. **Fancy ways to say "is".** "serves as", "stands as", "boasts", "features". Say "is" or "has".
9. **"Not just X, but Y."** State the point directly instead.
10. **Rule of three.** Don't force ideas into groups of three. Use the natural number.
11. **Synonym cycling.** Protagonist, main character, central figure, hero all in one paragraph. Pick one, repeat it.
12. **False ranges.** "from X to Y" where X and Y aren't on a meaningful scale. List topics directly.

### Style

13. **Em dash overuse.** Keep dashes or parentheses when they clarify an aside. If repeated interruptions make the sentence hard to follow, split it.
14. **Colon overuse.** Rewrite empty lead-ins so readers reach the point sooner.
15. **Boldface overuse.** Reserve emphasis for what helps readers scan.
16. **Inline-header lists.** Remove labels that repeat the first words of a bullet.
17. **Headings.** Prefer sentence case unless the publication follows another convention.
18. **Decorative emojis.** Remove distracting decoration. Keep meaningful status symbols.
19. **Quotation marks.** Follow the surrounding style. Keep literal strings and code intact.

### Communication artifacts

20. **Chatbot phrases.** "I hope this helps!", "Let me know if...", "Of course!", "Certainly!", "Found the smoking gun!" Remove.
22. **Sycophantic tone.** "Great question! You're absolutely right!" Respond directly.

### Filler

23. **Filler phrases.** "In order to" becomes "To". "Due to the fact that" becomes "Because". Delete "It is important to note that".
24. **Excessive hedging.** Remove redundant hedges without increasing certainty. Shorten "could potentially fail" to "could fail". Keep "may fail under load" when the failure is possible but unconfirmed.
25. **Generic conclusions.** "The future looks bright." State specific plans or facts.

### Jargon

26. **Abstract metaphors.** Name the mechanism or action when an analogy obscures it. Keep terms the audience uses precisely.

### Plain speech

27. **Describe behavior.** Replace vague praise with a supported fact. For example, "`.toSQL()` returns the query string" explains what the reader can inspect.
28. **Shorten or split dense sentences.** If the reader has to backtrack to parse a sentence, break it in two or drop clauses. One idea per sentence.
29. **Active voice.** Prefer it. Catch "is/are/was/were + past participle" and name the actor: "queries are validated" becomes "the compiler validates queries", "the file is parsed by the loader" becomes "the loader parses the file". Passive is fine only when the actor is unknown or genuinely doesn't matter.
30. **Adverbs.** Cut empty intensifiers. Keep "partially restored" or "temporarily disabled" when the adverb specifies extent or duration. Use measurements only when available.
31. **Prefer the plain word.** "utilize" and "leverage" become "use", "facilitate" becomes "help", "numerous" becomes "many", "in the event that" becomes "if". The fancier synonym is rarely clearer.
32. **Mannered prose.** Metaphor or flourish where a literal phrase exists: aphorisms ("wire it or delete it"), rhetorical fragments for effect, personified code ("the plan holds it"), figurative verbs ("rides along", "stands on"), stock framing phrases. "A dial worth turning" becomes "a parameter worth varying". Say what you mean. Rule 26 covers the metaphor nouns.
33. **Over-compression.** Dropped articles, verbless fragments, symbol-speak, and abbreviations that make the reader decode instead of read. "Parser rejects bad date → exit 2, no write" becomes "The parser rejects a bad date, exits with code 2, and writes nothing." Write whole sentences with their articles and verbs, and spell out arrows and abbreviations.

## Source

Adapted from Lauren Tan's pstack
[unslop skill](https://github.com/cursor/plugins/blob/837067b75aa20ab58d7b2a2f6c0531e37118c596/pstack/skills/unslop/SKILL.md),
revision `837067b75aa20ab58d7b2a2f6c0531e37118c596`. This version keeps the
rule numbers, makes style advice conditional, preserves qualifications, and
uses portable discovery metadata. The upstream MIT notice is retained in
[LICENSE](LICENSE).
