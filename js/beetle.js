/* === Beetle Dice Game === */

class BeetleGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Beetle</strong> — Roll a die to draw beetle parts. 1=Body, 2=Head, 3=Leg, 4=Eye, 5=Antenna, 6=Tail.
        You must draw a body first, then a head before eyes/antennae. First complete beetle wins!
        (Body x1, Head x1, Legs x6, Eyes x2, Antennae x2, Tail x1 = 13 parts total)
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="beetle-players">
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
    const n = parseInt(document.getElementById('beetle-players').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        parts: { body: 0, head: 0, legs: 0, eyes: 0, antennae: 0, tail: 0 },
      });
    }
    this.currentPlayerIndex = 0;
    this.render();
  }

  getPartsCount(parts) {
    return parts.body + parts.head + parts.legs + parts.eyes + parts.antennae + parts.tail;
  }

  isComplete(parts) {
    return parts.body >= 1 && parts.head >= 1 && parts.legs >= 6 &&
           parts.eyes >= 2 && parts.antennae >= 2 && parts.tail >= 1;
  }

  render() {
    const p = this.players[this.currentPlayerIndex];

    let html = `
      <div class="game-info">
        <strong>${p.name}'s Turn</strong> — Roll to add beetle parts!
      </div>
    `;

    // Beetle displays
    html += '<div class="beetle-canvas">';
    this.players.forEach((pl, i) => {
      html += `<div class="beetle-player ${i === this.currentPlayerIndex ? 'active' : ''}">
        <h3>${pl.name} (${this.getPartsCount(pl.parts)}/13)</h3>
        ${this.renderBeetleSVG(pl.parts)}
        <div style="font-size:0.75rem; color:var(--text-dim); margin-top:6px;">
          Body:${pl.parts.body}/1 Head:${pl.parts.head}/1 Legs:${pl.parts.legs}/6<br>
          Eyes:${pl.parts.eyes}/2 Ant:${pl.parts.antennae}/2 Tail:${pl.parts.tail}/1
        </div>
      </div>`;
    });
    html += '</div>';

    html += '<div class="dice-tray" id="beetle-dice"></div>';
    html += '<div id="beetle-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="beetle-actions"></div>';

    this.container.innerHTML = html;
    this.updateActions();
  }

  renderBeetleSVG(parts) {
    const c = (cond) => cond ? '#00d4aa' : '#2a3a4a';
    return `<svg class="beetle-svg" viewBox="0 0 160 200">
      <!-- Body -->
      <ellipse cx="80" cy="120" rx="35" ry="45" fill="${c(parts.body >= 1)}" stroke="#0f1923" stroke-width="2"/>
      <!-- Head -->
      <circle cx="80" cy="60" r="22" fill="${c(parts.head >= 1)}" stroke="#0f1923" stroke-width="2"/>
      <!-- Eyes -->
      <circle cx="70" cy="54" r="5" fill="${c(parts.eyes >= 1)}" stroke="#0f1923" stroke-width="1.5"/>
      <circle cx="90" cy="54" r="5" fill="${c(parts.eyes >= 2)}" stroke="#0f1923" stroke-width="1.5"/>
      <!-- Antennae -->
      <line x1="70" y1="42" x2="55" y2="20" stroke="${c(parts.antennae >= 1)}" stroke-width="3" stroke-linecap="round"/>
      <line x1="90" y1="42" x2="105" y2="20" stroke="${c(parts.antennae >= 2)}" stroke-width="3" stroke-linecap="round"/>
      <!-- Legs (left) -->
      <line x1="48" y1="100" x2="20" y2="85" stroke="${c(parts.legs >= 1)}" stroke-width="3" stroke-linecap="round"/>
      <line x1="46" y1="120" x2="15" y2="120" stroke="${c(parts.legs >= 2)}" stroke-width="3" stroke-linecap="round"/>
      <line x1="48" y1="140" x2="20" y2="155" stroke="${c(parts.legs >= 3)}" stroke-width="3" stroke-linecap="round"/>
      <!-- Legs (right) -->
      <line x1="112" y1="100" x2="140" y2="85" stroke="${c(parts.legs >= 4)}" stroke-width="3" stroke-linecap="round"/>
      <line x1="114" y1="120" x2="145" y2="120" stroke="${c(parts.legs >= 5)}" stroke-width="3" stroke-linecap="round"/>
      <line x1="112" y1="140" x2="140" y2="155" stroke="${c(parts.legs >= 6)}" stroke-width="3" stroke-linecap="round"/>
      <!-- Tail -->
      <line x1="80" y1="165" x2="80" y2="192" stroke="${c(parts.tail >= 1)}" stroke-width="3" stroke-linecap="round"/>
    </svg>`;
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('beetle-actions');
    const status = document.getElementById('beetle-status');

    if (p.isHuman) {
      status.textContent = 'Roll the die!';
      actions.innerHTML = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll</button>`;
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.doRoll(), 600);
    }
  }

  doRoll() {
    const p = this.players[this.currentPlayerIndex];
    const dice = Dice.roll(1);
    const val = dice[0];
    const tray = document.getElementById('beetle-dice');
    Dice.render(tray, dice);

    Dice.animateRoll(tray, dice).then(() => {
      const result = this.applyRoll(p, val);
      const status = document.getElementById('beetle-status');

      if (result) {
        status.textContent = `${p.name} rolled ${val} — added ${result}!`;
        status.className = 'status-bar info';
      } else {
        status.textContent = `${p.name} rolled ${val} — can't use it!`;
        status.className = 'status-bar neutral';
      }

      if (this.isComplete(p.parts)) {
        this.showWinner(p);
        return;
      }

      setTimeout(() => {
        this.currentPlayerIndex = (this.currentPlayerIndex + 1) % this.players.length;
        this.render();
      }, 800);
    });
  }

  applyRoll(player, val) {
    const parts = player.parts;
    switch (val) {
      case 1: // Body
        if (parts.body < 1) { parts.body = 1; return 'Body'; }
        return null;
      case 2: // Head (needs body)
        if (parts.body >= 1 && parts.head < 1) { parts.head = 1; return 'Head'; }
        return null;
      case 3: // Leg (needs body)
        if (parts.body >= 1 && parts.legs < 6) { parts.legs++; return 'Leg'; }
        return null;
      case 4: // Eye (needs head)
        if (parts.head >= 1 && parts.eyes < 2) { parts.eyes++; return 'Eye'; }
        return null;
      case 5: // Antenna (needs head)
        if (parts.head >= 1 && parts.antennae < 2) { parts.antennae++; return 'Antenna'; }
        return null;
      case 6: // Tail (needs body)
        if (parts.body >= 1 && parts.tail < 1) { parts.tail = 1; return 'Tail'; }
        return null;
    }
    return null;
  }

  showWinner(player) {
    let html = `<div class="status-bar win">${player.name} completed their beetle and wins!</div>`;
    html += '<div class="beetle-canvas">';
    this.players.forEach(pl => {
      html += `<div class="beetle-player">
        <h3>${pl.name} (${this.getPartsCount(pl.parts)}/13)</h3>
        ${this.renderBeetleSVG(pl.parts)}
      </div>`;
    });
    html += '</div>';
    html += `<div class="btn-group">
      <button class="btn btn-primary" onclick="currentGame.startGame()">Play Again</button>
      <button class="btn btn-secondary" onclick="currentGame.showSetup()">New Setup</button>
    </div>`;
    this.container.innerHTML = html;
  }

  cleanup() {}
}

BeetleGame.title = 'Beetle';
