"""Session capacity calculations shared by API and application services."""


def available_capacity(capacity: int, reserved_seats: int) -> int:
    if isinstance(capacity, bool) or isinstance(reserved_seats, bool):
        raise ValueError("capacity values must be integers")
    if not isinstance(capacity, int) or not isinstance(reserved_seats, int):
        raise ValueError("capacity values must be integers")
    if capacity < 0 or reserved_seats < 0 or reserved_seats > capacity:
        raise ValueError("reserved_seats must be between zero and capacity")
    return capacity - reserved_seats
