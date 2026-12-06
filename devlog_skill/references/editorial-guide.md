# Editorial guide

## Technical storytelling

Lead with the engineering question and the constraint that makes it interesting. Give the reader a small system map before examining a mechanism. Follow one concrete path through the system so relationships are visible without cataloguing every component.

Use selective implementation detail to explain cause and effect. A small data layout, diagram, or algorithm sketch earns its place when it explains a tradeoff. Numbers need interpretation: what resource dominates, what the baseline was, and why the difference matters. Connect local optimizations to architectural and production consequences. Distinguish observation from hypothesis, including where investigation stopped.

Organize progress around obstacles and changed understanding. Show what an earlier approach assumed, which evidence challenged it, and how the next approach responds. Explain external dependencies when they constrain a decision. Separate a successful demonstration from readiness for routine use; state what still prevents adoption. Include unexpected regressions when they reveal why a theoretically attractive approach failed in practice.

Use a neutral narrative voice rather than first-person singular or plural. Identify the developer, team, or AI system when attribution matters; neutrality should not obscure who proposed, tested, or decided something. Use calm, precise prose. Prefer descriptive headings and restrained enthusiasm to jokes, pop-culture references, rhetorical suspense, or celebratory claims. Preserve the technical substance while removing conversational padding.

## Compactness without superficiality

Compose the document as a development record readable by an external professional audience. Use direct descriptions of what was attempted, why, the expected result and what was observed. Avoid promotional framing, atmospheric scene-setting, grandiose claims and dramatic conclusions. Establish what the project is trying to achieve and why the selected developments matter without assuming access to internal discussions. Connect milestones and investigations with narrative transitions; use lists and tables only where they improve comparison or scanning. Avoid status-report boilerplate, editorial instructions, and unexplained references to prior chats. Each requested update should integrate into the existing article rather than simply append raw session summaries.

Give each paragraph one explanatory job. A topic generally needs a few focused paragraphs, not a paper-length treatment. Let significance determine depth; do not impose an arbitrary word count before the user settles the desired reading time.

Introduce specialized concepts in one or two sentences at the point of use, then connect them immediately to the decision. Link to deeper research rather than reproducing its derivation. Avoid basic programming tutorials, file-by-file descriptions, inventories of minor fixes, and code excerpts that merely prove work happened.

An alternative deserves space when its tradeoff helps the reader understand the choice. State why it was attractive, what was learned about it, and why it was retained, rejected, or deferred. Do not manufacture competing options to fill a template.

## Visuals as evidence

Favor screenshots for most visual evidence. Use architecture diagrams for relationships, harness screenshots for experimental setup, and comparable plots or images for outcomes. Add short, focused videos when motion or behavior over time is essential: demonstrating an interaction, explaining an animation, exposing a transient bug, or comparing successive implementations within a topic investigation. An audio judgment may require paired recordings rather than a screenshot. Keep comparison conditions consistent and disclose material differences.

Use video sparingly. Prefer a short clip of roughly 5–15 seconds that demonstrates one specific point; extend it only when the behavior genuinely needs more time. Avoid long walkthroughs, redundant clips, and multiple videos where a screenshot sequence communicates the same finding.

For implementation comparisons, label each variant with its date or milestone and approach, and explain what changed and what to watch. Prefer matched scenes or inputs so differences are interpretable. Supply a representative still and concise caption for video so the surrounding argument remains understandable without playback. Use existing artifacts where available; capture additional media during requested devlog work when feasible and within scope, without turning this into automatic recording during development. Never present a reconstructed run as historical footage.

Caption an artifact with what to inspect, the relevant conditions, and the conclusion it supports. Link it to its dated investigation. A diagram reconstructed for explanation must be distinguished from a captured experimental result. If an artifact is missing, record the capture needed in working notes rather than implying it exists. Avoid decorative screenshots.

## Generic illustrative example

The following is invented solely to illustrate structure; it is not evidence for any project:

> The initial assumption was that caching full query results would make the dashboard responsive. A replay harness exposed a different problem: small updates invalidated most entries. The revised approach retained a smaller cache of intermediate aggregates, accepting additional bookkeeping to preserve useful work across updates. The experiment suggests checking invalidation behavior before investing in cache capacity.

An actual devlog would identify which alternatives were really tested, link the harness results, and state the conditions under which the conclusion holds. If AI helped build the harness, explain how its output was checked and whether that changed the investigation; do not add AI attribution without evidence.
