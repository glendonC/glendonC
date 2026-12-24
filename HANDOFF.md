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
- Salidium: it hops along and every step stays behind as a box (command, bone, code, search), with a dotted trail, ripples and reflections.
- Two small changes since then: the blocks sit 30 pixels further left so its paws land on them, and the bone box comes second, so the two cards don't show their odd block at the same moment.

**A place of its own for each card**
- Seorak's logo is a mountain, and the name is a real mountain in Korea. Its card is up there: granite spires, a small pavilion, tall red pines, all above a sea of clouds. Height is performance, so there is a flag on the summit, and a wild goat already stands on a spire (they do live there). At night a golden moon with the rabbit from the Korean story stands behind the peaks.
- Salidium's logo is a stone arch and rocks. Its card is a dig deep inside a mountain: the skeleton of a dinosaur in the rock layers, grinning right behind the shiba's tail, a lantern, still water, and a stone gate with a gap at its top. At the end of the tunnel behind the gate floats what the shiba is after, a golden bone (computer only; on a phone the shiba would hide it). Digging up what happened is understanding.
- Nothing is shared between the two except the shiba, the hop and the lettering. Only Seorak has a moon, stars and clouds.
- Red on Seorak's card always means a failed run, so nothing else there is a loud red.
- The rock behind Salidium's name stays plain and dark, and Seorak's sky is deep blue up there, so the small line can be read (at least 3 to 1).

**How it works**
- `shiba/*.py` are Blender scripts (bpy 4.5.18, Python 3.11) that render every piece as a PNG. `shiba/make.sh` renders everything (about half an hour) and `shiba/cards.py` builds the SVG cards into `assets/`. The top of `make.sh` says how to install it.
- `dog.py`, `pose.py`, `hop.py`: the shiba. `boxes.py`: what it lands on. `letters.py`: the names. `peaks.py`, `meadow.py`, `moon.py`: Seorak's place. `cave.py`, `fossil.py`: Salidium's place. `vox.py`, `ground.py`: shared tools.
- The far picture behind the shiba stands still. Closer things pass by: Seorak's meadow and cloud bank, Salidium's small islands.
- GitHub runs no scripts in a README, so everything moves with CSS inside the SVG, and the pictures are embedded as WebP.
- Every card has four files: day and night, computer and phone. People who turned animations off get a still.
- A new project: add a line to `CARDS` in `cards.py`, write its scene as one more function next to `climb` and `trail`, run `make.sh`, and add its paragraph to `README.md`. Give it a place that comes from its own logo or name.

**Checks before showing anything**
Light and dark, computer and phone width, animations off, Chrome, Firefox and WebKit with GitHub's own header (`default-src 'none'; style-src 'unsafe-inline'; sandbox`), a steady 60 frames a second, valid XML, and GitHub's own rendering of the README on the branch.

**State**
- Finished and saved on this branch: the README and all eight cards with the new places, at full quality, day and night, computer and phone.
- Being checked right now: three browsers, frame rate, page layout, animations off, GitHub's own rendering, fresh viewers, a rebuild from a clean copy.
- Waiting for my yes: putting it on `main`. Delete this file first.
