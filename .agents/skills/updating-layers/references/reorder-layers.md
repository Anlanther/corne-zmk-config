# Make a layer the new default / reorder / rename

Use the position map in `SKILL.md`, and `behaviour-vocabulary.md` if you are choosing any new binding.

## Make a layer the new default

The default is **position 0** in `keymap { }`; reordering reindexes everything:

1. Move the layer node to the top of `keymap { }`.
2. Recount every `&thumb_lt` / `&mo` / `&tog` index, and update the header's `Layer numbering:` and `Number layer, left half:` blocks.
3. Reorder/renumber the README `### Layer N` headings so README order matches `keymap { }`, and fix every `held from` line.
4. Call out that the old default is now reachable only by holding its trigger, and verify nothing became unreachable.

## Rename or reorder only

Update the README heading, the keymap `display-name`, and prose naming the layer; for a reorder also reindex as above.
A `display-name` change alters what nice!view shows — mention it.
