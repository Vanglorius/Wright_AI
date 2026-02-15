/* === App Controller === */

const games = {
  ceelo: CeeLoGame,
  ship: ShipGame,
  boston: BostonGame,
  pig: PigGame,
  beetle: BeetleGame,
  farkle: FarkleGame,
  bunco: BuncoGame,
  zanzibar: ZanzibarGame,
  chicago: ChicagoGame,
  sevens: SevensGame,
};

let currentGame = null;

function loadGame(id) {
  const GameClass = games[id];
  if (!GameClass) return;

  document.getElementById('menu').classList.add('hidden');
  document.getElementById('game-area').classList.remove('hidden');
  document.getElementById('back-btn').classList.remove('hidden');
  document.getElementById('header-title').textContent = GameClass.title || 'Game';

  const container = document.getElementById('game-container');
  container.innerHTML = '';
  currentGame = new GameClass(container);
  currentGame.init();
}

function showMenu() {
  if (currentGame && currentGame.cleanup) currentGame.cleanup();
  currentGame = null;

  document.getElementById('menu').classList.remove('hidden');
  document.getElementById('game-area').classList.add('hidden');
  document.getElementById('back-btn').classList.add('hidden');
  document.getElementById('header-title').textContent = 'Dice Game Hub';
  document.getElementById('game-container').innerHTML = '';
}
