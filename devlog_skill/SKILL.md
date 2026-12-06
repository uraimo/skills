---
name: devlog
description: Create and maintain compact development narratives for senior professionals, covering milestones, technical investigations, research, product and design reasoning, engineering decisions, and the practical use of AI. Use for developer logs and development retrospectives rather than changelogs or release notes.
---

# Development log

Write a selective account of how a project is taking shape: what mattered, what was investigated, what changed the team's understanding, and why a direction was chosen. The reader is an experienced professional seeking transferable engineering insights and practical lessons about building with AI. Assume professional fluency, but explain unfamiliar domain concepts briefly.

Write clear development-document prose that can be used nearly verbatim as a development blog post. Use a factual, restrained account of work, expected outcomes, observations, limitations and next steps. Avoid marketing copy, grandiose descriptions, dramatic openings, sales language, and claims that try to elevate routine work. The devlog itself is the article, not an outline, internal report, or collection of notes awaiting an editorial rewrite. Provide enough project context for readers unfamiliar with the development conversations, a clear opening, coherent transitions, descriptive headings, and integrated references and media captions. Maintain the single evolving document and its dated milestones and topic sections, while making the reading experience feel like a cohesive article. Keep drafting commentary, evidence gaps, and questions for the author outside the publishable text. Adapting to a publishing platform should require only light formatting and media placement, not substantial rewriting.

This skill is reusable across projects. Keep its instructions and examples project-independent. Use a neutral narrative voice and maintain one evolving document. Its remaining editorial conventions are an initial draft to refine through user feedback; do not treat unspecified length or publishing format as settled preferences.

## Invocation and development overhead

Generate retrospective entries only on request, using existing evidence. Do not start background devlog work, capture ongoing development notes, or introduce logging hooks, recurring summaries, or media capture into ordinary development unless the user explicitly authorizes it. A request for a retrospective does not authorize future note capture. Keep development-time capture optional: its effect on development performance remains a user concern, not a settled tradeoff.

## Gather the story and its evidence

Use available development conversations, experiment notes, research references, design documents, test artifacts, and repository history. Commit history can establish changes and chronology; it cannot establish unrecorded motivations, alternatives, or AI involvement.

Select material for its significance: a consequential decision, surprising result, useful failure, changed assumption, reusable method, or meaningful capability milestone. Omit routine edits and exhaustive activity inventories.

Include product and design reasoning alongside technical research: intended user experience, scope choices, usability, aesthetics, and deliberate omissions. Explain the need or constraint, alternatives actually considered, evidence or judgment behind the choice, and its consequences. Distinguish observed user feedback from design hypotheses or subjective preference. Connect these decisions to implementation where useful without reducing them to code changes.

For each selected investigation, establish the problem and constraints, approaches actually considered, evidence obtained, conclusion, and remaining uncertainty. Distinguish an option discussed from one prototyped or measured. Do not invent a tidy sequence of experiments, precise dates, measurements, sources, or rationale. Ask focused questions where missing context materially affects the story; otherwise mark the gap in working notes and qualify or omit the claim in public prose.

During a requested retrospective, assemble lightweight evidence notes as needed: event date or interval, topic, finding or decision, supporting artifact/source, and unresolved questions. Keep these notes separate from publishable prose. Include all research found in the available development record, with its disposition; give the public narrative selective emphasis rather than equal space to every source. Do not claim this inventory is complete when records are incomplete. Capture notes during development only within explicitly authorized scope.

## Connect time and topics

Maintain one evolving devlog document with two complementary ways to read the same development story. Add dated entries and update topic sections within it, using internal links rather than splitting the narrative into separate posts or topic articles. Media and supporting evidence may live in companion files.

- **Dated milestones:** A chronological sequence showing meaningful changes in capability or understanding, the decisions behind them, and what became possible next. Use verified dates or date ranges; distinguish development dates from publication dates. Link to the relevant topic section instead of repeating its explanation.
- **Topic investigations:** Focused sections following a development area across milestones. Explain the initial question, relevant constraints, alternatives and experiments, findings, current decision, and transferable lesson. Include dates or milestone links so the investigation remains anchored in development progress.

Start a dated entry with a brief orientation to the period's most consequential progress. End with concrete unresolved questions or next investigations when useful. Do not force every topic into identical headings or require a section without substantive material. Keep established decisions dated; when later evidence reverses one, record the change rather than silently rewriting history.

Read [references/editorial-guide.md](references/editorial-guide.md) when drafting or revising technical explanations, research summaries, and visual evidence.

## Explain development with AI

Weave AI into the decisions and investigations where it actually influenced the work. Explain the task delegated, the context and constraints supplied, the useful output or failure, the evaluation method, and the human judgment that determined what to keep or change. Surface reusable practices such as constraining an experiment, building a comparison harness, or checking a plausible explanation against measurements.

Distinguish AI proposals from verified findings and human decisions. Include model/tool versions or short prompt excerpts only when they materially explain the result or help reproduce the method. Avoid transcript dumps, repeated statements that AI wrote code, promotional language, and unsupported claims of time saved or productivity gains. Failed suggestions are valuable when they reveal a limitation or improve the workflow.

Exclude AI cost accounting, token or usage budgets, development duration, and time-saved or productivity comparisons from the devlog. These snapshots age quickly as models and pricing change and are outside the intended editorial scope. Preserve milestone dates for chronology and technical runtime measurements when they explain system behavior; these are distinct from development effort. Explain abandoned approaches through their relevant product, design, or engineering tradeoffs without adding cost or effort reporting.

## Research and publication

For research used in the work, link the actual paper, documentation, implementation, or other source near the relevant claim. Briefly explain the concept, what was taken from it, how it was adapted, and any limitation that affected the decision. Mention rejected research briefly when the reason is informative; retain the rest in compact research notes or a reference index. Never imply an unread source was investigated.

Draft in **Markdown only** (for example `DEVLOG.md` plus companion media files) unless the user explicitly asks for another format. Do not create or maintain a parallel rendered HTML version. Preparing a devlog does not itself request external publication. Publish only when the user requests it and identifies a destination. Do not include private conversation text, credentials, or confidential artifacts in public copy.

Before delivery, check that the piece explains decisions rather than listing changes; dates and evidence support its claims; research is connected to actual use; AI's contribution is concrete; milestones and topics link without duplication; and the prose stays compact. Separate missing evidence or editorial questions from the publishable draft.
