# Validate README ⇄ keymap mechanically

Run the checked-in script and paste its output in your summary:

```sh
python3 scripts/check_layers.py
```

It exits 0 when the README diagrams match `config/eyelash_corne.keymap`, and 1 with a `FAIL:` line per problem otherwise.
It runs in CI (`.github/workflows/build.yml` → `layers` job), so drift fails the build.

The rest of this file documents what the script checks — read it to fix a failure, or if you ever need to re-implement the check elsewhere.

## Parse the README grid

A layer diagram is one fenced `text` block.
Each grid row is a `|`-delimited line; the rows are separated by `+---+` border lines.

1. Take the **first border line** of the block (it starts with `+`).
2. Collect every index of `+` in it: `bounds = [i for i, ch in enumerate(border) if ch == "+"]`.
   The halves are divided by a **double** `+` (`++`), so `bounds` holds two adjacent entries (`66, 67`) at the divider.
3. Left cells are `zip(bounds[:6], bounds[1:7])` (6 cells).
   Right cells are `zip(bounds[7:], bounds[8:])`.
4. Strip each cell with `line[a + 1 : c].strip()`.
   An empty string is the blank cell / `&trans`.

Cell widths differ per layer and per row — **never** assume a fixed width.
Derive everything from the border indices.

### Per-layer quirks

- **Layer 0 (Base) has an extra sub-row** under the home row holding the hold-modifier words (`Shift Ctrl Alt Cmd`).
  It is not a key row: drop any `|` row whose every non-blank cell is one of `Shift Ctrl Alt Cmd`, then index the remaining rows `0,1,2`.
- **A 7-cell right half is drift, not a 7th key.**
  The right hand is 6 keys per row (`7–12`, `22–27`, `36–41`), so a right row drawn with 7 cells holds one blank phantom column.
  When comparing, skip the blank cell whose removal makes the row equal the 6 keymap bindings; if none does, the layer genuinely disagrees.
  The shipped Utility diagram currently has this 7-column right half — expect it.

## Compare

For each layer, index the keymap bindings by position (see the position map in `SKILL.md`) and spell each one as the diagram writes it; compare case-insensitively.

| Binding                                       | README spelling                                |
| --------------------------------------------- | ---------------------------------------------- |
| `&kp X`                                       | the keycode name                               |
| `&hm <MOD> <KEY>` / `&hm_right <MOD> <KEY>`   | tap `KEY` (modifier lives on the Base sub-row) |
| `&thumb_lt N <KEY>` / `&thumb_lt_own N <KEY>` | tap `KEY` (hold is named in the prose)         |
| `&trans`                                      | blank                                          |
| `&none`                                       | `(none)`                                       |

### Keycode ⇄ spelling table

| Keymap token                                  | README cell                                             |
| --------------------------------------------- | ------------------------------------------------------- |
| `TAB` `Q` `W` `E` `R` `T` `Y` `U` `I` `O` `P` | the letter                                              |
| `GRAVE` `SEMI` `SQT`                          | `GRAVE` `SEMI` `SQT`                                    |
| `COMMA` `DOT` `FSLH` `SLASH`                  | `,` `.` `/` `/`                                         |
| `CAPS`                                        | `Caps Lock`                                             |
| `LSHFT` (left) / `LSHFT` (right)              | `Shift` / `SHIFT`                                       |
| `RSHFT` `RCTRL` `RALT` `RGUI`                 | `Shift` `Ctrl` `Alt` `Cmd` (right-hand mods, hold side) |
| `BSPC` `SPACE` `RET` `ESC` `DEL` `BSLH`       | `BKSP` `SPC` `ENT` `ESC` `DEL` `\`                      |
| `LPAR` `RPAR` `LBKT` `RBKT` `MINUS` `EQUAL`   | `(` `)` `[` `]` `-` `=`                                 |
| `UP` `DOWN` `LEFT` `RIGHT`                    | the same                                                |
| `F2` `F11`                                    | the same                                                |
| `MISSION_CONTROL` `LAUNCHPAD`                 | `Mission Control` `Launchpad`                           |
| `LG(SPACE)` `LA(ESC)`                         | `Spotlight` `Opt+Esc`                                   |
| `LC(UP)` `C_PREV` `C_PP` `C_NEXT`             | `Ctrl+Up` `Prev` `Play` `Next`                          |
| `LC(LG(LS(N4)))`                              | `Cmd+Ctrl+Shift+4`                                      |
| `LG(LS(N3))` `LG(LS(N4))` `LG(LS(N5))`        | `Cmd+Shift+3` `Cmd+Shift+4` `Cmd+Shift+5`               |
| `N0` … `N9`                                   | the digit                                               |
| `ENTER`                                       | `ENTER`                                                 |
| `&out OUT_USB` / `&out OUT_BLE`               | `USB` / `OBL`                                           |
| `&bt BT_SEL 0` … `4`                          | `P1` … `P5`                                             |
| `&bt BT_CLR`                                  | `BTC`                                                   |

Case is inconsistent (`Shift` on the left hand, `SHIFT` on the right), so compare case-insensitively.

### Thumb block and stick

The six thumb keys (`42–47`) are not in the grid: read them from the `THUMB KEYS` lines (`Left: … | … | …`, `Right: … | … | …`).
Compare the tap key only, and check any hold by the layer's **name** in the diagram's `(hold: <Name>)` text (map the name to the index with the position map), not by the raw index.

The stick (`6 19 20 21 35`) and the blank cell `34` are likewise described under `THUMB STICK`, not the grid; check them against that block's prose.

## Also assert

- Every layer has exactly **48** bindings.
- Every non-default layer is reachable from at least one `&thumb_lt N` / `&thumb_lt_own N` / `&mo N`.
- Every referenced layer index exists.
- Any `&hm` / `&hm_right` / `&thumb_lt` / `&thumb_lt_own` kept its `hold-trigger-key-positions` group.
