# For AI agents

This repository makes vertical story videos ("In this town...") with Blender and Python. A film is a script (`script.toml`), a list of shots
(`shots.toml`) and one small Python file for each shot. `uv run town --help` lists the commands.

The skills in `.agents/skills` lead you through the work:

| skill | for |
|---|---|
| `new-film` | a video from an idea to the finished file |
| `film-script` | writing or repairing the story |
| `film-review` | looking at what was built, finding and fixing mistakes |
| `add-to-library` | a new person, army, thing or place |

## Rules

- Times come from the words: `at = "called - 0.1"` in `shots.toml`. A frame number for the start of a shot is wrong after the next change of the script.
- A film's own things live in `films/NAME/`, shared ones in `library/`. `engine/` never knows a film. `pipeline/` never imports `bpy`.
- Every random generator has a fixed seed, so that the same input gives the same picture.
- Git holds code and small files. Keys go into `.env`, big files into `assets/`, and what comes from others into `CREDITS.md`.
- After a change in `engine/` or `library/`: `uv run town still gallery --at 0.6`, open the page, then `uvx ruff check && uvx ruff format`.
