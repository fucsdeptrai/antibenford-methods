#include <algorithm>
#include <cinttypes>
#include <cstdio>
#include <stdexcept>
#include <vector>

struct Edge {
    uint64_t key;
    int64_t weight;
};

int main(int argc, char** argv) {
    if (argc != 3) {
        std::fprintf(stderr, "Usage: %s input.edgelist output.edgelist\n", argv[0]);
        return 2;
    }
    FILE* input = std::fopen(argv[1], "r");
    if (!input) return 1;
    uint32_t nodes, rows;
    if (std::fscanf(input, "%" SCNu32 " %" SCNu32, &nodes, &rows) != 2) return 1;
    std::vector<Edge> edges;
    edges.reserve(rows);
    uint32_t loop_count = 0;
    int64_t loop_weight = 0;
    int64_t sum_before = 0;
    for (uint32_t row = 0; row < rows; ++row) {
        uint32_t u, v;
        int64_t weight;
        if (std::fscanf(input, "%" SCNu32 " %" SCNu32 " %" SCNd64, &u, &v, &weight) != 3 ||
            u >= nodes || v >= nodes || weight < 0) {
            throw std::runtime_error("Invalid edge in input");
        }
        sum_before += weight;
        if (u == v) {
            ++loop_count;
            loop_weight += weight;
            continue;
        }
        if (u > v) std::swap(u, v);
        edges.push_back({(static_cast<uint64_t>(u) << 32) | v, weight});
    }
    std::fclose(input);

    std::sort(edges.begin(), edges.end(), [](const Edge& left, const Edge& right) {
        return left.key < right.key;
    });
    size_t count = 0;
    for (const Edge edge : edges) {
        if (count > 0 && edges[count - 1].key == edge.key) {
            edges[count - 1].weight += edge.weight;
        } else {
            edges[count++] = edge;
        }
    }
    edges.resize(count);

    FILE* output = std::fopen(argv[2], "w");
    if (!output) return 1;
    std::fprintf(output, "%" PRIu32 " %zu\n", nodes, count);
    int64_t sum_after = 0;
    for (const Edge edge : edges) {
        auto u = static_cast<uint32_t>(edge.key >> 32);
        auto v = static_cast<uint32_t>(edge.key);
        std::fprintf(output, "%" PRIu32 " %" PRIu32 " %" PRId64 "\n", u, v, edge.weight);
        sum_after += edge.weight;
    }
    if (std::fclose(output) != 0 || sum_after != sum_before - loop_weight) return 1;
    std::printf("{\"nodes\":%" PRIu32 ",\"edge_rows\":%" PRIu32
                ",\"self_loops\":%" PRIu32 ",\"merged_rows\":%zu,\"undirected_edges\":%zu"
                ",\"removed_self_loop_weight\":%" PRId64 ",\"total_weight\":%" PRId64 "}\n",
                nodes, rows, loop_count, rows - loop_count - count, count, loop_weight, sum_after);
}
