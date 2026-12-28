---
name: check-screen-access
description: Check that a screen works by keyboard, screen reader and large text. Use when building, changing or reading any screen, form, dialog, menu or custom control, even if nobody mentions accessibility.
license: Not yet chosen
metadata:
  agents: frontend-builder frontend-reviewer
  kinds: "*"
---

# Check screen access

"Has labels" is not "can be used". Try the whole task the screen exists for, three ways. With no running screen,
trace the same questions through the code and component tests, and list these steps for whoever can run it.

**Keyboard only** (also stands for switch devices)
- Tab through: every action is reached, in the order the screen reads, and you can always see where you are.
- Enter and Space activate; arrows move within menus, tabs and lists of choices; Escape closes.
- A dialog takes focus, keeps it, and returns it to what opened it. Deleting an item leaves focus somewhere
  sensible.

**Screen reader** (the one the system provides)
- Each control says its name, kind and state: "Delete invoice 14, button", "Paid, checkbox, checked".
- Headings and regions let a person jump; pictures that carry meaning are described, decoration is silent.
- Errors are tied to their field and announced; saving, loading and results that appear are announced too.
- A custom control behaves like the standard one it imitates. A standard one is better than either.

**Large text**
- At the system's largest text size, or 200% zoom and a 320 pixel wide window, nothing is cut off, overlapped or
  reachable only by scrolling sideways. Fixed heights are the usual culprit.
- Nothing is told by color alone, and motion stops when the person asked for less.

Report each failure as the step, what was expected and what happened.
