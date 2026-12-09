"""Pandas/NumPy analysis: peak periods, congestion, route and time statistics."""
import numpy as np
import pandas as pd

ROUTES = {"500C": ["S001", "S002", "S003", "S004", "S005"],
          "G4":   ["S006", "S002", "S007", "S008"],
          "R101": ["S009", "S003", "S010", "S005"]}
FREE_FLOW_SPEED = 40  # km/h


def generate_sample_data(days=7, seed=42) -> pd.DataFrame:
    """Synthetic hourly records with morning (8-10) and evening (17-20) rush hours."""
    rng = np.random.default_rng(seed)
    rows = []
    for d in pd.date_range("2026-12-01", periods=days):
        for hour in range(5, 23):
            for route, stops in ROUTES.items():
                rush = (8 <= hour <= 10) or (17 <= hour <= 20)
                base = 120 if rush else 40
                passengers = max(0, int(rng.normal(base, 15)))
                speed = float(np.clip(rng.normal(14 if rush else 32, 4), 5, 50))
                rows.append({
                    "timestamp": d + pd.Timedelta(hours=hour),
                    "route_code": route,
                    "stop_id": rng.choice(stops),
                    "passengers": passengers,
                    "avg_speed_kmph": round(speed, 1),
                    "vehicles": int(max(1, rng.normal(60 if rush else 25, 8))),
                })
    return pd.DataFrame(rows)


def load_data(path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["timestamp"])
    df = df.dropna().drop_duplicates()
    df = df[(df.passengers >= 0) & (df.avg_speed_kmph > 0)]
    df["hour"] = df.timestamp.dt.hour
    df["date"] = df.timestamp.dt.date
    df["weekday"] = df.timestamp.dt.day_name()
    df["congestion_index"] = np.round(1 - df.avg_speed_kmph / FREE_FLOW_SPEED, 2).clip(0, 1)
    return df


def hourly_summary(df):
    return (df.groupby("hour")
              .agg(total_passengers=("passengers", "sum"),
                   avg_passengers=("passengers", "mean"),
                   avg_speed=("avg_speed_kmph", "mean"),
                   avg_congestion=("congestion_index", "mean"))
              .round(2))


def peak_hours(df, k=1.0):
    """Hours whose mean passenger count exceeds mean + k * std (NumPy statistics)."""
    hourly = df.groupby("hour").passengers.mean()
    threshold = np.mean(hourly.values) + k * np.std(hourly.values)
    return hourly[hourly > threshold].round(1), round(float(threshold), 1)


def route_summary(df):
    g = df.groupby("route_code")
    out = g.agg(total_passengers=("passengers", "sum"),
                avg_passengers_per_hour=("passengers", "mean"),
                avg_speed=("avg_speed_kmph", "mean"),
                avg_congestion=("congestion_index", "mean"),
                busiest_hour=("passengers", lambda s: int(df.loc[s.idxmax(), "hour"])))
    return out.round(2).sort_values("total_passengers", ascending=False)


def route_hour_matrix(df):
    """Pivot: rows = route, columns = hour, values = total passengers."""
    return df.pivot_table(index="route_code", columns="hour",
                          values="passengers", aggfunc="sum", fill_value=0)


def stop_frequency(df, top=5):
    return df.groupby("stop_id").passengers.sum().nlargest(top)


def weekday_summary(df):
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return (df.groupby("weekday").passengers.sum().reindex(order).dropna())


def congested_slots(df, threshold=0.55):
    return (df[df.congestion_index >= threshold]
            .groupby(["route_code", "hour"]).congestion_index.mean()
            .round(2).sort_values(ascending=False).head(10))
