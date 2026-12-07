import sys

import velopack


def main() -> int:
    # Must run first. During install, update or uninstall, Velopack may
    # run quick tasks here and exit. When run with `pixi run start`
    # (not installed), it does nothing.
    velopack.App().run()

    from myapp.app import run

    return run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())