# Handoff prompt

Paste everything below into a new session that has this repository. Delete this file before the branch goes live.

---

Continue the redesign of my GitHub profile README. Repository `glendonC/glendonC`, branch `claude/goat-island`. Read this file, `README.md` and `shiba/cards.py` first.

**Rules**
- `main` is live on my profile. Never push to it, and never open a pull request, without my explicit yes. Save work to the branch only.
- Be a direct, honest mentor: say what is weak and why, and propose something better. Don't just agree.
- The repository and its branches are public. No email, no names of private repositories, no notes about accounts.

**What I want**
- One animated card per project, each its own picture, so a new project is one more card. For now only Seorak ("Agent performance") and Salidium ("Agent understanding").
- My own dog, a shiba, is in every card, in 3D blocks. Cute and funny, bright and dreamy, not girly.
- The only words are the project name and that short line, both standing on the same slant.
- The action has to say what the project is about, and the background has to be a place that belongs to that project.

**What I rejected, so don't bring it back**
- Skill badges, extra sentences, captions, jokes in text, chart grid lines.
- A big picture at the top of the page, a label that says "AI agent", projects merged into one picture.
- Pastel pink looks, flat backgrounds, outlined cartoon animals, anything that looks like stock AI art.
- The same moon, clouds and stars copied into both cards.

**Approved: the animation.** Keep it exactly.
- Seorak: the shiba hops from pad to pad and every landing raises a bar, green with a check or red with a cross. On the red one it looks away.
- Salidium: it hops along and every step stays behind as a box (command, search, code, bone), with a dotted trail, ripples and reflections.

**In progress: a place of its own for each card**
- Seorak's logo is a mountain, and the name is a real mountain in Korea. New background: its granite spires with pines and a small pavilion, above a sea of clouds, seen from a path near the top. Height is performance.
- Salidium's logo is a stone arch and rocks. New background: deep inside a mountain, a stone gate with a gap at its top and light behind it, more gates nested inside it, crystals all around, and still water that mirrors everything. Going inside is understanding.
- Nothing is shared between the two except the shiba, the hop and the lettering. At most one of them has a moon.

**How it works**
- `shiba/*.py` are Blender scripts (bpy 4.5.18, Python 3.11) that render every piece as a PNG. `shiba/make.sh` renders everything and `shiba/cards.py` builds the SVG cards into `assets/`. The top of `make.sh` says how to install it.
- GitHub runs no scripts in a README, so everything moves with CSS inside the SVG, and the pictures are embedded as WebP.
- Every card has four files: day and night, computer and phone. People who turned animations off get a still.

**Checks before showing anything**
Light and dark, computer and phone width, animations off, Chrome, Firefox and WebKit with GitHub's own header (`default-src 'none'; style-src 'unsafe-inline'; sandbox`), a steady 60 frames a second, valid XML, and GitHub's own rendering of the README on the branch.

**State**
- Commit `4c904d4` is the last version where everything is finished and fits together: the README, all eight cards, the approved animation, and the old backgrounds. The files in `assets/` are still from that commit.
- The new backgrounds are drawn and wired into `cards.py` for the computer size, day and night, and look good. The animation code in `cards.py` was not touched.
- Left to do: the phone size (`peaks.py ... tall`, `cave.py ... tall`), a moon for Seorak at night (a new one, only there), something that moves in the cave, full quality renders, `make.sh`, the alt texts in `README.md`, and all the checks above. After that delete the scripts that nothing uses anymore: `land.py`, `cloud.py`, `moon.py`, `pine.py`, `gem.py`.
