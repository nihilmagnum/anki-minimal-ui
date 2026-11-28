# Minimal UI

A quieter, more focused interface for Anki.

## Features

- The top toolbar is hidden; Add, Browse, Stats and Sync move to the home screen
- Today's summary above the deck list: reviews, time studied and cards left
- A calendar of past reviews and upcoming ones by year, month or week, with your current streak; click a day to see its cards in the browser
- Deck list with labeled counts, chevrons for subdecks and wrapped long names
- Custom study and filtered deck actions in the deck options menu
- Clicking a deck starts the review right away; when the cards run out you're back at the deck list
- A "Decks" button on the review and overview screens
- Session progress and a volume slider on the review screen
- The bottom bar takes the background color of the current card
- One color palette across the interface, including the Statistics window

The add-on follows Anki's interface language. A few calendar phrases, such as the streak, are translated only into English and Russian.

## Installation

In Anki, open **Tools → Add-ons → Get Add-ons…**, enter `1123885638` and restart Anki.

Add-on page: https://ankiweb.net/shared/info/1123885638

Requires Anki 26.09 or newer.

## Development

```bash
uv sync
uv run pytest
uv run pyright
```

To try your changes in Anki, link the add-on folder into Anki's add-ons folder (**Tools → Add-ons → View Files** shows where it is) and restart Anki:

```bash
ln -s "$PWD/minimal_ui" ~/.local/share/Anki2/addons21/minimal_ui
```

To build a package for AnkiWeb from the current commit:

```bash
git archive --format=zip -o minimal_ui.ankiaddon HEAD:minimal_ui
```

## Feedback

Bug reports and suggestions: https://github.com/nihilmagnum/anki-minimal-ui/issues
