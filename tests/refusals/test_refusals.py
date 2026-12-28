"""Nothing the old hooks refuse or remark is let through by the new one."""

import contextlib
import io
import unittest

import play


class Refusals(unittest.TestCase):
    def test_every_recorded_refusal_and_remark_is_given(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = play.main([])
        print("\n" + out.getvalue())
        self.assertEqual(0, code, out.getvalue())


if __name__ == "__main__":
    unittest.main()
