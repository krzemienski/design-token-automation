"""CLI entry point for Design Token Automation."""

import argparse
import json
import sys
from pathlib import Path

from .core import parse_tokens, generate_all, ADAPTERS


def main():
    parser = argparse.ArgumentParser(
        prog="design-tokens",
        description="Cross-platform design token propagation",
    )
    sub = parser.add_subparsers(dest="command")

    gen = sub.add_parser("generate", help="Generate platform files from token YAML")
    gen.add_argument("source", help="Path to tokens.yaml")
    gen.add_argument("--output", default="generated", help="Output directory")
    gen.add_argument("--platforms", nargs="+", default=["css", "swift", "kotlin"],
                     help="Target platforms")

    info = sub.add_parser("info", help="Show token summary from YAML")
    info.add_argument("source", help="Path to tokens.yaml")

    init = sub.add_parser("init", help="Generate a sample tokens.yaml")
    init.add_argument("--output", default="tokens.yaml", help="Output path")

    args = parser.parse_args()

    if args.command == "generate":
        results = generate_all(Path(args.source), Path(args.output), args.platforms)
        for platform, path in results.items():
            print(f"  [{platform}] -> {path}")
        print(f"\nGenerated {len(results)} platform files")

    elif args.command == "info":
        tokens = parse_tokens(Path(args.source))
        print(f"Token summary:")
        print(f"  Colors:     {len(tokens.colors)}")
        print(f"  Spacing:    {len(tokens.spacing)}")
        print(f"  Typography: {len(tokens.typography)}")
        print(f"  Elevation:  {len(tokens.elevation)}")
        print(f"  Animation:  {len(tokens.animation)}")
        print(f"  Total:      {tokens.total_count()}")

    elif args.command == "init":
        sample = """color:
  palette:
    void-navy:    "#0f172a"
    slate-abyss:  "#1e293b"
    indigo-pulse: "#6366f1"
    cyan-signal:  "#22d3ee"
    cloud-text:   "#f1f5f9"
    slate-prose:  "#cbd5e1"
    mist-caption: "#94a3b8"
  semantic:
    background.primary: "{color.palette.void-navy}"
    surface.elevated:   "{color.palette.slate-abyss}"
    accent.primary:     "{color.palette.indigo-pulse}"
    text.heading:       "{color.palette.cloud-text}"
    text.body:          "{color.palette.slate-prose}"

spacing:
  xs:  4
  sm:  8
  md:  12
  lg:  16
  xl:  24
  2xl: 32
  3xl: 48

typography:
  heading:
    lg:
      family: "system-ui, -apple-system, sans-serif"
      weight: 800
      size: 32
      line-height: 1.15
  body:
    base:
      family: "system-ui, -apple-system, sans-serif"
      weight: 400
      size: 16
      line-height: 1.8

elevation:
  none:   { blur: 0, spread: 0, offset-y: 0, color: "transparent" }
  low:    { blur: 4, spread: 0, offset-y: 2, color: "rgba(0,0,0,0.25)" }
  medium: { blur: 8, spread: -1, offset-y: 4, color: "rgba(0,0,0,0.3)" }

animation:
  duration:
    fast:   150
    normal: 250
    slow:   400
  easing:
    standard: "cubic-bezier(0.4, 0, 0.2, 1)"
"""
        Path(args.output).write_text(sample)
        print(f"Sample tokens written to {args.output}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
