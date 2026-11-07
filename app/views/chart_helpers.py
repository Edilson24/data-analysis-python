import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


def chart_colors():
    if ctk.get_appearance_mode().lower() == "dark":
        return "#202124", "#F2F4F8", "#AAB2C0", "#65D6AD", "#3A414D"
    return "#FFFFFF", "#1D2733", "#5C6878", "#168A68", "#E4EAF0"


def create_figure(parent, title: str, ylabel: str) -> Figure:
    background, foreground, muted, _, grid = chart_colors()
    figure = Figure(figsize=(8, 3.3), dpi=100, facecolor=background)
    axis = figure.add_subplot(111)
    axis.set_facecolor(background)
    axis.set_title(title, color=foreground, fontsize=12, loc="left", pad=12)
    axis.set_ylabel(ylabel, color=muted)
    axis.tick_params(colors=muted)
    for spine in axis.spines.values():
        spine.set_color(grid)
    axis.grid(axis="y", color=grid, linewidth=0.7, alpha=0.8)
    figure.tight_layout()
    return figure


def embed_figure(parent, figure: Figure) -> FigureCanvasTkAgg:
    canvas = FigureCanvasTkAgg(figure, master=parent)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    return canvas
