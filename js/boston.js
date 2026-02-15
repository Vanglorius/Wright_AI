/* === Going to Boston Dice Game === */

class BostonGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.roundsTotal = 3;
    this.currentRound = 1;
    this.keptDice = [];
    this.remainingDice = 3;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Going to Boston</strong> — Roll 3 dice. Keep the highest die, then roll 2, keep
        the highest, then roll 1. Your score is the sum of all three kept dice. Win the most rounds!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="boston-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
        </select>
        <label>Number of Rounds</label>
        <select id="boston-rounds">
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
    const n = parseInt(document.getElementById('boston-players').value);
    this.roundsTotal = parseInt(document.getElementById('boston-rounds').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        roundScore: 0,
        roundsWon: 0,
      });
    }
    this.currentRound = 1;
    this.currentPlayerIndex = 0;
    this.startTurn();
  }

  startTurn() {
    this.keptDice = [];
    this.remainingDice = 3;
    this.players[this.currentPlayerIndex].roundScore = 0;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>Round ${this.currentRound}/${this.roundsTotal}</strong> — ${p.name}'s turn
        &nbsp;|&nbsp; Kept: [${this.keptDice.join(', ')}] &nbsp;|&nbsp; Dice to roll: ${this.remainingDice}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Rounds Won</th><th>Current Round Score</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td>
        <td>${pl.roundsWon}</td>
        <td>${pl.roundScore || '-'}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="boston-dice"></div>';
    html += '<div id="boston-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="boston-actions"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('boston-actions');
    const status = document.getElementById('boston-status');

    if (p.isHuman) {
      if (this.remainingDice > 0) {
        status.textContent = `Roll ${this.remainingDice} dice, then the highest is kept.`;
        actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll</button>`;
      }
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiFullTurn(), 500);
    }
  }

  doRoll() {
    if (this.remainingDice <= 0) return;

    const dice = Dice.roll(this.remainingDice);
    const tray = document.getElementById('boston-dice');
    Dice.render(tray, dice);

    Dice.animateRoll(tray, dice).then(() => {
      const best = Math.max(...dice);
      this.keptDice.push(best);
      this.remainingDice--;

      if (this.remainingDice === 0) {
        this.players[this.currentPlayerIndex].roundScore = Dice.sum(this.keptDice);
        this.advancePlayer();
      } else {
        this.render();
      }
    });
  }

  aiFullTurn() {
    this.keptDice = [];
    let remaining = 3;
    while (remaining > 0) {
      const dice = Dice.roll(remaining);
      this.keptDice.push(Math.max(...dice));
      remaining--;
    }
    this.players[this.currentPlayerIndex].roundScore = Dice.sum(this.keptDice);
    this.advancePlayer();
  }

  advancePlayer() {
    if (this.currentPlayerIndex < this.players.length - 1) {
      this.currentPlayerIndex++;
      this.startTurn();
    } else {
      this.endRound();
    }
  }

  endRound() {
    // Find round winner
    let best = -1;
    let winners = [];
    this.players.forEach(p => {
      if (p.roundScore > best) {
        best = p.roundScore;
        winners = [p];
      } else if (p.roundScore === best) {
        winners.push(p);
      }
    });
    winners.forEach(w => w.roundsWon++);

    if (this.currentRound >= this.roundsTotal) {
      this.showFinalResults();
    } else {
      let html = `<div class="status-bar info">Round ${this.currentRound} — Winner: ${winners.map(w => w.name).join(', ')} (Score: ${best})</div>`;
      html += '<table class="scoreboard"><tr><th>Player</th><th>Round Score</th><th>Rounds Won</th></tr>';
      this.players.forEach(p => {
        html += `<tr class="${p.roundScore === best ? 'winner' : ''}"><td>${p.name}</td><td>${p.roundScore}</td><td>${p.roundsWon}</td></tr>`;
      });
      html += '</table>';
      html += `<div class="btn-group"><button class="btn btn-primary" onclick="currentGame.nextRound()">Next Round</button></div>`;
      this.container.innerHTML = html;
    }
  }

  nextRound() {
    this.currentRound++;
    this.currentPlayerIndex = 0;
    this.players.forEach(p => { p.roundScore = 0; });
    this.startTurn();
  }

  showFinalResults() {
    let best = -1;
    let winner = null;
    this.players.forEach(p => {
      if (p.roundsWon > best) {
        best = p.roundsWon;
        winner = p;
      }
    });

    let html = `<div class="status-bar win">${winner.name} wins the game with ${best} rounds won!</div>`;
    html += '<table class="scoreboard"><tr><th>Player</th><th>Rounds Won</th></tr>';
    this.players.forEach(p => {
      html += `<tr class="${p === winner ? 'winner' : ''}"><td>${p.name}</td><td>${p.roundsWon}</td></tr>`;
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

BostonGame.title = 'Going to Boston';
