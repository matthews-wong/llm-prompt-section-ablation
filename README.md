# llm-prompt-section-ablation

Find out which parts of a prompt actually earn their tokens. The tool splits a
prompt into its `##` sections, removes one section at a time, reruns a golden
set, and prints how much accuracy and JSON validity each section is worth.

Stdlib Python, offline: every model call goes through a small provider
interface and the repo ships a deterministic fake provider.
