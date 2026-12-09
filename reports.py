"""Route-wise and time-wise report generation (text, CSV, optional chart)."""
from pathlib import Path
import analytics as an


def generate_reports(df, out_dir="reports"):
    out = Path(out_dir); out.mkdir(exist_ok=True)
    route = an.route_summary(df)
    hourly = an.hourly_summary(df)
    peaks, thr = an.peak_hours(df)
    matrix = an.route_hour_matrix(df)

    route.to_csv(out / "route_wise_report.csv")
    hourly.to_csv(out / "time_wise_report.csv")
    matrix.to_csv(out / "route_hour_matrix.csv")

    lines = ["=" * 60, "TRAFFIC & PUBLIC TRANSPORT REPORT", "=" * 60,
             f"Period: {df.timestamp.min():%d %b %Y} to {df.timestamp.max():%d %b %Y}",
             f"Total passengers: {int(df.passengers.sum()):,}", "",
             "ROUTE-WISE SUMMARY", route.to_string(), "",
             "TIME-WISE (HOURLY) SUMMARY", hourly.to_string(), "",
             f"PEAK HOURS (avg passengers > {thr})", peaks.to_string(), "",
             "TOP 5 BUSIEST STOPS", an.stop_frequency(df).to_string(), "",
             "MOST CONGESTED ROUTE/HOUR SLOTS", an.congested_slots(df).to_string(), "",
             "PASSENGERS BY WEEKDAY", an.weekday_summary(df).to_string()]
    (out / "summary_report.txt").write_text("\n".join(lines), encoding="utf-8")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(12, 4))
        hourly.total_passengers.plot(kind="bar", ax=ax[0], title="Passengers by hour")
        route.total_passengers.plot(kind="bar", ax=ax[1], title="Passengers by route")
        plt.tight_layout(); fig.savefig(out / "charts.png", dpi=120); plt.close(fig)
    except ImportError:
        pass
    return out / "summary_report.txt"
