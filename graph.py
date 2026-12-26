from collections import deque


class Graph[T, V]:
    def __init__(self) -> None:
        self.nodes: list[T] = []
        self.node_indices: dict[T, int] = {}
        self.node_data: dict[T, V] = {}
        self.matrix: list[dict[int, int]] = []

    def _get_index(self, node: T) -> int:
        return self.node_indices[node]

    def add_node(self, node: T, value: V) -> None:
        if node in self.node_indices:
            return

        self.node_indices[node] = len(self.nodes)
        self.nodes.append(node)
        self.node_data[node] = value
        self.matrix.append({})

    def add_edge(self, node1: T, node2: T) -> None:
        index1 = self._get_index(node1)
        index2 = self._get_index(node2)

        self.matrix[index1][index2] = 1
        self.matrix[index2][index1] = 1

    def has_edge(self, node1: T, node2: T) -> bool:
        index1 = self._get_index(node1)
        index2 = self._get_index(node2)

        return self.matrix[index1].get(index2, 0) == 1

    def get_neighbors(self, node: T) -> list[T]:
        index = self._get_index(node)
        neighbors: list[T] = []

        for neighbor_index in self.matrix[index]:
            neighbors.append(self.nodes[neighbor_index])

        return neighbors

    def get_value(self, node: T) -> V:
        return self.node_data[node]

    def get_nodes(self) -> list[T]:
        return self.nodes.copy()

    def _traverse(
        self,
        origin: T,
        condition,
        breadth_first: bool
    ) -> set[T]:

        visited: set[T] = set()
        queue: deque[T] = deque()

        if not condition(self.get_value(origin)):
            return visited

        queue.append(origin)
        visited.add(origin)

        while queue:
            if breadth_first:
                current = queue.popleft()
            else:
                current = queue.pop()

            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    if condition(self.get_value(neighbor)):
                        visited.add(neighbor)
                        queue.append(neighbor)

        return visited

    def bfs(self, origin: T, condition) -> set[T]:
        return self._traverse(origin, condition, True)

    def dfs(self, origin: T, condition) -> set[T]:
        return self._traverse(origin, condition, False)

    def print_graph(self) -> None:
        for node in self.nodes:
            print(node, ":", self.get_neighbors(node))


def main() -> None:
    pass
    
if __name__ == "__main__":
    main()
