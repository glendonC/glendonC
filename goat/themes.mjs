// Light mode is a clear morning in the mountains. Dark mode is the same island under the
// northern lights, and the goat has gone to bed.
//
// Orange is the one loud color. It belongs to the sun, the fires and whatever the goat has to say.
// land runs from no contributions (0, water) to the biggest day of the year (1, snow).
export const day = {
  land: [[0, '#2f9fdc'], [0.02, '#ffae4f'], [0.09, '#ffc064'], [0.135, '#dfd067'], [0.185, '#8ccb6b'], [0.27, '#31b083'], [0.36, '#129ca4'], [0.48, '#187fc4'], [0.6, '#2862bb'], [0.76, '#5b8bd8'], [0.88, '#d5e6fa'], [1, '#ffffff']],
  sun: '#ff7a2f', shadeLeft: '#1f5688', left: 0.2, shadeRight: '#0f2f60', right: 0.46, rim: 0.42, nook: 0.42,
  haze: '#cfe9ff', hazeAmount: 0.5,
  rock: ['#4a7aa8', '#a9cbe6', '#294f7e', '#83add2'],
  glow: [
    [['#8cc8f5', 0.6], ['#b5dcf8', 0.34], ['#b5dcf8', 0]],
    [['#79cfd2', 0.6], ['#a9e0e2', 0.34], ['#a9e0e2', 0]],
    [['#7fc2f7', 0.85], ['#a8d6fa', 0.46], ['#a8d6fa', 0]],
  ],
  orb: ['#ffa03c', '#ff6a2a'], orbGlow: '#ffb566',
  cloud: ['#ffffff', '#d6e6f5', '#a9c8e4', '#d3e3f2'],
  sky: '#33567f', scan: '#0b8f86', panel: '#17324f', panelInk: '#cfe2f5', tree: ['#3f9d74', '#1f6a57', '#6b4a35'],
  goat: { coat: '#fdfcf8', horn: '#5a4a42', dark: '#1c2537', ear: '#dba986', shade: '#5f82b8' },
  bubble: '#ff7a2f', bubbleInk: '#14233a', ink: '#12263f', soft: '#4a607a',
};

export const night = {
  land: [[0, '#0e5c92'], [0.02, '#34608f'], [0.1, '#336b9b'], [0.16, '#24889a'], [0.26, '#1fa895'], [0.36, '#2fcfb4'], [0.48, '#2ea3e4'], [0.6, '#3278dc'], [0.76, '#73a8f3'], [0.88, '#d2e4fc'], [1, '#ffffff']],
  sun: '#35e0ac', shadeLeft: '#0b2549', left: 0.36, shadeRight: '#061634', right: 0.58, rim: 0.22, nook: 0.5,
  haze: '#0f3a68', hazeAmount: 0.55,
  rock: ['#31598a', '#1f4272', '#1c3a66', '#122b52'],
  glow: [
    [['#12a98a', 0.42], ['#118a78', 0.2], ['#118a78', 0]],
    [['#2c66d8', 0.5], ['#2652b8', 0.24], ['#2652b8', 0]],
    [['#1592b4', 0.42], ['#14789c', 0.2], ['#14789c', 0]],
  ],
  orb: ['#ffd9a6', '#ff9a4d'], orbGlow: '#ff9a4d',
  aurora: [['#2fe6b0', 0], ['#2fe6b0', 0.2], ['#3df0c0', 0.62]], fire: '#ffa24a',
  cloud: ['#5b7fb0', '#3a5c8c', '#24416c', '#6b8dbb'],
  sky: '#dcebff', scan: '#3df0c0', panel: '#eef5ff', panelInk: '#33527f', tree: ['#2f9a7c', '#13574f', '#3a2c26'],
  goat: { coat: '#f6f8fc', horn: '#8a776a', dark: '#1c2537', ear: '#c99a7c', shade: '#3f629c' },
  bubble: '#ff8a3c', bubbleInk: '#14233a', ink: '#eef5ff', soft: '#9fb4cf',
  asleep: true,
};
