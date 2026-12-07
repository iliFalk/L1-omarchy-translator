# Development notes

The README is the page a stranger reads once. This file carries the rest.

## Files

| Path | Role |
|---|---|
| `manifest.json` | Plugin manifest, `bar-widget` kind, entry point `BarWidget.qml` |
| `BarWidget.qml` | Bar mark, panel host, IPC routes, selection reader |
| `Panel.qml` | Popup: input, translation, settings, language picker, history |
| `IconButton.qml` | One icon: frame, hover and pressed fill, glyph, optical offset, click |
| `l1-icon.svg` | The L1 mark, source of truth for the two PNGs |
| `l1-icon-light.png`, `l1-icon-dark.png` | The same mark in the two inks, 512 × 433, cropped to the ink |
| `Model.js` | Request building, reply parsing, language and history helpers |
| `install.sh` | Copies the files into the plugin directory and places the widget |
| `scripts/test-model.js` | Execution test for `Model.js`, 77 assertions |
| `scripts/qml-binding-check.py` | Fails on one property bound twice in one object |
| `scripts/make-icon.py` | Renders `l1-icon.svg` into both inks |

`Panel.qml` is loaded by `BarWidget.qml` through a `Loader`, so the manifest
declares one kind, not two.

## Models

`model` answers first. `fallbackModel` answers when the first one refuses or
returns empty text. Both are plain strings in `config.json`.

The prompt follows the model id, not a setting:

1. A translation model (`*-translate-*`) gets the language pair as its system
   message, for example `de-ru`.
2. Any other chat model gets a sentence that names the target language.

German needs an article. A chat model is told that a short noun phrase takes its
definite article and a capital letter: `Linie` → `Die Linie`. A translation
model cannot be asked for that, so for an input of three words or fewer the chat
model goes first and the translation model is the retry. Longer input keeps the
configured order.

Thinking is off in every request: `chat_template_kwargs: {enable_thinking: false}`.
A reasoning model otherwise spends seconds before the translation starts, and
the trace can fill `max_tokens` before any translation is written.

## Source language

The source language is not left to the model:

1. Cyrillic means Russian.
2. Umlauts, or two German function words, mean German.
3. Anything else counts as English.

If the detected source equals the target, the pair flips: Russian text goes to
German, everything else to Russian.

A stress mark over a Cyrillic vowel is a reading aid, not a letter. It is
stripped from the input, because it misleads both the model and the word count.

## Where the text comes from

Opening the popup is the hotkey's route. The panel reads the primary selection
itself with `wl-paste --primary`, and acts on it only when it differs from what
is already shown. A click on the bar glyph and the hotkey therefore do the same
thing, and no IPC route into the plugin is required.

`translate` is a plain function on the widget, not an IPC route: a third-party
plugin's own `ShellIpc` target is not reachable from the CLI on this shell, so
the panel is reached through the host route `omarchy-shell shell toggle
L1-translator`. The widget exposes no route of its own, and none that reads the
selection.

## The mark

`l1-icon.svg` is the source of truth. The bar draws an icon-font glyph or an image, never
an SVG file of the plugin's own, so `scripts/make-icon.py` renders the mark into two
PNGs — `l1-icon-light.png` (light ink) for a dark bar, `l1-icon-dark.png` (dark ink) for a
light one — and the widget picks one
by the bar's foreground: `Model.isLightInk` on its Rec. 709 brightness.

- The PNG is cropped to the ink and keeps the mark's ratio (512 × 433, 1.181), and
  the widget sizes its box from `Model.markAspect`: `markSize` is the height the mark
  is painted at, not a square it is fitted into. Baking the source's square viewBox
  into the file would shrink the mark twice.
- The bar paints it at `Style.bar.iconSize` (12), so it sits level with the glyphs
  beside it — heavier marks read as too large in a bar this slim. This mark is
  outlined: at ink height 12 the top bar and both stems stay separate but the edges
  soften; at 14 the strokes are crisp. `markSize` in the `shell.json` entry overrides
  the height, and the ink ratio is 1.181 (762 × 645 in the source).
- The popup header gives it the chip row's own height (`iconSide`, 20), at 75 %
  opacity, so it stays service ink like the pair line under it.
- `icon` in the `shell.json` entry puts a font glyph in both places instead, and is
  the fallback when a theme cannot draw an image.

## The chip ring

The three chips above the input are one control on a ring, not three targets:
the highlighted chip is the language in force, and a click moves one step
further — RU → DE → EN → RU — then translates the text into that language.

- `Model.nextChip` owns the order and the wrap; the panel owns the state.
- Each click carries the previous answer as its input, so a run of clicks relays
  the line round the ring. `chainTextLang` records the language the answer is in;
  `setInput` clears it, because new text on the line is not that answer.
- A hop into the language the text is already in asks the provider for a no-op,
  so the ring steps over it.
- A click on an empty line only moves the chip. A failed hop keeps the last good
  answer on screen and puts the provider's words in the pair line.
- A click also cancels whatever request is in flight: `requestSerial` is the only
  proof that a reply still belongs to the current hop.
- Every hop is one history entry, so an intermediate step stays one click away.

## The pair line carries one action

The status line names the pair (`DE → RU · model`). One icon sits at its right
end and changes meaning with the state:

1. After a translation it is `⇄`: the answer becomes the input, the pair turns
   round, and the reverse is translated. The new target language is written to
   `shell.json` at the same time.
2. After a failure it is `↻`: the same input is sent again.

The two states are exclusive, so the row never shows two icons, and `Enter` in
the input line is the same retry.

## Icons

Every icon is one `IconButton` instance. The frame, its radius, the hover and
pressed fill, the border and the glyph's optical offset live in that one file,
so a frame cannot differ from its neighbour in size or inset.

- A framed button takes `fieldHeight` from the panel's own token — the height of
  the input field — so a button and the field beside it form one strip.
- A glyph is centred in its box with `AlignHCenter`/`AlignVCenter`; the optical
  offset (`glyphOffsetX`, `glyphOffsetY`) is per glyph, because a Nerd Font
  paints past its advance box.
- A bare button (`framed: false`) draws the glyph only: the eye, the chevron,
  the clear cross, the swap and the retry.

## Tests

```sh
node scripts/test-model.js
```

The suite loads `Model.js`, drops the QML-only `.pragma` line, and asserts on
the pure functions: the language table and its search, the short-phrase test,
stress stripping, the model order, the request bodies for both prompt styles,
reply parsing including the error paths, and the history helpers. It needs
nothing but Node.

## Verification limits

Three layers run anywhere: this suite, the binding check, and `omarchy plugin
validate <folder>` from the Omarchy installation itself.

```sh
node scripts/test-model.js
python3 scripts/qml-binding-check.py Panel.qml IconButton.qml BarWidget.qml
```

The binding check covers the defect Quickshell reports as one line and no
location — `Property value set multiple times` — which keeps the whole panel
shut while the host route still answers. It is a heuristic: a brace inside a
string literal, or a JS object literal in a block it does not recognise as JS,
can mislead it.

`qmllint` is the third layer and it needs the running shell:

```sh
qmllint -I "$OMARCHY_PATH/shell" ~/.config/omarchy/plugins/L1-translator/BarWidget.qml \
  ~/.config/omarchy/plugins/L1-translator/Panel.qml
```

Without `$OMARCHY_PATH/shell` the tool cannot resolve `qs.Ui`, `qs.Commons` or
Quickshell, so it reports syntax only. Runtime behaviour is observable on an
Omarchy machine alone.

## Security

- `config.json` holds the token. It stays outside this repository.
  `install.sh` creates the plugin directory with mode 700 and that file with
  mode 600 from creation, so no window exists at a looser mode.
- The settings screen writes the file in-process, never through a command line:
  a payload in argv is readable in `/proc` for the life of the process, and
  this one carries the key. A chmod follows the write as a second line.
- The reply is untrusted text from a third-party endpoint: it is cut at 8000
  characters before it reaches layout, the clipboard or the history file, and a
  provider error message is cut at 200.
- The request times out after 20 s. A newer translation aborts the request in
  flight, and closing the popup cancels it.
- The primary selection and the clipboard are read through
  `wl-paste | head -c 8192`: the cap applies in the pipe.
- The plugin exposes one IPC route, `translate <text>`, which takes its text
  from the caller. No route reads the user's selection, so a local process
  cannot make the widget pull what is highlighted and send it out.
- `install.sh` copies files and calls Omarchy commands. It starts no service
  and asks for no privilege beyond the user's own. A removal that fails reports
  the failure instead of printing success.

### Limits that stay

- The response body is buffered whole by the QML `XMLHttpRequest` before the
  character cap applies; only a streaming client or a proxy can bound it
  earlier.
- Qt follows redirects for this request and QML cannot set a redirect policy,
  so a 30x answered by the configured endpoint sends the request, header
  included, to wherever it points. Use an `https` endpoint you trust.

## Update

`git pull`, then `bash start.sh` again. The installer overwrites the QML and
leaves `config.json` untouched.

## Remove

```sh
bash start.sh --uninstall
```

That calls `omarchy plugin disable L1-translator`, `omarchy plugin remove
L1-translator` and rescans the plugins. `config.json` and the history file stay
in place; delete them by hand if you want them gone.
