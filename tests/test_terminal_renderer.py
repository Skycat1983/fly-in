"""Behavior checks for visual playback and its CLI option."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from io import StringIO
from pathlib import Path
import unittest
from unittest.mock import patch

from main import main
from parse import Connection, InputParser
from terminal_renderer import TerminalRenderer


ROOT = Path(__file__).resolve().parents[1]
LINEAR = ROOT / "maps/easy/01_linear_path.txt"
RESTRICTED = ROOT / "examples/one_drone_restricted.txt"


class TerminalStream(StringIO):
    """Capture interactive output without requiring a real terminal."""

    def isatty(self) -> bool:
        """Enable the renderer's interactive behavior."""

        return True


class TerminalRendererTests(unittest.TestCase):
    """Replay real schedules through plain and interactive output streams."""

    def test_custom_color_names_still_provide_visual_feedback(self) -> None:
        """Arbitrary legal color names receive a stable ANSI approximation."""

        original = InputParser(RESTRICTED).parse()
        custom = replace(original.start_hub, metadata=replace(
            original.start_hub.metadata, color="rainbow",
        ))
        renderer = TerminalRenderer(replace(original, start_hub=custom))
        label = renderer._hub_label(custom, True)
        self.assertRegex(label, r"\x1b\[3[1-6]mstart\x1b\[0m")
        self.assertEqual(label, renderer._hub_label(custom, True))
        self.assertEqual(renderer._hub_label(custom, False), "start")

    def test_redirected_cli_shows_waiting_and_delivery(self) -> None:
        """Piped visualization retains every frame with no ANSI escapes."""

        output = StringIO()
        with patch("sys.argv", ["main.py", str(LINEAR), "--visualize"]), \
                redirect_stdout(output), \
                patch("terminal_renderer.time.sleep") as sleep:
            self.assertEqual(main(), 0)
        frames = output.getvalue().split("Turn ")[1:]
        self.assertEqual(len(frames), 5)
        self.assertIn("0 / 4 — Delivered: 0 / 2", frames[0])
        self.assertIn("D2 (waiting)", frames[1])
        self.assertIn("4 / 4 — Delivered: 2 / 2", frames[-1])
        self.assertIn("D1 (delivered)", frames[-1])
        self.assertIn("D2 (delivered)", frames[-1])
        self.assertNotIn("\033", output.getvalue())
        sleep.assert_not_called()

    def test_restricted_transit_and_reverse_link_labels(self) -> None:
        """Link orientation in the input does not reverse the travel target."""

        original = InputParser(RESTRICTED).parse()
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                map_data = original
                label = "start-restricted"
                if reverse:
                    map_data = replace(original, connections=tuple(
                        Connection(link.destination, link.source,
                                   link.metadata)
                        for link in original.connections
                    ))
                    label = "restricted-start"
                output = StringIO()
                TerminalRenderer(map_data, stream=output).play([
                    f"D1-{label}", "D1-restricted", "D1-goal",
                ])
                frames = output.getvalue().split("Turn ")[1:]
                self.assertIn(f"D1 on {label} → restricted", frames[1])
                self.assertIn("restricted [restricted]  D1", frames[2])
                self.assertIn("In transit: —", frames[2])
                self.assertIn("Delivered: 1 / 1", frames[-1])

    def test_interactive_playback_colors_and_restores_cursor(self) -> None:
        """ANSI playback draws initial/final frames and restores the cursor."""

        output = TerminalStream()
        with patch.dict("os.environ", {"TERM": "xterm"}, clear=True), \
                patch("terminal_renderer.time.sleep") as sleep:
            with patch("sys.argv", ["main.py", str(LINEAR),
                                    "--visualize", "--delay", "0.1"]), \
                    redirect_stdout(output):
                self.assertEqual(main(), 0)
        rendered = output.getvalue()
        self.assertIn("\033[32mstart\033[0m", rendered)
        self.assertEqual(rendered.count("\033[2J\033[H"), 5)
        self.assertEqual(sleep.call_count, 4)
        sleep.assert_called_with(0.1)
        self.assertTrue(rendered.endswith("\033[0m\033[?25h"))

    def test_interrupt_restores_cursor(self) -> None:
        """Interrupting an animation returns 130 with the cursor visible."""

        output = TerminalStream()
        with patch.dict("os.environ", {"TERM": "xterm"}, clear=True), \
                patch("terminal_renderer.time.sleep",
                      side_effect=KeyboardInterrupt), \
                patch("sys.argv", ["main.py", str(LINEAR), "--visualize"]), \
                redirect_stdout(output):
            self.assertEqual(main(), 130)
        self.assertTrue(output.getvalue().endswith("\033[0m\033[?25h"))

    def test_no_color_and_dumb_terminal(self) -> None:
        """Color opt-out retains labels; dumb terminals avoid animation."""

        for environment in ({"TERM": "xterm", "NO_COLOR": ""},
                            {"TERM": "dumb"}):
            with self.subTest(environment=environment):
                output = TerminalStream()
                with patch.dict("os.environ", environment, clear=True), \
                        patch("terminal_renderer.time.sleep") as sleep:
                    TerminalRenderer(InputParser(LINEAR).parse(),
                                     stream=output).play([
                                         "D1-waypoint1",
                                     ])
                self.assertNotIn("\033[32m", output.getvalue())
                self.assertIn("start [start, normal]", output.getvalue())
                if environment["TERM"] == "dumb":
                    self.assertNotIn("\033", output.getvalue())
                    sleep.assert_not_called()

    def test_invalid_delays_report_usage_errors(self) -> None:
        """Negative and non-finite delays fail before reading a map."""

        for delay in ("-1", "nan", "inf", "abc"):
            with self.subTest(delay=delay), \
                    patch("sys.argv", ["main.py", str(LINEAR),
                                       "--visualize", "--delay", delay]), \
                    redirect_stderr(StringIO()):
                self.assertEqual(main(), 2)


if __name__ == "__main__":
    unittest.main()
