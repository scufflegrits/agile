# WCAG 2.1 AA: a brief guide for this project

> **Not a project target.** On December 5, 2026 the project dropped WCAG conformance as a goal. This guide is kept for reference only.

The **Web Content Accessibility Guidelines (WCAG)** are the W3C's standard for making web content usable by people with disabilities: low vision, color blindness, motor impairments that rule out a mouse, screen reader users, and more. Version 2.1 was published in June 2018. **AA** is the conformance level most organizations, laws, and procurement rules ask for.

## How it's organized

- **Four principles.** Content must be **perceivable**, **operable**, **understandable**, and **robust**.
- **Testable success criteria** sit under the principles, numbered like `1.4.3`. Each has a level:
  - **A:** the minimum; without it, some people can't use the content at all.
  - **AA:** the usual target. Conforming at AA means meeting every A and AA criterion (50 in WCAG 2.1).
  - **AAA:** the strictest; not expected for whole sites.

## The AA criteria that matter most here

| Criterion | Level | What it requires | Prototype status |
|---|---|---|---|
| 1.4.3 Contrast (Minimum) | AA | Text at least **4.5:1** against its background; large text (about 24px, or 19px bold) at least **3:1**. | Secondary text `#3F4652` is 9.51:1 on white. |
| 1.4.11 Non-text Contrast | AA | Graphics and control boundaries people need to see (borders, bars, icons, focus outlines) at least **3:1** against adjacent colors. New in 2.1. | Borders `#7A8290` (3.87:1); bar outlines `#5D6B85` (5.37:1). |
| 1.4.1 Use of Color | A | Color is never the only way information is conveyed. | Statuses use shape plus text; marks use ⚠ and ◇ plus text. |
| 2.1.1 Keyboard | A | Everything works from the keyboard. | Cards, links, and the preview card are focusable. Controls aren't wired. |
| 2.4.7 Focus Visible | AA | The keyboard focus indicator is visible. | 3px outline; `tools/check-focus.py` checks focused items aren't hidden. |
| 1.3.1 Info and Relationships | A | Structure shown visually (headings, tables, lists) is also in the markup. | Timelines use table roles; strips have text lists. |
| 4.1.2 Name, Role, Value | A | Controls expose a name, role, and state to assistive technology. | Cards have full accessible names (item, feature, build, sprint, status). |
| 4.1.3 Status Messages | AA | Status updates are announced without moving focus. New in 2.1. | The move preview's warnings use `role="status"`. |
| 1.4.4 Resize Text | AA | Text can be zoomed to 200% without loss of content or function. | Layout stacks and wraps at the 200% width; `tools/check-reflow.py` finds no spill or sideways page scroll. |
| 1.4.10 Reflow | AA | At 320 CSS px wide (about 400% zoom on a 1280px screen), content reflows without scrolling in two directions, **except** content that needs a two-dimensional layout, such as data tables and timelines. New in 2.1. | "Desktop only" doesn't exempt zoom. At the 400% width (340px) the page reflows into one column; the timeline and scope table keep their own sideways scroll under the exception, and the to-scale strips keep every label readable without covering markers. Checked by `tools/check-reflow.py`. |

## Measuring contrast

Contrast ratio is `(L1 + 0.05) / (L2 + 0.05)`, where L1 and L2 are the relative luminance of the lighter and darker colors. It runs from 1:1 (identical colors) to 21:1 (black on white). Browser developer tools and online checkers calculate it from two hex colors.

## Worth knowing

- **WCAG 2.2** (October 2023) is the current version and adds criteria. One fits this project closely: **2.4.11 Focus Not Obscured (Minimum)**, AA. A focused item must not be entirely hidden by sticky content, such as the timeline's lane labels. Content that conforms to 2.2 also conforms to 2.1.
- **Legal and procurement references vary by jurisdiction and sector.** WCAG 2.1 AA is a common baseline: the European standard EN 301 549 references it, and so do many public-sector and procurement rules. US Section 508 still references WCAG 2.0 AA. Check which applies to your organization before relying on any one of them.
- **Automated checks find only part of the problems.** Contrast and missing labels can be checked automatically; keyboard flow and screen-reader experience need manual testing.

## Sources

- W3C, [Web Content Accessibility Guidelines (WCAG) 2.1](https://www.w3.org/TR/WCAG21/)
- W3C, [Understanding WCAG 2.1](https://www.w3.org/WAI/WCAG21/Understanding/)
- W3C, [What's New in WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/)
