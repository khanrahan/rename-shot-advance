"""The real controller and window, with a fake flame.

Needs PySide6, so it is skipped by the script's own .venv. Run it with the
library's Qt environment, see CLAUDE.md.
"""

from __future__ import annotations

import importlib
import os
import sys
import types
from collections.abc import Callable, Iterator

import pytest

# Must be set before anything imports Qt, so no window is ever shown.
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

QtCore = pytest.importorskip('PySide6.QtCore')
QtGui = pytest.importorskip('PySide6.QtGui')
QtWidgets = pytest.importorskip('PySide6.QtWidgets')

MODULE = 'rename_shot_advance'


class FakeValue:
    """A Flame attribute read with get_value()."""

    def __init__(self, value: object) -> None:
        self.value = value

    def get_value(self) -> object:
        return self.value


class FakeSegment:
    """A segment that records the shot names set on it."""

    def __init__(
            self, name: str, start: int, end: int, shot_name: str = '',
            kind: str = 'Video Segment') -> None:
        self.name = FakeValue(name)
        self.shot_name = FakeValue(shot_name)
        self.source_name = f'src_{name}'
        self.tape_name = f'tape_{name}'
        self.type = kind
        self.markers = []
        # The sequence starts at frame 86400, one hour at 24 fps
        self.record_in = types.SimpleNamespace(
            frame=86399 + start, relative_frame=start)
        self.record_out = types.SimpleNamespace(frame=86399 + end)
        self.changes = []

    def get_colour_space(self) -> str:
        return 'ACEScg'

    def __setattr__(self, name: str, value: object) -> None:
        if name in ('tokenized_shot_name', 'dynamic_shot_name'):
            self.changes.append((name, value))
        object.__setattr__(self, name, value)


class FakeTransition:
    """Stands in for flame.PyTransition."""


@pytest.fixture
def script(monkeypatch: pytest.MonkeyPatch) -> Iterator[types.ModuleType]:
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    flame = types.ModuleType('flame')
    flame.PySegment = FakeSegment
    flame.PyTransition = FakeTransition
    flame.PyTrack = types.SimpleNamespace
    flame.project = types.SimpleNamespace(
        current_project=types.SimpleNamespace(
            name='proj',
            nickname='pj',
            current_workspace=types.SimpleNamespace(name=FakeValue('ws'))))
    flame.get_version = lambda: '2028.pr253'
    flame.get_version_major = lambda: '2028'
    flame.get_version_minor = lambda: '0'
    flame.get_version_patch = lambda: '0'
    flame.get_version_stamp = lambda: '127'
    flame.users = types.SimpleNamespace(
        current_user=types.SimpleNamespace(name='kh', nickname='k'))
    monkeypatch.setitem(sys.modules, 'flame', flame)
    monkeypatch.delitem(sys.modules, MODULE, raising=False)
    yield importlib.import_module(MODULE)
    for widget in app.topLevelWidgets():
        widget.close()
    app.processEvents()


def timeline(*tracks: list[FakeSegment]) -> None:
    """Put segments on the tracks of one version, bottom track first."""
    version = types.SimpleNamespace(
        parent=types.SimpleNamespace(
            versions=[], name=FakeValue('seq'), width=1920, height=1080), tracks=[])
    version.parent.versions.append(version)
    for segments in tracks:
        track = types.SimpleNamespace(
            segments=segments, parent=version, name=FakeValue('V'))
        version.tracks.append(track)
        for segment in segments:
            segment.parent = track


@pytest.fixture
def segments() -> list[FakeSegment]:
    """Three segments with a gap after the first, the second one named."""
    made = [
        FakeSegment('a', 1, 11),
        FakeSegment('', 11, 21, kind='Gap'),
        FakeSegment('b', 21, 31, shot_name='sh_b'),
        FakeSegment('c', 31, 41),
    ]
    timeline(made)
    return [made[0], made[2], made[3]]


@pytest.fixture
def dialogs(
        script: types.ModuleType, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record the titles of message windows instead of showing them."""
    shown = []

    def error(message: str, parent: object = None, title: str = 'Error') -> None:
        shown.append(title)

    monkeypatch.setattr(script.PyFlameWindowMessage, 'error', error)
    return shown


_KEPT = []


def open_window(
        script: types.ModuleType, selection: tuple[object, ...]) -> object:
    """Run the script and return its window, keeping the controller alive.

    Flame keeps what the menu item returns, which is the controller.
    """
    _KEPT[:] = [script.RenameShotAdvance(selection)]
    return _KEPT[0]._windows['main']


def names(segments: list[FakeSegment]) -> list[object]:
    return [getattr(s, 'tokenized_shot_name', None) for s in segments]


def test_renames_every_segment(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(reversed(segments)))
    main.pattern = 'sh<index###@10+10>_<track>'
    assert main.preview == 'sh010_001'
    main._buttons['ok'].click()
    assert names(segments) == ['sh010_<track>', 'sh020_<track>', 'sh030_<track>']


def test_skip_existing(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    # The named one is in the middle, and uses up no index number
    main = open_window(script, tuple(segments))
    main.pattern = 'sh<index>_<segment name>_<segment>'
    assert main.preview == 'sh1_a_0001'
    main._buttons['skip_existing'].click()
    assert main.preview == 'sh1_a_0001'
    main._buttons['ok'].click()
    assert names(segments) == [
        'sh1_<segment name>_<segment>', None, 'sh2_<segment name>_<segment>']


def test_preview_skips_to_the_first_unnamed_segment(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(segments[1:]))
    main.pattern = 'sh<index###@10+10>_<segment name>'
    assert main.preview == 'sh010_b'
    main._buttons['skip_existing'].click()
    assert main.preview == 'sh010_c'
    main._buttons['ok'].click()
    assert names(segments) == [None, None, 'sh010_<segment name>']


def test_unknown_token_and_long_name_in_preview(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(segments))
    width = main.width()
    main.pattern = '<b>' + 'x' * 500
    main.layout().activate()
    assert main.preview == main.pattern
    assert main._labels['preview_text'].textFormat() == QtCore.Qt.PlainText
    assert main.minimumSizeHint().width() <= width


@pytest.mark.parametrize('dynamic', [True, False])
def test_dynamic_is_set_after_the_name(
        script: types.ModuleType, segments: list[FakeSegment],
        dynamic: bool) -> None:
    main = open_window(script, (segments[0],))
    main.pattern = 'x_<track>'
    if dynamic:
        main._buttons['dynamic'].click()
    main._buttons['ok'].click()
    assert segments[0].changes == [
        ('tokenized_shot_name', 'x_<track>'), ('dynamic_shot_name', dynamic)]


def test_nothing_to_rename_keeps_the_window_open(
        script: types.ModuleType, segments: list[FakeSegment],
        dialogs: list[str]) -> None:
    main = open_window(script, (segments[1],))
    main.pattern = 'x'
    main._buttons['skip_existing'].click()
    assert main.preview == ''
    main._buttons['ok'].click()
    assert dialogs == ['Nothing to Rename']
    assert main.isVisible()
    assert segments[1].changes == []


@pytest.mark.parametrize('confirmed', [True, False])
def test_empty_pattern_asks_first(
        script: types.ModuleType, segments: list[FakeSegment],
        monkeypatch: pytest.MonkeyPatch, confirmed: bool) -> None:
    monkeypatch.setattr(
        script.PyFlameWindowMessage, 'confirm', lambda *_args: confirmed)
    main = open_window(script, (segments[1],))
    main._buttons['ok'].click()
    assert names([segments[1]]) == ['' if confirmed else None]


def test_tracks_are_numbered_from_the_bottom(script: types.ModuleType) -> None:
    low = FakeSegment('low', 1, 21)
    high = [FakeSegment('h1', 1, 11), FakeSegment('h2', 11, 21)]
    timeline([low], high)
    controller = script.RenameShotAdvance((*reversed(high), low))
    assert controller.segments == [low, *high]
    store = controller._get_token_store(2)
    assert store.resolve(
        '<segment>_<track>_<background segment>_<background name>') == (
            '0002_002_0001_low')


def test_menu_is_the_one_in_flame(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(segments))
    assert list(main.tokens)[:2] == ['Source Name', 'Segment Index']
    assert len(main.tokens) == 46


def test_time_tokens_in_result_match_the_preview(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, (segments[0],))
    main.pattern = '<HH>_<pp>_<PP>'
    preview = main.preview
    assert '<' not in preview
    main._buttons['ok'].click()
    assert names(segments[:1]) == [preview]


def test_custom_index_from_the_menu(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(segments))
    main._buttons['tokens']._insert_token('Custom Index')
    assert main.pattern == '<index##@1+1>'
    assert main.preview == '01'
    main._buttons['ok'].click()
    assert names(segments) == ['01', '02', '03']


@pytest.mark.parametrize(('pattern', 'expected'), [
    ('<name>_<record frame>_<shot name>', 'seq_21_sh_b'),
    ('<resolution>_<width>_<height>', '1920x1080_1920_1080'),
    ('<colour space>', 'ACEScg'),
    ('<marker name>_<marker comment>', 'ravioli_note'),
    ('<application_version>_<application_major_version>', '2028.pr253_2028'),
    ('<application_full_version>', '2028.0.0.127'),
])
def test_preview_writes_values_like_flame(
        script: types.ModuleType, segments: list[FakeSegment], pattern: str,
        expected: str) -> None:
    segments[1].markers = [types.SimpleNamespace(
        name=FakeValue('ravioli'), comment=FakeValue('note'))]
    main = open_window(script, (segments[1],))
    main.pattern = pattern
    assert main.preview == expected


def test_marker_tokens_are_empty_without_a_marker(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, (segments[0],))
    main.pattern = 'x_<marker name><marker comment>'
    assert main.preview == 'x_'


def test_preview_leaves_tokens_it_does_not_know(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    main = open_window(script, tuple(segments))
    main.pattern = '<tape>_<track name>_<workspace>_<event number>'
    assert main.preview == 'tape_a_V_ws_<event number>'


def test_gaps_audio_and_transitions_are_left_out(
        script: types.ModuleType, segments: list[FakeSegment],
        dialogs: list[str]) -> None:
    gap = segments[0].parent.segments[1]
    audio = FakeSegment('snd', 1, 11, kind='Audio Segment')
    controller = script.RenameShotAdvance((gap, audio, FakeTransition()))
    assert controller.segments == []
    assert dialogs == ['No Segments Selected']


def test_one_failure_does_not_stop_the_rest(
        script: types.ModuleType, segments: list[FakeSegment],
        dialogs: list[str], monkeypatch: pytest.MonkeyPatch) -> None:
    original: Callable = FakeSegment.__setattr__

    def fail(self: FakeSegment, name: str, value: object) -> None:
        if name == 'tokenized_shot_name' and self is segments[0]:
            raise RuntimeError('locked')
        original(self, name, value)

    monkeypatch.setattr(FakeSegment, '__setattr__', fail)
    main = open_window(script, tuple(segments))
    main.pattern = 'x<index>'
    main._buttons['ok'].click()
    assert names(segments) == [None, 'x2', 'x3']
    assert dialogs == ['Segments Not Renamed']


@pytest.mark.parametrize(('ratio', 'height'), [(1.0, 28), (2.0, 22)])
def test_window_scales_with_the_monitor(
        script: types.ModuleType, segments: list[FakeSegment],
        monkeypatch: pytest.MonkeyPatch, ratio: float, height: int) -> None:
    geometry = QtGui.QGuiApplication.primaryScreen().geometry
    screen = types.SimpleNamespace(
        devicePixelRatio=lambda: ratio, geometry=geometry)
    monkeypatch.setattr(
        QtGui.QGuiApplication, 'primaryScreen', staticmethod(lambda: screen))
    main = open_window(script, tuple(segments))
    widgets = [
        *main._buttons.values(), *main._line_edits.values(),
        *main._labels.values()]
    assert {widget.height() for widget in widgets} == {height}


def test_menu_scope(
        script: types.ModuleType, segments: list[FakeSegment]) -> None:
    scope = script.scope_selection_timeline
    assert scope((segments[0], FakeTransition()))
    assert not scope((FakeTransition(),))
    assert not scope((segments[0], object()))
