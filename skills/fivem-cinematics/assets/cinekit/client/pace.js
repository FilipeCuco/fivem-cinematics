// Holds the game to an even number of pictures a second while it is filmed.
// A recorder takes 60 pictures a second. When the game draws 70 or 140 of them, some moments are recorded twice and others never,
// and every camera move seems to stumble. (JavaScript, because Lua has no clock on the client that goes on inside one picture.)
let pace = null, next = 0;
const clock = typeof performance !== 'undefined' && performance.now ? () => performance.now() : () => Date.now();
exports('Pace', fps => {
  if (pace !== null) { clearTick(pace); pace = null; }
  if (!fps) return;
  const step = 1000 / fps; next = clock() + step;
  pace = setTick(() => { while (clock() < next); const now = clock(); next += step; if (next < now) next = now + step; });
});
