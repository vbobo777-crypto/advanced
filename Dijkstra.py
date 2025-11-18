import sys

# HW3
graph = {
    1: {2: 2, 7: 8, 6: 5, 5: 1},
    2: {1: 2, 3: 4, 8: 4, 6: 3},
    3: {2: 4, 4: 2, 7: 3},
    4: {3: 2, 6: 3, 8: 3},
    5: {1: 1, 6: 3, 11: 9, 10: 5, 9: 4},
    6: {1: 5, 2: 3, 4: 3, 5: 3, 7: 2, 11: 7, 10: 1},
    7: {1: 8, 3: 3, 6: 2, 8: 8, 12: 4, 11: 9},
    8: {2: 4, 4: 3, 7: 8, 9: 7, 12: 5},
    9: {5: 4, 8: 7, 10: 2},
    10: {5: 5, 6: 1, 9: 2, 11: 4},
    11: {5: 9, 6: 7, 7: 9, 10: 4, 12: 3},
    12: {7: 4, 8: 5, 11: 3}
}

def get_smallest_node(distance, visited):
    min_value = float('inf')
    index = -1
    for i in range(1, len(distance)):
        if distance[i] < min_value and not visited[i]:
            min_value = distance[i]
            index = i
    return index

def dijkstra(start, end):
    n = len(graph)

    distance = [float('inf')] * (n + 1)

    visited = [False] * (n + 1)
    paths = {node: [] for node in range(1, n + 1)}

    distance[start] = 0
    visited[start] = True
    paths[start].append(start)

    for neighbor, weight in graph[start].items():
        distance[neighbor] = weight
        paths[neighbor] = [start, neighbor]

    for _ in range(n - 1):

        now = get_smallest_node(distance, visited)
        visited[now] = True

        for neighbor, weight in graph[now].items():
            cost = distance[now] + weight

            if cost < distance[neighbor]:
                distance[neighbor] = cost
                paths[neighbor] = paths[now] + [neighbor]

    if distance[end] == float('inf'):
        print("도달할 수 없습니다.")
    else:
        print(f"{start}번 노드에서 {end}번 노드까지의 최단 거리: {distance[end]}")
        print(f"최단 경로: {paths[end]}")

start_node = 1
end_node = 12   

dijkstra(start_node, end_node)