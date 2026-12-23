// Draws every picture on the profile into assets/.
//
//   node goat/build.mjs            redraw from the saved activity
//   node goat/build.mjs --fetch    ask GitHub for the latest year first (needs GITHUB_TOKEN)
//
// To change a project card, edit projects.mjs. To change the colors, edit themes.mjs.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { scene } from './scene.mjs';
import { projects, card } from './projects.mjs';
import * as themes from './themes.mjs';

const LOGIN = 'glendonC';
const ACTIVITY = new URL('./activity.json', import.meta.url);
const ASSETS = new URL('../assets/', import.meta.url);

// What the camera sees: [x, y, width, height]. Phones get a tighter crop.
const VIEWS = { '': [-420, -286, 840, 500], '-phone': [-278, -286, 556, 500] };

/** Contributions per day for the past year: the same numbers as the green squares on the profile. */
async function fetchYear(login) {
  const res = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { authorization: `bearer ${process.env.GITHUB_TOKEN}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      query: 'query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }',
      variables: { login },
    }),
  });
  const { data, errors, message } = await res.json();
  const weeks = data?.user?.contributionsCollection.contributionCalendar.weeks;
  if (!weeks) throw new Error(`GitHub did not return the year (${res.status}): ${errors?.[0].message ?? message}`);
  const days = Object.fromEntries(weeks.flatMap(w => w.contributionDays).map(d => [d.date, d.contributionCount]));
  // An empty year means the request went wrong, and it would flatten the island.
  if (!Object.values(days).some(Boolean)) throw new Error('GitHub returned a year with no contributions. Keeping the old picture.');
  return days;
}

if (process.argv.includes('--fetch')) writeFileSync(ACTIVITY, JSON.stringify(await fetchYear(LOGIN), null, 2) + '\n');
const days = JSON.parse(readFileSync(ACTIVITY, 'utf8'));

mkdirSync(ASSETS, { recursive: true });
const save = (name, svg) => writeFileSync(new URL(`${name}.svg`, ASSETS), svg);
for (const [time, theme] of Object.entries(themes)) {
  for (const [crop, view] of Object.entries(VIEWS)) save(`year-${time}${crop}`, scene(days, theme, view));
  for (const project of projects) save(`${project.id}-${time}`, card(project, theme));
}
