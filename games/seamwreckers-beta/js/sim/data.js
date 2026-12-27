// Seamwreckers Beta: the drivers, their cars, what they throw, and the three games. Produced by Jack Orville Rose Jr
// The drivers are the riders of Seamrippers, on the one night a year they wake up wrong.
export const CARS = {
  biscuit: { name: 'Burnt Biscuit', was: 'Biscuit', kind: 'Teddy bear', car: 'The Range', what: 'A cast-iron stove with the fire still in', col: '#ff7a2a', top: 33, acc: 23, turn: 2.35, hp: 118, mass: 1.25, len: 2.0, wid: 1.25, sp: 'stoke', spn: 'Stoke', spt: 'Spits three hot coals that leave the ground burning', cd: 11, bars: [3, 3, 4, 4], line: 'Somebody left him by the fire. He remembers who.' },
  clover: { name: 'Hollow Clover', was: 'Clover', kind: 'Lop rabbit', car: 'The Perambulator', what: 'A black pram with nobody in it', col: '#e9dfd0', top: 36, acc: 27, turn: 2.75, hp: 88, mass: .85, len: 1.8, wid: 1.05, sp: 'burrow', spn: 'Burrow', spt: 'Goes under the floor and comes up beneath the nearest rival', cd: 12, bars: [4, 5, 2, 4], line: 'If you hear scratching under the floor, move.' },
  moss: { name: 'Drowned Moss', was: 'Moss', kind: 'Tree frog', car: 'The Tub', what: 'A claw-foot bath that never quite empties', col: '#86d84a', top: 34, acc: 24, turn: 2.6, hp: 104, mass: 1.1, len: 1.95, wid: 1.2, sp: 'tongue', spn: 'Tongue', spt: 'Grabs whoever is in front, reels them in and stuns them', cd: 9, bars: [3, 4, 3, 3], line: 'He was left in the bath. He liked it there.' },
  juniper: { name: 'Cinder Juniper', was: 'Juniper', kind: 'Red fox', car: 'The Fiddle', what: 'A violin case built for speed', col: '#3df0a0', top: 39.5, acc: 27, turn: 2.45, hp: 84, mass: .85, len: 2.15, wid: 1.05, sp: 'foxfire', spn: 'Foxfire', spt: 'Five green flames that find their own way', cd: 11, bars: [5, 4, 2, 4], line: 'The tune gets faster. You will not.' },
  domino: { name: 'Domino, Undertaker', was: 'Domino', kind: 'Panda', car: 'The Upright', what: 'Half a piano, out of tune on purpose', col: '#dfe6ff', top: 31, acc: 21, turn: 2.2, hp: 128, mass: 1.4, len: 2.0, wid: 1.35, sp: 'chord', spn: 'Dead Chord', spt: 'One terrible chord throws everything near him into the air', cd: 12, bars: [2, 2, 5, 4], line: 'He has a hole measured for everybody.' },
  zip: { name: 'Frostbit Zip', was: 'Zip', kind: 'Penguin', car: 'The Icebox', what: 'An old fridge with the door open', col: '#66d9ff', top: 40.5, acc: 25, turn: 2.3, hp: 86, mass: .95, len: 2.05, wid: 1.1, sp: 'snap', spn: 'Cold Snap', spt: 'A blast of cold that freezes rivals where they are', cd: 12, bars: [5, 4, 2, 3], line: 'The light inside goes out when you shut the door. He checked.' },
  tuba: { name: 'Dirge Tuba', was: 'Tuba', kind: 'Elephant', car: 'The Boiler', what: 'A steam engine with a brass throat', col: '#ff4a3a', top: 28.5, acc: 19, turn: 2.05, hp: 150, mass: 1.75, len: 2.2, wid: 1.45, sp: 'dirge', spn: 'Dirge', spt: 'A long low note that pushes cars back and shakes them apart', cd: 13, bars: [1, 2, 5, 4], line: 'An elephant never forgets. This one never forgives either.' },
  pickle: { name: 'Nine-Times Pickle', was: 'Pickle', kind: 'Tabby cat', car: 'The Treadle', what: 'A sewing machine with three wheels', col: '#f6e23a', top: 37, acc: 29, turn: 3.0, hp: 80, mass: .75, len: 1.75, wid: .95, sp: 'needlework', spn: 'Needlework', spt: 'Stitches a rival full of needles, then pulls the thread', cd: 10, bars: [4, 5, 1, 4], line: 'Eight down.' },
  waffles: { name: 'Bad Dog Waffles', was: 'Waffles', kind: 'Spaniel', car: 'The Kennel', what: 'A kennel with an engine and a very long chain', col: '#ff3d3d', top: 35, acc: 25, turn: 2.5, hp: 100, mass: 1.05, len: 2.0, wid: 1.2, sp: 'leash', spn: 'Off the Leash', spt: 'Lets go of two sets of wind-up teeth', cd: 12, bars: [4, 3, 3, 3], line: 'Nobody has ever called him that twice.' },
  nap: { name: 'Eucalypta Never-Wakes', was: 'Eucalypta', kind: 'Koala', car: 'The Four-Poster', what: 'A bed. She has not got out of it', col: '#b98cff', top: 32, acc: 22, turn: 2.35, hp: 112, mass: 1.2, len: 2.15, wid: 1.3, sp: 'draught', spn: 'Sleeping Draught', spt: 'A cloud that sends rivals off while they are driving', cd: 12, bars: [3, 3, 4, 3], line: 'She sewed her own eyes shut to stay in.' },
  thread: { name: 'Old Threadbare', was: 'Old Threadbare', kind: 'The first bear', car: 'The Loom', what: 'A hand loom that pulls instead of weaves', col: '#ff2f4e', top: 34, acc: 24, turn: 2.45, hp: 122, mass: 1.25, len: 2.1, wid: 1.3, sp: 'unravel', spn: 'Unravel', spt: 'Hooks up to three rivals and winds their light into his own', cd: 13, bars: [3, 3, 4, 5], line: 'He was here before the house.', lock: 0 },
  moth: { name: 'The Moth', was: 'The Moth', kind: 'Moth', car: 'The Chandelier', what: 'Glass, candles and no wheels at all', col: '#ffc24a', top: 38, acc: 26, turn: 2.8, hp: 94, mass: .8, len: 1.9, wid: 1.25, hover: 1, sp: 'dust', spn: 'Dust', spt: 'A storm of wings that blinds and eats whatever is near', cd: 13, bars: [4, 4, 2, 5], line: 'It only ever wanted the light.', lock: 1 },
};
export const ROSTER = ['biscuit', 'clover', 'moss', 'juniper', 'domino', 'zip', 'tuba', 'pickle', 'waffles', 'nap', 'thread', 'moth'];
export const BARS = ['Speed', 'Handling', 'Light', 'Special'];

// what can be picked up. from: the first game that has it
export const WEAPONS = {
  seeker: { name: 'Threaded Needle', n: 2, w: 10, from: 0, dmg: 13, speed: 50, turn: 2.5, life: 3.4, note: 'Follows the car you are aiming at' },
  knitter: { name: 'Knitting Needle', n: 2, w: 9, from: 0, dmg: 24, speed: 96, life: 1.2, note: 'Straight, fast and heavy' },
  button: { name: 'Bouncing Buttons', n: 3, w: 9, from: 0, dmg: 17, speed: 44, life: 4.2, splash: 4.6, note: 'Bounce off walls until they hit somebody' },
  thimble: { name: 'Thimble Mortar', n: 2, w: 7, from: 0, dmg: 28, speed: 30, life: 5, splash: 8.5, note: 'Goes up. Comes down' },
  tacks: { name: 'Tacks', n: 3, w: 8, from: 0, dmg: 15, life: 45, note: 'Dropped behind you. Mind your own' },
  zap: { name: 'Static', n: 2, w: 6, from: 0, dmg: 11, range: 24, note: 'Jumps between up to three cars' },
  moths: { name: 'Jar of Moths', n: 1, w: 7, from: 1, dmg: 3.4, speed: 30, turn: 2.2, life: 7, note: 'They cling, and they are hungry' },
  glue: { name: 'Glue Pot', n: 2, w: 7, from: 1, dmg: 0, life: 13, note: 'Nobody turns or hops in glue' },
  snips: { name: 'Snips', n: 1, w: 5, from: 1, dmg: 21, speed: 58, life: 3.2, note: 'Scissors that come back' },
  iron: { name: 'Flat Iron', n: 1, w: 6, from: 2, dmg: 30, life: 2.2, note: 'Two hot seconds. Ram something' },
  decoy: { name: 'False Light', n: 1, w: 6, from: 2, dmg: 17, life: 6.5, splash: 8, note: 'Everyone chases it. Then it goes off' },
};
export const WLIST = Object.keys(WEAPONS);
export const ITEMS = { patch: { name: 'Patch', w: 9 }, bigpatch: { name: 'New Stuffing', w: 0 }, wick: { name: 'Wick', w: 7 }, shield: { name: 'Thimble Shield', w: 4 } };
export const PIN = { dmg: 1.25, rate: .11, speed: 128, life: .47 };

export const DIFF = [
  { name: 'Drowsy', note: 'Rivals are slow to notice you', aim: .16, react: .55, fire: 1.7, dmg: .55, mob: 1, turbo: .25, heal: .55, regen: 1.35 },
  { name: 'Restless', note: 'The way it was meant to be', aim: .085, react: .32, fire: 1.1, dmg: .8, mob: 2, turbo: .5, heal: .45, regen: 1 },
  { name: 'Wide awake', note: 'They have been waiting all year', aim: .045, react: .18, fire: .8, dmg: 1, mob: 3, turbo: .8, heal: .4, regen: .9 },
  { name: 'Night terror', note: 'Opens when you finish any game', aim: .02, react: .1, fire: .6, dmg: 1.25, mob: 5, turbo: 1, heal: .35, regen: .85 },
];

export const READY = [0]; // which of the three nights can be played
export const GAMES = [
  { id: 'lights', n: 1, title: 'Seamwreckers', short: 'Seamwreckers', year: 'Two o’clock', col: '#ffb14a', rule: 'Last light burning wins', how: ['Every car runs on a night light. When the light goes out, so do you.', 'Each time a car is wrecked, a lamp in the arena goes out with it.', 'Turn your headlights off in the dark and rivals lose you. The Lint does not.'],
    arenas: ['cellar', 'row', 'hospital', 'garden', 'attic'],
    intro: 'The clocks go back once a year, and one hour happens twice. The first time, it belongs to the house. The second time, it belongs to whatever the toys are afraid of. Tonight twelve toys climbed off one bed with their eyes open and nobody behind them. They went down to the cellar and built cars.' },
  { id: 'moths', n: 2, title: 'Moth Season', short: 'Moth Season', year: 'The second night', col: '#d9c27a', rule: 'First to wind enough golden thread', how: ['Golden thread is lying about. Drive over a spool to wind it on.', 'Wreck a car and it drops half of what it was carrying.', 'Moths are eating the floor. When it starts to fray, be somewhere else.'],
    arenas: ['mill', 'wardrobe', 'carpet', 'theatre', 'shade'],
    intro: 'They all woke up sewn, brushed and sorry, and nobody spoke of it. But somebody had left the wardrobe open that night. Things laid eggs in it. A year later the clocks went back again, and the floor of the hour had holes.' },
  { id: 'unpick', n: 3, title: 'The Long Unpicking', short: 'The Long Unpicking', year: 'The last night', col: '#ff5a5f', rule: 'Stay in the light and outlast them all', how: ['One light is left, and it moves. Inside it you are safe.', 'Outside it, the dark unpicks you a stitch at a time.', 'Everybody has two spares. The light gets smaller.'],
    arenas: ['railway', 'globe', 'clock', 'musicbox', 'selvedge'],
    intro: 'The third year the hour did not end. Its edge was coming undone, a stitch at a time, and something was on the other end of the thread, pulling. There was one light left in it. The light would not keep still.' },
];

// what each driver finds at the end of each game: one short epilogue apiece
export const ENDINGS = {
  biscuit: ['Biscuit sat by the cold stove until the real two o’clock. Then he opened the little door and shut the dream inside. The kitchen has been warm ever since. Nobody has lit it.', 'He ate the last moth. It tasted of jumpers.', 'He held the last thread over the fire and waited. It asked him nicely. He let go.'],
  clover: ['Clover dug all night. In the morning there was one new hole in the garden and no pram. She will not say what the other end comes out of.', 'She lined the burrow with golden thread. It is very bright down there now, and something is reading.', 'The unpicking followed her down the hole. Only she came back up. She filled it in twice.'],
  moss: ['Moss let the water out. It took four hours and it was not all water.', 'He croaked once. Every moth in the wardrobe answered, a long way off, in the wrong voice.', 'He pulled the plug on the dark. It went round and round, like everything does.'],
  juniper: ['Juniper played the last tune with one string left. The shadows danced until it broke, and then they had nowhere to stand.', 'She restrung the fiddle in gold. It only plays things that have not happened yet.', 'She played the thread like a string, and the thing at the far end finally slept.'],
  domino: ['Domino shut the lid. It stayed shut, although it did not want to.', 'He buried the wardrobe. It was a good service. It knocked.', 'He measured the dark and found it was exactly his size. He declined.'],
  zip: ['Zip closed the fridge from the inside and saw that the light does stay on. There is somebody in there to look after it.', 'He froze the last egg. It is behind the peas. Please do not tidy.', 'He froze the edge of the night where it had frayed. If you walk softly, it holds.'],
  tuba: ['Tuba played the last note and held it. Glasses broke in houses that have not been built.', 'She never forgot who opened the wardrobe. She has let them know.', 'She put her foot on the thread. That was all. It was enough.'],
  pickle: ['Pickle counted. One left. She has decided to be careful with it, starting tomorrow.', 'She batted the golden thread down the stairs and followed it. The stairs went on longer than usual.', 'She caught the end of the thread, sat on it, and would not get up for anyone.'],
  waffles: ['Waffles brought the light back in his mouth and put it down on the bed. Good boy, said somebody. He has been looking for them ever since.', 'He chased the last moth home and learned where home is. He sleeps with one eye open now, on that side.', 'He fetched it. Whatever was pulling, he fetched it. It is under the porch.'],
  nap: ['Eucalypta did not wake up. She won, she turned over, and the dream was very careful not to disturb her.', 'The moths ate her blanket and found another blanket under it. They are still going.', 'She undid the stitches, opened her eyes, looked at the dark, and it looked away first.'],
  thread: ['Old Threadbare wound the hour back onto his spool. There is a little less of him than there was, and a little more of it.', 'He mended the wardrobe with himself. If you find a button in your coat, leave it.', 'It was his thread all along. He tied it off, bit it, and was finished.'],
  moth: ['It reached the light at last. It was only a lamp. It has decided to love it anyway.', 'It could not eat its own children. It ate the season instead.', 'At the end there was one small light in all that dark, and wings round it, holding still.'],
};

export const LANDS = { // a name, a line of story and the light in one word, for every arena
  cellar: { name: 'The Coal Cellar', say: 'The furnace has not been lit since spring. It is lit.', g: 0 }, row: { name: 'Button Row', say: 'Somebody built a street for the toys. Nobody built the lights in the windows.', g: 0 }, hospital: { name: 'The Toys’ Hospital', say: 'You came here to be mended once. They kept some of you.', g: 0 }, garden: { name: 'The Drowned Garden', say: 'It has rained since the clocks changed. The pond has come to look at the house.', g: 0 }, attic: { name: 'The Attic', say: 'He was put up here when the new toys came. He has had time to build.', g: 0, boss: 'loom' },
  mill: { name: 'The Wool Mill', say: 'The machines are running. There is nothing on them but moths.', g: 1 }, wardrobe: { name: 'The Wardrobe', say: 'Do not brush against the coats. Some of them are occupied.', g: 1 }, carpet: { name: 'The Carpet Sea', say: 'Under the table it is always evening, and the pattern goes on for miles.', g: 1 }, theatre: { name: 'The Paper Theatre', say: 'The scenery changes by itself. The audience has not moved for a year.', g: 1 }, shade: { name: 'The Lampshade', say: 'Every moth goes to the light. This is the one that got there.', g: 1, boss: 'moth' },
  railway: { name: 'The Night Railway', say: 'The last train has a lamp on it. Do not miss the last train.', g: 2 }, globe: { name: 'The Broken Globe', say: 'It is always snowing here. Something outside is looking in.', g: 2 }, clock: { name: 'The Clockworks', say: 'The lamp swings with the pendulum. The hour is nearly up, and then it is not.', g: 2 }, musicbox: { name: 'The Music Box', say: 'Wind it and she dances. Nobody wound it.', g: 2 }, selvedge: { name: 'The Selvedge', say: 'This is where the night is hemmed. Somebody is unpicking it.', g: 2, boss: 'unpicker' },
};
