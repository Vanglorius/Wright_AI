/* === Ship, Captain & Crew Dice Game === */

class ShipGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.rollsLeft = 0;
    this.dice = [0, 0, 0, 0, 0];
    this.locked = []; // indices of locked dice
    this.hasShip = false;
    this.hasCaptain = false;
    this.hasCrew = false;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Ship, Captain & Crew</strong> — Roll 5 dice. You must get a 6 (Ship), then 5 (Captain),
        then 4 (Crew) in order. The remaining two dice are your "cargo" score. Highest cargo wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="ship-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
          <option value="5">5 Players</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('ship-players').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        score: null,
      });
    }
    this.currentPlayerIndex = 0;
    this.startTurn();
  }

  startTurn() {
    const p = this.players[this.currentPlayerIndex];
    this.rollsLeft = 3;
    this.dice = [0, 0, 0, 0, 0];
    this.locked = [];
    this.hasShip = false;
    this.hasCaptain = false;
    this.hasCrew = false;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>${p.name}'s Turn</strong> — Rolls left: ${this.rollsLeft} &nbsp;|&nbsp;
        Ship (6): ${this.hasShip ? 'Yes' : 'No'} &nbsp;|&nbsp;
        Captain (5): ${this.hasCaptain ? 'Yes' : 'No'} &nbsp;|&nbsp;
        Crew (4): ${this.hasCrew ? 'Yes' : 'No'}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Cargo Score</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td>
        <td>${pl.score !== null ? pl.score : '-'}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="ship-dice"></div>';
    html += '<div id="ship-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="ship-actions"></div>';

    this.container.innerHTML = html;

    if (this.dice[0] !== 0) {
      Dice.render(document.getElementById('ship-dice'), this.dice, { locked: this.locked });
    }

    this.updateActions();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('ship-actions');
    const status = document.getElementById('ship-status');

    if (p.isHuman) {
      if (this.rollsLeft > 0) {
        const canReroll = this.hasShip && this.hasCaptain && this.hasCrew && this.rollsLeft > 0;
        let btns = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Dice</button>`;
        if (canReroll && this.dice[0] !== 0) {
          btns += `<button class="btn btn-secondary" onclick="currentGame.keepCargo()">Keep Cargo</button>`;
        }
        actions.innerHTML = btns;
        if (this.hasShip && this.hasCaptain && this.hasCrew) {
          const cargo = this.getCargoScore();
          status.textContent = `You have Ship-Captain-Crew! Cargo: ${cargo}. Roll again or keep?`;
        } else {
          status.textContent = `Roll to find your Ship (6), Captain (5), and Crew (4)!`;
        }
      } else {
        this.finishTurn();
      }
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiTurn(), 600);
    }
  }

  doRoll() {
    if (this.rollsLeft <= 0) return;
    this.rollsLeft--;

    // Roll unlocked dice
    const newDice = [...this.dice];
    for (let i = 0; i < 5; i++) {
      if (!this.locked.includes(i)) {
        newDice[i] = Dice.roll(1)[0];
      }
    }
    this.dice = newDice;

    // Auto-lock ship/captain/crew in order
    this.autoLock();

    const tray = document.getElementById('ship-dice');
    Dice.render(tray, this.dice, { locked: this.locked });
    Dice.animateRoll(tray, this.dice, { locked: this.locked }).then(() => {
      if (this.rollsLeft <= 0) {
        this.finishTurn();
      } else {
        this.render();
      }
    });
  }

  autoLock() {
    // Must lock in order: 6 first, then 5, then 4
    for (let i = 0; i < 5; i++) {
      if (this.locked.includes(i)) continue;

      if (!this.hasShip && this.dice[i] === 6) {
        this.locked.push(i);
        this.hasShip = true;
      } else if (this.hasShip && !this.hasCaptain && this.dice[i] === 5) {
        this.locked.push(i);
        this.hasCaptain = true;
      } else if (this.hasShip && this.hasCaptain && !this.hasCrew && this.dice[i] === 4) {
        this.locked.push(i);
        this.hasCrew = true;
      }
    }
  }

  getCargoScore() {
    if (!this.hasShip || !this.hasCaptain || !this.hasCrew) return 0;
    let cargo = 0;
    for (let i = 0; i < 5; i++) {
      if (!this.locked.includes(i)) {
        cargo += this.dice[i];
      }
    }
    return cargo;
  }

  keepCargo() {
    this.finishTurn();
  }

  finishTurn() {
    const p = this.players[this.currentPlayerIndex];
    if (this.hasShip && this.hasCaptain && this.hasCrew) {
      p.score = this.getCargoScore();
    } else {
      p.score = 0;
    }

    // Next player or results
    if (this.currentPlayerIndex < this.players.length - 1) {
      this.currentPlayerIndex++;
      this.startTurn();
    } else {
      this.showResults();
    }
  }

  aiTurn() {
    for (let roll = 0; roll < 3; roll++) {
      for (let i = 0; i < 5; i++) {
        if (!this.locked.includes(i)) {
          this.dice[i] = Dice.roll(1)[0];
        }
      }
      this.autoLock();

      if (this.hasShip && this.hasCaptain && this.hasCrew) {
        const cargo = this.getCargoScore();
        if (cargo >= 8 || roll === 2) break; // AI stops if cargo >= 8 or last roll
      }
    }
    this.finishTurn();
  }

  showResults() {
    let best = -1;
    let winner = null;
    this.players.forEach(p => {
      if (p.score > best) {
        best = p.score;
        winner = p;
      }
    });

    let html = `<div class="status-bar win">${winner.name} wins with cargo score of ${best}!</div>`;
    html += `<table class="scoreboard"><tr><th>Player</th><th>Cargo Score</th></tr>`;
    this.players.forEach(p => {
      html += `<tr class="${p === winner ? 'winner' : ''}"><td>${p.name}</td><td>${p.score}</td></tr>`;
    });
    html += '</table>';
    html += `<div class="btn-group">
      <button class="btn btn-primary" onclick="currentGame.startNewRound()">Play Again</button>
      <button class="btn btn-secondary" onclick="currentGame.showSetup()">New Setup</button>
    </div>`;
    this.container.innerHTML = html;
  }

  startNewRound() {
    this.players.forEach(p => { p.score = null; });
    this.currentPlayerIndex = 0;
    this.startTurn();
  }

  cleanup() {}
}

ShipGame.title = 'Ship, Captain & Crew';
