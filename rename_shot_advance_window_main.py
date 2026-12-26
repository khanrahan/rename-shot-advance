"""Main Window Module.

This module provides the WindowMain widget class for the main application
interface.
"""

from PySide6 import QtCore, QtGui, QtWidgets

from rename_shot_advance_pyflame_button import PyFlameButton
from rename_shot_advance_pyflame_label import PyFlameLabel
from rename_shot_advance_pyflame_line_edit import PyFlameLineEdit
from rename_shot_advance_pyflame_push_button import PyFlamePushButton
from rename_shot_advance_pyflame_push_button_token import PyFlamePushButtonToken
from rename_shot_advance_pyflame_scaler import PyFlameScaler
from rename_shot_advance_pyflame_window_mixin import WindowMixin


class WindowMain(WindowMixin, QtWidgets.QWidget):
    """Main application window for Rename Shot Advance.

    Laid out like the Rename Shot window in Flame, plus a Skip Existing
    button. The window uses Qt signals to communicate user interactions to
    the controller class (RenameShotAdvance), following a view-controller
    pattern.

    Attributes:
        signal_pattern: Emitted with the pattern text when it changes.
        signal_skip_existing: Emitted with the checked state when the Skip
            Existing button is clicked.
        signal_ok: Emitted when the Rename Shot button is clicked or
            Enter/Return is pressed.
        signal_cancel: Emitted when the Cancel button is clicked or Escape is
            pressed.
    """

    signal_pattern = QtCore.Signal(str)
    signal_skip_existing = QtCore.Signal(bool)
    signal_ok = QtCore.Signal()
    signal_cancel = QtCore.Signal()

    # Measured from Rename Shot in Flame, with a row added for Skip Existing
    _WINDOW_X = 845
    _WINDOW_Y = 247
    _MARGINS = (27, 49, 22, 34)  # left, top, right, bottom
    _SPACING_X = 3
    _SPACING_Y = 6
    _SPACING_BUTTONS = 40  # above Cancel and Rename Shot
    _WIDTH_BUTTON = 108
    _WIDTH_LABEL = 81

    def __init__(
            self,
            title_version: str,
            parent_widget: QtWidgets.QWidget | None = None
    ) -> None:
        """Initialize the main window instance.

        Args:
            title_version: Window title string to display.
            parent_widget: Optional parent Qt widget.

        Note:
            PySide can behave unexpectedly when a parent widget is not
            provided. For example, the WindowMain could get lost behind the
            Flame app window.
        """
        super().__init__(parent=parent_widget)
        self.title_version = title_version
        self.px = PyFlameScaler()
        self._labels = {}
        self._line_edits = {}
        self._buttons = {}
        self._shortcuts = {}
        self._layouts = {}
        self._init_window()

    def _init_labels(self) -> None:
        """Initialize all label widgets used in the window."""
        self._labels['preview'] = PyFlameLabel(
            'Preview', label_width=self._WIDTH_LABEL)
        self._labels['preview_text'] = PyFlameLabel('', 'background')
        # Otherwise a <token> can be taken for HTML and disappear
        self._labels['preview_text'].setTextFormat(QtCore.Qt.PlainText)
        # Otherwise a long name widens the window
        self._labels['preview_text'].setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self._labels['pattern'] = PyFlameLabel(
            'Pattern', label_width=self._WIDTH_LABEL)

    def _init_line_edits(self) -> None:
        """Initialize the pattern line edit."""
        self._line_edits['pattern'] = PyFlameLineEdit('')
        self._line_edits['pattern'].textChanged.connect(self.signal_pattern.emit)

    def _init_buttons(self) -> None:
        """Initialize all button widgets used in the window."""
        self._buttons['dynamic'] = PyFlamePushButton(
            'Dynamic',
            False,
            button_width=self._WIDTH_BUTTON,
            button_max_width=self._WIDTH_BUTTON,
        )
        self._buttons['tokens'] = PyFlamePushButtonToken(
            self._line_edits['pattern'],
            button_width=self._WIDTH_BUTTON,
            button_max_width=self._WIDTH_BUTTON,
        )
        self._buttons['skip_existing'] = PyFlamePushButton(
            'Skip Existing',
            False,
            button_width=self._WIDTH_BUTTON,
            button_max_width=self._WIDTH_BUTTON,
        )
        self._buttons['skip_existing'].clicked.connect(
            self._on_skip_existing_clicked)

        self._buttons['ok'] = PyFlameButton(
            'Rename Shot',
            button_color='blue',
            button_width=self._WIDTH_BUTTON,
            button_max_width=self._WIDTH_BUTTON,
        )
        self._buttons['ok'].clicked.connect(self._on_ok_clicked)
        self._buttons['cancel'] = PyFlameButton(
            'Cancel',
            button_width=self._WIDTH_BUTTON,
            button_max_width=self._WIDTH_BUTTON,
        )
        self._buttons['cancel'].clicked.connect(self._on_cancel_clicked)

    def _on_skip_existing_clicked(self, checked: bool) -> None:
        """Emit signal_skip_existing with the new state."""
        self.signal_skip_existing.emit(checked)

    def _on_ok_clicked(self) -> None:
        """Emit signal_ok; ignore the checked state clicked emits."""
        self.signal_ok.emit()

    def _on_cancel_clicked(self) -> None:
        """Emit signal_cancel; ignore the checked state clicked emits."""
        self.signal_cancel.emit()

    def _init_shortcuts(self) -> None:
        """Initialize the keyboard shortcuts."""
        self._shortcuts['enter'] = QtGui.QShortcut(
            QtGui.QKeySequence('Enter'), self._buttons['ok'], self.signal_ok.emit)
        self._shortcuts['escape'] = QtGui.QShortcut(
            QtGui.QKeySequence('Escape'),
            self._buttons['cancel'],
            self.signal_cancel.emit,
        )
        self._shortcuts['return'] = QtGui.QShortcut(
            QtGui.QKeySequence('Return'), self._buttons['ok'], self.signal_ok.emit)

    def _init_layouts(self) -> None:
        """Initialize and configure all layout managers for the window."""
        self._layouts['grid'] = QtWidgets.QGridLayout()
        self._layouts['grid'].setVerticalSpacing(self.px(self._SPACING_Y))
        self._layouts['grid'].setHorizontalSpacing(self.px(self._SPACING_X))
        self._layouts['grid'].addWidget(self._labels['preview'], 0, 0)
        self._layouts['grid'].addWidget(self._labels['preview_text'], 0, 1)
        self._layouts['grid'].addWidget(self._buttons['dynamic'], 0, 2)
        self._layouts['grid'].addWidget(self._labels['pattern'], 1, 0)
        self._layouts['grid'].addWidget(self._line_edits['pattern'], 1, 1)
        self._layouts['grid'].addWidget(self._buttons['tokens'], 1, 2)
        self._layouts['grid'].addWidget(self._buttons['skip_existing'], 2, 2)

        self._layouts['hbox'] = QtWidgets.QHBoxLayout()
        self._layouts['hbox'].setSpacing(self.px(self._SPACING_X))
        self._layouts['hbox'].addStretch(1)
        self._layouts['hbox'].addWidget(self._buttons['cancel'])
        self._layouts['hbox'].addWidget(self._buttons['ok'])

        self._layouts['vbox'] = QtWidgets.QVBoxLayout()
        self._layouts['vbox'].setContentsMargins(*map(self.px, self._MARGINS))
        self._layouts['vbox'].setSpacing(0)
        self._layouts['vbox'].addLayout(self._layouts['grid'])
        self._layouts['vbox'].addSpacing(self.px(self._SPACING_BUTTONS))
        self._layouts['vbox'].addStretch(1)
        self._layouts['vbox'].addLayout(self._layouts['hbox'])

    def _init_window(self) -> None:
        """Build and configure the complete window interface."""
        self.setMinimumSize(self.px(self._WINDOW_X), self.px(self._WINDOW_Y))
        self.setStyleSheet('background-color: #242424')
        self.setWindowTitle(self.title_version)

        # Mac needs this to close the window
        self.setAttribute(QtCore.Qt.WA_DeleteOnClose)

        # Keeps on top of Flame but not other windows
        self.setWindowFlags(QtCore.Qt.Tool)

        # Widgets
        self._init_labels()
        self._init_line_edits()
        self._init_buttons()
        self._init_shortcuts()

        # Layouts
        self._init_layouts()
        self.setLayout(self._layouts['vbox'])

        # Ready to type a pattern, as in Flame
        self._line_edits['pattern'].setFocus()

        # Center window
        self._center_window()

    @property
    def dynamic(self) -> bool:
        """Whether the Dynamic button is on."""
        return self._buttons['dynamic'].isChecked()

    @property
    def pattern(self) -> str:
        """The shot name pattern. Can be set."""
        return self._line_edits['pattern'].text()

    @pattern.setter
    def pattern(self, string: str) -> None:
        self._line_edits['pattern'].setText(string)

    @property
    def preview(self) -> str:
        """The example of a new shot name. Can be set."""
        return self._labels['preview_text'].text()

    @preview.setter
    def preview(self, string: str) -> None:
        self._labels['preview_text'].setText(string)

    @property
    def skip_existing(self) -> bool:
        """Whether the Skip Existing button is on."""
        return self._buttons['skip_existing'].isChecked()

    @property
    def tokens(self) -> dict[str, str]:
        """Names and tokens in the Add Token menu. Can be set."""
        return self._buttons['tokens'].token_dict

    @tokens.setter
    def tokens(self, tokens: dict[str, str]) -> None:
        self._buttons['tokens'].populate_menu(tokens)
