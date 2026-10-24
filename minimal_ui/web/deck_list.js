"use strict";

class DeckList {
  static decorate(countTitles) {
    for (const row of document.querySelectorAll("tr.deck")) {
      row.querySelectorAll("td[align=end]").forEach((cell, index) => {
        cell.title = countTitles[index];
      });
    }
    for (const toggle of document.querySelectorAll("a.collapse")) {
      toggle.classList.add(toggle.textContent.trim() === "+" ? "collapsed" : "expanded");
    }
  }
}
