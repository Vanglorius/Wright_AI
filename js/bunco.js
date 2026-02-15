/* === Bunco Dice Game (Simplified for 2-6 players) === */

class BuncoGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.currentRound = 1;
    this.totalRounds = 6;
    this.turnScore = 0;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Bunco</strong> — Roll 3 dice each turn. Score 1 point for each die matching the round number.
        Roll all three matching = BUNCO (21 points)! Three of a kind (non-matching) = 5 points.
        Keep rolling as long as you score. 6 rounds, highest total wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="bunco-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
          <option value="5">5 Players</option>
          <option value="6">6 Players</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('bunco-players').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        totalScore: 0,
        roundScore: 0,
        buncos: 0,
      });
    }
    this.currentRound = 1;
    this.currentPlayerIndex = 0;
    this.startRound();
  }

  startRound() {
    this.players.forEach(p => { p.roundScore = 0; });
    this.turnScore = 0;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>Round ${this.currentRound}/${this.totalRounds}</strong> — Target number: <strong>${this.currentRound}</strong>
        &nbsp;|&nbsp; ${p.name}'s turn &nbsp;|&nbsp; Round Score: ${p.roundScore}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Total</th><th>Round</th><th>Buncos</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td><td>${pl.totalScore}</td><td>${pl.roundScore}</td><td>${pl.buncos}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="bunco-dice"></div>';
    html += '<div id="bunco-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="bunco-actions"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('bunco-actions');
    const status = document.getElementById('bunco-status');

    if (p.isHuman) {
      status.textContent = `Roll to match ${this.currentRound}s!`;
      actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Dice</button>`;
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.doRoll(), 600);
    }
  }

  doRoll() {
    const p = this.players[this.currentPlayerIndex];
    const dice = Dice.roll(3);
    const tray = document.getElementById('bunco-dice');
    Dice.render(tray, dice);

    Dice.animateRoll(tray, dice).then(() => {
      const status = document.getElementById('bunco-status');
      const target = this.currentRound;

      // Check for Bunco (all three match target)
      if (dice[0] === target && dice[1] === target && dice[2] === target) {
        p.roundScore += 21;
        p.buncos++;
        status.textContent = `BUNCO! +21 points!`;
        status.className = 'status-bar win';
        // Keep rolling
        setTimeout(() => {
          this.render();
        }, 1000);
        return;
      }

      // Check for three of a kind (non-target)
      if (dice[0] === dice[1] && dice[1] === dice[2]) {
        p.roundScore += 5;
        status.textContent = `Three of a kind! +5 points!`;
        status.className = 'status-bar info';
        // Keep rolling
        setTimeout(() => {
          this.render();
        }, 1000);
        return;
      }

      // Count matching dice
      const matches = dice.filter(d => d === target).length;
      if (matches > 0) {
        p.roundScore += matches;
        status.textContent = `Rolled ${matches} x ${target}! +${matches} points. Roll again!`;
        status.className = 'status-bar info';
        // Keep rolling
        setTimeout(() => {
          this.render();
        }, 1000);
      } else {
        // No matches - turn over
        status.textContent = `No ${target}s! Turn over.`;
        status.className = 'status-bar neutral';
        setTimeout(() => {
          this.nextPlayer();
        }, 1000);
      }
    });
  }

  nextPlayer() {
    if (this.currentPlayerIndex < this.players.length - 1) {
      this.currentPlayerIndex++;
      this.render();
    } else {
      this.endRound();
    }
  }

  endRound() {
    // Add round scores to totals
    this.players.forEach(p => {
      p.totalScore += p.roundScore;
    });

    if (this.currentRound >= this.totalRounds) {
      this.showFinalResults();
    } else {
      // Show round summary
      let html = `<div class="status-bar info">Round ${this.currentRound} Complete!</div>`;
      html += '<table class="scoreboard"><tr><th>Player</th><th>Round Score</th><th>Total</th><th>Buncos</th></tr>';
      this.players.forEach(p => {
        html += `<tr><td>${p.name}</td><td>${p.roundScore}</td><td>${p.totalScore}</td><td>${p.buncos}</td></tr>`;
      });
      html += '</table>';
      html += `<div class="btn-group"><button class="btn btn-primary" onclick="currentGame.advanceRound()">Next Round</button></div>`;
      this.container.innerHTML = html;
    }
  }

  advanceRound() {
    this.currentRound++;
    this.currentPlayerIndex = 0;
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

    let html = `<div class="status-bar win">${winner.name} wins with ${best} points and ${winner.buncos} Buncos!</div>`;
    html += '<table class="scoreboard"><tr><th>Player</th><th>Total Score</th><th>Buncos</th></tr>';
    this.players.forEach(p => {
      html += `<tr class="${p === winner ? 'winner' : ''}"><td>${p.name}</td><td>${p.totalScore}</td><td>${p.buncos}</td></tr>`;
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

BuncoGame.title = 'Bunco';
