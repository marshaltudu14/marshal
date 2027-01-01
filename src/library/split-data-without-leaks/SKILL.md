---
name: split-data-without-leaks
description: How to split data so that a test number means something. Use before any split, feature or evaluation set, and when a score looks too good.
license: Apache-2.0
metadata:
  agents: lead experiment-designer data-engineer evaluation-engineer experiment-runner feature-engineer methods-reviewer data-quality-auditor ml-code-reviewer
---

# Split data without leaks

A test set answers one question: how will this do on what it has never seen? Anything it shares with training
answers a different question.

1. **Name what is new at the moment of use**: a new person, document, device, site, later day or environment. That
   is the unit that stays on one side.
2. **Deduplicate first**, near copies too (normalised text, perceptual hash, same source file). Copies made by
   augmentation or paraphrase belong with their original.
3. **Order in time**: when the model predicts forward, test on later data only, with a gap as long as the horizon.
4. **Write ids, not rows**: one id per line, from the entity or a hash of the content. Row numbers change with a
   reload and hide every overlap.
5. **Fit on training data only**: scalers, vocabularies, selection, imputation, thresholds. Inside
   cross-validation, inside each fold.
6. **Check**: the id sets do not overlap; no entity is on two sides; a model trained to tell train from test cannot
   easily do it unless time explains it; no single input nearly solves the task.
7. **Seal the test**: keep it in its own path, open it for nobody, score it once. Once it has chosen anything it is
   spent; take fresh items.

A prompt, a threshold or a feature list tuned by looking at test results was trained on the test set.
