/* === Farkle Dice Game === */

class FarkleGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.dice = [];
    this.selectedIndices = [];
    this.lockedIndices = [];
    this.turnScore = 0;
    this.activeDiceCount = 6;
    this.targetScore = 10000;
    this.finalRound = false;
    this.finalRoundStarter = -1;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Farkle</strong> — Roll 6 dice and set aside scoring combos.
        Single 1 = 100, Single 5 = 50. Three of a kind = value x 100 (three 1s = 1000).
        Straight (1-6) = 1500, Three pairs = 750.
        If no scoring dice appear, you "Farkle" and lose your turn points. First to 10,000 wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="farkle-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('farkle-players').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        totalScore: 0,
      });
    }
    this.currentPlayerIndex = 0;
    this.finalRound = false;
    this.finalRoundStarter = -1;
    this.startTurn();
  }

  startTurn() {
    this.dice = [];
    this.selectedIndices = [];
    this.lockedIndices = [];
    this.turnScore = 0;
    this.activeDiceCount = 6;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>${p.name}'s Turn</strong> — Turn Score: ${this.turnScore}
        &nbsp;|&nbsp; Total: ${p.totalScore} &nbsp;|&nbsp; Target: ${this.targetScore}
        ${this.finalRound ? ' (FINAL ROUND!)' : ''}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Total Score</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td><td>${pl.totalScore}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="farkle-dice"></div>';
    html += '<div id="farkle-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="farkle-actions"></div>';

    this.container.innerHTML = html;

    if (this.dice.length > 0) {
      this.renderDice();
    }
    this.updateActions();
  }

  renderDice() {
    const tray = document.getElementById('farkle-dice');
    if (!tray) return;
    Dice.render(tray, this.dice, {
      locked: this.lockedIndices,
      selected: this.selectedIndices,
      clickable: this.players[this.currentPlayerIndex].isHuman,
      onClick: (i) => this.toggleSelect(i),
    });
  }

  toggleSelect(index) {
    if (this.lockedIndices.includes(index)) return;
    const pos = this.selectedIndices.indexOf(index);
    if (pos >= 0) {
      this.selectedIndices.splice(pos, 1);
    } else {
      this.selectedIndices.push(index);
    }
    this.renderDice();
    this.updateActionButtons();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('farkle-actions');
    const status = document.getElementById('farkle-status');

    if (p.isHuman) {
      if (this.dice.length === 0) {
        status.textContent = `Roll ${this.activeDiceCount} dice!`;
        actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Dice</button>`;
      } else {
        this.updateActionButtons();
      }
    } else {
      status.textContent = `${p.name} is playing...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiTurn(), 500);
    }
  }

  updateActionButtons() {
    const actions = document.getElementById('farkle-actions');
    const status = document.getElementById('farkle-status');
    if (!actions) return;

    const selectedDice = this.selectedIndices.map(i => this.dice[i]);
    const selScore = FarkleGame.scoreSelection(selectedDice);

    if (this.selectedIndices.length > 0 && selScore > 0) {
      status.textContent = `Selected dice score: ${selScore}. Set aside and roll again, or bank total?`;
      status.className = 'status-bar info';
      const potentialTotal = this.turnScore + selScore;
      const remaining = this.activeDiceCount - this.selectedIndices.length;
      const hotDice = remaining === 0;

      let btns = `<button class="btn btn-primary" onclick="currentGame.setAsideAndRoll()">
        Set Aside & Roll${hotDice ? ' (Hot Dice! 6 new dice)' : ` (${remaining} dice)`}
      </button>`;
      btns += `<button class="btn btn-warning" onclick="currentGame.bankScore()">Bank ${potentialTotal} Points</button>`;
      actions.innerHTML = btns;
    } else if (this.selectedIndices.length > 0) {
      status.textContent = `Selected dice don't form a valid scoring combo. Try a different selection.`;
      status.className = 'status-bar neutral';
      actions.innerHTML = `<button class="btn btn-secondary" disabled>Invalid Selection</button>`;
    } else {
      status.textContent = 'Click dice to select scoring combinations, then set aside.';
      status.className = 'status-bar info';
      actions.innerHTML = '';
      if (this.turnScore > 0) {
        actions.innerHTML = `<button class="btn btn-warning" onclick="currentGame.bankScore()">Bank ${this.turnScore} Points</button>`;
      }
    }
  }

  doRoll() {
    const newDice = [];
    let diceToRoll = this.activeDiceCount;

    // Keep locked dice in position, roll the rest
    if (this.dice.length === 0) {
      for (let i = 0; i < diceToRoll; i++) {
        newDice.push(Dice.roll(1)[0]);
      }
    } else {
      for (let i = 0; i < this.dice.length; i++) {
        if (this.lockedIndices.includes(i)) {
          newDice.push(this.dice[i]);
        } else {
          newDice.push(Dice.roll(1)[0]);
        }
      }
    }

    this.dice = newDice;
    this.selectedIndices = [];

    const tray = document.getElementById('farkle-dice');
    Dice.render(tray, this.dice, { locked: this.lockedIndices });

    Dice.animateRoll(tray, this.dice, { locked: this.lockedIndices }).then(() => {
      // Check for farkle (no scoring dice among unlocked)
      const activeDice = this.dice.filter((_, i) => !this.lockedIndices.includes(i));
      if (!FarkleGame.hasAnyScoringDice(activeDice)) {
        this.farkle();
      } else {
        this.renderDice();
        this.updateActionButtons();
      }
    });
  }

  farkle() {
    const status = document.getElementById('farkle-status');
    const actions = document.getElementById('farkle-actions');
    status.textContent = `FARKLE! No scoring dice — lost ${this.turnScore} points this turn!`;
    status.className = 'status-bar lose';
    actions.innerHTML = '';
    this.turnScore = 0;
    setTimeout(() => this.endTurn(), 1500);
  }

  setAsideAndRoll() {
    const selectedDice = this.selectedIndices.map(i => this.dice[i]);
    const selScore = FarkleGame.scoreSelection(selectedDice);
    if (selScore <= 0) return;

    this.turnScore += selScore;

    // Lock selected dice
    this.selectedIndices.forEach(i => this.lockedIndices.push(i));
    this.activeDiceCount -= this.selectedIndices.length;
    this.selectedIndices = [];

    // Hot dice: if all dice used, reset to 6
    if (this.activeDiceCount <= 0) {
      this.dice = [];
      this.lockedIndices = [];
      this.activeDiceCount = 6;
      this.render();
      return;
    }

    this.doRoll();
  }

  bankScore() {
    const selectedDice = this.selectedIndices.map(i => this.dice[i]);
    const selScore = FarkleGame.scoreSelection(selectedDice);
    if (selScore > 0) this.turnScore += selScore;

    this.players[this.currentPlayerIndex].totalScore += this.turnScore;
    this.endTurn();
  }

  endTurn() {
    const p = this.players[this.currentPlayerIndex];

    // Check for game end trigger
    if (p.totalScore >= this.targetScore && !this.finalRound) {
      this.finalRound = true;
      this.finalRoundStarter = this.currentPlayerIndex;
    }

    // Advance to next player
    const nextIndex = (this.currentPlayerIndex + 1) % this.players.length;

    // Check if final round is over
    if (this.finalRound && nextIndex === this.finalRoundStarter) {
      this.showFinalResults();
      return;
    }

    this.currentPlayerIndex = nextIndex;
    this.startTurn();
  }

  aiTurn() {
    const p = this.players[this.currentPlayerIndex];
    this.dice = Dice.roll(6);
    this.lockedIndices = [];
    this.activeDiceCount = 6;
    this.turnScore = 0;

    const playRound = () => {
      const activeDice = this.dice.filter((_, i) => !this.lockedIndices.includes(i));
      if (!FarkleGame.hasAnyScoringDice(activeDice)) {
        this.turnScore = 0;
        this.endTurn();
        return;
      }

      // AI: greedily take all scoring dice
      const bestSelection = FarkleGame.findBestSelection(activeDice);
      this.turnScore += bestSelection.score;
      this.activeDiceCount -= bestSelection.count;

      if (this.activeDiceCount <= 0) {
        // Hot dice
        this.dice = Dice.roll(6);
        this.lockedIndices = [];
        this.activeDiceCount = 6;
      }

      // AI decides to bank if turn score >= 300 or would win
      if (this.turnScore >= 300 || p.totalScore + this.turnScore >= this.targetScore) {
        p.totalScore += this.turnScore;
        this.endTurn();
      } else {
        // Roll again
        const newDice = Dice.roll(this.activeDiceCount);
        this.dice = newDice;
        this.lockedIndices = [];
        playRound();
      }
    };

    playRound();
  }

  showFinalResults() {
    let best = -1;
    let winner = null;
    this.players.forEach(p => {
      if (p.totalScore > best) {
        best = p.totalScore;
        winner = p;
      }
    });

    let html = `<div class="status-bar win">${winner.name} wins with ${best} points!</div>`;
    html += '<table class="scoreboard"><tr><th>Player</th><th>Score</th></tr>';
    this.players.forEach(p => {
      html += `<tr class="${p === winner ? 'winner' : ''}"><td>${p.name}</td><td>${p.totalScore}</td></tr>`;
    });
    html += '</table>';
    html += `<div class="btn-group">
      <button class="btn btn-primary" onclick="currentGame.startGame()">Play Again</button>
      <button class="btn btn-secondary" onclick="currentGame.showSetup()">New Setup</button>
    </div>`;
    this.container.innerHTML = html;
  }

  /* === Static Scoring Logic === */

  static scoreSelection(dice) {
    if (dice.length === 0) return 0;
    const sorted = Dice.sorted(dice);
    const counts = Dice.counts(dice);

    // Check straight (1-2-3-4-5-6)
    if (dice.length === 6 && sorted.join('') === '123456') return 1500;

    // Check three pairs
    if (dice.length === 6) {
      const vals = Object.values(counts);
      if (vals.length === 3 && vals.every(v => v === 2)) return 750;
    }

    let score = 0;
    const used = { ...counts };

    // Score three+ of a kind
    for (const [val, count] of Object.entries(counts)) {
      const v = Number(val);
      if (count >= 3) {
        let base = v === 1 ? 1000 : v * 100;
        let extra = count - 3;
        // Double for each extra die
        for (let i = 0; i < extra; i++) base *= 2;
        score += base;
        used[val] -= count;
      }
    }

    // Score remaining 1s and 5s
    for (const [val, count] of Object.entries(used)) {
      const v = Number(val);
      const remaining = count > 0 ? count : 0;
      if (remaining <= 0) continue;
      if (v === 1) score += remaining * 100;
      else if (v === 5) score += remaining * 50;
      else if (remaining > 0) return 0; // Non-scoring dice in selection = invalid
    }

    return score;
  }

  static hasAnyScoringDice(dice) {
    if (dice.length === 0) return false;
    // Check if any single die or combo scores
    if (dice.includes(1) || dice.includes(5)) return true;
    const counts = Dice.counts(dice);
    for (const count of Object.values(counts)) {
      if (count >= 3) return true;
    }
    if (dice.length === 6) {
      const sorted = Dice.sorted(dice);
      if (sorted.join('') === '123456') return true;
      const vals = Object.values(counts);
      if (vals.length === 3 && vals.every(v => v === 2)) return true;
    }
    return false;
  }

  static findBestSelection(dice) {
    // AI helper: find highest-scoring subset
    const counts = Dice.counts(dice);
    let score = 0;
    let count = 0;

    // Take all three+ of a kinds
    for (const [val, cnt] of Object.entries(counts)) {
      const v = Number(val);
      if (cnt >= 3) {
        let base = v === 1 ? 1000 : v * 100;
        let extra = cnt - 3;
        for (let i = 0; i < extra; i++) base *= 2;
        score += base;
        count += cnt;
        counts[val] = 0;
      }
    }

    // Take remaining 1s and 5s
    if (counts[1] > 0) { score += counts[1] * 100; count += counts[1]; counts[1] = 0; }
    if (counts[5] > 0) { score += counts[5] * 50; count += counts[5]; counts[5] = 0; }

    return { score, count };
  }

  cleanup() {}
}

FarkleGame.title = 'Farkle';
