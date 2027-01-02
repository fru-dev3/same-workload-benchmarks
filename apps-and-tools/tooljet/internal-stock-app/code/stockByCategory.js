const totals = {};
queries.getInventory.data.forEach(r => {
  totals[r.category] = (totals[r.category] || 0) + r.on_hand;
});
return Object.entries(totals).map(([x, y]) =>
({ x, y }));
