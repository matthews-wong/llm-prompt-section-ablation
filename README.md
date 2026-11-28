# llm-prompt-section-ablation

Find out which parts of a prompt actually earn their tokens. The tool splits a
prompt into its `##` sections, removes one section at a time, reruns a golden
set, and prints how much accuracy and JSON validity each section is worth.

Stdlib Python, offline: every model call goes through a small provider
interface and the repo ships a deterministic fake provider.

## Usage

```
python3 -m ablate fixtures/prompt.md fixtures/cases.jsonl
python3 -m ablate fixtures/prompt.md fixtures/cases.jsonl --keep Labels
```

A prompt is split on `## ` headings; text before the first heading is the
`preamble` section. Cases are JSONL rows of `{"id", "ticket", "label"}`. Replies
must be `{"label": "<str>"}`; anything else counts as invalid JSON.

## Example output

Produced by `make eval` against the fixture prompt and 10 fixture cases, using
the deterministic fake provider. These numbers describe the fake, not a real
model:

```
prompt.md: baseline accuracy 100%, valid JSON 100% on 10 cases
section      tokens saved  accuracy drop  valid drop
Labels                  6          +100%         +0%
Format                  8          +100%       +100%
Examples               14           +30%         +0%
preamble                7            +0%         +0%
Tone                    9            +0%         +0%
```

`Tone` costs 9 tokens and changes nothing on this set; `Examples` is worth
30 points. Tokens are whitespace words, a rough ranking aid rather than a
tokenizer count.

## Design notes

- `ablate.provider.Provider` is the only seam to a model. `FakeProvider`
  reacts to the prompt text (label list, JSON instruction, worked examples),
  so tests run offline. To try a real model, implement `complete(prompt, ticket)`.
- One section is removed at a time, so interactions are not measured: two
  sections that cover for each other both look cheap to drop.
- Ten cases is a smoke test. Move one case and a drop shifts by 10 points, so
  use a larger golden set before deleting anything.

## Validate

```
make validate
```

Runs the unit tests (`python3 -m unittest`) and the fixture ablation.
