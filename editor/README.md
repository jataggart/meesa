# MEESA editor support [2.2]

Gungan code should not look like plain text.

## VS Code

`editor/vscode/` is a complete extension (TextMate grammar +
language configuration):

* **From source:** open `editor/vscode/` in VS Code, press `F5`
  (Extension Development Host), then open any `.mesa` file.
* **Install:** copy the `editor/vscode/` folder into your extensions
  directory (`%USERPROFILE%\.vscode\extensions\meesa` on Windows,
  `~/.vscode/extensions/meesa` elsewhere) and restart VS Code.

What it highlights:

| Thing | Colour scope |
|---|---|
| `da podrace` comments | `comment.line.podrace.mesa` |
| sacred utterances (Mesa say, Mesa zoom zoom, ...) | `keyword.control.mesa` |
| comparisons (de same as, more den, ...) | `keyword.operator.comparison.mesa` |
| particles (from, to, wiv, as, again, ...) | `keyword.other.mesa` |
| Gungan names (yousa, wesa, binks, ...) | `variable.language.mesa` |
| strings and numbas | `string` / `constant.numeric` |

## Other editors

`editor/meesa.tmLanguage.json` is a portable TextMate grammar - drop
it into anything that speaks TextMate grammars (most modern editors,
via plugins).

Indentation is sacred in MEESA (it marks blocks), so the VS Code
extension auto-indents after block-openers (`Mesa tink`,
`Mesa zoom zoom`, `Mesa hear if`, `Mesa or else`, ...) and out of
them at `Mesa finish`.

Exsceezme if a phrase looks funny - da grammar grows wiv da language.

