"""
Script Name: Rename Shot Advance
Written by: Kieran Hanrahan

Script Version: 1.0.0
Flame Version: 2025

URL: http://github.com/khanrahan/rename-shot-advance

Creation Date: 12.24.26
Update Date: 12.26.26

Description:

    Rename the shots of the selected segments with a pattern, like Rename Shot
    in Flame, with the option to skip segments that already have a shot name.

Menus:

    Right-click selected segments in the Timeline --> Edit... -->
        Rename Shot Advance

To Install:

    Copy all of the rename_shot_advance*.py files together into the same
    folder.

    For all users, copy the files to:
    /opt/Autodesk/shared/python/

    For a specific user on Linux, copy the files to:
    /home/<user_name>/flame/python/

    For a specific user on Mac, copy the files to:
    /Users/<user_name>/Library/Preferences/Autodesk/flame/python/
"""  # noqa: D205, D212, D415

import datetime as dt
from typing import Any

import flame

from rename_shot_advance_model import (
    TOKENS,
    indices_to_rename,
    number_at,
    pattern_prepared,
    pattern_previewed,
)
from rename_shot_advance_pyflame_window_message import PyFlameWindowMessage
from rename_shot_advance_token_store_output import TokenStoreOutput
from rename_shot_advance_window_main import WindowMain

TITLE = 'Rename Shot Advance'
VERSION_INFO = (1, 0, 0)
VERSION = '.'.join([str(num) for num in VERSION_INFO])
TITLE_VERSION = f'{TITLE} v{VERSION}'
MESSAGE_PREFIX = '[PYTHON]'


class RenameShotAdvance:
    """Rename the shots of the selected timeline segments.

    Flame fills in the tokens of each new shot name, apart from Custom Index,
    Hour (12hr) and am/pm, which it cannot. That way the Dynamic button is the
    one from Flame. The preview is worked out here, because Flame can only
    resolve a pattern by applying it. It leaves the tokens it does not know as
    they are.

    Attributes:
        segments: Segments to rename, bottom track first and left to right.
        shot_names: Current shot name of each segment, empty if it has none.
        now: Moment used for the date and time tokens filled in here.
    """

    def __init__(self, selection: tuple[object, ...]) -> None:
        """Create the controller and show the window.

        Args:
            selection: The selected Flame objects.
        """
        self._message(TITLE_VERSION)
        self._message(f'Script called from {__file__}')

        self.now = dt.datetime.now()
        self.segments = self._get_segments(selection)
        self.shot_names = [
            self._get_shot_name(segment) for segment in self.segments]
        self._token_stores: dict[int, TokenStoreOutput] = {}  # by index, lazy

        self._windows = {
            'parent': WindowMain.get_flame_parent(),
            'main': None,
        }
        if self._windows['parent'] is None:
            self._message('Could not find Flame main window!')

        if not self.segments:
            self._message('No video segments selected.')
            PyFlameWindowMessage.error(
                'Please select at least one video segment.',
                self._windows['parent'],
                title='No Segments Selected')
            return

        self._windows['main'] = WindowMain(
            TITLE_VERSION, self._windows['parent'])
        self._windows['main'].tokens = TOKENS

        self._windows['main'].signal_pattern.connect(self._on_pattern_change)
        self._windows['main'].signal_skip_existing.connect(
            self._on_skip_existing_clicked)
        self._windows['main'].signal_ok.connect(self._on_ok_clicked)
        self._windows['main'].signal_cancel.connect(self._on_cancel_clicked)

        self._windows['main'].show()

    @staticmethod
    def _message(string: str) -> None:
        """Print message to shell window with MESSAGE_PREFIX.

        Args:
            string: Message to print.
        """
        print(' '.join([MESSAGE_PREFIX, string]))

    @staticmethod
    def _get_shot_name(segment: flame.PySegment) -> str:
        """Get the current shot name of a segment, empty if it has none."""
        try:
            return str(segment.shot_name.get_value() or '')
        except TypeError:
            return ''

    @staticmethod
    def _get_order(segment: flame.PySegment) -> tuple[int, int, int]:
        """Get the version, track and record frame to sort a segment by."""
        track = segment.parent
        version = track.parent
        return (
            version.parent.versions.index(version),
            version.tracks.index(track),
            segment.record_in.frame)

    def _get_segments(
            self, selection: tuple[object, ...]) -> list[flame.PySegment]:
        """Get the segments to rename, in the order they are numbered.

        Transitions are left out, since a shift + click range selection
        includes the ones between segments. Gaps and audio have no shot.

        Args:
            selection: The selected Flame objects.

        Returns:
            The segments, bottom track first and left to right on each track.
        """
        segments = [
            item for item in selection
            if isinstance(item, flame.PySegment)
            and item.type != 'Gap'
            and 'Audio' not in item.type]
        return sorted(segments, key=self._get_order)

    @staticmethod
    def _get_track_segments(track: flame.PyTrack) -> list[flame.PySegment]:
        """Get the segments of a track without its gaps."""
        return [segment for segment in track.segments if segment.type != 'Gap']

    def _get_number(self, track: flame.PyTrack, frame: int) -> str:
        """Get the number of the segment at a record frame of a track."""
        return number_at(
            [(segment.record_in.frame, segment.record_out.frame)
             for segment in self._get_track_segments(track)],
            frame)

    def _get_token_store(self, index: int) -> TokenStoreOutput:
        """Get the tokens to preview a segment with, creating them if needed.

        Args:
            index: Position of the segment in self.segments.

        Returns:
            The tokens of that segment.
        """
        if index not in self._token_stores:
            segment = self.segments[index]
            track = segment.parent
            tracks = track.parent.tracks
            frame = segment.record_in.frame
            number = self._get_number(tracks[0], frame)
            background = (
                self._get_track_segments(tracks[0])[int(number) - 1]
                if number else None)
            sequence = track.parent.parent
            markers = segment.markers
            project = flame.project.current_project
            user = flame.users.current_user
            self._token_stores[index] = TokenStoreOutput(
                exclude=['version'],
                values={
                    'application_full_version': '.'.join([
                        flame.get_version_major(),
                        flame.get_version_minor(),
                        flame.get_version_patch(),
                        flame.get_version_stamp(),
                    ]),
                    'application_major_version': flame.get_version_major(),
                    'application_version': flame.get_version(),
                    'background name': (
                        str(background.name.get_value()) if background else ''),
                    'background segment': number,
                    'background shot name': (
                        self._get_shot_name(background) if background else ''),
                    'colour space': str(segment.get_colour_space()),
                    'height': str(sequence.height),
                    'marker comment': (
                        str(markers[0].comment.get_value()) if markers else ''),
                    'marker name': (
                        str(markers[0].name.get_value()) if markers else ''),
                    'name': str(sequence.name.get_value()),
                    'project': str(project.name),
                    'project nickname': str(project.nickname or ''),
                    'record frame': str(segment.record_in.relative_frame),
                    'resolution': f'{sequence.width}x{sequence.height}',
                    'segment': self._get_number(track, frame),
                    'segment name': str(segment.name.get_value()),
                    'shot name': self.shot_names[index],
                    'source name': str(segment.source_name),
                    'tape': str(segment.tape_name),
                    'track': str(tracks.index(track) + 1),
                    'track name': str(track.name.get_value()),
                    'user': str(user.name),
                    'user nickname': str(user.nickname or ''),
                    'width': str(sequence.width),
                    'workspace': str(project.current_workspace.name.get_value()),
                },
                now=self.now,
                index=0,  # the preview is always the first one renamed
            )
        return self._token_stores[index]

    def _get_indices(self) -> list[int]:
        """Get the positions of the segments that will be renamed."""
        return indices_to_rename(
            self.shot_names, self._windows['main'].skip_existing)

    def _update_preview(self) -> None:
        """Show the new name of the first segment that will be renamed."""
        main = self._windows['main']
        indices = self._get_indices()
        main.preview = (
            self._get_token_store(indices[0]).resolve(
                pattern_previewed(main.pattern))
            if indices else '')

    def _rename(self, indices: list[int], pattern: str, dynamic: bool) -> int:
        """Rename the shot of each segment.

        Args:
            indices: Positions in self.segments of the segments to rename.
            pattern: Pattern of the new shot names.
            dynamic: Whether Flame keeps the tokens of the names up to date.

        Returns:
            Number of segments that could not be renamed.
        """
        failed = 0
        for number, index in enumerate(indices):
            segment = self.segments[index]
            old = self.shot_names[index]
            try:
                segment.tokenized_shot_name = pattern_prepared(
                    pattern, number, self.now)
                # After the name, because setting a name turns Dynamic off
                segment.dynamic_shot_name = dynamic
            except (AttributeError, RuntimeError, TypeError) as error:
                failed += 1
                self._message(f'Could not rename "{old}": {error}')
                continue
            self._message(f'Renamed "{old}" to "{self._get_shot_name(segment)}"')
        return failed

    def _on_pattern_change(self, _pattern: str) -> None:
        """Update the preview when the pattern changes."""
        self._update_preview()

    def _on_skip_existing_clicked(self, _checked: bool) -> None:
        """Update the preview when Skip Existing is turned on or off."""
        self._update_preview()

    def _on_ok_clicked(self) -> None:
        """Rename the shots when the Rename Shot button is pressed.

        The window stays open if there is nothing to rename, or if the pattern
        is empty and the user decides not to clear the shot names.
        """
        main = self._windows['main']
        indices = self._get_indices()
        pattern = main.pattern
        dynamic = main.dynamic

        if not indices:
            PyFlameWindowMessage.error(
                'Every selected segment already has a shot name.',
                main,
                title='Nothing to Rename')
            return
        if not pattern and not PyFlameWindowMessage.confirm(
                'Clear Shot Names',
                'The pattern is empty. Are you sure you want to clear the '
                f'shot name of {len(indices)} segments?',
                main):
            return

        main.close()

        skipped = len(self.segments) - len(indices)
        if skipped:
            self._message(f'Skipped {skipped} segments with a shot name')
        failed = self._rename(indices, pattern, dynamic)
        if failed:
            PyFlameWindowMessage.error(
                f'{failed} of {len(indices)} segments could not be renamed.<br/>'
                'See the shell for details.',
                self._windows['parent'],
                title='Segments Not Renamed')
        self._message('Done!')

    def _on_cancel_clicked(self) -> None:
        """Close the window when the Cancel button is pressed."""
        self._windows['main'].close()
        self._message('Cancelled!')


def scope_selection_timeline(selection: tuple[object, ...]) -> bool:
    """Determine if the selection is segments, with or without transitions.

    A shift + click range selection of segments includes the transitions
    between them. Transitions on their own have no shot to rename.
    """
    valid_objects = (flame.PySegment, flame.PyTransition)

    return (
        all(isinstance(item, valid_objects) for item in selection)
        and any(isinstance(item, flame.PySegment) for item in selection))


def get_timeline_custom_ui_actions() -> list[dict[str, Any]]:
    """Add right click menu item to the Timeline."""
    menu_name = 'Edit...'
    action = {
        'name': TITLE,
        'isVisible': scope_selection_timeline,
        'execute': RenameShotAdvance,
        'minimumVersion': '2025.0.0.0'
    }
    menu = {'name': menu_name, 'actions': [action]}
    return [menu]
