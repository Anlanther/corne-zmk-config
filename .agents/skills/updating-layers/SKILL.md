---
name: updating-layers
description: Edit or add keyboard layers in this Eyelash Corne ZMK repo — rebind or move a key, add/rename/reorder a layer, or make a layer the new default — keeping the README layer diagrams, config/eyelash_corne.keymap, its header comment and other docs in sync.
---

# Updating layers

`config/eyelash_corne.keymap` is what the firmware runs; the ASCII diagrams in `README.md` are the same map for humans.
They must always match: update the README diagram and the keymap together, and never leave one ahead of the other.
If they already disagree, say so in one line and fix the drift as part of the work (the keymap is the running truth, per `AGENTS.md` → "Rules for editing this repo").

## Before editing

1. Read `README.md` (layer diagrams) and `config/eyelash_corne.keymap` (bindings + header comment).
2. If you need keycode, behaviour or encoder syntax not already in the keymap, check `docs/reference/layers.md` and `docs/reference/custom-behaviours.md`; `AGENTS.md` → "Rules for editing this repo" overrides them.
3. Validate the current state first (see "Validate before finishing"): if it already drifts, report it and fix it — don't build on top of drift.
4. `config/eyelash_corne.conf` and the shield DTS are out of scope for layer edits; a `CONFIG_*` request is a separate change to that file.

## Position map

Each layer is one flat list of 48 bindings in **keymap order**.
The README grid draws the 36 non-stick keys; the five stick keys and the blank cell at `34` interleave in keymap order as shown below, and the README describes the stick separately under `THUMB STICK`.
The halves are not symmetric, and the stick sits between them:

| Diagram area               | Positions  |
| -------------------------- | ---------- |
| Row 0, left                | `0–5`      |
| Stick up                   | `6`        |
| Row 0, right               | `7–12`     |
| Row 1, left                | `13–18`    |
| Stick left / click / right | `19 20 21` |
| Row 1, right               | `22–27`    |
| Row 2, left                | `28–33`    |
| Blank cell between halves  | `34`       |
| Stick down                 | `35`       |
| Row 2, right               | `36–41`    |
| Thumbs, left               | `42–44`    |
| Thumbs, right              | `45–47`    |

The same layout is reproduced in the keymap's header comment (`/* Keymap positions ... */`); re-derive from layer 0 if the keymap has changed shape.
Consequences of the flat list:

- Inserting or reordering a layer node changes every `&thumb_lt N` / `&mo N` / `&tog N` index at or after it — recount them all.
- `hold-trigger-key-positions` uses keymap positions, not matrix positions (`LEFT_KEYS` / `RIGHT_KEYS` / `THUMB_KEYS` macros); adding a layer doesn't change them, but moving a thumb key or adding a hand does.

## Pick the workflow — read only the reference your task needs

Paths are relative to this skill's directory.

| Task                                                | Read                                 |
| --------------------------------------------------- | ------------------------------------ |
| Rebind or move a key                                | inline below                         |
| Add a layer                                         | `references/add-layer.md`            |
| Make a layer the new default                        | `references/reorder-layers.md`       |
| Rename or reorder only                              | `references/reorder-layers.md`       |
| Choose new bindings, hold-taps, combos, or keycodes | `references/behaviour-vocabulary.md` |
| Run the mechanical README ⇄ keymap check            | `references/validation.md`           |

### Rebind or move a key

1. Edit the affected cell(s) in the README diagram; keep box widths and columns aligned, and update the legend/prose if a new kind of binding appears.
2. Make the same change in the matching keymap binding, preserving the file's visual row alignment.
3. Update the keymap header comment if the alpha/thumb summary changed.

## Validate before finishing (mandatory)

1. **Count and compare mechanically** — run `python3 scripts/check_layers.py` and paste its output in your summary. It covers the 48-per-layer count, the README cell diff, the Base sub-row and the 7-cell right row; `references/validation.md` documents what it checks and the parse rules for fixing a failure.
2. **Reachability.** Every non-default layer is triggered by at least one binding, and every `&thumb_lt N` / `&mo N` points at an existing layer.
3. **Hold-taps.** Any new `&hm` / `&hm_right` / `&thumb_lt` / `&thumb_lt_own` usage keeps its `hold-trigger-key-positions` group (`hm`: `RIGHT_KEYS THUMB_KEYS`; `hm_right`: `LEFT_KEYS THUMB_KEYS`; `thumb_lt`: `RIGHT_KEYS`; `thumb_lt_own`: `LEFT_KEYS THUMB_KEYS`).
4. **Header comment.** Check the keymap's header against final bindings: alpha rows, thumb summary, layer numbering, Number-layer block.
5. **Other docs.** Check `README.md` prose (`thumb scroller`, `Notes`, Bluetooth legend), `AGENTS.md` → "Known divergences" if layer count/names changed, and `.agents/skills/reference-docs-navigation/SKILL.md` if it lists the layers; don't edit `docs/reference/`.
6. **Typing profile.** If you touched hold-taps, the home row or combos, confirm flavour, timings and hand-gating are intact and no combo sits on a chorded home-row pair.
7. **Don't re-derive from scratch.** If a fact you need is already in `references/`, use it; only investigate past the skill when a stated fact contradicts the files.

## Report

Tell the user briefly:

- what changed, file by file (README diagram → keymap → header comment → other docs);
- the validation result (all layers 48/48, matching);
- any integral binding missing from every layer — e.g. a reachable trigger for every non-default layer, soft-off (`Q+S+Z`) if still valid after moving keys, Bluetooth/output control (currently only Number, left hand), Caps Lock, RGB control (`RGB_TOG`/`RGB_ON`/`RGB_OFF`) if underglow is expected, media transport, and any key the user removed without re-placing. Propose a home; don't add unasked;
- whether both halves need re-flashing (keymap is compiled into each image; the right half only needs a flash if its bindings changed, but shared hold-tap/flavour config affects both — say what you recommend).
