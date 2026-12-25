"""Tkinter viewer for a vertically scrollable portfolio dashboard."""

from src.portfolio.visualization.plots import plot_dashboard


def show_scrollable_dashboard(analysis):
    """Open the dashboard in a resizable window with vertical scrolling.

    The chart grid stays two columns wide. The overall figure scales with the
    window width, while its height remains tall enough to give each chart row
    room. The caller returns after the window is closed.
    """
    try:
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    except ImportError as exc:
        raise RuntimeError(
            "The scrollable dashboard requires Tkinter, which is not available "
            "in this Python installation."
        ) from exc

    root = tk.Tk()
    root.title("Portfolio Manager - Analysis Dashboard")
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width = min(1240, max(760, screen_width - 80))
    window_height = min(900, max(520, screen_height - 100))
    root.geometry(f"{window_width}x{window_height}")
    root.minsize(min(760, window_width), min(520, window_height))

    container = ttk.Frame(root, padding=(14, 10, 10, 10))
    container.pack(fill=tk.BOTH, expand=True)

    heading = ttk.Frame(container)
    heading.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(
        heading,
        text="Portfolio overview",
        font=("Segoe UI", 16, "bold"),
    ).pack(side=tk.LEFT)
    ttk.Label(
        heading,
        text=f"{analysis.model.upper()} model | {analysis.prices.index.min():%Y-%m-%d} to {analysis.prices.index.max():%Y-%m-%d}",
    ).pack(side=tk.LEFT, padx=(14, 0), pady=(6, 0))
    ttk.Button(heading, text="Close", command=root.destroy).pack(side=tk.RIGHT)

    body = ttk.Frame(container)
    body.pack(fill=tk.BOTH, expand=True)
    body.rowconfigure(0, weight=1)
    body.columnconfigure(0, weight=1)

    canvas = tk.Canvas(body, highlightthickness=0, borderwidth=0)
    scrollbar = ttk.Scrollbar(body, orient=tk.VERTICAL, command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")

    plot_frame = ttk.Frame(canvas)
    plot_window = canvas.create_window((0, 0), window=plot_frame, anchor="nw")
    figure, _ = plot_dashboard(analysis, figsize=(11, 13.5))
    figure_canvas = FigureCanvasTkAgg(figure, master=plot_frame)
    figure_widget = figure_canvas.get_tk_widget()
    figure_widget.pack(fill=tk.BOTH, expand=True)

    def update_scroll_region(_event=None):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def resize_plot(event):
        canvas.itemconfigure(plot_window, width=event.width)
        dpi = figure.get_dpi()
        width_inches = max(8.5, min(12.0, (event.width - 12) / dpi))
        height_inches = width_inches * 1.23
        if abs(figure.get_figwidth() - width_inches) > 0.05:
            figure.set_size_inches(width_inches, height_inches, forward=True)
            figure_canvas.draw_idle()
        update_scroll_region()

    plot_frame.bind("<Configure>", update_scroll_region)
    canvas.bind("<Configure>", resize_plot)

    def scroll_with_wheel(event):
        if getattr(event, "num", None) == 4:
            canvas.yview_scroll(-3, "units")
        elif getattr(event, "num", None) == 5:
            canvas.yview_scroll(3, "units")
        elif event.delta:
            steps = int(event.delta / 120)
            if steps == 0:
                steps = 1 if event.delta > 0 else -1
            canvas.yview_scroll(-steps, "units")
        return "break"

    root.bind_all("<MouseWheel>", scroll_with_wheel)
    root.bind_all("<Button-4>", scroll_with_wheel)
    root.bind_all("<Button-5>", scroll_with_wheel)
    root.bind("<Escape>", lambda _event: root.destroy())

    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()
