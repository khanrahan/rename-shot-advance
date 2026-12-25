# TODO

## Test in Flame

- **Preview matches the result:** compare every token the preview fills in with
  the name in the shell. If they differ, fix the token store.
- **Gaps:** whether `<segment>` and `<background segment>` count gaps. The preview
  doesn't count them.
- **Several tracks:** Custom Index numbers one track at a time from the bottom up.
  Check that against the regular Rename Shot.
- **Audio:** audio segments are left out. Check whether the regular Rename Shot
  changes them.
- **Clearing:** an empty pattern should clear the shot name.
- **Flame 2025:** run it there. Segments have had both shot name attributes
  since 2023, but only 2028 was tested.
- **Several markers:** which one `<marker name>` uses. The preview uses the first.
- **Tokens the preview leaves as they are:** `<source frame>` (counted from the
  source or its start frame), `<event number>` (always `0000` so far), `<depth>`
  (how float is written), `<source version name>`, `<source version>`,
  `<workstation>` and `<application>`.

## Later

- Add `screenshot.png` for the README.
