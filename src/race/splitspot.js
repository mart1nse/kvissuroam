// Where a checkpoint split pill stands under its lap panel (Martin, 22 Dec 2026, a small iPhone at Ahvenisto: "quite a
// few rows of text under the timer. If the split pill pops up ... it goes below all the current rows and it hinders the
// visibility of the track. Perhaps could be more compact or split pill higher overlapping other texts as it disappears
// quickly anyway"). On a phone the pill stands right under the timer's own row, over the rows below it (best, last
// laps, checkpoint), on a dark ground that hides them for its 3 s; on a computer under the whole panel as before.
// Read before the pill's text is written, once a split: no layout forced after a write.
export function splitTop(panel) {
  if (document.body.classList.contains('touch')) {
    const row = panel.querySelector('.lt');
    if (row) return Math.round(row.getBoundingClientRect().bottom + 2);
  }
  return Math.round(panel.getBoundingClientRect().bottom + 6);
}
