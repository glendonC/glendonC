// Light mode is morning. Dark mode is night. Same place, same dog.
const from = { pitch: 16, sun: [-0.6, -0.7, 0.8], corner: 1.15 };

export const day = {
  land: { ...from, key: '#fff0d2', keyPower: 1.05, sky: '#c9e4ff', skyPower: 0.66, bounce: '#ffd9a8', bouncePower: 0.34 },
  dog: { ...from, key: '#fff0d2', keyPower: 1.2, sky: '#dfeaff', skyPower: 0.78, bounce: '#ffd9a8', bouncePower: 0.36 },
  air: { ...from, key: '#fff3dc', keyPower: 0.42, sky: '#dcefff', skyPower: 0.92, bounce: '#c4e2fb', bouncePower: 0.72, corner: 0.6 },
  sky: [[0, '#1f78d1'], [0.38, '#62b8f0'], [0.68, '#ffe9bf'], [1, '#ffcf86']], glow: ['#fff2cc', '#c9ebff'],
  near: { snow: '#ffffff', rock: ['#7fa0c6', '#6585b0'], grass: ['#58b67c', '#46a274'], pine: ['#2f9468', '#227553'] },
  far: { snow: '#ffffff', rock: ['#a9cbea', '#98bee3'], grass: ['#a9cbea', '#98bee3'] },
  seorak: ['#2b83dc', '#58b0f2'], salidium: ['#12928c', '#48c0a8'],
};

export const night = {
  asleep: true,
  land: { ...from, key: '#cfe2ff', keyPower: 0.34, sky: '#4f7fb4', skyPower: 0.36, bounce: '#2f9aa8', bouncePower: 0.16 },
  dog: { ...from, key: '#fff3d6', keyPower: 0.84, sky: '#b9d2ea', skyPower: 0.5, bounce: '#a9c6cf', bouncePower: 0.26 },
  air: { ...from, key: '#cfe2ff', keyPower: 0.12, sky: '#5f94c8', skyPower: 0.42, bounce: '#3f78ac', bouncePower: 0.34, corner: 0.6 },
  sky: [[0, '#060c1c'], [0.45, '#0d2450'], [0.75, '#18507f'], [1, '#2b7f97']], glow: ['#2f8aa8', '#235f96'],
  near: { snow: '#ffffff', rock: ['#7fa0c6', '#6585b0'], grass: ['#58b67c', '#46a274'], pine: ['#2f9468', '#227553'] },
  far: { snow: '#e4efff', rock: ['#6f93bd', '#6388b4'], grass: ['#6f93bd', '#6388b4'] },
  seorak: ['#164584', '#0c2348'], salidium: ['#0f6163', '#08302f'],
};

/** The cards are lit like a photo studio: bright on the dog even when the wall is dark. */
export const studio = t => ({ ...day.dog, pitch: 22, ...(t.asleep && { keyPower: 1, skyPower: 0.62, bounce: '#9cc4ec' }) });
