import csv
from typing import NamedTuple

from graph import Graph


class Coordinate(NamedTuple):
    row: int
    col: int
    

def _load_graph[V](filename: str, convert) -> Graph[Coordinate, V]:
    graph = Graph[Coordinate, V]()

    with open(filename, "r") as file:
        reader = csv.reader(file)

        for row_index, row in enumerate(reader):
            for col_index, value in enumerate(row):
                coordinate = Coordinate(row_index, col_index)
                graph.add_node(coordinate, convert(value))

                if row_index > 0:
                    above = Coordinate(row_index - 1, col_index)
                    graph.add_edge(coordinate, above)

                if col_index > 0:
                    left = Coordinate(row_index, col_index - 1)
                    graph.add_edge(coordinate, left)

    return graph


def _load_features(filename: str) -> dict[str, tuple[Coordinate, int]]:
    features: dict[str, tuple[Coordinate, int]] = {}
    with open(filename, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = row["Name"]
            coordinate = Coordinate(int(row["Row"]), int(row["Column"]))

            classification = int(row["Classification"])
            features[name] = (coordinate, classification)

    return features


def _calculate_ocean_area(graph: Graph[Coordinate, float], sea_level: float) -> int:
    def is_flooded(elevation: float) -> bool:
        return elevation <= sea_level

    origin = Coordinate(0, 0)
    visited = graph.bfs(origin, is_flooded)

    return len(visited) * 9


def show_sea_levels(map_elevation_csv_file: str, sea_levels_csv_file: str) -> None:
    graph = _load_graph(map_elevation_csv_file, float)
    current_area = _calculate_ocean_area(graph, 0.0)

    print(f"Present ocean area: {current_area:,}meters squared")

    with open(sea_levels_csv_file, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            year = int(row["Year"])
            low = float(row["LowMeters"])
            high = float(row["HighMeters"])

            estimates = {"low": low, "high": high}

            for estimate, sea_level in estimates.items():
                future_area = _calculate_ocean_area(
                    graph,
                    sea_level
                )

                flooded_area = future_area - current_area

                print(f"({year}, {estimate}) sea level")
                print(f"{sea_level} meters floods {flooded_area:,}m^2")

            print("========================================================================")


def _get_feature_nodes(graph: Graph[Coordinate, int], coordinate: Coordinate, classification: int) -> set[Coordinate]:
    def same_classification(value: int) -> bool:
        return value == classification

    return graph.bfs(coordinate, same_classification)


def _calculate_center(coordinates: set[Coordinate]) -> Coordinate:
    rows: list[int] = []
    columns: list[int] = []

    for coordinate in coordinates:
        rows.append(coordinate.row)
        columns.append(coordinate.col)

    min_row = min(rows)
    max_row = max(rows)
    min_col = min(columns)
    max_col = max(columns)
    center_row = (min_row + max_row) // 2
    center_col = (min_col + max_col) // 2

    return Coordinate(center_row, center_col)


def show_features(classification_map_csv_file: str, labels_csv_file: str) -> None:
    graph = _load_graph(classification_map_csv_file, int)
    features = _load_features(labels_csv_file)

    for name in features:
        coordinate, classification = features[name]
        coordinates = _get_feature_nodes(graph, coordinate, classification)
        center = _calculate_center(coordinates)
        print(f"{name}: ({center.row},{center.col})")

    print("========================================================================")


def _is_water(classification: int) -> bool:
    return classification in {51, 52, 53, 54}


def _get_component(graph: Graph[Coordinate, int], name: str, features: dict[str, tuple[Coordinate, int]]) -> list[str]:
    coordinate, classification = features[name]

    if not _is_water(classification):
        return [name]

    visited = graph.dfs(coordinate, _is_water)
    component: list[str] = []

    for other_name in features:
        other_coordinate = features[other_name][0]

        if other_coordinate in visited:
            component.append(other_name)

    return component


def _print_components(components: list[list[str]]) -> None:
    for index, component in enumerate(components, start=1):
        print(f"{index}. {', '.join(component)}")


def show_connected_components(classification_map_csv_file: str, labels_csv_file: str) -> None:
    graph = _load_graph(classification_map_csv_file, int)
    features = _load_features(labels_csv_file)

    components: list[list[str]] = []
    visited_features: set[str] = set()

    for name in features:
        if name in visited_features:
            continue

        component = _get_component(graph, name, features)

        components.append(component)

        for member in component:
            visited_features.add(member)

    _print_components(components)
    

def main() -> None:
    show_sea_levels("tillamook_elevation_map.csv", "sea_level_estimates.csv")
    show_features("deschutes_classification_map.csv", "deschutes_labels.csv")
    show_connected_components("deschutes_classification_map.csv", "deschutes_labels.csv")


if __name__ == "__main__":
    main()
