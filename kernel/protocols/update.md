# Protocol: update

Upgrade the axlOS framework files in a project without touching its brain.

1. **Get upstream read-only.** Fetch the axlOS source the human names (a git remote, a
   zip, or a local folder) into a temp folder outside the project.
2. **Plan (dry run).**
   ```
   python <upstream>/tools/install.py <project-root> --update
   ```
   This prints every file it would add, update or remove, the shield list, and
   "already up to date" if nothing differs. If it's up to date, stop.
3. **Show the plan and wait for an explicit yes.**
4. **Apply.**
   ```
   python <upstream>/tools/install.py <project-root> --update --yes
   ```
   Shielded, always: `<AXL>/brain/**`, any skill or rule not in `.axl-manifest.json`
   (project-installed personas, your own skills), `.obsidian/`, custom profiles,
   and source code.
5. **Doctor.** Read the new `AGENTS.md`, run `brain.py doctor --fix` (it migrates
   older brains, e.g. adds `current_build` and the game files), and report.

**Coming from genOS.** Install axlOS with `install.py <root> --from-genos <path-to-genOS-folder>`.
That copies the genOS `brain/` into `axl/brain/` untouched, then runs doctor. Remove
the old `genOS/` folder only after the human confirms.
