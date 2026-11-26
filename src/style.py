"""Visual identity, Okabe-Ito palette, 2-AM vs morning-after styles, stamps, and tables."""

from __future__ import annotations

import logging
import warnings
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch

from src.torture_chamber import REPO_ROOT

PALETTE: dict[str, str] = {
    "sin": "#D55E00",
    "redemption": "#009E73",
    "null": "#0072B2",
    "sky": "#56B4E9",
    "highlight": "#E69F00",
    "context": "#999999",
    "noir": "#1B1B22",
    "spotlight": "#F0E442",
    "ink": "#1E222A",
    "paper": "#FFFFFF",
}

STAMP_COLORS: dict[str, str] = {
    "sin": PALETTE["sin"],
    "busted": "#B02A00",
    "redemption": PALETTE["redemption"],
}


def apply_house_style() -> None:
    """Apply clean defaults shared across all figures."""
    mpl.rcParams.update(
        {
            "figure.facecolor": PALETTE["paper"],
            "axes.facecolor": PALETTE["paper"],
            "axes.edgecolor": PALETTE["noir"],
            "axes.labelcolor": PALETTE["ink"],
            "text.color": PALETTE["ink"],
            "xtick.color": PALETTE["ink"],
            "ytick.color": PALETTE["ink"],
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.size": 11,
            "axes.titlesize": 13.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "figure.dpi": 120,
        }
    )


@contextmanager
def two_am_style() -> Iterator[None]:
    """Context manager for sketchy '2:00 AM' plots without font warnings."""
    font_logger = logging.getLogger("matplotlib.font_manager")
    prev_level = font_logger.level
    font_logger.setLevel(logging.ERROR)
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", module="matplotlib.*")
            with plt.xkcd(scale=1, length=100, randomness=2):
                mpl.rcParams["font.family"] = "sans-serif"
                mpl.rcParams["font.sans-serif"] = [
                    "Comic Sans MS",
                    "DejaVu Sans",
                    "Arial",
                    "Liberation Sans",
                ]
                mpl.rcParams["axes.spines.top"] = False
                mpl.rcParams["axes.spines.right"] = False
                mpl.rcParams["axes.titlesize"] = 13
                mpl.rcParams["axes.titleweight"] = "bold"
                yield
    finally:
        font_logger.setLevel(prev_level)


@contextmanager
def morning_after_style() -> Iterator[None]:
    """Context manager for clean 'morning after' redemption plots."""
    with plt.rc_context():
        apply_house_style()
        mpl.rcParams.update(
            {
                "axes.grid": True,
                "grid.alpha": 0.25,
                "grid.linestyle": "-",
                "grid.color": "#CBD5E1",
                "font.size": 11.5,
                "axes.titlesize": 14,
                "axes.labelsize": 11.5,
            }
        )
        yield


def stamp(
    ax: Axes,
    text: str,
    kind: Literal["sin", "busted", "redemption"] = "sin",
    xy: tuple[float, float] = (0.72, 0.82),
    rotation: float = -12.0,
) -> None:
    """Draw a high-contrast double-bordered rubber-stamp overlay in axes coordinates.

    Parameters
    ----------
    ax : Axes
        Target matplotlib axes.
    text : str
        Short stamp text (converted to uppercase).
    kind : {"sin", "busted", "redemption"}, default="sin"
        Semantic role selecting the Okabe-Ito stamp color.
    xy : tuple[float, float], default=(0.72, 0.82)
        Center anchor in axes fraction coordinates ``(0..1, 0..1)``.
    rotation : float, default=-12.0
        Tilt angle in degrees.
    """
    color = STAMP_COLORS[kind]
    label = text.upper()
    ax.text(
        xy[0],
        xy[1],
        label,
        transform=ax.transAxes,
        ha="center",
        va="center",
        rotation=rotation,
        fontsize=11.5,
        fontweight="bold",
        family="monospace",
        color=color,
        alpha=0.90,
        zorder=20,
        bbox={
            "boxstyle": "round,pad=0.35,rounding_size=0.15",
            "facecolor": "#FFFFFF",
            "edgecolor": color,
            "linewidth": 2.4,
            "alpha": 0.90,
        },
    )
    # Subtle outer ring for double-border rubber-stamp silhouette
    pad_w = max(0.14, 0.021 * len(label))
    pad_h = 0.095
    outer = FancyBboxPatch(
        (xy[0] - pad_w / 2.0, xy[1] - pad_h / 2.0),
        pad_w,
        pad_h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        transform=ax.transAxes,
        facecolor="none",
        edgecolor=color,
        linewidth=1.1,
        alpha=0.45,
        zorder=19,
    )
    outer.set_transform(
        mpl.transforms.Affine2D().rotate_deg_around(xy[0], xy[1], rotation) + ax.transAxes
    )
    ax.add_patch(outer)


def format_p(p: float) -> str:
    """Format a p-value consistently without false precision.

    Parameters
    ----------
    p : float
        Observed p-value.

    Returns
    -------
    str
        String such as ``"p = 0.030"`` or ``"p < 0.001"``.
    """
    if p < 0.001:
        return "p < 0.001"
    return f"p = {p:.3f}"


def format_ci(lo: float, hi: float, digits: int = 3) -> str:
    """Format a confidence interval consistently.

    Parameters
    ----------
    lo : float
        Lower interval bound.
    hi : float
        Upper interval bound.
    digits : int, default=3
        Decimal places per endpoint.

    Returns
    -------
    str
        Formatted interval ``"[lo, hi]"``.
    """
    return f"[{lo:.{digits}f}, {hi:.{digits}f}]"


def styled_summary(
    df: pd.DataFrame,
    caption: str | None = None,
    row_roles: Sequence[str] | None = None,
) -> object:
    """Style a summary DataFrame with semantic tints for sin vs redemption rows.

    Parameters
    ----------
    df : pd.DataFrame
        Before-vs-after comparison table.
    caption : str | None, optional
        Table caption displayed above the table.
    row_roles : Sequence[str] | None, optional
        Sequence of ``"sin"``, ``"redemption"``, or ``"neutral"`` per row.

    Returns
    -------
    object
        ``pandas.io.formats.style.Styler`` if Jinja2 is available, otherwise ``df``.
    """
    try:
        import jinja2  # noqa: F401
    except ImportError:
        return df

    roles = list(row_roles) if row_roles is not None else ["neutral"] * len(df)
    tint_map = {
        "sin": "background-color: rgba(213, 94, 0, 0.14); color: #7A2B00; font-weight: 600;",
        "redemption": (
            "background-color: rgba(0, 158, 115, 0.14); color: #004D38; font-weight: 600;"
        ),
        "neutral": "",
    }

    def _row_css(row: pd.Series) -> list[str]:
        pos = df.index.get_loc(row.name)
        role = roles[int(pos)] if isinstance(pos, int) else "neutral"
        css = tint_map.get(role, "")
        return [css] * len(row)

    styler = df.style.apply(_row_css, axis=1)
    num_cols = df.select_dtypes(include="number").columns
    if len(num_cols) > 0:
        styler = styler.format({col: "{:.3f}" for col in num_cols})
    if caption:
        styler = styler.set_caption(caption)
    return styler.hide(axis="index")


def show_case_card(module_id: str) -> None:
    """Display the SVG case-file card for ``module_id`` from notebook code.

    Parameters
    ----------
    module_id : str
        Two-digit module identifier (e.g., ``"00"``, ``"01"``).
    """
    svg_path = REPO_ROOT / "docs" / "assets" / "cards" / f"case-{module_id}.svg"
    if not svg_path.exists():
        print(f"Case card {svg_path.name} not generated yet (built in Phase 3).")
        return
    try:
        from IPython.display import SVG, display

        display(SVG(filename=str(svg_path)))
    except ImportError:
        print(f"Case card located at {svg_path}")


def save_figure(fig: Figure, name: str, dpi: int = 150) -> Path:
    """Save a figure under ``docs/assets/figures/{name}.png`` within the 600 KB budget.

    Parameters
    ----------
    fig : Figure
        Matplotlib figure to save.
    name : str
        Filename stem (without ``.png``).
    dpi : int, default=150
        Target output resolution.

    Returns
    -------
    Path
        Path to the saved PNG file.
    """
    out_dir = REPO_ROOT / "docs" / "assets" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{name}.png"
    fig.savefig(out_path, dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    if out_path.stat().st_size > 600 * 1024:
        fig.savefig(out_path, dpi=115, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path
