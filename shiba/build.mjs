// Draws every picture in the README into assets/. Run: node shiba/build.mjs
//
// The dog's colors are in dog.mjs, the words on the cards in cards.mjs, day and night in light.mjs.
import { mkdirSync, writeFileSync } from 'node:fs';
import { CORNER, MARGIN, WIDE, card, cards } from './cards.mjs';
import * as times from './light.mjs';
import { sunrise } from './sunrise.mjs';

const ASSETS = new URL('../assets/', import.meta.url);
mkdirSync(ASSETS, { recursive: true });
const save = (name, svg) => writeFileSync(new URL(`${name}.svg`, ASSETS), svg);

// The scene is shown 820 pixels wide on a desktop. On a phone everything is as wide as the screen,
// so the tighter crop takes its margin and corners from the cards, scaled up.
const DESKTOP = { wide: 846, margin: MARGIN * 846 / 820, corner: CORNER * 846 / 820 };
const PHONE = { wide: 556, margin: MARGIN * 556 / WIDE, corner: CORNER * 556 / WIDE };

for (const time of ['day', 'night']) {
  save(`sunrise-${time}`, sunrise(times[time], DESKTOP));
  save(`sunrise-${time}-phone`, sunrise(times[time], PHONE));
  for (const [name, project] of Object.entries(cards)) save(`${name}-${time}`, card(times[time], project));
}
