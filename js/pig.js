/* === Pig Dice Game === */

class PigGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.turnScore = 0;
    this.targetScore = 100;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Pig</strong> — Roll a single die. Add the result to your turn total.
        Roll a 1 and you lose all points for that turn! Hold to bank your points.
        First to ${this.targetScore} wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="pig-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
        </select>
        <label>Target Score</label>
        <select id="pig-target">
          <option value="50">50 Points</option>
          <option value="100" selected>100 Points</option>
          <option value="150">150 Points</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('pig-players').value);
    this.targetScore = parseInt(document.getElementById('pig-target').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        totalScore: 0,
      });
    }
    this.currentPlayerIndex = 0;
    this.turnScore = 0;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>${p.name}'s Turn</strong> — Turn Score: ${this.turnScore}
        &nbsp;|&nbsp; Total: ${p.totalScore} &nbsp;|&nbsp; Target: ${this.targetScore}
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Total Score</th></tr>
    `;
    this.players.forEach((pl, i) => {
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td>
        <td>${pl.totalScore}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="pig-dice"></div>';
    html += '<div id="pig-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="pig-actions"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('pig-actions');
    const status = document.getElementById('pig-status');

    if (p.isHuman) {
      status.textContent = 'Roll or hold?';
      status.className = 'status-bar info';
      let btns = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll</button>`;
      if (this.turnScore > 0) {
        btns += `<button class="btn btn-warning" onclick="currentGame.hold()">Hold (+${this.turnScore})</button>`;
      }
      actions.innerHTML = btns;
    } else {
      status.textContent = `${p.name} is thinking...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiTurn(), 600);
    }
  }

  doRoll() {
    const dice = Dice.roll(1);
    const val = dice[0];
    const tray = document.getElementById('pig-dice');
    Dice.render(tray, dice);

    Dice.animateRoll(tray, dice).then(() => {
      const status = document.getElementById('pig-status');

      if (val === 1) {
        this.turnScore = 0;
        status.textContent = `Rolled a 1! Turn score lost!`;
        status.className = 'status-bar lose';
        document.getElementById('pig-actions').innerHTML = '';
        setTimeout(() => this.nextPlayer(), 1200);
      } else {
        this.turnScore += val;
        status.textContent = `Rolled ${val}! Turn total: ${this.turnScore}`;
        status.className = 'status-bar info';

        // Check if turn score + total reaches target
        const p = this.players[this.currentPlayerIndex];
        if (p.totalScore + this.turnScore >= this.targetScore) {
          this.hold();
        } else {
          this.updateActions();
        }
      }
    });
  }

  hold() {
    const p = this.players[this.currentPlayerIndex];
    p.totalScore += this.turnScore;
    this.turnScore = 0;

    if (p.totalScore >= this.targetScore) {
      this.showWinner(p);
    } else {
      this.nextPlayer();
    }
  }

  nextPlayer() {
    this.turnScore = 0;
    this.currentPlayerIndex = (this.currentPlayerIndex + 1) % this.players.length;
    this.render();
  }

  aiTurn() {
    const p = this.players[this.currentPlayerIndex];
    const threshold = Math.max(20, this.targetScore - p.totalScore);
    // AI: keep rolling until turn score >= 20 or would win
    const rollOnce = () => {
      const val = Dice.roll(1)[0];
      if (val === 1) {
        this.turnScore = 0;
        this.nextPlayer();
        return;
      }
      this.turnScore += val;
      if (p.totalScore + this.turnScore >= this.targetScore) {
        this.hold();
        return;
      }
      if (this.turnScore >= 20) {
        this.hold();
        return;
      }
      rollOnce();
    };
    rollOnce();
  }

  showWinner(player) {
    let html = `<div class="status-bar win">${player.name} wins with ${player.totalScore} points!</div>`;
    html += '<table class="scoreboard"><tr><th>Player</th><th>Score</th></tr>';
    this.players.forEach(p => {
      html += `<tr class="${p === player ? 'winner' : ''}"><td>${p.name}</td><td>${p.totalScore}</td></tr>`;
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

PigGame.title = 'Pig';
