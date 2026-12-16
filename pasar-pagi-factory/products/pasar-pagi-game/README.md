# Pasar Pagi: Market Rush

A cozy, fast-paced HTML5 game about running a morning market stall (*pasar pagi*) in Indonesia. Customers arrive with shopping lists — fill each basket exactly as ordered before their patience runs out, earn coins, build combos, and hit the day's coin target to unlock a busier tomorrow.

![Cover](cover.png)

## How to play

1. Read the customer's order (item icons, names, and quantities).
2. Tap/click items on the market shelf to put them in the basket. Tap again for more of the same item.
3. Press **Serve ✔** when the basket matches the order **exactly**.
4. Correct, fast serves earn coins (item value + speed bonus + combo bonus), score, and +2 seconds. A wrong basket costs 5 seconds and your combo. If a customer's patience bar empties, they leave and your combo resets.
5. Reach the coin target before the day timer ends to win the day. Each new day raises the target, grows the orders, and shortens patience.

Items on the shelf: chili 🌶️, tomato 🍅, banana 🍌, egg 🥚, fish 🐟, bread 🍞, coffee ☕, watermelon 🍉, mango 🥭, and corn 🌽 — each with its own coin price.

## Controls

| Action | Mouse / Touch | Keyboard |
|---|---|---|
| Add item to basket | Click / tap shelf item | `1`–`9`, `0` |
| Remove one item | Right-click / long-press shelf item | — |
| Serve customer | **Serve ✔** button | `Enter` or `Space` |
| Clear basket | **Clear** button | `C` or `Backspace` |
| Pause / resume | **Pause** button | `P` or `Esc` |
| Mute / unmute | 🔊 button | `M` |

## Features

- Complete game loop: title screen with tutorial, day timer, coin target, win/lose day screens, next-day progression, restart, and pause.
- 8 named customers with their own faces and morning-market lines.
- Combo system, speed bonuses, patience bars, floating coin feedback, and live order checkmarks (✅ done / ⚠️ too many or not ordered).
- Procedural sound effects via WebAudio (clicks, coin chimes, errors, win/lose jingles) — no audio files.
- Best score and mute preference saved in `localStorage`.
- Responsive layout for desktop and mobile; touch, mouse, and keyboard input.
- **Single self-contained `index.html`** — inline CSS/JS, no external assets, no network requests. Works fully offline: just open the file in any modern browser, or drop it on any static host / itch.io as an HTML game.

## Running

Open `index.html` in a browser. That's it. For itch.io, upload the zip containing `index.html` and tick "This file will be played in the browser".

## License

MIT License — you may use, copy, modify, and distribute this game, including commercially, provided the copyright and permission notice are included. The game is provided "as is", without warranty of any kind.

Item/customer glyphs are rendered with the player's system emoji font; no third-party artwork, fonts, audio, or code libraries are bundled.

## Disclosure

This game was created with AI assistance (code, cover art generation script, and documentation), then tested with an automated logic harness and manual visual checks. No real businesses, people, or brands are depicted; customer names are fictional.
