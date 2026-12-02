# -*- coding: utf-8 -*-
"""Console fallback for ASHA Legacy Lite."""
from __future__ import print_function

import os
import sys

from asha_core.app import AshaApp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    if sys.version_info < (3, 8):
        print("ASHA requires Python 3.8 or newer. On Windows 7 use Python 3.8.10 x64.")
        return 2
    app = AshaApp(BASE_DIR)
    print("=" * 64)
    print("ASHA LEGACY LITE 0.3.0")
    print("هسته محلی فعال | موتور: {}".format(app.engine.engine_id))
    print("برای راهنما /help و برای خروج /quit")
    print("=" * 64)
    try:
        while True:
            try:
                value = input("\nشما> ").strip()
            except (EOFError, KeyboardInterrupt):
                value = "/quit"
            if value == "/quit":
                break
            if not value:
                continue
            print("\nآشا> {}".format(app.process(value)))
    finally:
        app.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
