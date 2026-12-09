"""Data structures: graph (routes/connections), queues (passengers), heap (schedules)."""
import heapq
from collections import deque, defaultdict


class TransportGraph:
    """Weighted undirected graph. Node = stop, edge = direct connection (minutes)."""

    def __init__(self):
        self.adj = defaultdict(dict)

    def add_connection(self, a, b, minutes):
        self.adj[a][b] = minutes
        self.adj[b][a] = minutes

    def build_from_route(self, stop_ids, minutes_between=5):
        for a, b in zip(stop_ids, stop_ids[1:]):
            self.add_connection(a, b, minutes_between)

    def fewest_stops(self, src, dst):
        """BFS - path with fewest stops."""
        prev, seen, q = {src: None}, {src}, deque([src])
        while q:
            u = q.popleft()
            if u == dst:
                break
            for v in self.adj[u]:
                if v not in seen:
                    seen.add(v); prev[v] = u; q.append(v)
        return self._path(prev, dst)

    def fastest(self, src, dst):
        """Dijkstra - path with least travel time. Returns (path, minutes)."""
        dist, prev = {src: 0}, {src: None}
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, float("inf")):
                continue
            if u == dst:
                break
            for v, w in self.adj[u].items():
                nd = d + w
                if nd < dist.get(v, float("inf")):
                    dist[v], prev[v] = nd, u
                    heapq.heappush(pq, (nd, v))
        return self._path(prev, dst), dist.get(dst)

    @staticmethod
    def _path(prev, dst):
        if dst not in prev:
            return []
        path = []
        while dst is not None:
            path.append(dst); dst = prev[dst]
        return path[::-1]


class PassengerQueue:
    """FIFO queue of passengers waiting at one stop (deque = O(1) at both ends)."""

    def __init__(self, stop_id):
        self.stop_id = stop_id
        self._q = deque()

    def join(self, passenger_id):
        self._q.append(passenger_id)

    def board(self, seats):
        """Board up to `seats` passengers; returns list of boarded ids."""
        return [self._q.popleft() for _ in range(min(seats, len(self._q)))]

    def __len__(self):
        return len(self._q)


class ScheduleManager:
    """Min-heap of (departure 'HH:MM', route, bus_id) - always yields earliest next."""

    def __init__(self):
        self._heap = []

    def add(self, time_hhmm, route_code, bus_id):
        heapq.heappush(self._heap, (time_hhmm, route_code, bus_id))

    def next_departure(self):
        return heapq.heappop(self._heap) if self._heap else None

    def upcoming(self, n=5):
        return heapq.nsmallest(n, self._heap)

    def __len__(self):
        return len(self._heap)
