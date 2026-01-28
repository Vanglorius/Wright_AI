/**
 * Local storage management for journal entries.
 */

const JournalStorage = {
  STORAGE_KEY: "guided_journal_entries",

  /**
   * Get all saved entries, newest first.
   */
  getAll() {
    try {
      const data = localStorage.getItem(this.STORAGE_KEY);
      const entries = data ? JSON.parse(data) : [];
      return entries.sort((a, b) => new Date(b.date) - new Date(a.date));
    } catch {
      return [];
    }
  },

  /**
   * Save a new journal entry.
   * @param {Object} entry - { type, typeName, motivation, motivationLabel, prompt, text, date }
   */
  save(entry) {
    const entries = this.getAll();
    entry.id = Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
    entry.date = new Date().toISOString();
    entries.push(entry);
    localStorage.setItem(this.STORAGE_KEY, JSON.stringify(entries));
    return entry;
  },

  /**
   * Delete an entry by ID.
   */
  delete(id) {
    const entries = this.getAll().filter(e => e.id !== id);
    localStorage.setItem(this.STORAGE_KEY, JSON.stringify(entries));
  },

  /**
   * Get entries filtered by journal type.
   */
  getByType(typeId) {
    return this.getAll().filter(e => e.type === typeId);
  },

  /**
   * Get unique journal types that have entries.
   */
  getUsedTypes() {
    const entries = this.getAll();
    const types = new Set(entries.map(e => e.type));
    return Array.from(types);
  }
};
