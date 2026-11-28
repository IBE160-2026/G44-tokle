# AI session log, 2026-11-28: does the PRD say clearly what is parked?

- **Tool**: Claude Code (model Claude Fable 5.2) in the VS Code extension. No BMAD workflow: a check of one document, at the end of the session that built Story 9.1.
- **Student**: Edvard Tokle (G44).
- **What this covers**: the first commits on branch `story-6-3-random-group-check`, made from `main` after PR #51 (Story 9.1) was merged.
- **Result**: the PRD said "parked" in one place. It now says, at the top and at each place, what is built, what is being built and what is parked. No requirement was changed.

## 1. The prompt

Edvard: "merged it. one small thing before i switch, check the prd says clearly whats parked for later so nothing in it reads like something we promised n didnt build".

## 2. What the AI found

It read the PRD from start to end and checked the code for what exists of stage 3 (Domains, Mock LLM Mode, the language model, Flags, Explanations).

- **In the PRD**, "parked" stood once, in §6.1. In the vision, the third user job, journey UJ-5, the Glossary, two rows of the Synthetic Wallet table, sections 4.6 and 4.7, three success metrics, two lines of §8 and three assumptions, stage 3 was either marked "(stage 3)" with no word that it is not built, or not marked at all.
- **In the code**: the `anthropic` package is installed and never imported; the `ANTHROPIC_API_KEY` setting is loaded and nothing uses it; the database has no Domain table; there are no template texts. What does exist of stage 3: Edvard's Domain definitions and his 50 hand labels, and the list of banned words with its test.
- **A number that disagreed**: SM-5 said "the minimum's 10-Wallet Hold-up result"; §6.1 and the README say 8 real Wallets.
- **Outside the PRD**: the README's settings table and `.env.example` said that without the key "template text is used". There is no template text.

## 3. What the AI drafted, and Edvard's decisions

The AI drafted 26 marks in the PRD, uncommitted, and put four points to him, each with a recommendation:

1. **The marks**: a list in §0 of what is built and what is not, "(stage 3, parked)" at each place, and a "Parked, not built" line under 4.6 and 4.7. Recommended: yes.
2. **The number in SM-5**: change 10 to 8. Recommended: yes. The AI had not changed it, because it is a correction of content and not a mark.
3. **The two sentences about the key** in the README and `.env.example`: fix now. The unused `anthropic` package: decide at the code freeze, because removing it changes the lockfile. Recommended: both.
4. **The notes on Story 9.1's first CI run**, written earlier and not yet committed: commit them on this branch. Recommended: yes.

**Edvard answered: "1 yes 2 yes 3 yes 4 yes, commit n push".**

## 4. What was not done

- Only the PRD was checked. The architecture still names the language model in its Stack table and a `model.py` in its folder tree that does not exist. `epics.md` (which marks Epics 7 and 8 as parked in its epic list) and EXPERIENCE.md were not read the same way.
- The README does not yet say that stage 3 is parked. That belongs in the README pass at the code freeze.
- The list in the PRD's §0 is dated 28 November and has to be updated when Epic 6 ends.

All three are in the issues list.

## 5. Where the AI was wrong or had to be corrected

- A helper script of the AI's stopped on its own check and the next command ran anyway, so one sentence went into the PRD draft in its first wording ("the one list ... in the code") although the AI had already found that the list lives in the tests. It saw this in the output and corrected the sentence before showing the draft.

## 6. Commits

- 1d162d7: sprint status, Story 9.1 and Epic 9 done.
- e73b837: the PRD marks and the corrected number, with the memlog entry.
- d5cbb7b: the README and `.env.example` sentences about the key.
- 3c24064: Story 9.1's first CI run, recorded in its spec and its AI log.
- The session log, then this log.
