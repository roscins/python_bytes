# Map tilesets

The roadmap asks for a factory tileset. Each world (1 to 10) gets three 8 x 8 tiles in `art/`:

| File | What it is |
| --- | --- |
| `node-w<world>-open.txt` | An open level: the world's emblem |
| `node-w<world>-locked.txt` | A locked level: a padlock on the world's floor |
| `path-w<world>.txt` | The path, filling the two rows the map draws it on |

Emblems for worlds 1 to 10: power button, radar dish, vault door, core chip,
anvil, conveyor crate, gear, data streams, magnifying glass, server rack.

## Choice

- **Chosen (recommended): a set of three tiles per world.** Each world looks
  different, and `node-open.txt` and `node-locked.txt` stay as a fallback.
- Rejected: one shared factory set. It adds little to the two tiles we have.

## Not done here

The map does not draw these files yet. `render/world_map.py` needs
`load_map_art` to take the world number, load its three tiles, and repeat the
path tile between the first and last node.
