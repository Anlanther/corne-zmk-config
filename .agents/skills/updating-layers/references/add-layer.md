# Add a layer

The README diagram comes first, then the keymap.
If you are choosing any new binding, check `behaviour-vocabulary.md` first.

1. **Ask for the trigger if the user didn't say how the layer is reached.** Don't invent one or wire it to an unnamed key; a layer nobody can reach is a bug.
2. Add a `### Layer N — <Name>` heading and a diagram in the existing style. `N` is the display order and must equal the node's index in `keymap { }`.
3. **Fill rule:** leave every cell the user didn't specify blank/transparent (`&trans` in the keymap; blank in the diagram), and use the user's exact bindings for the rest.
   Only a **new default layer** gets full content, since a blank default removes access to everything.
   Use `&none` / `(none)` only for a cell the user explicitly wants dead — it blocks inheritance, never use it as filler.
4. **Append the layer node to the end of `keymap { }`** unless the user asks for a position; the first node is always the default, so appending keeps the default and every existing `&thumb_lt N` / `&mo N` index stable.
5. Add the trigger binding (`&thumb_lt N <tap>`, `&hm`, `&mo N`, …) to the owning layer in both diagram and keymap, and update that layer's `held from` line.
6. Give the layer `sensor-bindings = <&rsr_vol &rsr_trans>;` unless the user wants different encoder behaviour on it.

Blank diagram template (7-character cells like Layer 0; widen columns if content needs it, but keep both halves aligned and each row 6 cells per side):

````text
### Layer N — Name

Held from <where>.

```text
LEFT HALF                                          RIGHT HALF
+-------+-------+-------+-------+-------+-------++-------+-------+-------+-------+-------+-------+
|       |       |       |       |       |       ||       |       |       |       |       |       |
+-------+-------+-------+-------+-------+-------++-------+-------+-------+-------+-------+-------+
|       |       |       |       |       |       ||       |       |       |       |       |       |
|       |       |       |       |       |       ||       |       |       |       |       |       |
+-------+-------+-------+-------+-------+-------++-------+-------+-------+-------+-------+-------+
|       |       |       |       |       |       ||       |       |       |       |       |       |
+-------+-------+-------+-------+-------+-------++-------+-------+-------+-------+-------+-------+

THUMB KEYS
Left:  key (hold: Name) | key (hold: Name) | key (hold: Name)
Right: key              | key (hold: Name) | key (hold: Name)

THUMB STICK
Transparent — inherits the layer below.
```
````

In this template the six cells on each side of every row are the 36 non-stick keys: top-right cell is `12`, bottom-left `28`, bottom-right `41`, and the thumbs are `42–47` in reading order (left `42 43 44`, right `45 46 47`).
The stick cross (`6` up, `19` left, `20` click, `21` right, `35` down) and blank `34` are described under `THUMB STICK`, not drawn in the grid.

A right row drawn with **7** cells is drift, not a 7th key — the right hand has 6 keys per row.
`references/validation.md` explains how to drop the phantom blank when checking (the shipped Utility diagram has one).
