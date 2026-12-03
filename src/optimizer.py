import math

def haversine_km(a, b):
    """Great-circle distance between (latitude, longitude) pairs, in kilometres."""
    lat1, lon1 = a
    lat2, lon2 = b
    radius = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    h = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(h)))

def route_distance_km(depot, route):
    """Total route distance including travel from and back to the depot."""
    if not route:
        return 0.0
    points = [depot] + [(b["latitude"], b["longitude"]) for b in route] + [depot]
    return sum(haversine_km(points[i], points[i + 1]) for i in range(len(points) - 1))

def optimize_route(depot, bins):
    """
    Build a route using nearest neighbour, then improve it with 2-opt.
    Each bin is a dict with bin_id, latitude, longitude, and fill_level.
    """
    remaining = list(bins)
    route = []
    current = depot

    # Nearest-neighbour construction
    while remaining:
        next_bin = min(
            remaining,
            key=lambda b: haversine_km(current, (b["latitude"], b["longitude"]))
        )
        route.append(next_bin)
        remaining.remove(next_bin)
        current = (next_bin["latitude"], next_bin["longitude"])

    # 2-opt local improvement; depot is included at both ends for distance calculation.
    improved = True
    while improved and len(route) >= 3:
        improved = False
        for i in range(len(route) - 1):
            for j in range(i + 1, len(route)):
                before = route_distance_km(depot, route)
                candidate = route[:i] + list(reversed(route[i:j + 1])) + route[j + 1:]
                after = route_distance_km(depot, candidate)
                if after + 1e-9 < before:
                    route = candidate
                    improved = True
    return route
