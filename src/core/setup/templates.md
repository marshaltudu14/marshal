---
id: setup/templates
title: "Setup: the five drafts"
---

# Templates

Keep the headings. A heading that does not apply says "Does not apply, because ...".

## project.md

Use `project-template.md`, every heading of it: it is what the run and the hooks read. Fill what the files
show and leave the rest `[unknown]`. Add at the top:

```markdown
---
kinds: []
---
Plan shared: no
```

In `kinds:` name the ids found; `[]` stays only when none fits. And at the end "What was read" and "Not read".

## product.md

```markdown
# Product
## What it is for
## Who it is for
## What they do on a working day
## What it must not do
## What is sold
## Still unknown
```

## features.md

```markdown
# Features, in order
| # | Feature | Who gains what | State |
|---|---|---|---|
## Not now
```

## standards.md

```markdown
# Standards
## Stack
## Look and words
## Tests
- A change in behavior comes with a test. [assumed]
## Never
```

## glossary.md

```markdown
# Glossary
| Word the users use | Meaning | Do not call it |
|---|---|---|
```

## → NEXT

[`step.md`](step.md).
