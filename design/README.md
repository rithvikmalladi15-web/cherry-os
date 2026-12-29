# Cherry OS design (handoff, 2026-12-29)

- Source: `gen5.py` writes `project/*.dc.html`. Edit it, not the boards (unless edited on the canvas; read the live files first).
- Build and check, from this folder:
  `python3 -I gen5.py && python3 -I check.py && python3 -I clicks.py && python3 -I shot.py`
  shot.py writes static pages to `shot/` to screenshot with headless Chrome. Then update all files in `project/` on the canvas.
- Build plan: `../docs/PLAN.md`

## What the user wants
- Debian 13 + Cinnamon, Mint-like. Name "Cherry" and cherry color only, no cherry fruit. Hex "C" logo.
- Calm: flat rows, one accent, no gradients/blur/cards, short plain copy.
- Must not look AI-made. Copy real Linux apps' layouts (Mint first) instead of inventing.
- Customizable; niches: local AI, gaming, security, privacy.

## Now
- Welcome follows linuxmint/mintwelcome: header bar, sidebar (Welcome, First Steps, Documentation, Help, Contribute), Launch rows.
  Sidebar and First Steps order come from its .ui; the home page and footer are from memory (the .py was not read). No license file seen in that repo: copy layout, not its text or icons.
- Font is Ubuntu (Mint's). Other screens are restyled but not yet rebuilt from Mint's apps.

## Direction (user, 2026-12-29)
Take Mint's whole design and apps, recolor to cherry, rearrange a few things, keep it original enough to be Cherry.
Done on canvas: Welcome, Settings (cinnamon-settings grid), Software (mintinstall), Updates (mintupdate). The last three are laid out from memory.

## Real build, next step
In a Debian 13 VM, fork Mint's actual theme (linuxmint/mint-themes) and recolor it, set Ubuntu font and Cinnamon panel,
and port the mint tools wanted. Check each repo's license, keep its notices and publish changes; do not use Mint's name or logo.

## Full context for a new chat

### Project
- Open questions never answered: which PC gets it first; personal or public release.

### Canvas
Design-type artifact (private). Boards: Main (brief), Desktop, Hubs (= System Settings), ControlCenter, Welcome, Software, Updates, Prompts, Logo.
- Before uploading, call get_artifact / list_files; if the live version differs from the one above, the user edited it: read those files first.
- Upload with publish_files: `as` = `project/<name>`, `path` = absolute local path, `base_version` = live version. Say "updated", not "published".
- `project/support.js` is supplied by the artifact type and is not stored here.

### Source notes
- `gen5.py` run from this folder writes `project/`. It edits `Logo.dc.html` and `canvas.json` in place, so keep them.
- Board runtime: `<x-dc>`, `{{holes}}`, `sc-if`, `sc-for`, `class Component extends DCLogic`. Inside Python f-strings write `{{{{ x }}}}` to get `{{ x }}`.
- `clicks.py` tests Welcome and Desktop logic only (uses macOS osascript). Settings, Software and Updates clicks are untested.
- For a render of a non-default state, inject `Object.assign(c.state,{...});` before `walk(document` in `shot/<Board>.html`.
- Screenshot: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=out.png --window-size=W,H --virtual-time-budget=6000 file://...`

### Look
- Dark: base #1B1E25, window #232730, raised #2C313C, line #3A404D, text #E6E8EC, muted #A9B0BF, cherry #D2042D.
- Light: #E9EBF0, #F7F8FA, #DDE1E9, #CDD2DC, text #1B1E25, muted #4F5666.
- Ubuntu + Ubuntu Mono. Corners 6px / 3px. Spacing in 4px steps. Animations off under reduced motion.
- `[SIZE]`, `[GPU]`, `[VRAM]`, `[VERSION]` are placeholders on purpose.

### Theme references checked earlier
- linuxmint/mint-themes, linuxmint/mint-l-theme (license not verified), vinceliuice/Colloid-gtk-theme and icon theme (GPL-3.0),
  Catppuccin-GTK (GPL-3.0, archived, CSS not read), K3N0SU/kingolo (MIT), Kali-Dark (GPL-3.0+).
- Icons on the boards are simple hand-made SVGs, not any theme's icon set; they are a likely source of the "AI" look.
  Using a real icon theme (check its license) is a good next improvement.

### History of feedback
Disliked: the first design; cherry fruit art; "AI CSS" feel; the wizard-style Welcome. Liked: the slate + cherry colors, the calm flat rules.
Latest ask: copy Mint's whole design and fonts, recolor, rearrange a few things, still look original. The user has not yet reviewed
the Mint-style Settings, Software and Updates screens.
