/* === Chicago (Rotation) Dice Game === */

class ChicagoGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.currentRound = 1; // rounds 1-11, targets 2-12
    this.totalRounds = 11;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Chicago (Rotation)</strong> — Roll 2 dice over 11 rounds. Each round has a target sum
        (Round 1 = 2, Round 2 = 3, ... Round 11 = 12). If your roll matches the target, you score those points.
        Otherwise, zero for that round. Highest total after 11 rounds wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="chi-players">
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
    const n = parseInt(document.getElementById('chi-players').value);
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

  getTarget() {
    return this.currentRound + 1; // Round 1 = target 2, Round 11 = target 12
  }

  startRound() {
    this.players.forEach(p => { p.roundScore = null; });
    this.currentPlayerIndex = 0;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];
    const target = this.getTarget();

    let html = `
      <div class="game-info">
        <strong>Round ${this.currentRound}/${this.totalRounds}</strong> — Target: <strong>${target}</strong>
        &nbsp;|&nbsp; ${p.name}'s turn
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Total Score</th><th>This Round</th></tr>
    `;
    this.players.forEach((pl, i) => {
      const rs = pl.roundScore !== null ? (pl.roundScore > 0 ? `+${pl.roundScore}` : '0') : '-';
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td><td>${pl.totalScore}</td><td>${rs}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="chi-dice"></div>';
    html += '<div id="chi-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="chi-actions"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('chi-actions');
    const status = document.getElementById('chi-status');
    const target = this.getTarget();

    if (p.isHuman) {
      status.textContent = `Roll 2 dice to hit ${target}!`;
      actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll Dice</button>`;
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.doRoll(), 600);
    }
  }

  doRoll() {
    const p = this.players[this.currentPlayerIndex];
    const dice = Dice.roll(2);
    const total = Dice.sum(dice);
    const target = this.getTarget();

    const tray = document.getElementById('chi-dice');
    Dice.render(tray, dice);

    Dice.animateRoll(tray, dice).then(() => {
      const status = document.getElementById('chi-status');

      if (total === target) {
        p.roundScore = target;
        p.totalScore += target;
        status.textContent = `${p.name} rolled ${dice.join('+')}=${total} — HIT! +${target} points!`;
        status.className = 'status-bar win';
      } else {
        p.roundScore = 0;
        status.textContent = `${p.name} rolled ${dice.join('+')}=${total} — missed (needed ${target}).`;
        status.className = 'status-bar neutral';
      }

      document.getElementById('chi-actions').innerHTML = '';
      setTimeout(() => this.nextPlayer(), 1000);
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
    if (this.currentRound >= this.totalRounds) {
      this.showFinalResults();
    } else {
      let html = `<div class="status-bar info">Round ${this.currentRound} (Target: ${this.getTarget()}) Complete!</div>`;
      html += '<table class="scoreboard"><tr><th>Player</th><th>Round</th><th>Total</th></tr>';
      this.players.forEach(p => {
        html += `<tr><td>${p.name}</td><td>${p.roundScore > 0 ? '+' + p.roundScore : '0'}</td><td>${p.totalScore}</td></tr>`;
      });
      html += '</table>';
      html += `<div class="btn-group"><button class="btn btn-primary" onclick="currentGame.advanceRound()">Next Round (Target: ${this.currentRound + 2})</button></div>`;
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

ChicagoGame.title = 'Chicago (Rotation)';
