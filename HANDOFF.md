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

**Approved: the animation.** Keep the hop.
- Seorak: the shiba hops from pad to pad and every landing raises a bar, green with a check or red with a cross. On the red one it looks away.
- Salidium: it hops along and every step stays behind as a box (command, search, code, bone) that stands in still water, with ripples and reflections. The box comes up out of the water just before the paws land on it.
- Small changes since then: its paws stand on the middle of a box (one used to hang over the back edge), the leap off a tall bar is higher so no paw goes through the bar, its tongue hangs down when it stands still, and the yellow dots along its path are gone, because nobody could tell what they were.

**A place of its own for each card**
- Seorak's logo is a mountain, and the name is a real mountain in Korea. Its card is up there: granite spires and a small pavilion above a sea of clouds, low dwarf pines at the edge of the meadow. Height is performance: the green bars climb a bit with every run until one goes wrong and it drops. There is a flag on the summit, and a wild goat already stands on a spire (they do live there). It eats, it watches the shiba climb, and on the red bar it stares straight at you. At night a golden moon with the rabbit from the Korean story stands behind the peaks, on the left, and everything on this card is lit from there.
- Salidium's card is a dig deep inside a mountain, with one lantern, a strip of sand, and a shovel somebody left in it. There is one idea in it: every step uncovers a bit more until you see the whole thing. The snout of a giant T-rex skull sticks out of the rock. Every landing knocks off more of the rock, with ragged edges, and on the golden bone box the whole skull is free: an eye lights up and the jaw chatters. Two landings later rocks come down and cover it again. The loop starts with half of the skull free, so all of it is out after three seconds: most visitors don't wait much longer than that. The shiba stands nose to nose with it, on computers and on phones.
- Nothing is shared between the two except the shiba, the hop and the lettering. Only Seorak has a sky, a moon and clouds. Seorak is the blue card and Salidium the green one, by day (jade) and at night (emerald), and the orange shiba stands out from both.
- Red on Seorak's card always means a failed run, so nothing else there is a loud red.
- The rock behind Salidium's name stays plain and dark, and Seorak's sky is deep blue up there, so the small line can be read (at least 3 to 1).

**How it works**
- `shiba/*.py` are Blender scripts (bpy 4.5.18, Python 3.11) that render every piece as a PNG. `shiba/make.sh` renders everything and `shiba/cards.py` builds the SVG cards into `assets/`. The top of `make.sh` says how to install it and how long it takes.
- `dog.py`, `pose.py`, `hop.py`: the shiba (by night once more in the light of the moon, for Seorak only). `boxes.py`: what it lands on. `letters.py`: the names. `peaks.py`, `meadow.py`, `moon.py`: Seorak's place. `rex.py` (the skull, drawn from outlines) and `dig.py` (the rock around it, once for every stage of the dig): Salidium's place. `vox.py`, `ground.py`: shared tools.
- `peaks.py` also renders every pose of the goat as a small picture of its own, and `goat()` in `cards.py` plays them.
- The far picture behind the shiba stands still. On Seorak's card the meadow and a cloud bank pass by. On Salidium's card the wall stands still and changes: `cards.py` compares the stages and only stores what is different.
- GitHub runs no scripts in a README, so everything moves with CSS inside the SVG, and the pictures are embedded as WebP.
- Every card has four files: day and night, computer and phone. People who turned animations off get a still.
- A new project: add a line to `CARDS` in `cards.py`, write its scene as one more function next to `climb` and `trail`, run `make.sh`, and add its paragraph to `README.md`. Give it a place that comes from its own logo or name.

**Checks before showing anything**
Light and dark, computer and phone width, animations off, Chrome, Firefox and WebKit with GitHub's own header (`default-src 'none'; style-src 'unsafe-inline'; sandbox`), a steady 60 frames a second, valid XML, and GitHub's own rendering of the README on the branch.

**State**
- Complete: `assets/` holds all eight finished cards, made with exactly the scripts in `shiba/`.
- Checked: valid files, words readable (at least 3.6 to 1), a steady 60 frames a second, a still when animations are off, Chrome, Firefox and WebKit, phone, tablet and computer widths, and GitHub's own rendering of this branch.
- Three fresh viewers looked at the version before this one. What they found and what was done: the skull ended in straight cuts (now ragged), on phones the shiba hid it and seemed to run away (now face to face), wall and water had the same color (now there is sand between them), the shiba hovered behind its box, oval shadows lay under square boxes, the light at night came from the wrong side, and the goat stood on the shiba's ears on phones.
- Still true, and my decision: neither card says what I actually get (a command line tool, a library, a website?). A visitor would click Seorak and hesitate at Salidium.
- Not tried: Safari itself and a real phone (WebKit's engine was).
- Waiting for my yes: putting it on `main`. Delete this file first.
