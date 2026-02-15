/* === Dice Utility Module === */

const Dice = {
  /** Roll n six-sided dice, returns array of values 1-6 */
  roll(n) {
    const results = [];
    for (let i = 0; i < n; i++) {
      results.push(Math.floor(Math.random() * 6) + 1);
    }
    return results;
  },

  /** Render dice into a container element */
  render(container, values, options = {}) {
    container.innerHTML = '';
    const { locked = [], selected = [], clickable = false, onClick = null } = options;

    values.forEach((val, i) => {
      const die = document.createElement('div');
      die.className = 'die';
      die.textContent = val;
      die.dataset.index = i;
      die.dataset.value = val;

      if (locked.includes(i)) die.classList.add('locked');
      if (selected.includes(i)) die.classList.add('selected');
      if (clickable) {
        die.classList.add('clickable');
        die.addEventListener('click', () => onClick && onClick(i, val));
      }

      container.appendChild(die);
    });
  },

  /** Animate dice roll then show final values */
  animateRoll(container, finalValues, options = {}, duration = 400) {
    return new Promise(resolve => {
      const diceEls = container.querySelectorAll('.die:not(.locked)');
      const frames = 8;
      let frame = 0;

      // Show rolling animation
      diceEls.forEach(el => el.classList.add('rolling'));

      const interval = setInterval(() => {
        diceEls.forEach(el => {
          el.textContent = Math.floor(Math.random() * 6) + 1;
        });
        frame++;
        if (frame >= frames) {
          clearInterval(interval);
          // Render final state
          Dice.render(container, finalValues, options);
          resolve();
        }
      }, duration / frames);
    });
  },

  /** Sum an array of numbers */
  sum(arr) {
    return arr.reduce((a, b) => a + b, 0);
  },

  /** Sort array ascending */
  sorted(arr) {
    return [...arr].sort((a, b) => a - b);
  },

  /** Count occurrences of each value */
  counts(arr) {
    const c = {};
    arr.forEach(v => { c[v] = (c[v] || 0) + 1; });
    return c;
  }
};
