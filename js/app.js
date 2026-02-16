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

/* === Event Delegation (mobile-friendly) ===
 * Instead of inline onclick="..." attributes (unreliable on some mobile
 * browsers), we use a single delegated click listener on the document.
 * Game cards use data-game, action buttons use data-action.
 */
document.addEventListener('click', function (e) {
  // Game card selection from the menu
  var card = e.target.closest('[data-game]');
  if (card) {
    e.preventDefault();
    loadGame(card.dataset.game);
    return;
  }

  // Back button
  if (e.target.closest('#back-btn')) {
    e.preventDefault();
    showMenu();
    return;
  }

  // Game action buttons: data-action="methodName"
  var actionBtn = e.target.closest('[data-action]');
  if (actionBtn && currentGame) {
    e.preventDefault();
    var method = actionBtn.dataset.action;
    if (typeof currentGame[method] === 'function') {
      currentGame[method]();
    }
    return;
  }
});
