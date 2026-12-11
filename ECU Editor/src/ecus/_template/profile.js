// order: 99
// Copy this folder to ecus/<id>, change every line marked CHANGE, then run: python build.py
// Helpers you can use: findAscii(d, text, from, to), rd(d, address, type), par(address, raw), tab(address, fn), base(), F()
ECU({
  id: '_template',                                 // CHANGE: same as the folder name
  name: 'My ECU',                                  // CHANGE: shown in the header
  be: true,                                        // CHANGE: true = big-endian (PowerPC), false = little-endian (TriCore)

  // CHANGE: is this file ours? Return null for "no", or {build, known}. Look at the bytes, never the file name.
  // Runs before the byte order is set, so use findAscii or single bytes here, not rd().
  detect: d => findAscii(d, 'MY-SOFTWARE-ID', 0x20000, 0x30000) < 0 ? null : {build: 'stock', known: true},

  // CHANGE: the checksum. blocks() lists what is checked; fix() repairs d in place and returns the words it changed.
  // For Bosch ME17-style CRC blocks these two lines are enough:  blocks: d => blocks(d), fix: d => fixChecksums(d),
  blocks: d => [],                                 // [{n: 'Calibration', r: [[0x20000, 0x40000]], checked: true, ok: true, fix: true}]
  fix: d => [],                                    // [{at: 0x3FFFC, t: 'u32'}]

  cal: 'Calibration is 0x20000–0x3FFFF.',          // CHANGE: shown on the Hex page
  home: 'for my ECU.',                             // CHANGE: "<n> tables and <n> named settings …"
  ckText: 'How this checksum works.',
  ckNote: 'Not tested on a car.',

  findings: [],                                    // [['Title', 'Text', 'group:rev', 'Button text']]
  quick: [],                                       // [['Heading'], {id, n, d, w, inp: ['rpm', 5800, 4000, 6500], f: v => [par(0x20000, v)]}]
});
