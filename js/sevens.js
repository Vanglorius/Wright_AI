/* === Sevens Dice Game === */

class SevensGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.currentRound = 1;
    this.totalRounds = 3;
    this.dice = [];
    this.removedIndices = [];
    this.rollsUsed = 0;
    this.firstPlayerRolls = 0;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Sevens</strong> — Roll 6 dice. Any pair of dice that sums to 7 must be removed.
        Your score is the sum of remaining dice. Roll up to 3 times (subsequent players get
        the same number of rolls or fewer). Highest score across rounds wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="sev-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
        </select>
        <label>Number of Rounds</label>
        <select id="sev-rounds">
          <option value="3" selected>3 Rounds</option>
          <option value="5">5 Rounds</option>
          <option value="7">7 Rounds</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('sev-players').value);
    this.totalRounds = parseInt(document.getElementById('sev-rounds').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        totalScore: 0,
        roundScore: null,
      });
    }
    this.currentRound = 1;
    this.currentPlayerIndex = 0;
    this.startRound();
  }

  startRound() {
    this.players.forEach(p => { p.roundScore = null; });
    this.currentPlayerIndex = 0;
    this.firstPlayerRolls = 0;
    this.startTurn();
  }

  startTurn() {
    this.dice = [];
    this.removedIndices = [];
    this.rollsUsed = 0;
    this.render();
  }

  getMaxRolls() {
    return this.currentPlayerIndex === 0 ? 3 : this.firstPlayerRolls;
  }

  getActiveDice() {
    return this.dice.filter((_, i) => !this.removedIndices.includes(i));
  }

  render() {
    const p = this.players[this.currentPlayerIndex];
    const rollsLeft = this.getMaxRolls() - this.rollsUsed;

    let html = `
      <div class="game-info">
        <strong>Round ${this.currentRound}/${this.totalRounds}</strong> — ${p.name}'s turn
        &nbsp;|&nbsp; Rolls used: ${this.rollsUsed}/${this.getMaxRolls()}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Total Score</th><th>Round Score</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td><td>${pl.totalScore}</td><td>${pl.roundScore !== null ? pl.roundScore : '-'}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="sev-dice"></div>';
    html += '<div id="sev-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="sev-actions"></div>';

    this.container.innerHTML = html;

    if (this.dice.length > 0) {
      this.renderDice();
    }
    this.updateActions();
  }

  renderDice() {
    const tray = document.getElementById('sev-dice');
    if (!tray) return;
    tray.innerHTML = '';

    this.dice.forEach((val, i) => {
      if (this.removedIndices.includes(i)) return;
      const die = document.createElement('div');
      die.className = 'die';
      die.textContent = val;
      die.dataset.index = i;
      tray.appendChild(die);
    });
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('sev-actions');
    const status = document.getElementById('sev-status');
    const rollsLeft = this.getMaxRolls() - this.rollsUsed;

    if (p.isHuman) {
      if (rollsLeft > 0 || this.rollsUsed === 0) {
        const activeDice = this.getActiveDice();
        if (this.rollsUsed > 0 && activeDice.length > 0) {
          const score = Dice.sum(activeDice);
          status.textContent = `Current score: ${score}. Roll remaining dice again or keep score?`;
          let btns = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Again</button>`;
          btns += `<button class="btn btn-warning" onclick="currentGame.keepScore()">Keep Score (${score})</button>`;
          actions.innerHTML = btns;
        } else if (this.rollsUsed > 0 && activeDice.length === 0) {
          status.textContent = `All dice removed! Score: 0`;
          status.className = 'status-bar lose';
          actions.innerHTML = '';
          setTimeout(() => this.finishTurn(0), 1000);
        } else {
          status.textContent = 'Roll 6 dice!';
          actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Dice</button>`;
        }
      } else {
        const score = Dice.sum(this.getActiveDice());
        this.finishTurn(score);
      }
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiTurn(), 500);
    }
  }

  doRoll() {
    const activeDice = this.getActiveDice();
    const activeIndices = [];
    this.dice.forEach((_, i) => {
      if (!this.removedIndices.includes(i)) activeIndices.push(i);
    });

    if (this.rollsUsed === 0) {
      // First roll: roll 6 dice
      this.dice = Dice.roll(6);
      this.removedIndices = [];
    } else {
      // Re-roll only active dice
      activeIndices.forEach(i => {
        this.dice[i] = Dice.roll(1)[0];
      });
    }

    this.rollsUsed++;
    if (this.currentPlayerIndex === 0 && this.rollsUsed > this.firstPlayerRolls) {
      this.firstPlayerRolls = this.rollsUsed;
    }

    // Remove pairs summing to 7
    this.removeSevens();

    const tray = document.getElementById('sev-dice');
    const displayDice = this.dice.filter((_, i) => !this.removedIndices.includes(i));
    Dice.render(tray, this.dice);

    Dice.animateRoll(tray, this.dice).then(() => {
      this.renderDice();
      const remaining = this.getActiveDice();
      const score = Dice.sum(remaining);

      const status = document.getElementById('sev-status');
      if (remaining.length === 0) {
        status.textContent = 'All dice removed! Score: 0';
        status.className = 'status-bar lose';
        setTimeout(() => this.finishTurn(0), 1000);
      } else {
        this.updateActions();
      }
    });
  }

  removeSevens() {
    // Remove pairs of active dice that sum to 7
    let changed = true;
    while (changed) {
      changed = false;
      const activeIndices = [];
      this.dice.forEach((_, i) => {
        if (!this.removedIndices.includes(i)) activeIndices.push(i);
      });

      for (let a = 0; a < activeIndices.length; a++) {
        for (let b = a + 1; b < activeIndices.length; b++) {
          const ai = activeIndices[a];
          const bi = activeIndices[b];
          if (this.dice[ai] + this.dice[bi] === 7) {
            this.removedIndices.push(ai, bi);
            changed = true;
            break;
          }
        }
        if (changed) break;
      }
    }
  }

  keepScore() {
    if (this.currentPlayerIndex === 0) {
      this.firstPlayerRolls = this.rollsUsed;
    }
    const score = Dice.sum(this.getActiveDice());
    this.finishTurn(score);
  }

  finishTurn(score) {
    const p = this.players[this.currentPlayerIndex];
    p.roundScore = score;
    p.totalScore += score;

    if (this.currentPlayerIndex < this.players.length - 1) {
      this.currentPlayerIndex++;
      this.startTurn();
    } else {
      this.endRound();
    }
  }

  aiTurn() {
    const maxRolls = this.currentPlayerIndex === 0 ? 3 : this.firstPlayerRolls;
    this.dice = Dice.roll(6);
    this.removedIndices = [];
    this.rollsUsed = 1;

    if (this.currentPlayerIndex === 0) this.firstPlayerRolls = 1;

    this.removeSevens();

    for (let roll = 1; roll < maxRolls; roll++) {
      const active = this.getActiveDice();
      if (active.length === 0) break;
      const score = Dice.sum(active);
      if (score >= 15 || active.length <= 2) break; // AI keeps if score decent

      // Re-roll active dice
      const activeIndices = [];
      this.dice.forEach((_, i) => {
        if (!this.removedIndices.includes(i)) activeIndices.push(i);
      });
      activeIndices.forEach(i => {
        this.dice[i] = Dice.roll(1)[0];
      });
      this.rollsUsed++;
      if (this.currentPlayerIndex === 0 && this.rollsUsed > this.firstPlayerRolls) {
        this.firstPlayerRolls = this.rollsUsed;
      }
      this.removeSevens();
    }

    const score = Dice.sum(this.getActiveDice());
    this.finishTurn(score);
  }

  endRound() {
    if (this.currentRound >= this.totalRounds) {
      this.showFinalResults();
    } else {
      let html = `<div class="status-bar info">Round ${this.currentRound} Complete!</div>`;
      html += '<table class="scoreboard"><tr><th>Player</th><th>Round Score</th><th>Total</th></tr>';
      this.players.forEach(p => {
        html += `<tr><td>${p.name}</td><td>${p.roundScore}</td><td>${p.totalScore}</td></tr>`;
      });
      html += '</table>';
      html += `<div class="btn-group"><button class="btn btn-primary" onclick="currentGame.advanceRound()">Next Round</button></div>`;
      this.container.innerHTML = html;
    }
  }

  advanceRound() {
    this.currentRound++;
    this.startRound();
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
    html += '<table class="scoreboard"><tr><th>Player</th><th>Total Score</th></tr>';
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

  cleanup() {}
}

SevensGame.title = 'Sevens';
