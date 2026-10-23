"use strict";

class ActivitySeries {
  constructor({ kind, countsByDay, levels, emptyText, describe }) {
    this.kind = kind;
    this.counts = new Map(Object.entries(countsByDay));
    this.levels = levels;
    this.emptyText = emptyText;
    this.describe = describe;
    const nonEmpty = [...this.counts.values()].filter((count) => count > 0);
    this.average = nonEmpty.length ? nonEmpty.reduce((sum, count) => sum + count, 0) / nonEmpty.length : 1;
  }

  countOn(day) {
    return this.counts.get(ActivityHeatmap.dayKey(day)) ?? 0;
  }

  levelOf(count) {
    if (!count) {
      return 0;
    }
    return Math.min(this.levels, Math.max(1, Math.ceil(((count / this.average) * this.levels) / 2)));
  }

  summaryOn(day) {
    const count = this.countOn(day);
    return count ? this.describe(count) : this.emptyText;
  }
}

class ActivityHeatmap {
  // Месяцы и дни недели заданы вручную: Intl.DateTimeFormat для ru даёт «янв.», «пн» и «2026 г.»,
  // а интерфейс показывает «янв», «Пн» и «2026». Английский описан так же, чтобы языки не расходились.
  static TEXT = {
    ru: {
      title: "Активность",
      modes: { year: "Год", month: "Месяц", week: "Неделя" },
      previous: "Назад",
      next: "Вперёд",
      months: [
        "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
      ],
      monthsGenitive: [
        "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря",
      ],
      monthsShort: ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"],
      monthsShortGenitive: ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"],
      weekdays: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
      streak: { one: "день подряд", few: "дня подряд", many: "дней подряд" },
      noReviews: "нет повторений",
      nothingPlanned: "ничего не запланировано",
      showCards: "Показать карточки",
      planned(reviews) {
        return `запланировано ${reviews}`;
      },
      shortDate(day) {
        return `${day.getDate()} ${this.monthsShortGenitive[day.getMonth()]}`;
      },
      mediumDate(day) {
        return `${this.shortDate(day)} ${day.getFullYear()}`;
      },
      fullDate(day) {
        const weekday = this.weekdays[ActivityHeatmap.weekday(day)];
        return `${weekday}, ${day.getDate()} ${this.monthsGenitive[day.getMonth()]} ${day.getFullYear()}`;
      },
      weekRange(start, end, showYear) {
        const year = showYear ? ` ${end.getFullYear()}` : "";
        if (start.getMonth() === end.getMonth()) {
          return `${start.getDate()}–${end.getDate()} ${this.monthsShortGenitive[end.getMonth()]}${year}`;
        }
        return `${this.shortDate(start)} – ${this.shortDate(end)}${year}`;
      },
    },
    en: {
      title: "Activity",
      modes: { year: "Year", month: "Month", week: "Week" },
      previous: "Previous",
      next: "Next",
      months: [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
      ],
      monthsShort: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
      weekdays: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
      streak: { one: "day in a row", other: "days in a row" },
      noReviews: "No reviews",
      nothingPlanned: "Nothing planned",
      showCards: "Show cards",
      planned(reviews) {
        return `${reviews} planned`;
      },
      shortDate(day) {
        return `${this.monthsShort[day.getMonth()]} ${day.getDate()}`;
      },
      mediumDate(day) {
        return `${this.shortDate(day)}, ${day.getFullYear()}`;
      },
      fullDate(day) {
        const weekday = this.weekdays[ActivityHeatmap.weekday(day)];
        return `${weekday}, ${this.months[day.getMonth()]} ${day.getDate()}, ${day.getFullYear()}`;
      },
      weekRange(start, end, showYear) {
        const year = showYear ? `, ${end.getFullYear()}` : "";
        if (start.getMonth() === end.getMonth()) {
          return `${this.monthsShort[end.getMonth()]} ${start.getDate()}–${end.getDate()}${year}`;
        }
        return `${this.shortDate(start)} – ${this.shortDate(end)}${year}`;
      },
    },
  };
  static MODES = {
    year: {
      view: (heatmap) => heatmap.yearView(),
      shift: (anchor, step) => new Date(anchor.getFullYear() + step, anchor.getMonth(), 1),
      period: (heatmap, anchor) => String(anchor.getFullYear()),
    },
    month: {
      view: (heatmap) => heatmap.monthView(),
      shift: (anchor, step) => new Date(anchor.getFullYear(), anchor.getMonth() + step, 1),
      period: (heatmap, anchor) => `${heatmap.text.months[anchor.getMonth()]} ${anchor.getFullYear()}`,
    },
    week: {
      view: (heatmap) => heatmap.weekView(),
      shift: (anchor, step) => ActivityHeatmap.addDays(anchor, 7 * step),
      period: (heatmap, anchor) => heatmap.weekPeriod(anchor),
    },
  };
  static MODE_STORAGE_KEY = "minimal-ui:heatmap-mode";

  constructor(root, activity) {
    const requestedLanguage = activity.language.split("_")[0];
    const language = Object.hasOwn(ActivityHeatmap.TEXT, requestedLanguage) ? requestedLanguage : "en";
    this.root = root;
    this.text = ActivityHeatmap.TEXT[language];
    this.pluralRules = new Intl.PluralRules(language);
    this.browseCommand = activity.browseCommand;
    this.legendLabels = activity.legend;
    this.today = ActivityHeatmap.parseDay(activity.today);
    this.streak = activity.streak;
    const reviewPhrase = (count) => activity.reviewPhrases[count];
    this.history = new ActivitySeries({
      kind: "review",
      countsByDay: activity.reviews,
      levels: 4,
      emptyText: this.text.noReviews,
      describe: reviewPhrase,
    });
    this.forecast = new ActivitySeries({
      kind: "forecast",
      countsByDay: activity.forecast,
      levels: 3,
      emptyText: this.text.nothingPlanned,
      describe: (count) => this.text.planned(reviewPhrase(count)),
    });
    this.mode = ActivityHeatmap.savedMode();
    this.anchor = this.today;
    this.selected = this.today;
    root.addEventListener("click", (event) => this.onClick(event));
  }

  render() {
    this.root.innerHTML = this.header() + ActivityHeatmap.MODES[this.mode].view(this) + this.footer();
  }

  onClick(event) {
    const cell = event.target.closest(".hm-cell[data-day]");
    if (cell) {
      this.selected = ActivityHeatmap.parseDay(cell.dataset.day);
      this.render();
      return;
    }
    const button = event.target.closest("button");
    if (!button) {
      return;
    }
    if (button.dataset.browse) {
      pycmd(this.browseCommand + button.dataset.browse);
      return;
    }
    if (button.dataset.step) {
      this.anchor = ActivityHeatmap.MODES[this.mode].shift(this.anchor, Number(button.dataset.step));
    } else if (button.dataset.mode) {
      this.mode = button.dataset.mode;
      ActivityHeatmap.saveMode(this.mode);
    }
    this.render();
  }

  seriesOn(day) {
    return day > this.today ? this.forecast : this.history;
  }

  header() {
    const text = this.text;
    const modes = Object.keys(ActivityHeatmap.MODES)
      .map((mode) => {
        const active = mode === this.mode;
        return `<button type="button" data-mode="${mode}" class="${active ? "active" : ""}" aria-pressed="${active}">${text.modes[mode]}</button>`;
      })
      .join("");
    const period = ActivityHeatmap.MODES[this.mode].period(this, this.anchor);
    return `
      <header class="hm-header">
        <h2 class="mui-title hm-title">${text.title}</h2>
        <div class="hm-period">
          <button type="button" class="mui-button hm-step" data-step="-1" aria-label="${text.previous}"><span class="mui-icon mui-chevron-left"></span></button>
          <span class="hm-period-label">${period}</span>
          <button type="button" class="mui-button hm-step" data-step="1" aria-label="${text.next}"><span class="mui-icon mui-chevron-right"></span></button>
        </div>
        <span class="hm-streak${this.streak ? "" : " empty"}">${this.quantity(this.streak, text.streak)}</span>
        <div class="hm-modes" role="group">${modes}</div>
      </header>`;
  }

  weekPeriod(anchor) {
    const start = ActivityHeatmap.weekStart(anchor);
    const end = ActivityHeatmap.addDays(start, 6);
    return this.text.weekRange(start, end, end.getFullYear() !== this.today.getFullYear());
  }

  yearView() {
    const year = this.anchor.getFullYear();
    const start = ActivityHeatmap.weekStart(new Date(year, 0, 1));
    const last = new Date(year, 11, 31);
    const weekOf = (day) => Math.floor(ActivityHeatmap.daysBetween(start, day) / 7);
    let html = "";
    this.text.monthsShort.forEach((name, month) => {
      const column = weekOf(new Date(year, month, 1)) + 2;
      html += `<span class="hm-month" style="grid-column:${column}">${name}</span>`;
    });
    this.text.weekdays.forEach((name, row) => {
      html += `<span class="hm-weekday" style="grid-row:${row + 2}">${name}</span>`;
    });
    for (let day = start; day <= last; day = ActivityHeatmap.addDays(day, 1)) {
      const placement = `grid-column:${weekOf(day) + 2};grid-row:${ActivityHeatmap.weekday(day) + 2}`;
      html += this.cell(day, { placement, outside: day.getFullYear() !== year });
    }
    return `<div class="hm-year" style="--weeks:${weekOf(last) + 1}">${html}</div>`;
  }

  monthView() {
    const year = this.anchor.getFullYear();
    const month = this.anchor.getMonth();
    const length = new Date(year, month + 1, 0).getDate();
    const firstColumn = ActivityHeatmap.weekday(new Date(year, month, 1)) + 1;
    let html = this.text.weekdays.map((name) => `<span class="hm-weekday">${name}</span>`).join("");
    for (let date = 1; date <= length; date++) {
      const placement = date === 1 ? `grid-column-start:${firstColumn}` : "";
      html += this.cell(new Date(year, month, date), { placement, detailed: true });
    }
    return `<div class="hm-calendar">${html}</div>`;
  }

  weekView() {
    const start = ActivityHeatmap.weekStart(this.anchor);
    const days = Array.from({ length: 7 }, (_, index) => ActivityHeatmap.addDays(start, index));
    const heads = days
      .map((day, index) => `<span class="hm-weekday">${this.text.weekdays[index]} <b>${day.getDate()}</b></span>`)
      .join("");
    const cells = days.map((day) => this.cell(day, { detailed: true })).join("");
    return `<div class="hm-calendar hm-week">${heads}${cells}</div>`;
  }

  cell(day, { placement = "", detailed = false, outside = false } = {}) {
    const series = this.seriesOn(day);
    const count = series.countOn(day);
    const classes = ["hm-cell"];
    if (outside) {
      classes.push("outside");
    }
    if (day.getTime() === this.today.getTime()) {
      classes.push("today");
    }
    if (day.getTime() === this.selected.getTime()) {
      classes.push("selected");
    }
    const selectable = outside ? "" : `data-day="${ActivityHeatmap.dayKey(day)}"`;
    const content = detailed
      ? `<span class="hm-date">${day.getDate()}</span>${count ? `<span class="hm-count">${count}</span>` : ""}`
      : "";
    const title = outside ? "" : ActivityHeatmap.escape(`${this.text.mediumDate(day)}: ${series.summaryOn(day)}`);
    return `<div class="${classes.join(" ")}" ${selectable} data-kind="${series.kind}" data-level="${series.levelOf(count)}" style="${placement}" title="${title}">${content}</div>`;
  }

  quantity(count, forms) {
    const category = this.pluralRules.select(count);
    return `${count} ${forms[category] ?? forms.many ?? forms.other}`;
  }

  footer() {
    return `<footer class="hm-footer">${this.details()}${this.legend()}</footer>`;
  }

  details() {
    const day = this.selected;
    const series = this.seriesOn(day);
    const browse = series.countOn(day)
      ? `<button type="button" class="mui-button" data-browse="${ActivityHeatmap.dayKey(day)}">${this.text.showCards}</button>`
      : "";
    return `
      <div class="hm-details">
        <span class="hm-details-date">${this.text.fullDate(day)}</span>
        <span class="hm-details-summary">${ActivityHeatmap.escape(series.summaryOn(day))}</span>
        ${browse}
      </div>`;
  }

  legend() {
    const group = (series, label) => {
      const swatches = Array.from(
        { length: series.levels },
        (_, index) => `<i data-kind="${series.kind}" data-level="${index + 1}"></i>`,
      ).join("");
      return `<span>${ActivityHeatmap.escape(label)}</span>${swatches}`;
    };
    return `
      <div class="hm-legend">
        ${group(this.history, this.legendLabels.reviews)}
        ${group(this.forecast, this.legendLabels.forecast)}
      </div>`;
  }

  static escape(text) {
    return text.replace(/[&<>"]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[char]);
  }

  static parseDay(key) {
    const [year, month, date] = key.split("-").map(Number);
    return new Date(year, month - 1, date);
  }

  static dayKey(day) {
    const month = String(day.getMonth() + 1).padStart(2, "0");
    const date = String(day.getDate()).padStart(2, "0");
    return `${day.getFullYear()}-${month}-${date}`;
  }

  static addDays(day, days) {
    return new Date(day.getFullYear(), day.getMonth(), day.getDate() + days);
  }

  static daysBetween(from, to) {
    return Math.round((to - from) / 86_400_000);
  }

  static weekday(day) {
    return (day.getDay() + 6) % 7;
  }

  static weekStart(day) {
    return ActivityHeatmap.addDays(day, -ActivityHeatmap.weekday(day));
  }

  static savedMode() {
    try {
      const mode = localStorage.getItem(ActivityHeatmap.MODE_STORAGE_KEY);
      return Object.hasOwn(ActivityHeatmap.MODES, mode) ? mode : "year";
    } catch {
      return "year";
    }
  }

  static saveMode(mode) {
    try {
      localStorage.setItem(ActivityHeatmap.MODE_STORAGE_KEY, mode);
    } catch {
      // без localStorage выбранный режим просто не переживёт перерисовку
    }
  }
}
