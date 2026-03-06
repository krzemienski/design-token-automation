#!/usr/bin/env python3
"""Basic usage of design-token-automation.

Demonstrates cross-platform design token propagation:
1. Define tokens in YAML format
2. Parse and resolve cross-references
3. Generate CSS custom properties
4. Generate SwiftUI extensions
5. Generate Kotlin/Compose objects
6. Generate Stitch MCP prompt blocks
"""

from pathlib import Path
from design_token_automation.core import (
    ADAPTERS,
    CSSAdapter,
    KotlinAdapter,
    StitchPromptAdapter,
    SwiftAdapter,
    generate_all,
    parse_tokens,
)


EXAMPLE_TOKENS = """
color:
  palette:
    navy: "#0f172a"
    slate: "#1e293b"
    indigo: "#6366f1"
    cyan: "#22d3ee"
    cloud: "#f1f5f9"
    mist: "#94a3b8"

  semantic:
    background: "{color.palette.navy}"
    surface: "{color.palette.slate}"
    primary: "{color.palette.indigo}"
    accent: "{color.palette.cyan}"
    text-primary: "{color.palette.cloud}"
    text-secondary: "{color.palette.mist}"

spacing:
  xs: 4
  sm: 8
  md: 16
  lg: 24
  xl: 32
  2xl: 48

typography:
  heading:
    h1:
      family: "Inter"
      weight: 700
      size: 36
      line-height: 1.2
    h2:
      family: "Inter"
      weight: 600
      size: 28
      line-height: 1.3
  body:
    regular:
      family: "Inter"
      weight: 400
      size: 16
      line-height: 1.6
    small:
      family: "Inter"
      weight: 400
      size: 14
      line-height: 1.5

elevation:
  none:
    blur: 0
    spread: 0
    offset-y: 0
    color: "transparent"
  sm:
    blur: 4
    spread: 0
    offset-y: 2
    color: "rgba(0,0,0,0.1)"
  md:
    blur: 8
    spread: -1
    offset-y: 4
    color: "rgba(0,0,0,0.15)"
  lg:
    blur: 16
    spread: -2
    offset-y: 8
    color: "rgba(0,0,0,0.2)"

animation:
  duration:
    fast: 150
    normal: 300
    slow: 500
  easing:
    ease-out: "cubic-bezier(0, 0, 0.2, 1)"
    ease-in-out: "cubic-bezier(0.4, 0, 0.2, 1)"
    spring: "cubic-bezier(0.34, 1.56, 0.64, 1)"
"""


def main() -> None:
    # --- 1. Parse tokens ---
    print("=== Parsing Tokens ===\n")
    tokens = parse_tokens(EXAMPLE_TOKENS)
    print(f"Total tokens: {tokens.total_count()}")
    print(f"  Colors: {len(tokens.colors)}")
    print(f"  Spacing: {len(tokens.spacing)}")
    print(f"  Typography: {len(tokens.typography)}")
    print(f"  Elevation: {len(tokens.elevation)}")
    print(f"  Animation: {len(tokens.animation)}")

    # Show resolved semantic colors
    print("\nResolved semantic colors:")
    for c in tokens.colors:
        if not c.name.startswith("palette."):
            print(f"  {c.name}: {c.value}")

    # --- 2. Generate CSS ---
    print("\n=== CSS Output ===\n")
    css = CSSAdapter()
    css_output = css.emit(tokens)
    print(css_output[:600])
    print("...\n")

    # --- 3. Generate SwiftUI ---
    print("=== SwiftUI Output ===\n")
    swift = SwiftAdapter()
    swift_output = swift.emit(tokens)
    print(swift_output[:500])
    print("...\n")

    # --- 4. Generate Kotlin/Compose ---
    print("=== Kotlin Output ===\n")
    kotlin = KotlinAdapter()
    kotlin_output = kotlin.emit(tokens)
    print(kotlin_output[:500])
    print("...\n")

    # --- 5. Generate Stitch MCP prompt ---
    print("=== Stitch Prompt Output ===\n")
    stitch = StitchPromptAdapter()
    stitch_output = stitch.emit(tokens)
    print(stitch_output[:400])
    print("...\n")

    # --- 6. Generate all platforms to files ---
    print("=== Generate All Platforms ===\n")
    output_dir = Path("generated_tokens")
    results = generate_all(
        token_source=EXAMPLE_TOKENS,
        output_dir=output_dir,
        platforms=["css", "swift", "kotlin", "stitch"],
    )
    for platform, path in results.items():
        size = path.stat().st_size
        print(f"  {platform}: {path} ({size} bytes)")

    print(f"\nAvailable adapters: {list(ADAPTERS.keys())}")


if __name__ == "__main__":
    main()
