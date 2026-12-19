
import matplotlib.pyplot as plt
import pandas as pd


BACKGROUND = "#111318"
AXES_BACKGROUND = "#191E2A"
BLUE = "#2563EB"
RED = "#DC2626"
WHITE = "#F8FAFC"
MUTED = "#B8C2D1"
GRID = "#566174"


def _prepare_stats(segment_stats):
    if segment_stats.empty:
        raise ValueError("Нет статистики для построения графиков.")

    stats = segment_stats.copy()
    stats.index = stats.index.map(lambda value: str(value).strip())

    required_columns = {
        "Customers", "Median_Recency", "Median_Frequency", "Median_Monetary"
    }
    missing_columns = required_columns.difference(stats.columns)
    if missing_columns:
        raise ValueError(
            "Для графиков отсутствуют столбцы: "
            + ", ".join(sorted(missing_columns))
        )
    return stats


def _style_axes(fig, ax, title, xlabel):
    fig.patch.set_facecolor(BACKGROUND)
    ax.set_facecolor(AXES_BACKGROUND)
    ax.set_title(title, color=WHITE, fontsize=12, pad=12)
    ax.set_xlabel(xlabel, color=WHITE)
    ax.set_ylabel("Сегмент", color=WHITE)
    ax.tick_params(axis="both", colors=MUTED, labelsize=8)
    ax.grid(axis="x", color=GRID, alpha=0.35, linestyle="--")
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(GRID)
        spine.set_alpha(0.45)


def plot_segment_distribution(statistics):
    stats = _prepare_stats(statistics).sort_values("Customers", ascending=True)
    total_customers = stats["Customers"].sum()
    if total_customers <= 0:
        raise ValueError("Количество клиентов должно быть положительным.")

    fig, ax = plt.subplots(figsize=(6.1, 3.65), dpi=90)
    bars = ax.barh(stats.index, stats["Customers"], color=BLUE)
    max_value = float(stats["Customers"].max())

    for bar, value in zip(bars, stats["Customers"]):
        percentage = value / total_customers * 100
        ax.text(
            value + max_value * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{int(value)} ({percentage:.1f}%)",
            va="center",
            color=WHITE,
            fontsize=7,
        )

    _style_axes(fig, ax, "Клиенты по сегментам", "Количество клиентов")
    ax.set_xlim(0, max_value * 1.28)
    fig.tight_layout()
    return fig


def _plot_median_metric(
    segment_stats: pd.DataFrame,
    column: str,
    title: str,
    xlabel: str,
    formatter,
):
    stats = _prepare_stats(segment_stats).sort_values(column, ascending=True)
    fig, ax = plt.subplots(figsize=(6.1, 3.65), dpi=90)
    values = stats[column].astype(float)
    bars = ax.barh(stats.index, values, color=BLUE)
    max_value = float(values.max()) if len(values) else 0.0
    padding = max_value * 0.25 if max_value > 0 else 1.0

    for bar, value in zip(bars, values):
        ax.text(
            value + padding * 0.04,
            bar.get_y() + bar.get_height() / 2,
            formatter(value),
            va="center",
            color=WHITE,
            fontsize=7,
        )

    _style_axes(fig, ax, title, xlabel)
    ax.set_xlim(0, max_value + padding)
    fig.tight_layout()
    return fig


def plot_median_monetary(segment_stats):
    return _plot_median_metric(
        segment_stats,
        column="Median_Monetary",
        title="Медианная денежная ценность",
        xlabel="Monetary (£)",
        formatter=lambda value: f"£{value:,.0f}",
    )


def plot_median_frequency(segment_stats):
    return _plot_median_metric(
        segment_stats,
        column="Median_Frequency",
        title="Медианная частота покупок",
        xlabel="Количество заказов",
        formatter=lambda value: f"{value:g}",
    )


def plot_median_recency(segment_stats):
    return _plot_median_metric(
        segment_stats,
        column="Median_Recency",
        title="Медианная давность последней покупки",
        xlabel="Количество дней",
        formatter=lambda value: f"{value:g}",
    )


def create_segment_charts(segment_stats):
    return {
        "distribution": plot_segment_distribution(segment_stats),
        "monetary": plot_median_monetary(segment_stats),
        "frequency": plot_median_frequency(segment_stats),
        "recency": plot_median_recency(segment_stats),
    }
