"""Core entities."""
from dataclasses import dataclass, field
from validators import validate, normalise_vehicle_reg


@dataclass
class Stop:
    stop_id: str
    name: str
    lat: float = 0.0
    lon: float = 0.0

    def __post_init__(self):
        if not validate("stop_id", self.stop_id):
            raise ValueError(f"Invalid stop id {self.stop_id!r}")


@dataclass
class Route:
    code: str
    name: str
    stops: list = field(default_factory=list)  # ordered list of stop_ids

    def __post_init__(self):
        self.code = self.code.upper()
        if not validate("route_code", self.code):
            raise ValueError(f"Invalid route code {self.code!r}")


@dataclass
class Vehicle:
    reg_no: str
    vehicle_type: str = "Car"      # Car / Bike / Truck / Bus

    def __post_init__(self):
        self.reg_no = normalise_vehicle_reg(self.reg_no)


@dataclass
class Bus(Vehicle):
    bus_id: str = ""
    route_code: str = ""
    capacity: int = 50

    def __post_init__(self):
        super().__post_init__()
        self.vehicle_type = "Bus"
        if not validate("bus_id", self.bus_id):
            raise ValueError(f"Invalid bus id {self.bus_id!r}")


@dataclass
class Passenger:
    passenger_id: str
    name: str
    phone: str
    email: str
