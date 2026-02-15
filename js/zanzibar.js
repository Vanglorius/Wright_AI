/* === Zanzibar Dice Game === */

class ZanzibarGame {
  constructor(container) {
    this.container = container;
    this.players = [];
    this.currentPlayerIndex = 0;
    this.firstPlayerRolls = 0; // how many rolls the first player used
    this.maxRolls = 3;
    this.rollsUsed = 0;
    this.dice = [0, 0, 0];
    this.keptDice = [false, false, false];
  }

  init() {
    this.showSetup();
  }

  showSetup() {
    this.container.innerHTML = `
      <div class="game-info">
        <strong>Zanzibar</strong> — Roll 3 dice up to 3 times. Keep dice between rolls.
        Best combos: 4-5-6 (Zanzibar!), then triples (1-1-1 highest), then 1-2-3 (straight).
        Otherwise, sum dice (1s count as 100). Lowest scorer gets chips. First to shed all chips wins!
      </div>
      <div class="setup-panel">
        <h2>Game Setup</h2>
        <label>Number of Players</label>
        <select id="zan-players">
          <option value="2" selected>2 Players</option>
          <option value="3">3 Players</option>
          <option value="4">4 Players</option>
          <option value="5">5 Players</option>
        </select>
        <label>Starting Chips</label>
        <select id="zan-chips">
          <option value="10">10 Chips</option>
          <option value="15">15 Chips</option>
          <option value="20" selected>20 Chips</option>
        </select>
        <br>
        <button class="btn btn-primary" onclick="currentGame.startGame()">Start Game</button>
      </div>
    `;
  }

  startGame() {
    const n = parseInt(document.getElementById('zan-players').value);
    const chips = parseInt(document.getElementById('zan-chips').value);
    this.players = [];
    for (let i = 0; i < n; i++) {
      this.players.push({
        name: i === 0 ? 'You' : `Player ${i + 1}`,
        isHuman: i === 0,
        chips: chips,
        roundScore: null,
        roundRank: 0,
        roundComboType: '',
      });
    }
    this.startRound();
  }

  startRound() {
    this.players.forEach(p => {
      p.roundScore = null;
      p.roundRank = 0;
      p.roundComboType = '';
    });
    this.currentPlayerIndex = 0;
    this.firstPlayerRolls = 0;
    this.startTurn();
  }

  startTurn() {
    this.dice = [0, 0, 0];
    this.keptDice = [false, false, false];
    this.rollsUsed = 0;
    this.maxRolls = this.currentPlayerIndex === 0 ? 3 : this.firstPlayerRolls;
    this.render();
  }

  render() {
    const p = this.players[this.currentPlayerIndex];
    const rollsLeft = this.maxRolls - this.rollsUsed;

    let html = `
      <div class="game-info">
        <strong>${p.name}'s Turn</strong> — Rolls left: ${rollsLeft}/${this.maxRolls}
        &nbsp;|&nbsp; Chips: <span class="chips">${p.chips}</span>
      </div>
      <table class="scoreboard">
        <tr><th>Player</th><th>Chips</th><th>Round Result</th></tr>
    `;
    this.players.forEach((pl, i) => {
      const result = pl.roundScore !== null ? `${pl.roundComboType} (${pl.roundRank})` : '-';
      html += `<tr class="${i === this.currentPlayerIndex ? 'active' : ''}">
        <td>${pl.name}</td>
        <td><span class="chips">${pl.chips}</span></td>
        <td>${result}</td>
      </tr>`;
    });
    html += '</table>';
    html += '<div class="dice-tray" id="zan-dice"></div>';
    html += '<div id="zan-status" class="status-bar info"></div>';
    html += '<div class="btn-group" id="zan-actions"></div>';

    this.container.innerHTML = html;

    if (this.dice[0] !== 0) {
      Dice.render(document.getElementById('zan-dice'), this.dice, {
        locked: this.keptDice.map((k, i) => k ? i : -1).filter(i => i >= 0),
        clickable: p.isHuman && rollsLeft > 0,
        onClick: (i) => this.toggleKeep(i),
      });
    }

    this.updateActions();
  }

  toggleKeep(index) {
    if (this.rollsUsed === 0) return; // Can't keep before first roll
    this.keptDice[index] = !this.keptDice[index];
    this.render();
  }

  updateActions() {
    const p = this.players[this.currentPlayerIndex];
    const actions = document.getElementById('zan-actions');
    const status = document.getElementById('zan-status');
    const rollsLeft = this.maxRolls - this.rollsUsed;

    if (p.isHuman) {
      if (rollsLeft > 0) {
        let btns = `<button class="btn btn-primary" onclick="currentGame.doRoll()">Roll${this.rollsUsed > 0 ? ' Again' : ''}</button>`;
        if (this.rollsUsed > 0) {
          btns += `<button class="btn btn-warning" onclick="currentGame.stopRolling()">Stop Rolling</button>`;
        }
        status.textContent = this.rollsUsed === 0 ? 'Roll your dice!' : 'Click dice to keep/unkeep, then roll again or stop.';
        actions.innerHTML = btns;
      } else {
        this.finishTurn();
      }
    } else {
      status.textContent = `${p.name} is rolling...`;
      actions.innerHTML = '';
      setTimeout(() => this.aiTurn(), 500);
    }
  }

  doRoll() {
    const rollsLeft = this.maxRolls - this.rollsUsed;
    if (rollsLeft <= 0) return;

    for (let i = 0; i < 3; i++) {
      if (!this.keptDice[i]) {
        this.dice[i] = Dice.roll(1)[0];
      }
    }
    this.rollsUsed++;

    if (this.currentPlayerIndex === 0 && this.rollsUsed > this.firstPlayerRolls) {
      this.firstPlayerRolls = this.rollsUsed;
    }

    const tray = document.getElementById('zan-dice');
    const locked = this.keptDice.map((k, i) => k ? i : -1).filter(i => i >= 0);
    Dice.render(tray, this.dice, { locked });

    Dice.animateRoll(tray, this.dice, { locked }).then(() => {
      const remaining = this.maxRolls - this.rollsUsed;
      if (remaining <= 0) {
        this.finishTurn();
      } else {
        this.render();
      }
    });
  }

  stopRolling() {
    // For player 1, set the max rolls for others
    if (this.currentPlayerIndex === 0) {
      this.firstPlayerRolls = this.rollsUsed;
    }
    this.finishTurn();
  }

  finishTurn() {
    const p = this.players[this.currentPlayerIndex];
    const result = ZanzibarGame.evaluate(this.dice);
    p.roundScore = result.score;
    p.roundRank = result.rank;
    p.roundComboType = result.label;

    if (this.currentPlayerIndex < this.players.length - 1) {
      this.currentPlayerIndex++;
      this.startTurn();
    } else {
      this.resolveRound();
    }
  }

  aiTurn() {
    const maxRolls = this.currentPlayerIndex === 0 ? 3 : this.firstPlayerRolls;
    this.dice = Dice.roll(3);
    this.rollsUsed = 1;

    if (this.currentPlayerIndex === 0) this.firstPlayerRolls = 1;

    for (let roll = 1; roll < maxRolls; roll++) {
      const result = ZanzibarGame.evaluate(this.dice);
      if (result.rank >= 200) break; // Good enough

      // Keep highest die, reroll rest
      const max = Math.max(...this.dice);
      this.keptDice = this.dice.map(d => d === max);
      // Only keep one of the max dice
      let kept = false;
      this.keptDice = this.dice.map(d => {
        if (!kept && d === max) { kept = true; return true; }
        return false;
      });

      for (let i = 0; i < 3; i++) {
        if (!this.keptDice[i]) this.dice[i] = Dice.roll(1)[0];
      }
      this.rollsUsed++;
      if (this.currentPlayerIndex === 0 && this.rollsUsed > this.firstPlayerRolls) {
        this.firstPlayerRolls = this.rollsUsed;
      }
    }

    this.finishTurn();
  }

  resolveRound() {
    // Find lowest and highest scorer
    let lowest = Infinity, lowestPlayer = null;
    let highest = -Infinity, highestPlayer = null;

    this.players.forEach(p => {
      if (p.chips <= 0) return; // Already out
      if (p.roundRank < lowest) { lowest = p.roundRank; lowestPlayer = p; }
      if (p.roundRank > highest) { highest = p.roundRank; highestPlayer = p; }
    });

    // Determine chip penalty based on highest combo
    let penalty = 1;
    if (highestPlayer) {
      const combo = highestPlayer.roundComboType;
      if (combo === 'Zanzibar (4-5-6)') penalty = 4;
      else if (combo.includes('Triple')) penalty = 3;
      else if (combo === 'Straight (1-2-3)') penalty = 2;
    }

    // Loser receives chips
    if (lowestPlayer) {
      lowestPlayer.chips += penalty;
    }

    // Show round results
    let html = `<div class="status-bar ${lowestPlayer && lowestPlayer.isHuman ? 'lose' : 'info'}">
      ${lowestPlayer.name} gets +${penalty} chips (lowest score)!
      ${highestPlayer.name} had the best combo: ${highestPlayer.roundComboType}
    </div>`;

    html += '<table class="scoreboard"><tr><th>Player</th><th>Result</th><th>Rank</th><th>Chips</th></tr>';
    this.players.forEach(p => {
      html += `<tr class="${p === lowestPlayer ? 'active' : ''} ${p === highestPlayer ? 'winner' : ''}">
        <td>${p.name}</td>
        <td>${p.roundComboType}</td>
        <td>${p.roundRank}</td>
        <td><span class="chips">${p.chips}</span></td>
      </tr>`;
    });
    html += '</table>';

    // Check for winner (first to 0 chips)
    const winners = this.players.filter(p => p.chips <= 0);
    if (winners.length > 0) {
      html += `<div class="status-bar win">${winners[0].name} shed all their chips and wins!</div>`;
      html += `<div class="btn-group">
        <button class="btn btn-primary" onclick="currentGame.showSetup()">New Game</button>
      </div>`;
    } else {
      html += `<div class="btn-group">
        <button class="btn btn-primary" onclick="currentGame.startRound()">Next Round</button>
      </div>`;
    }

    this.container.innerHTML = html;
  }

  static evaluate(dice) {
    const s = Dice.sorted(dice);
    const sum = Dice.sum(dice);

    // 4-5-6 (Zanzibar) - highest
    if (s[0] === 4 && s[1] === 5 && s[2] === 6) {
      return { score: 456, rank: 500, label: 'Zanzibar (4-5-6)' };
    }

    // Triples (1-1-1 is highest, then 6-6-6, etc.)
    if (s[0] === s[1] && s[1] === s[2]) {
      const val = s[0];
      const rank = val === 1 ? 400 : 300 + val;
      return { score: val * 3, rank, label: `Triple ${val}s` };
    }

    // 1-2-3 (straight)
    if (s[0] === 1 && s[1] === 2 && s[2] === 3) {
      return { score: 123, rank: 200, label: 'Straight (1-2-3)' };
    }

    // Points: sum with 1s counting as 100
    let points = 0;
    dice.forEach(d => { points += d === 1 ? 100 : d; });

    return { score: points, rank: points, label: `Points: ${points}` };
  }

  cleanup() {}
}

ZanzibarGame.title = 'Zanzibar';
