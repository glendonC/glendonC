// Draws every picture in the README into assets/. Run: node shiba/build.mjs
//
// The dog's colors are in dog.mjs, the top picture in agent.mjs, the cards and their words in cards.mjs,
// day and night in light.mjs.
import { mkdirSync, writeFileSync } from 'node:fs';
import { agent } from './agent.mjs';
import { CORNER, MARGIN, WIDE, card, cards } from './cards.mjs';
import * as times from './light.mjs';

const ASSETS = new URL('../assets/', import.meta.url);
mkdirSync(ASSETS, { recursive: true });
const save = (name, svg) => writeFileSync(new URL(`${name}.svg`, ASSETS), svg);

// The top picture is shown 820 pixels wide on a desktop. On a phone everything is as wide as the screen,
// so the tighter crop takes its margin and corners from the cards, scaled up.
const frame = (left, wide, shown) => ({ left, wide, margin: MARGIN * wide / shown, corner: CORNER * wide / shown });
const DESKTOP = { ...frame(-423, 846, 820), you: -264, ask: [-262, 206], done: [196, 124], talk: 4.4 };
const PHONE = { ...frame(-302, 580, WIDE), you: -224, ask: [-220, 206], done: [147, 104], talk: 3 };

for (const time of ['day', 'night']) {
  save(`agent-${time}`, agent(times[time], DESKTOP));
  save(`agent-${time}-phone`, agent(times[time], PHONE));
  for (const [name, project] of Object.entries(cards)) save(`${name}-${time}`, card(times[time], project));
}
