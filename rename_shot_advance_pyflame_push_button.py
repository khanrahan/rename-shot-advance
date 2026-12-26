"""PyFlame Push Button Widget Module.

Script Version: 3.2.0
URL: http://www.github.com/khanrahan/
Creation Date: 10.28.26
Update Date: 12.26.26

Description:
    This module provides the PyFlamePushButton widget class for creating
    Flame-themed push buttons with toggle functionality.

Credits:
    All the credit goes to Mike Vaglienty and his incredible PyFlame Library
    that he has very generously shared with us. You can find more information
    about the library and its usage at http://logik-portal.com/#pyflame/
"""

from PySide6 import QtCore, QtGui, QtWidgets

from rename_shot_advance_pyflame_button_mixin import ButtonMixin
from rename_shot_advance_pyflame_colors import PyFlameColors
from rename_shot_advance_pyflame_scaler import PyFlameScaler


class PyFlamePushButton(ButtonMixin, QtWidgets.QPushButton):
    """Custom PyFlame Push Button Widget.

    A custom push button widget with Flame-style theming that can be toggled
    between checked and unchecked states.

    Examples:
        Basic usage:
            >>> def on_click():
            ...     print('Button clicked')
            >>> button = PyFlamePushButton('Click Me', False)
            ...     button.clicked.connect(on_click)

        With checked state:
            >>> button = PyFlamePushButton('Toggle', True)

        Custom button dimensions:
            >>> button = PyFlamePushButton(
            ...     'Toggle', False, button_width=200, button_max_width=300)
    """

    _STRIPE_WIDTH = 9

    # Type hints for instance attributes
    button_width: int
    button_max_width: int

    def __init__(
            self,
            name: str,
            checked: bool,
            button_width: int = 150,
            button_max_width: int = 150
    ) -> None:
        """Initialize the PyFlamePushButton instance.

        Validates all parameters, stores instance variables, and initializes
        the button UI components with Flame-themed styling.

        Args:
            name: Text displayed on the button.
            checked: Initial checked state of the button. If True, the button
                will appear in its checked state (highlighted).
            button_width: Minimum width of the button in pixels. Defaults to
                150.
            button_max_width: Maximum width of the button in pixels. Defaults
                to 150. Must be >= button_width.

        Raises:
            TypeError: If name is not a string, checked is not a bool.
            ValueError: If name is empty, or button_width or button_max_width
                are non-positive, or button_max_width < button_width.
        """
        super().__init__()

        self.px = PyFlameScaler()

        # Validate parameters
        self._check_name(name)
        self._check_checked(checked)
        self._check_button_dimensions(button_width, button_max_width)

        # Store instance variables
        self.button_width = button_width
        self.button_max_width = button_max_width

        # Initialize UI components
        self._init_button(name, checked, button_width, button_max_width)

    def _check_name(self, name: str) -> None:
        """Validate name parameter.

        Args:
            name: Button text to validate.

        Raises:
            TypeError: If name is not a string.
            ValueError: If name is empty.
        """
        if not isinstance(name, str):
            raise TypeError(
                f'name must be a string, got {type(name).__name__}')
        if not name:
            raise ValueError('name cannot be empty')

    def _check_checked(self, checked: bool) -> None:
        """Validate checked parameter.

        Args:
            checked: Initial checked state to validate.

        Raises:
            TypeError: If checked is not a bool.
        """
        if not isinstance(checked, bool):
            raise TypeError(
                f'checked must be a bool, got {type(checked).__name__}')

    def _init_button(
            self,
            name: str,
            checked: bool,
            button_width: int,
            button_max_width: int
    ) -> None:
        """Initialize button UI components.

        Sets button properties, connects signals, sets dimensions, and
        applies Flame-themed styling.

        Args:
            name: Text to display on the button.
            checked: Initial checked state of the button.
            button_width: Minimum width of the button in pixels.
            button_max_width: Maximum width of the button in pixels.
        """
        # Set button properties
        self.setText(name)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setFocusPolicy(QtCore.Qt.NoFocus)

        # Set button dimensions
        self.setMinimumSize(self.px(button_width), self.px(28))
        self.setMaximumSize(self.px(button_max_width), self.px(28))

        # Apply stylesheet
        self.setStyleSheet(f"""
            QPushButton {{
                color: {PyFlameColors.TEXT_PRIMARY};
                background-color: {PyFlameColors.BG_DARK};
                border: 1px solid {PyFlameColors.BG_DARK};
                text-align: left;
                padding-left: {self.px(5)}px;
                font: {self.px(13)}px 'Discreet'}}
            QPushButton:checked {{
                color: {PyFlameColors.TEXT_SELECTED};
                background-color: {PyFlameColors.BG_MEDIUM};
                border: 1px solid {PyFlameColors.BG_MEDIUM};
                font: italic}}
            QPushButton:hover {{
                border: 1px solid {PyFlameColors.BORDER_HOVER}}}
            QPushButton:disabled {{
                color: {PyFlameColors.TEXT_SECONDARY};
                background-color: {PyFlameColors.BG_DARK};
                border: 1px solid {PyFlameColors.BG_DARK};
                font: light}}
            QToolTip {{
                color: {PyFlameColors.TEXT_TOOLTIP};
                background-color: {PyFlameColors.BG_MEDIUM};
                border: {self.px(10)}px solid {PyFlameColors.BG_MEDIUM}}}""")

    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        """Draw the button, then the stripe on its right edge.

        The stripe has the same width on every button, as in Flame. It is
        painted because a stylesheet gradient can only size it as a share of
        the button's width.

        Args:
            event: Paint event information from Qt.
        """
        super().paintEvent(event)
        if not self.isEnabled():
            color = PyFlameColors.BG_DISABLED
        elif self.isChecked():
            color = PyFlameColors.BORDER_CHECKED
        else:
            color = PyFlameColors.BORDER_ACCENT

        # Leave the outline visible when the mouse is over the button
        outline = 1 if self.isEnabled() and self.underMouse() else 0
        rect = self.rect().adjusted(0, outline, -outline, -outline)
        rect.setLeft(self.width() - self.px(self._STRIPE_WIDTH))
        QtGui.QPainter(self).fillRect(rect, color.qcolor)
