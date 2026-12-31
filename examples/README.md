# Examples — 99% of product UI

Every pattern is one `Component`. `render()` returns a **ux-dom tag tree**.
Behavior (MorphState / RefState / `@action`) is the live unit. Tags are the
return type, not the class.

The same class is valid at L1 (offline `dispatch`) and L3 (`use_channel` +
`use_motion`). Zero rewrite.

**Components come from `ux_components`.** `src/ux_components/`
is the single source of every component class. These files are thin usage
demos: they import the classes and show how to boot, add and dispatch them.
Do not copy a component class into `examples/`; a test fails if you do. To own
and edit a component, run `uxcompose add <slug>`.

To see the components, run `apps/gallery`. The older host (`apps/atelier_studio`) still serves every card, but it does
not know the colors of the components.

## Encoding rule

| What | Where |
|------|--------|
| Open / value / query / named step / named band | `MorphState` (qualitative) |
| A visitor's own lists, ISO dates, file names, typed text | `MorphState` (per visitor, shows on a page load) |
| Errors, scratch | `RefState` + `dirty = MorphState("idle")` |
| One-shot message | `notify(...)` |
| Domain stock / money source | Host DB, never the client plane |
| Protected verb | `@action(caps=("orders.place",))` + live `submit_intent` |

Channel's session plane stores plain numbers and refuses a `Quantity`.

## Map

| Group | File | Cases |
|-------|------|--------|
| Foundation | `foundation.py` | Counter, toggle, Morph vs Ref, return algebra, Cap reset |
| Presence | `presence.py` `modal.py` `shell.py` | Tabs, accordion, dropdown, sheet, modal, app frame, breadcrumbs, bottom nav, popover, overflow |
| Overlays | `overlays.py` | Toasts, confirm, lightbox, command palette, banner |
| Forms | `forms.py` `fields.py` | Validation, a form in steps, typeahead, radio/checkbox, combobox, date, files, slider, OTP (Cap), password, autosave, limited note |
| Collections | `lists.py` `table_board.py` `feeds.py` | Filter+sort+stagger, optimistic, pagination, undo, table bulk, kanban, carousel, comments (Cap moderate), timeline, empty/error/retry, reorder, activity |
| Navigation | `navigation.py` | Region swap, master/detail |
| Commerce | `systems.py` `commerce_more.py` | Stepper (finish Cap), rating, wishlist, coupon (Cap), checkout (Cap), stock band, compare |
| Live Caps | `live_caps.py` | Fail-closed offline, mint vs refuse live |
| Motion | `motion_xor.py` | XOR, Morph-then-Play, `scene.share` |
| Systems | `systems.py` `ops.py` | Chat, inbox, tree, skeleton, consent, locale, chips, inline edit, calendar, progress, copy, settings (Cap), offline, presence, KPI, shortcuts |
| Host | `document_boot.py` | One Document owns the HTML shell |
