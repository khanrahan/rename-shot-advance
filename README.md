# Rename Shot Advance
Plugin for [Autodesk Flame software](http://www.autodesk.com/products/flame).

Rename the shots of the selected segments with a pattern, like Rename Shot in Flame, with the option to skip segments that already have a shot name.

![screenshot](screenshot.png)

## Usage
- **Pattern:** the new shot name. Tokens are replaced for each segment.
- **Preview:** the new name of the first segment that will be renamed.
- **Dynamic:** the same as in Flame. The shot name keeps its tokens and updates when their values change.
- **Skip Existing:** leaves segments that already have a shot name as they are. They do not use up an index number, so the new names are numbered without gaps.

Leaving the pattern empty clears the shot names, after a confirmation.

## Tokens
The Add Token menu has the same tokens as Rename Shot in Flame, plus `Hour (12hr)`, `am/pm` and `AM/PM`. A token that the preview cannot work out is shown as is, and Flame fills it in when renaming.

- `Source Name`
- `Segment Index`
- `Segment Name`
- `Shot Name`
- `Background Index`
- `Background Name`
- `Background Shot Name`
- `Marker Name`
- `Marker Comment`
- `Custom Index`
- `Track`
- `Track Name`
- `Record Frame`
- `Source Frame`
- `Event Number`
- `Tape/Reel/Source`
- `Resolution`
- `Width`
- `Height`
- `Depth`
- `Colour Space`
- `Source Version Name`
- `Source Version ID`
- `Clip Name`
- `Date`
- `Time`
- `Year (YYYY)`
- `Year (YY)`
- `Month`
- `Day`
- `Hour`
- `Hour (12hr)`
- `am/pm`
- `AM/PM`
- `Minute`
- `Second`
- `Workstation`
- `User Nickname`
- `User`
- `Project Nickname`
- `Project`
- `Workspace`
- `Application`
- `Application Version`
- `Application Major Version`
- `Application Full Version`

### Custom Index
`<index>` numbers the segments being renamed, one track at a time from the bottom track up and left to right. It takes optional padding, start and step. The menu adds `<index##@1+1>`, as Flame does.
|Token|Result|
|---|---|
|`<index>`|1, 2, 3|
|`<index##@1+1>`|01, 02, 03|
|`<index###>`|001, 002, 003|
|`<index###@10+10>`|010, 020, 030|

The numbers stay as they were when renaming, even with Dynamic on. The same goes for `Hour (12hr)`, `am/pm` and `AM/PM`.

## Compatibility
|Script Version|Flame Version|
|---|---|
|v1.X.X|Flame 2025 and up|

## Installation
Download the latest release from [Github](https://github.com/khanrahan/rename-shot-advance/releases).

Extract the zip and copy the `rename-shot-advance-#.#.#/` folder to the appropriate location below:

To make available to all users on the workstation, copy the folder to `/opt/Autodesk/shared/python/`

For specific users, copy the folder to the appropriate path below...
|Platform|Path|
|---|---|
|Linux|`/home/<user_name>/flame/python/`|
|Mac|`/Users/<user_name>/Library/Preferences/Autodesk/flame/python/`|

### Last Step
Finally, inside of Flame, go to Flame (fish) menu `->` Python `->` Rescan Python Hooks

## Menus
- Right-click selected segments in the Timeline `->` Edit... `->` Rename Shot Advance

## Acknowledgements
UI Templates courtesy of [pyflame.com](http://www.pyflame.com)
