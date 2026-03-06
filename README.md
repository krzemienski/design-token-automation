# Design Token Automation

> A structured design token architecture eliminates visual drift across web, iOS, and Android with zero manual synchronization.

One YAML file. Three platform adapters. 47 tokens. Zero manual synchronization. This pipeline parses a single `tokens.yaml` definition and generates platform-native code -- CSS custom properties, SwiftUI Color/Font extensions, and Jetpack Compose theme objects. A Stitch MCP prompt block adapter ensures AI-generated screens use the same tokens. Automated visual regression catches cross-platform drift at build time.

## Architecture

```mermaid
graph LR
    A[tokens.yaml] --> B[Token Parser]
    B --> C{Platform Adapters}
    C --> D[CSS Variables<br/>+ Tailwind Config]
    C --> E[SwiftUI Color<br/>+ Font Extensions]
    C --> F[Compose<br/>MaterialTheme]
    C --> G[Stitch MCP<br/>Prompt Block]
    D --> H[Web]
    E --> I[iOS]
    F --> J[Android]
    G --> K[AI Screen Gen]
```

## Quick Start

```bash
pip install -e .
design-tokens generate --input tokens.yaml --output ./generated
design-tokens validate --input tokens.yaml  # Check for missing references
```

## Usage

Define your tokens:

```yaml
# tokens.yaml
color:
  palette:
    void-navy:    "#0f172a"
    slate-abyss:  "#1e293b"
    indigo-pulse: "#6366f1"
    cyan-signal:  "#22d3ee"
  semantic:
    background.primary: "{color.palette.void-navy}"
    accent.primary:     "{color.palette.indigo-pulse}"

spacing:
  xs: 4
  sm: 8
  md: 12
  lg: 16
  xl: 24

typography:
  heading:
    lg:
      family: "system-ui, -apple-system, sans-serif"
      weight: 800
      size: 32
      line-height: 1.15
```

Generate platform code:

```python
from design_token_automation.core import (
    TokenParser, CSSAdapter, SwiftAdapter, KotlinAdapter, StitchPromptAdapter
)

# Parse and resolve cross-references
parser = TokenParser()
tokens = parser.parse("tokens.yaml")

# Generate platform-native code
CSSAdapter().emit(tokens, Path("generated/tokens.css"))
SwiftAdapter().emit(tokens, Path("generated/DesignTokens.swift"))
KotlinAdapter().emit(tokens, Path("generated/AppTokens.kt"))
StitchPromptAdapter().emit(tokens, Path("generated/stitch-prompt.txt"))
```

Add a new platform by implementing one adapter:

```python
from design_token_automation.core import PlatformAdapter

class FlutterAdapter(PlatformAdapter):
    def adapt_color(self, name, value):
        dart_name = to_camel_case(name)
        hex_val = value.lstrip("#")
        return f"  static const {dart_name} = Color(0xFF{hex_val.upper()});"

    def adapt_spacing(self, name, value):
        return f"  static const {name} = {value}.0;"
```

## Token Categories

| Category | Count | Outputs |
|----------|-------|---------|
| Color (palette + semantic) | 14 | CSS vars, SwiftUI Color, Compose Color |
| Spacing | 7 | CSS rem, CGFloat, dp |
| Typography | 4 styles | CSS font shorthand, Font.system, TextStyle |
| Elevation | 4 levels | box-shadow, NSShadow, elevation dp |
| Animation | 6 | CSS ms/bezier, Double/CAMediaTimingFunction, AnimationSpec |

## From the Blog

This is the companion repo for [Agentic Development #20: One Token File, Three Platforms](https://agenticdevelopment.com/posts/post-20-design-token-automation).

## License

MIT
