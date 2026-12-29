# Behaviour vocabulary

| Intent                                     | Use                                                        | Not                                      |
| ------------------------------------------ | ---------------------------------------------------------- | ---------------------------------------- |
| mod on hold, key on tap (home row, thumbs) | `&hm <MOD> <KEY>` (left) / `&hm_right <MOD> <KEY>` (right) | `&mt`                                    |
| layer on hold, key on tap                  | `&thumb_lt <layer> <KEY>`                                  | `&lt`                                    |
| momentary layer, no tap                    | `&mo <layer>`                                              | bare `&mo` on a thumb — you lose the tap |
| shift+a letter                             | `&kp LS(A)`, or `&hm LSHFT A` if it is a hold              |                                          |
| dead cell                                  | `&none`                                                    | `&trans` (which inherits)                |
| inherit                                    | `&trans`                                                   | omitting the binding (breaks the count)  |

Modifiers: `LSHFT LCTRL LALT LGUI RSHFT RCTRL RALT RGUI`, combined as `LC(...) LS(...) LA(...) LG(...)`.
Diagram legend: `Ctrl`, `Shift`, `Alt`, `Cmd`, `key / hold` for hold-taps, blank for transparent, `-` for a key that sends minus, `(none)` for `&none`.

Hold-tap flavour, timings and hand-gating belong to the owner's typing profile (`docs/user-preference/typing-profile.md`, if present); reuse the existing `hm` / `hm_right` / `thumb_lt` / `thumb_lt_own` unchanged rather than retuning per layer, and never put a combo on a chorded home-row mod pair (`A`/`S` and the rest of the home row).
