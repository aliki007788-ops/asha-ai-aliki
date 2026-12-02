# -*- coding: utf-8 -*-
"""ASHA Legacy Lite launcher. GUI by default; CLI fallback."""
from __future__ import print_function

import sys

if __name__ == "__main__":
    if sys.version_info < (3, 8):
        print("ASHA requires Python 3.8 or newer. On Windows 7 use Python 3.8.10 x64.")
        sys.exit(2)
    if "--cli" in sys.argv:
        from asha_cli import main
        sys.exit(main())
    try:
        from asha_gui import main
        main()
    except Exception as exc:
        print("GUI could not start: {}".format(exc))
        print("Starting console mode instead...")
        from asha_cli import main
        sys.exit(main())
