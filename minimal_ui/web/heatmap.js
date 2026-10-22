"use strict";

class ActivityHeatmap {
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
      weekdays: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
      streak: { one: "день подряд", few: "дня подряд", many: "дней подряд" },
      reviews: { one: "повторение", few: "повторения", many: "повторений" },
      noReviews: "нет повторений",
      nothingPlanned: "ничего не запланировано",
      showCards: "Показать карточки",
      legendReviews: "Повторения",
      legendForecast: "Прогноз",
      planned(reviews) {
        return `запланировано ${reviews}`;
      },
      shortDate(day) {
        return `${day.getDate()} ${this.monthsShort[day.getMonth()]}`;
      },
      mediumDate(day) {
        return `${this.shortDate(day)} ${day.getFullYear()}`;
      },
      fullDate(day) {
        const weekday = this.weekdays[ActivityHeatmap.weekday(day)];
        return `${weekday}, ${day.getDate()} ${this.monthsGenitive[day.getMonth()]} ${day.getFullYear()}`;
      },
      monthTitle(day) {
        return `${this.months[day.getMonth()]} ${day.getFullYear()}`;
      },
      weekRange(start, end, showYear) {
        const year = showYear ? ` ${end.getFullYear()}` : "";
        if (start.getMonth() === end.getMonth()) {
          return `${start.getDate()}–${end.getDate()} ${this.monthsShort[end.getMonth()]}${year}`;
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
      reviews: { one: "review", other: "reviews" },
      noReviews: "No reviews",
      nothingPlanned: "Nothing planned",
      showCards: "Show cards",
      legendReviews: "Reviews",
      legendForecast: "Forecast",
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
      monthTitle(day) {
        return `${this.months[day.getMonth()]} ${day.getFullYear()}`;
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
  static MODES = ["year", "month", "week"];
  static REVIEW_LEVELS = 4;
  static FORECAST_LEVELS = 3;
  static MODE_STORAGE_KEY = "minimal-ui:heatmap-mode";
  static CHEVRON_LEFT =
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3.5 5.5 8l4.5 4.5" /></svg>';
  static CHEVRON_RIGHT =
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3.5 10.5 8 6 12.5" /></svg>';

  constructor(root, activity) {
    const language = activity.language.split("_")[0];
    this.root = root;
    this.text = ActivityHeatmap.TEXT[language] ?? ActivityHeatmap.TEXT.en;
    this.pluralRules = new Intl.PluralRules(language in ActivityHeatmap.TEXT ? language : "en");
    this.today = ActivityHeatmap.parseDay(activity.today);
    this.streak = activity.streak;
    this.reviews = new Map(Object.entries(activity.reviews));
    this.forecast = new Map(Object.entries(activity.forecast));
    this.reviewAverage = ActivityHeatmap.average(this.reviews);
    this.forecastAverage = ActivityHeatmap.average(this.forecast);
    this.mode = ActivityHeatmap.savedMode();
    this.anchor = this.today;
    this.selected = this.today;
    root.addEventListener("click", (event) => this.onClick(event));
  }

  render() {
    const views = {
      year: () => this.yearView(),
      month: () => this.monthView(),
      week: () => this.weekView(),
    };
    this.root.innerHTML = this.header() + views[this.mode]() + this.footer();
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
      pycmd(`minimal_ui:browse_day:${button.dataset.browse}`);
      return;
    }
    if (button.dataset.step) {
      this.anchor = this.shiftedAnchor(Number(button.dataset.step));
    } else if (button.dataset.mode) {
      this.mode = button.dataset.mode;
      ActivityHeatmap.saveMode(this.mode);
    }
    this.render();
  }

  shiftedAnchor(direction) {
    const anchor = this.anchor;
    if (this.mode === "year") {
      return new Date(anchor.getFullYear() + direction, anchor.getMonth(), 1);
    }
    if (this.mode === "month") {
      return new Date(anchor.getFullYear(), anchor.getMonth() + direction, 1);
    }
    return ActivityHeatmap.addDays(anchor, 7 * direction);
  }

  header() {
    const text = this.text;
    const modes = ActivityHeatmap.MODES.map((mode) => {
      const active = mode === this.mode;
      return `<button type="button" data-mode="${mode}" class="${active ? "active" : ""}" aria-pressed="${active}">${text.modes[mode]}</button>`;
    }).join("");
    return `
      <header class="hm-header">
        <h2 class="mui-title hm-title">${text.title}</h2>
        <div class="hm-period">
          <button type="button" class="mui-button hm-step" data-step="-1" aria-label="${text.previous}">${ActivityHeatmap.CHEVRON_LEFT}</button>
          <span class="hm-period-label">${this.periodLabel()}</span>
          <button type="button" class="mui-button hm-step" data-step="1" aria-label="${text.next}">${ActivityHeatmap.CHEVRON_RIGHT}</button>
        </div>
        <span class="hm-streak${this.streak ? "" : " empty"}">${this.quantity(this.streak, text.streak)}</span>
        <div class="hm-modes" role="group">${modes}</div>
      </header>`;
  }

  periodLabel() {
    const anchor = this.anchor;
    if (this.mode === "year") {
      return String(anchor.getFullYear());
    }
    if (this.mode === "month") {
      return this.text.monthTitle(anchor);
    }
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
    const future = day > this.today;
    const kind = future ? "forecast" : "review";
    const count = this.countOn(day);
    const level = future
      ? ActivityHeatmap.level(count, this.forecastAverage, ActivityHeatmap.FORECAST_LEVELS)
      : ActivityHeatmap.level(count, this.reviewAverage, ActivityHeatmap.REVIEW_LEVELS);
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
    const title = outside ? "" : `${this.text.mediumDate(day)}: ${this.summary(day)}`;
    return `<div class="${classes.join(" ")}" ${selectable} data-kind="${kind}" data-level="${level}" style="${placement}" title="${title}">${content}</div>`;
  }

  countOn(day) {
    const counts = day > this.today ? this.forecast : this.reviews;
    return counts.get(ActivityHeatmap.dayKey(day)) ?? 0;
  }

  summary(day) {
    const future = day > this.today;
    const count = this.countOn(day);
    if (!count) {
      return future ? this.text.nothingPlanned : this.text.noReviews;
    }
    const reviews = this.quantity(count, this.text.reviews);
    return future ? this.text.planned(reviews) : reviews;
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
    const browse = this.countOn(day)
      ? `<button type="button" class="mui-button" data-browse="${ActivityHeatmap.dayKey(day)}">${this.text.showCards}</button>`
      : "";
    return `
      <div class="hm-details">
        <span class="hm-details-date">${this.text.fullDate(day)}</span>
        <span class="hm-details-summary">${this.summary(day)}</span>
        ${browse}
      </div>`;
  }

  legend() {
    const swatches = (kind, levels) =>
      Array.from({ length: levels }, (_, index) => `<i data-kind="${kind}" data-level="${index + 1}"></i>`).join("");
    return `
      <div class="hm-legend">
        <span>${this.text.legendReviews}</span>${swatches("review", ActivityHeatmap.REVIEW_LEVELS)}
        <span>${this.text.legendForecast}</span>${swatches("forecast", ActivityHeatmap.FORECAST_LEVELS)}
      </div>`;
  }

  static level(count, average, levels) {
    if (!count) {
      return 0;
    }
    return Math.min(levels, Math.max(1, Math.ceil(((count / average) * levels) / 2)));
  }

  static average(countsByDay) {
    const counts = [...countsByDay.values()].filter((count) => count > 0);
    return counts.length ? counts.reduce((sum, count) => sum + count, 0) / counts.length : 1;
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
      return ActivityHeatmap.MODES.includes(mode) ? mode : "year";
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
