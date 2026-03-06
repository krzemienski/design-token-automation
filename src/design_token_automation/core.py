"""
Design Token Automation — Cross-platform design token propagation.

Parses a single YAML token source file and generates platform-native code for
CSS, SwiftUI, and Kotlin/Compose. Supports color, spacing, typography, elevation,
and animation tokens with cross-reference resolution and platform-specific adapters.
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]


@dataclass(frozen=True)
class ColorToken:
    name: str
    value: str  # hex color


@dataclass(frozen=True)
class SpacingToken:
    name: str
    value: int  # pixels


@dataclass(frozen=True)
class TypographyToken:
    name: str
    family: str
    weight: int
    size: int
    line_height: float


@dataclass(frozen=True)
class ElevationToken:
    name: str
    blur: int
    spread: int
    offset_y: int
    color: str


@dataclass(frozen=True)
class AnimationToken:
    name: str
    duration_ms: Optional[int] = None
    easing: Optional[str] = None


@dataclass
class TokenSet:
    """Complete resolved token set."""
    colors: list[ColorToken] = field(default_factory=list)
    spacing: list[SpacingToken] = field(default_factory=list)
    typography: list[TypographyToken] = field(default_factory=list)
    elevation: list[ElevationToken] = field(default_factory=list)
    animation: list[AnimationToken] = field(default_factory=list)

    def total_count(self) -> int:
        return len(self.colors) + len(self.spacing) + len(self.typography) + len(self.elevation) + len(self.animation)


# ---------- Parser ----------

_REF_PATTERN = re.compile(r"\{([^}]+)\}")


def parse_tokens(source: str | Path) -> TokenSet:
    """Parse a YAML token file into a resolved TokenSet."""
    if yaml is None:
        raise ImportError("PyYAML is required: pip install pyyaml")
    if isinstance(source, Path):
        data = yaml.safe_load(source.read_text())
    else:
        data = yaml.safe_load(source)
    return _resolve_tokens(data)


def _resolve_tokens(data: dict) -> TokenSet:
    token_set = TokenSet()

    # Build reference lookup for palette colors
    palette: dict[str, str] = {}
    color_data = data.get("color", {})
    for name, value in color_data.get("palette", {}).items():
        palette[f"color.palette.{name}"] = value

    # Resolve semantic colors
    for name, value in color_data.get("semantic", {}).items():
        resolved = _resolve_ref(str(value), palette)
        token_set.colors.append(ColorToken(name=name, value=resolved))

    # Add palette colors too
    for name, value in color_data.get("palette", {}).items():
        token_set.colors.append(ColorToken(name=f"palette.{name}", value=str(value)))

    # Spacing
    for name, value in data.get("spacing", {}).items():
        token_set.spacing.append(SpacingToken(name=str(name), value=int(value)))

    # Typography
    for group_name, variants in data.get("typography", {}).items():
        for variant_name, spec in variants.items():
            token_set.typography.append(TypographyToken(
                name=f"{group_name}.{variant_name}",
                family=spec.get("family", "system-ui"),
                weight=int(spec.get("weight", 400)),
                size=int(spec.get("size", 16)),
                line_height=float(spec.get("line-height", 1.5)),
            ))

    # Elevation
    for name, spec in data.get("elevation", {}).items():
        if isinstance(spec, dict):
            token_set.elevation.append(ElevationToken(
                name=name,
                blur=int(spec.get("blur", 0)),
                spread=int(spec.get("spread", 0)),
                offset_y=int(spec.get("offset-y", 0)),
                color=str(spec.get("color", "transparent")),
            ))

    # Animation
    anim_data = data.get("animation", {})
    for name, value in anim_data.get("duration", {}).items():
        token_set.animation.append(AnimationToken(name=f"duration.{name}", duration_ms=int(value)))
    for name, value in anim_data.get("easing", {}).items():
        token_set.animation.append(AnimationToken(name=f"easing.{name}", easing=str(value)))

    return token_set


def _resolve_ref(value: str, lookup: dict[str, str]) -> str:
    match = _REF_PATTERN.search(value)
    if match:
        ref_key = match.group(1)
        resolved = lookup.get(ref_key, value)
        return _REF_PATTERN.sub(resolved, value)
    return value


# ---------- Platform Adapters ----------

class PlatformAdapter(ABC):
    """Base class for platform-specific token adapters."""

    @abstractmethod
    def adapt_color(self, token: ColorToken) -> str: ...
    @abstractmethod
    def adapt_spacing(self, token: SpacingToken) -> str: ...
    @abstractmethod
    def adapt_typography(self, token: TypographyToken) -> str: ...
    @abstractmethod
    def adapt_elevation(self, token: ElevationToken) -> str: ...
    @abstractmethod
    def adapt_animation(self, token: AnimationToken) -> str: ...
    @abstractmethod
    def header(self) -> str: ...
    @abstractmethod
    def footer(self) -> str: ...

    def emit(self, token_set: TokenSet) -> str:
        """Generate the complete platform file."""
        lines = [self.header()]
        if token_set.colors:
            for t in token_set.colors:
                line = self.adapt_color(t)
                if line:
                    lines.append(line)
        if token_set.spacing:
            lines.append("")
            for t in token_set.spacing:
                line = self.adapt_spacing(t)
                if line:
                    lines.append(line)
        if token_set.typography:
            lines.append("")
            for t in token_set.typography:
                line = self.adapt_typography(t)
                if line:
                    lines.append(line)
        if token_set.elevation:
            lines.append("")
            for t in token_set.elevation:
                line = self.adapt_elevation(t)
                if line:
                    lines.append(line)
        if token_set.animation:
            lines.append("")
            for t in token_set.animation:
                line = self.adapt_animation(t)
                if line:
                    lines.append(line)
        lines.append(self.footer())
        return "\n".join(lines) + "\n"


class CSSAdapter(PlatformAdapter):
    """Generates CSS custom properties."""

    def header(self) -> str:
        return "/* Generated by design-token-automation — do not edit */\n:root {"

    def footer(self) -> str:
        return "}"

    def adapt_color(self, token: ColorToken) -> str:
        css_name = f"--color-{token.name.replace('.', '-')}"
        return f"  {css_name}: {token.value};"

    def adapt_spacing(self, token: SpacingToken) -> str:
        rem = token.value / 16
        return f"  --spacing-{token.name}: {rem}rem;"

    def adapt_typography(self, token: TypographyToken) -> str:
        size_rem = token.size / 16
        return f"  --font-{token.name.replace('.', '-')}: {token.weight} {size_rem}rem/{token.line_height} {token.family};"

    def adapt_elevation(self, token: ElevationToken) -> str:
        if token.blur == 0 and token.offset_y == 0:
            return f"  --shadow-{token.name}: none;"
        return f"  --shadow-{token.name}: 0 {token.offset_y}px {token.blur}px {token.spread}px {token.color};"

    def adapt_animation(self, token: AnimationToken) -> str:
        if token.duration_ms is not None:
            return f"  --{token.name.replace('.', '-')}: {token.duration_ms}ms;"
        if token.easing:
            return f"  --{token.name.replace('.', '-')}: {token.easing};"
        return ""


class SwiftAdapter(PlatformAdapter):
    """Generates SwiftUI Color/Font extensions."""

    WEIGHT_MAP = {
        100: ".ultraLight", 200: ".thin", 300: ".light",
        400: ".regular", 500: ".medium", 600: ".semibold",
        700: ".bold", 800: ".heavy", 900: ".black",
    }

    def header(self) -> str:
        return "// Generated by design-token-automation — do not edit\nimport SwiftUI\n\nextension Color {"

    def footer(self) -> str:
        return "}"

    def adapt_color(self, token: ColorToken) -> str:
        swift_name = _to_camel(token.name.replace(".", "_"))
        return f'    static let {swift_name} = Color(hex: "{token.value}")'

    def adapt_spacing(self, token: SpacingToken) -> str:
        swift_name = token.name.replace("-", "")
        return f"    // spacing.{token.name} = {token.value}pt"

    def adapt_typography(self, token: TypographyToken) -> str:
        weight = self.WEIGHT_MAP.get(token.weight, ".regular")
        return f"    // font.{token.name}: size={token.size}, weight={weight}"

    def adapt_elevation(self, token: ElevationToken) -> str:
        return f"    // shadow.{token.name}: blur={token.blur}, y={token.offset_y}"

    def adapt_animation(self, token: AnimationToken) -> str:
        if token.duration_ms is not None:
            sec = token.duration_ms / 1000
            return f"    // {token.name} = {sec}s"
        return ""


class KotlinAdapter(PlatformAdapter):
    """Generates Jetpack Compose theme objects."""

    def header(self) -> str:
        return (
            "// Generated by design-token-automation — do not edit\n"
            "package com.app.design.tokens\n\n"
            "import androidx.compose.ui.graphics.Color\n"
            "import androidx.compose.ui.unit.dp\n"
            "import androidx.compose.ui.unit.sp\n\n"
            "object AppColors {"
        )

    def footer(self) -> str:
        return "}"

    def adapt_color(self, token: ColorToken) -> str:
        kt_name = _to_camel(token.name.replace(".", "_"))
        hex_val = token.value.lstrip("#").upper()
        return f"    val {kt_name} = Color(0xFF{hex_val})"

    def adapt_spacing(self, token: SpacingToken) -> str:
        return f"    // spacing.{token.name} = {token.value}.dp"

    def adapt_typography(self, token: TypographyToken) -> str:
        return f"    // font.{token.name}: {token.size}.sp, weight={token.weight}"

    def adapt_elevation(self, token: ElevationToken) -> str:
        return f"    // elevation.{token.name} = {token.blur}.dp"

    def adapt_animation(self, token: AnimationToken) -> str:
        if token.duration_ms is not None:
            return f"    // {token.name} = {token.duration_ms}ms"
        return ""


class StitchPromptAdapter(PlatformAdapter):
    """Generates a natural language prompt block for Stitch MCP."""

    def header(self) -> str:
        return ""

    def footer(self) -> str:
        return ""

    def adapt_color(self, token: ColorToken) -> str:
        return f"- {token.name}: {token.value}"

    def adapt_spacing(self, token: SpacingToken) -> str:
        return f"- spacing {token.name}: {token.value}px"

    def adapt_typography(self, token: TypographyToken) -> str:
        return f"- font {token.name}: {token.family}, {token.weight}, {token.size}px"

    def adapt_elevation(self, token: ElevationToken) -> str:
        return f"- shadow {token.name}: blur={token.blur}px, y={token.offset_y}px"

    def adapt_animation(self, token: AnimationToken) -> str:
        if token.duration_ms is not None:
            return f"- animation {token.name}: {token.duration_ms}ms"
        if token.easing:
            return f"- easing {token.name}: {token.easing}"
        return ""

    def emit(self, token_set: TokenSet) -> str:
        raw = super().emit(token_set)
        lines = [l for l in raw.strip().split("\n") if l.strip()]
        return "Design tokens:\n" + "\n".join(lines) + "\n"


# ---------- Generation orchestrator ----------

ADAPTERS: dict[str, type[PlatformAdapter]] = {
    "css": CSSAdapter,
    "swift": SwiftAdapter,
    "kotlin": KotlinAdapter,
    "stitch": StitchPromptAdapter,
}


def generate_all(
    token_source: str | Path,
    output_dir: Path,
    platforms: Optional[list[str]] = None,
) -> dict[str, Path]:
    """Parse tokens and generate platform files.

    Returns mapping of platform name -> output file path.
    """
    tokens = parse_tokens(token_source)
    target_platforms = platforms or ["css", "swift", "kotlin"]
    output_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Path] = {}

    ext_map = {"css": "css", "swift": "swift", "kotlin": "kt", "stitch": "txt"}
    for platform_name in target_platforms:
        adapter_cls = ADAPTERS.get(platform_name)
        if not adapter_cls:
            continue
        adapter = adapter_cls()
        content = adapter.emit(tokens)
        ext = ext_map.get(platform_name, "txt")
        out_path = output_dir / f"tokens.{ext}"
        out_path.write_text(content)
        results[platform_name] = out_path

    return results


# ---------- Helpers ----------

def _to_camel(name: str) -> str:
    parts = re.split(r"[_\-.]", name)
    return parts[0] + "".join(p.capitalize() for p in parts[1:]) if parts else name
