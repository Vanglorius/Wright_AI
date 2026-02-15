/* === Cee-Lo (4-5-6) Dice Game === */

class CeeLoGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.bankerIndex = 0;
    this.betAmount = 10;
    this.phase = 'setup'; // setup, banker-roll, player-roll, results
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Cee-Lo (4-5-6)</strong> — Roll 3 dice. 4-5-6 is an instant win, 1-2-3 is an instant loss.
        Triples beat everything (6-6-6 is best). A pair + point: higher point wins.
        The banker rolls first; players try to beat the banker.
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players (including you)</label>
        <select id="ceelo-players">
          <option value="2">2 Players</option>
          <option value="3" selected>3 Players</option>
          <option value="4">4 Players</option>
          <option value="5">5 Players</option>
          <option value="6">6 Players</option>
        </select>
        <label>Starting Money</label>
        <select id="ceelo-money">
          <option value="50">$50</option>
          <option value="100" selected>$100</option>
          <option value="200">$200</option>
          <option value="500">$500</option>
        </select>
        <label>Bet Per Round</label>
        <select id="ceelo-bet">
          <option value="5">$5</option>
          <option value="10" selected>$10</option>
          <option value="25">$25</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const numPlayers = parseInt(document.getElementById('ceelo-players').value);
    const money = parseInt(document.getElementById('ceelo-money').value);
    this.betAmount = parseInt(document.getElementById('ceelo-bet').value);

    this.players = [];
    for (let i = 0; i < numPlayers; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        money: money,
        isHuman: i === 0,
        dice: [],
        result: null,
      });
    }
    this.bankerIndex = 0;
    this.startRound();
  }

  startRound() {
    // Reset results
    this.players.forEach(p => { p.dice = []; p.result = null; });
    this.phase = 'banker-roll';
    this.currentPlayerIndex = this.bankerIndex;
    this.renderGame();
  }

  renderGame() {
    const banker = this.players[this.bankerIndex];
    const isBankerHuman = banker.isHuman;

    let html = `
      <div class="game-info">
        <strong>Round Banker:</strong> ${banker.name} &nbsp;|&nbsp;
        <strong>Bet:</strong> $${this.betAmount} per player
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Money</th><th>Role</th><th>Dice</th><th>Result</th></tr>
    `;

    this.players.forEach((p, i) => {
      const isCurrent = i === this.currentPlayerIndex;
      const role = i === this.bankerIndex ? 'Banker' : 'Player';
      const diceStr = p.dice.length ? p.dice.join(' - ') : '-';
      const resultStr = p.result ? p.result.label : '-';
      html += `<tr class="${isCurrent ? 'active' : ''} ${p.result && p.result.type === 'win456' ? 'winner' : ''}">
        <td>${p.name}</td>
        <td>$${p.money}</td>
        <td>${role}</td>
        <td>${diceStr}</td>
        <td>${resultStr}</td>
      </tr>`;
    });
    html += '</table>';

    html += '<div class="dice-tray" id="ceelo-dice"></div>';
    html += '<div id="ceelo-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="ceelo-actions"></div>';
    html += '<div class="game-log" id="ceelo-log"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  updateActions() {
    const actions = document.getElementById('ceelo-actions');
    const status = document.getElementById('ceelo-status');
    const current = this.players[this.currentPlayerIndex];

    if (this.phase === 'banker-roll' || this.phase === 'player-roll') {
      if (!current.result) {
        if (current.isHuman) {
          status.textContent = `${current.name}: Roll your dice!`;
          status.className = 'status-bar info';
          actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.rollForCurrent()">Roll Dice</button>`;
        } else {
          status.textContent = `${current.name} is rolling...`;
          status.className = 'status-bar neutral';
          actions.innerHTML = '';
          setTimeout(() => this.rollForCurrent(), 800);
        }
      }
    } else if (this.phase === 'results') {
      this.showResults();
    }
  }

  rollForCurrent() {
    const player = this.players[this.currentPlayerIndex];
    let result = null;
    let attempts = 0;
    let lastDice = [];

    // In Cee-Lo you keep rolling until you get a scoring combination (max 3 rolls)
    const doRoll = () => {
      attempts++;
      const dice = Dice.roll(3);
      lastDice = dice;
      player.dice = dice;
      result = CeeLoGame.evaluate(dice);

      const tray = document.getElementById('ceelo-dice');
      Dice.render(tray, dice);

      return Dice.animateRoll(tray, dice).then(() => {
        Dice.render(tray, dice);

        if (result || attempts >= 3) {
          if (!result) {
            result = { type: 'nothing', rank: -1, label: 'No Score (re-roll)' };
          }
          player.result = result;
          this.renderGame();
          this.advancePlayer();
        } else {
          // No scoring combo, roll again
          const log = document.getElementById('ceelo-log');
          if (log) {
            const p = document.createElement('p');
            p.textContent = `${player.name} rolled ${dice.join('-')} — no combo, rolling again...`;
            log.prepend(p);
          }
          setTimeout(doRoll, 600);
        }
      });
    };

    doRoll();
  }

  advancePlayer() {
    if (this.phase === 'banker-roll') {
      // Banker done, check for auto-win/loss
      const bankerResult = this.players[this.bankerIndex].result;
      if (bankerResult.type === 'win456') {
        this.logMsg(`Banker rolled 4-5-6! Banker wins all bets!`);
        this.phase = 'results';
        this.resolveResults();
        return;
      }
      if (bankerResult.type === 'loss123') {
        this.logMsg(`Banker rolled 1-2-3! Banker loses to all players!`);
        this.phase = 'results';
        this.resolveResults();
        return;
      }
      // Move to players
      this.phase = 'player-roll';
      this.currentPlayerIndex = this.getNextNonBanker(this.bankerIndex);
      this.renderGame();
    } else if (this.phase === 'player-roll') {
      const next = this.getNextNonBanker(this.currentPlayerIndex);
      if (next === -1) {
        this.phase = 'results';
        this.resolveResults();
      } else {
        this.currentPlayerIndex = next;
        this.renderGame();
      }
    }
  }

  getNextNonBanker(afterIndex) {
    for (let i = 1; i < this.players.length; i++) {
      const idx = (afterIndex + i) % this.players.length;
      if (idx !== this.bankerIndex && !this.players[idx].result) {
        return idx;
      }
    }
    return -1;
  }

  resolveResults() {
    const banker = this.players[this.bankerIndex];
    const bankerResult = banker.result;

    this.players.forEach((p, i) => {
      if (i === this.bankerIndex) return;

      if (bankerResult.type === 'win456') {
        // Banker auto-wins
        p.money -= this.betAmount;
        banker.money += this.betAmount;
        this.logMsg(`${banker.name} takes $${this.betAmount} from ${p.name}`);
      } else if (bankerResult.type === 'loss123') {
        // Banker auto-loses
        banker.money -= this.betAmount;
        p.money += this.betAmount;
        this.logMsg(`${banker.name} pays $${this.betAmount} to ${p.name}`);
      } else {
        const pResult = p.result;
        if (!pResult || pResult.type === 'nothing') {
          // Player failed to score, banker wins
          p.money -= this.betAmount;
          banker.money += this.betAmount;
          this.logMsg(`${p.name} has no score — ${banker.name} wins $${this.betAmount}`);
        } else if (pResult.type === 'win456') {
          banker.money -= this.betAmount;
          p.money += this.betAmount;
          this.logMsg(`${p.name} rolled 4-5-6! Takes $${this.betAmount} from banker`);
        } else if (pResult.type === 'loss123') {
          p.money -= this.betAmount;
          banker.money += this.betAmount;
          this.logMsg(`${p.name} rolled 1-2-3! Loses $${this.betAmount} to banker`);
        } else if (pResult.rank > bankerResult.rank) {
          banker.money -= this.betAmount;
          p.money += this.betAmount;
          this.logMsg(`${p.name} (${pResult.label}) beats banker (${bankerResult.label}) — wins $${this.betAmount}`);
        } else if (pResult.rank < bankerResult.rank) {
          p.money -= this.betAmount;
          banker.money += this.betAmount;
          this.logMsg(`${p.name} (${pResult.label}) loses to banker (${bankerResult.label}) — loses $${this.betAmount}`);
        } else {
          this.logMsg(`${p.name} ties with banker — push (no exchange)`);
        }
      }
    });

    this.renderGame();
    this.showRoundEnd();
  }

  showRoundEnd() {
    const actions = document.getElementById('ceelo-actions');
    const status = document.getElementById('ceelo-status');

    // Check for elimination
    const alive = this.players.filter(p => p.money > 0);
    if (alive.length <= 1) {
      const winner = alive[0] || this.players[0];
      status.textContent = `Game Over! ${winner.name} wins with $${winner.money}!`;
      status.className = 'status-bar win';
      actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.showSetup()">New Game</button>`;
      return;
    }

    // Rotate banker
    status.textContent = 'Round complete!';
    status.className = 'status-bar info';
    actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.nextRound()">Next Round</button>`;
  }

  nextRound() {
    // Rotate banker, skipping eliminated players
    let next = (this.bankerIndex + 1) % this.players.length;
    while (this.players[next].money <= 0 && next !== this.bankerIndex) {
      next = (next + 1) % this.players.length;
    }
    this.bankerIndex = next;
    this.startRound();
  }

  logMsg(msg) {
    const log = document.getElementById('ceelo-log');
    if (log) {
      const p = document.createElement('p');
      p.textContent = msg;
      log.prepend(p);
    }
  }

  static evaluate(dice) {
    const s = Dice.sorted(dice);
    const counts = Dice.counts(dice);
    const vals = Object.keys(counts).map(Number);

    // Check 4-5-6
    if (s[0] === 4 && s[1] === 5 && s[2] === 6) {
      return { type: 'win456', rank: 1000, label: '4-5-6 (Instant Win!)' };
    }

    // Check 1-2-3
    if (s[0] === 1 && s[1] === 2 && s[2] === 3) {
      return { type: 'loss123', rank: -1000, label: '1-2-3 (Instant Loss!)' };
    }

    // Check triples
    if (vals.length === 1) {
      const tripleVal = vals[0];
      // Rank: triples range from 100 + value (111=101, ..., 666=106)
      return { type: 'triple', rank: 100 + tripleVal, label: `Triple ${tripleVal}s` };
    }

    // Check pair + point
    for (const [val, count] of Object.entries(counts)) {
      if (count === 2) {
        const pairVal = Number(val);
        // The point is the die that's NOT part of the pair
        const pointVal = dice.find(d => d !== pairVal);
        if (pointVal !== undefined) {
          return { type: 'point', rank: pointVal, label: `Pair of ${pairVal}s, Point: ${pointVal}` };
        }
      }
    }

    // No scoring combination
    return null;
  }

  cleanup() {}
}

CeeLoGame.title = 'Cee-Lo (4-5-6)';
