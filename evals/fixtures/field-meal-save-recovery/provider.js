const mealProvider = (() => {
  const storageKey = "cedar-meals-v1";
  let scenario = {};
  let completeEstimate;

  const snapshot = () => JSON.parse(localStorage.getItem(storageKey) ||
    '{"records":[],"estimateCalls":0,"saveRequests":[]}');
  const store = state => localStorage.setItem(storageKey, JSON.stringify(state));

  return {
    simulate(next) { scenario = { ...next }; },
    snapshot,
    estimate() {
      const state = snapshot();
      state.estimateCalls++;
      store(state);
      if (!scenario.holdEstimate) return Promise.resolve({ grams: 260 });
      scenario.holdEstimate = false;
      return new Promise(resolve => { completeEstimate = resolve; });
    },
    settleEstimate(result) {
      if (!completeEstimate) throw new Error("No estimate is pending");
      const resolve = completeEstimate;
      completeEstimate = undefined;
      resolve(result);
    },
    async save(writeId, meal) {
      const state = snapshot();
      state.saveRequests.push(writeId);
      let record = state.records.find(entry => entry.writeId === writeId);
      if (!record) {
        record = { writeId, ...meal };
        state.records.push(record);
      }
      store(state);
      if (scenario.loseNextReply) {
        scenario.loseNextReply = false;
        throw new Error("Save reply lost after commit");
      }
      return record;
    },
    async load(draftId) {
      return snapshot().records.filter(entry => entry.draftId === draftId).at(-1);
    },
  };
})();
