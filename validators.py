"""Regex validation for vehicle registrations, route codes and passenger details."""
import re

PATTERNS = {
    # Indian registration: KA01AB1234, KA 01 AB 1234, KA-01-AB-1234
    "vehicle_reg": re.compile(r"^[A-Z]{2}[ -]?\d{2}[ -]?[A-Z]{1,3}[ -]?\d{4}$"),
    # Route code: R101, 500C, KBS-335E, G-4
    "route_code": re.compile(r"^(?:[A-Z]{1,3}-?\d{1,3}[A-Z]?|\d{1,3}[A-Z])$"),
    "stop_id": re.compile(r"^S\d{3}$"),
    "bus_id": re.compile(r"^B\d{3}$"),
    "passenger_id": re.compile(r"^P\d{4,6}$"),
    "name": re.compile(r"^[A-Za-z][A-Za-z .'-]{1,49}$"),
    "phone": re.compile(r"^(?:\+91[- ]?)?[6-9]\d{9}$"),
    "email": re.compile(r"^[\w.+-]+@[\w-]+(?:\.[\w-]+)+$"),
    "time_24h": re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$"),
}


def validate(kind: str, value: str) -> bool:
    """Return True if value matches the pattern for `kind`."""
    return bool(PATTERNS[kind].match(str(value).strip().upper() if kind in
                ("vehicle_reg", "route_code") else str(value).strip()))


def normalise_vehicle_reg(value: str) -> str:
    """KA 01 ab 1234 -> KA01AB1234 (raises ValueError if invalid)."""
    if not validate("vehicle_reg", value):
        raise ValueError(f"Invalid vehicle registration: {value!r}")
    return re.sub(r"[ -]", "", value.strip().upper())


def validate_passenger(p: dict) -> list[str]:
    """Return a list of error messages (empty list = valid)."""
    errors = []
    checks = [("passenger_id", "passenger_id"), ("name", "name"),
              ("phone", "phone"), ("email", "email")]
    for field, kind in checks:
        if field not in p or not validate(kind, p[field]):
            errors.append(f"Invalid or missing {field}: {p.get(field)!r}")
    return errors
