"""Command line entry point: python -m webhook ..."""
import argparse
import json
import sys

from . import verify_signature


def _text(value):
    """'-' reads stdin, '@path' reads a file, anything else is used as given."""
    if value is None:
        return None
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8", newline="") as fh:
            return fh.read()
    return value


def _json(value):
    return json.loads(value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="webhook", description='Webhook signature verification for identity verification callbacks')
    parser.add_argument('payload', help='raw body, or - for stdin')
    parser.add_argument('secret')
    parser.add_argument('header')
    parser.add_argument('now', type=int)
    args = parser.parse_args(argv)

    result = verify_signature(_text(args.payload), _text(args.secret), _text(args.header), args.now)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
