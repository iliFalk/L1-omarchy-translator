# L1 Translator

A translator in the Omarchy bar: highlight text, press a key, read the translation.

![The popup with the translated line](docs/screenshot.png)

```
$ node scripts/test-model.js | tail -3
ok   history json parses
ok   junk history is empty

ALL PASS
```

- **What it is:** a widget for the Omarchy bar with a popup.
- **What it does:** it translates the text you highlight, or a line you paste or type, and puts the result on the clipboard. Without it you copy every sentence into a browser.
- **What it needs:** a free NVIDIA key from build.nvidia.com, the Omarchy desktop, and `wl-clipboard`.
- **How to start:** run `bash start.sh` in this folder. It copies the widget into `~/.config/omarchy/plugins/` and places it on the bar.

## Install

1. Download the repository as an archive and unpack it whole.
2. In the unpacked folder run `bash start.sh`. It installs the widget and turns it on.
3. Add the hotkey to a file under `~/.config/hypr/bindings/`, then run `hyprctl reload`:

```lua
o.bind("SUPER + Y", "Translate selection", "omarchy-shell -q shell toggle L1-translator")
```

4. Put the key into `~/.config/omarchy/plugins/L1-translator/config.json`, or paste it into the popup's gear screen.

For updates, clone the repository instead: `git clone https://github.com/iliFalk/L1-omarchy-translator && bash L1-omarchy-translator/start.sh` — then `git pull` fetches later versions.

To remove the widget: `bash start.sh --uninstall`. It disables the plugin, removes it from the plugin folder and rescans the shell.

## Use

| Where | What it does |
|---|---|
| `SUPER+Y` | translates the highlighted text and opens the popup |
| bar mark | opens the popup with the text from before |
| paste icon | fills the line from the clipboard and translates at once |
| copy icon | copies the translation again |
| `RU` `DE` `EN` chips | each click steps the ring one language further and relays the text into it |
| ⇄ on the pair line | translates the answer back, and the pair turns round |
| ↻ on the pair line | repeats the request after a failure |
| `History` | folds the last twenty pairs open; a click brings one back |
| `Enter`, `Esc` | translates the typed line, closes the popup |

The target language is not a setting you must find: `RU`, `DE`, `EN` sit in the popup, and the gear carries the other 39.

The three chips are a ring, not three buttons: the highlighted chip is the language in force, and any click moves one step further — RU → DE → EN → RU — and translates the text into it. The next click relays the answer on, so a run of clicks carries the line round the ring; every hop lands in the history.

## Settings

| Path | Holds |
|---|---|
| `~/.config/omarchy/plugins/L1-translator/config.json` | `apiKey`, `model`, `fallbackModel`, `endpoint`, `maxChars` |
| the popup's gear icon | the same five fields, and a searchable list of 42 target languages |
| the widget entry in `shell.json` | target language, the mark (`icon`, `markSize`), nothing else |
| `~/.local/state/omarchy/L1-translator-history.json` | the last twenty pairs, with pair and time |

`endpoint` takes any OpenAI-compatible base (`https://host/v1`) or the full chat path, so the widget is not tied to one provider: change the address together with the key and the model name.

## The mark

The bar and the popup carry the plugin's own mark, an `L1` monogram from `icon.svg`. The bar needs an image or an icon-font glyph, so the monogram ships as two PNGs and the widget picks the ink the theme needs: `icon-on-dark.png` on a dark bar, `icon-on-light.png` on a light one. `python3 scripts/make-icon.py` rebuilds both from the SVG.

- `markSize` in the bar's `shell.json` entry sets the mark's height in pixels; the default is the bar's icon canvas (16), because the drawing's strokes vanish below that.
- `icon` in the same entry puts a font glyph on the bar instead of the monogram, for a theme that cannot draw an image.

## Docs

- `docs/development.md` — models, prompt rules, tests, verification and removal
- `LICENSE` — MIT
