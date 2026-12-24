// Light mode is a sunny day. Dark mode is the night shift. Same desk, same dog.
const from = { pitch: 16, sun: [-0.6, -0.7, 0.8], corner: 1.15 };

export const day = {
  dog: { ...from, key: '#fff0d2', keyPower: 1.2, sky: '#dfeaff', skyPower: 0.78, bounce: '#ffd9a8', bouncePower: 0.36 },
  air: { ...from, key: '#fff3dc', keyPower: 0.42, sky: '#dcefff', skyPower: 0.92, bounce: '#c4e2fb', bouncePower: 0.72, corner: 0.6 },
  sky: [[0, '#1f78d1'], [0.42, '#62b8f0'], [0.74, '#ffe9bf'], [1, '#ffcf86']],
  seorak: ['#2b83dc', '#58b0f2'], salidium: ['#12928c', '#48c0a8'],
};

export const night = {
  night: true,
  dog: { ...from, key: '#fff0d2', keyPower: 1.02, sky: '#d3e2ff', skyPower: 0.6, bounce: '#8fc0f0', bouncePower: 0.4 },
  air: { ...from, key: '#cfe2ff', keyPower: 0.14, sky: '#5f94c8', skyPower: 0.46, bounce: '#3f78ac', bouncePower: 0.36, corner: 0.6 },
  sky: [[0, '#060c1c'], [0.45, '#0d2450'], [0.8, '#1a558a'], [1, '#2f86a4']],
  seorak: ['#164584', '#0c2348'], salidium: ['#0f6163', '#08302f'],
};
