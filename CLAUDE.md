# Rename Shot Advance

Autodesk Flame 2025+ Timeline plugin (Python 3.11, PySide6). It recreates
Flame's Rename Shot window and adds a Skip Existing button. It follows the
layout of `../continue-folder/` (see the `flame-script-refactor` skill).

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- Qt tests: `tests/test_controller.py` runs the real controller and window
  offscreen with a fake `flame`. The `.venv` has no PySide6, so it skips
  them. Run them with the library's environment:
  `../pyflame-lib-knhn/.venv/bin/python -m pytest -q`
- `flame` only imports inside Flame. Say what was not run in Flame when a
  change touches the real API calls, such as `tokenized_shot_name`.

## Layout

All modules sit flat in the repo root, prefixed `rename_shot_advance_`,
because Flame loads every `rename_shot_advance*.py` from one folder.

- `rename_shot_advance.py`: entry point and controller
  (`RenameShotAdvance`), the Flame menu hook, and `TITLE` / `VERSION_INFO`
  constants.
- Model, no Qt or Flame: `_model` (which segments, and their numbers), plus
  the token store below. Both are tested.
- Token store: `_token`, `_token_store_input`, `_token_store_output` are
  copies of the token-store library (`../token-store/`), with only their
  imports renamed. Their tests are copied from it too. Fix them there first,
  then copy across.
- Window: `_window_main` (`WindowMain`). It emits Qt signals; the controller
  connects them and pushes data in through properties.
- Widgets: `_pyflame_*` are copies of the pyflame-lib-knhn library
  (`../pyflame-lib-knhn/`), with only their imports renamed. Fix them there
  first, then copy across.
- Library copies come from each library's `master` branch. To check one,
  apply the same import renames to the library file and `diff` it against
  the copy; only an empty diff means it is current.

## How Flame handles shot names

Tested in Flame 2028 pr253. Segments have had `tokenized_shot_name` and
`dynamic_shot_name` since Flame 2023; Flame 2026 only added them to `PyClip`
and `PyClipNode`.

- Setting `tokenized_shot_name` makes Flame resolve the tokens, with Dynamic
  on or off. `dynamic_shot_name` is set after it.
- Flame resolves `<index>` to its first number for every segment, because it
  sees one at a time, and stores the number instead of the token. So
  `pattern_prepared` replaces `<index>` before Flame gets the pattern.
- `<segment>` and `<background segment>` have 4 digits, `<track>` has 3.
- Hashes set the padding of `<segment>`, `<background segment>` and `<track>`.
- `<hh>` is 24 hour, `<date>` is like `2026_12_25` and `<time>` like `22h46`.
- The background tokens are empty above a gap, even with hashes.
- `<name>` is the sequence name, and `<resolution>`, `<width>` and `<height>`
  are those of the sequence, not the media.
- `<record frame>` is `record_in.relative_frame`, so 1 is the first frame of the
  sequence.
- The preview comes from the token store, not from Flame, because Flame can
  only resolve a pattern by applying it. Tokens it does not know stay as they
  are in the preview.
- `TOKENS` in `_model` is the menu of Rename Shot in Flame, in its order, plus
  `<HH>`, `<pp>` and `<PP>`. Flame does not have those three, so
  `pattern_prepared` replaces them too (`TOKENS_SCRIPT`).

## Conventions

- Module and class names use the same word order: `<script>_<group>_<thing>`
  → `<Group><Thing>` (`window_main` → `WindowMain`).
- Controller signal handlers are `_on_<thing>_<event>`; helpers are private.
- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines ≤ 88, docstring lines ≤ 79.
- Rename files with `git mv`, never a plain move.

## Leave as is

- The `rename_shot_advance.py` module docstring is a fixed Flame script
  header and fails D205/D212/D415 (silenced with `noqa`). Don't reformat it.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`. Bump all three together, along with `Update Date`.
  `tests/test_version.py` checks they match.
- Skipped segments do not use up an index number.
