# exp16 Sidebar Scrollbar Gutter Audit

## Scope

Narrow UI hotfix only. Downloader behavior and Top/Bottom Configuration geometry are unchanged.

## Problem

On desktop styles that use compact or overlay vertical scrollbars, the Left/Right Configuration `QScrollArea` could show its scrollbar over the right edge of the live form. At narrow sidebar widths, combo arrows, section borders, and wrapping `Current save path:` text could therefore extend underneath the scrollbar.

## Fix

- Keep `ScrollBarAsNeeded`; do not force a permanent scrollbar.
- Observe the Configuration vertical scrollbar `rangeChanged` signal.
- When the live range indicates scrolling is required, reserve a right-side form gutter equal to the larger of Qt's native `PM_ScrollBarExtent` and the scrollbar's own `sizeHint().width()`, plus a small clearance.
- Remove that reserve when scrolling is no longer needed or when switching to Top/Bottom.
- Re-invalidate Configuration geometry after the reserve changes so the form reflows to the unobstructed width.

## Expected behavior

The scrollbar may appear only when needed, but sidebar content always ends visibly to its left. No control should be clipped or painted under the bar.
