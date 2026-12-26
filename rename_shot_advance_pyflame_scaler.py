"""PyFlame Scaler Module.

Script Version: 3.2.0
URL: http://www.github.com/khanrahan/
Creation Date: 12.24.26
Update Date: 12.26.26

Description:
    This module provides the PyFlameScaler class, which scales sizes in pixels
    to match the Flame UI on the current monitor.
"""

from PySide6 import QtGui


class PyFlameScaler:
    """Scales sizes in pixels to match the Flame UI on this monitor.

    All sizes in the widgets, and those passed to them, are for a regular
    monitor. Flame draws its UI smaller than that on a retina display. Its
    standard button is 28 pixels high on a regular monitor, whatever the
    resolution, and 22 on a retina display.

    The scale is read once, from the primary screen, because that is where
    windows open. Create the scaler along with the widget that uses it, not
    when the module loads, so that it matches the monitor in use.

    Examples:
        In a widget:
            >>> self.px = PyFlameScaler()
            >>> self.setMinimumHeight(self.px(28))

        In a stylesheet:
            >>> f"font: {self.px(13)}px 'Discreet'"
    """

    _SCALE_REGULAR = 1
    _SCALE_RETINA = 22 / 28

    def __init__(self) -> None:
        """Initialize the PyFlameScaler instance."""
        ratio = QtGui.QGuiApplication.primaryScreen().devicePixelRatio()
        self._scale = self._SCALE_RETINA if ratio > 1 else self._SCALE_REGULAR

    def __call__(self, value: int) -> int:
        """Scale a size.

        Args:
            value: Size in pixels on a regular monitor.

        Returns:
            The size in pixels on this monitor.
        """
        return round(value * self._scale)
