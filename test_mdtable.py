import io
import unittest

from mdtable import get_matrix_from_md


class MarkdownInputTests(unittest.TestCase):
    """Check that optional outer pipes do not change the cell values."""

    def test_optional_outer_pipes(self) -> None:
        """Keep both columns with every combination of outer pipes."""
        for left in ('', '|'):
            for right in ('', '|'):
                with self.subTest(left=left, right=right):
                    table = io.StringIO(
                        f'{left} ID | Item {right}\n'
                        f'{left}---|---{right}\n'
                        f'{left}1 | Apples{right}\n'
                    )
                    self.assertEqual(get_matrix_from_md(table), [['ID', 'Item'], ['1', 'Apples']])

    def test_empty_outer_cells(self) -> None:
        """Remove only one outer pipe per side, even on indented rows."""
        table = io.StringIO('ID | Item | Qty\n---|---|---\n  |Apples|  \n')
        self.assertEqual(get_matrix_from_md(table), [['ID', 'Item', 'Qty'], ['', 'Apples', '']])

    def test_blank_lines_around_table(self) -> None:
        """Ignore whitespace-only lines without skipping the table header."""
        table = io.StringIO('\n| ID | Item |\n|---|---|\n| 1 | Apples |\n \t\n')
        self.assertEqual(get_matrix_from_md(table), [['ID', 'Item'], ['1', 'Apples']])

    def test_boundary_pipes(self) -> None:
        """Drive the markdown table parsing with the presence/absence of boundary pipes."""
        for left in ('', '|'):
            for right in ('', '|'):
                for blank in ('', ' ', '  '):
                    with self.subTest(
                        left=left,
                        right=right,
                        blank=blank,
                    ):
                        table = io.StringIO(
                            f'{left}ID | Item | Qty{right}\n'
                            f'{left}---|---|---{right}\n'
                            f'{left}{blank}|{blank}|{blank}{right}\n'
                        )
                        self.assertEqual(
                            get_matrix_from_md(table),
                            [
                                ['ID', 'Item', 'Qty'],
                                ['', '', ''],
                            ],
                        )

    def test_escaped_pipes(self) -> None:
        """Ignore escaped pipes when parsing columns."""
        table = io.StringIO(
            'ID | Item\n'
            '---|---\n'
            '1 | Apples \\| Oranges\n'
        )
        self.assertEqual(get_matrix_from_md(table), [['ID', 'Item'], ['1', r'Apples \| Oranges']])
