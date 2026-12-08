#include <algorithm>
#include <chrono>
#include <cinttypes>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <numeric>
#include <string>
#include <vector>

struct InputEdge {
    uint32_t u, v, weight;
};

struct Neighbor {
    uint32_t node, weight;
};

class IndexedHeap {
public:
    static constexpr uint32_t absent = std::numeric_limits<uint32_t>::max();

    explicit IndexedHeap(const std::vector<int64_t>& degree)
        : degree_(degree), nodes_(degree.size()), positions_(degree.size()) {
        std::iota(nodes_.begin(), nodes_.end(), 0);
        std::iota(positions_.begin(), positions_.end(), 0);
        for (size_t i = nodes_.size() / 2; i > 0; --i) sift_down(i - 1);
    }

    bool contains(uint32_t node) const { return positions_[node] != absent; }

    uint32_t pop() {
        uint32_t node = nodes_.front();
        swap_at(0, nodes_.size() - 1);
        nodes_.pop_back();
        positions_[node] = absent;
        if (!nodes_.empty()) sift_down(0);
        return node;
    }

    void decrease(uint32_t node) {
        size_t index = positions_[node];
        while (index > 0) {
            size_t parent = (index - 1) / 2;
            if (!less(nodes_[index], nodes_[parent])) break;
            swap_at(index, parent);
            index = parent;
        }
    }

private:
    bool less(uint32_t u, uint32_t v) const {
        return degree_[u] < degree_[v] || (degree_[u] == degree_[v] && u < v);
    }

    void swap_at(size_t a, size_t b) {
        std::swap(nodes_[a], nodes_[b]);
        positions_[nodes_[a]] = static_cast<uint32_t>(a);
        positions_[nodes_[b]] = static_cast<uint32_t>(b);
    }

    void sift_down(size_t index) {
        while (2 * index + 1 < nodes_.size()) {
            size_t child = 2 * index + 1;
            if (child + 1 < nodes_.size() && less(nodes_[child + 1], nodes_[child])) ++child;
            if (!less(nodes_[child], nodes_[index])) break;
            swap_at(index, child);
            index = child;
        }
    }

    const std::vector<int64_t>& degree_;
    std::vector<uint32_t> nodes_, positions_;
};

int main(int argc, char** argv) {
    if (argc < 3 || argc > 5) {
        std::fprintf(stderr, "Usage: %s input.edgelist output [iterations [clusters]]\n", argv[0]);
        return 2;
    }
    const int iterations = argc >= 4 ? std::atoi(argv[3]) : 1;
    const int clusters = argc == 5 ? std::atoi(argv[4]) : 1;
    if (iterations < 1 || clusters < 1) return 2;
    using Clock = std::chrono::steady_clock;
    auto start = Clock::now();
    FILE* input = std::fopen(argv[1], "r");
    if (!input) return 1;
    uint32_t nodes, m;
    if (std::fscanf(input, "%" SCNu32 " %" SCNu32, &nodes, &m) != 2 ||
        nodes == 0 || m > UINT32_MAX / 2) return 1;

    std::vector<InputEdge> edges;
    edges.reserve(m);
    std::vector<uint32_t> offsets(static_cast<size_t>(nodes) + 1);
    std::vector<int64_t> initial_degree(nodes);
    uint32_t self_loops = 0;
    int64_t total_weight = 0;
    for (uint32_t index = 0; index < m; ++index) {
        InputEdge edge;
        if (std::fscanf(input, "%" SCNu32 " %" SCNu32 " %" SCNu32,
                        &edge.u, &edge.v, &edge.weight) != 3 ||
            edge.u >= nodes || edge.v >= nodes) return 1;
        if (edge.u == edge.v) {
            ++self_loops;
            continue;
        }
        if (edge.weight == 0) continue;
        edges.push_back(edge);
        ++offsets[edge.u + 1];
        ++offsets[edge.v + 1];
        initial_degree[edge.u] += edge.weight;
        initial_degree[edge.v] += edge.weight;
        total_weight += edge.weight;
    }
    std::fclose(input);
    std::partial_sum(offsets.begin(), offsets.end(), offsets.begin());
    std::vector<Neighbor> adjacency(offsets.back());
    {
        auto next = offsets;
        for (const auto& edge : edges) {
            adjacency[next[edge.u]++] = {edge.v, edge.weight};
            adjacency[next[edge.v]++] = {edge.u, edge.weight};
        }
    }
    std::vector<InputEdge>().swap(edges);

    double setup = std::chrono::duration<double>(Clock::now() - start).count();
    std::vector<bool> found(nodes, false);
    for (int cluster = 0; cluster < clusters; ++cluster) {
        auto peel_start = Clock::now();
        std::vector<int64_t> vertex_weight(nodes);
        std::vector<uint32_t> best_nodes;
        double best_density = 0.0;
        if (cluster > 0) {
            total_weight = 0;
            std::fill(initial_degree.begin(), initial_degree.end(), 0);
            for (uint32_t u = 0; u < nodes; ++u) {
                if (found[u]) continue;
                for (uint32_t j = offsets[u]; j < offsets[u + 1]; ++j) {
                    const auto& neighbor = adjacency[j];
                    if (!found[neighbor.node]) initial_degree[u] += neighbor.weight;
                }
                total_weight += initial_degree[u];
            }
            total_weight /= 2;
        }
        for (int iteration = 0; iteration < iterations; ++iteration) {
            auto degree = initial_degree;
            for (uint32_t i = 0; i < nodes; ++i) degree[i] += vertex_weight[i];
            IndexedHeap heap(degree);
            std::vector<uint32_t> removed;
            removed.reserve(nodes);
            size_t best_prefix = 0;
            int64_t current_weight = total_weight;
            double current_best = static_cast<double>(total_weight) / nodes;
            for (uint32_t remaining = nodes; remaining > 0; --remaining) {
                const uint32_t u = heap.pop();
                vertex_weight[u] = degree[u];
                removed.push_back(u);
                if (!found[u]) {
                    for (uint32_t j = offsets[u]; j < offsets[u + 1]; ++j) {
                        const auto& neighbor = adjacency[j];
                        if (!found[neighbor.node] && heap.contains(neighbor.node)) {
                            degree[neighbor.node] -= neighbor.weight;
                            current_weight -= neighbor.weight;
                            heap.decrease(neighbor.node);
                        }
                    }
                }
                if (remaining > 1 && static_cast<double>(current_weight) / (remaining - 1) > current_best) {
                    current_best = static_cast<double>(current_weight) / (remaining - 1);
                    best_prefix = removed.size();
                }
            }
            if (current_best > best_density) {
                best_density = current_best;
                best_nodes.assign(removed.begin() + best_prefix, removed.end());
            }
        }

        std::sort(best_nodes.begin(), best_nodes.end());
        auto peel_end = Clock::now();
        std::string name = argv[2];
        if (clusters > 1) name += std::to_string(cluster);
        FILE* output = std::fopen(name.c_str(), "w");
        if (!output) return 1;
        for (uint32_t node : best_nodes) {
            found[node] = true;
            std::fprintf(output, "%" PRIu32 "\n", node);
        }
        if (std::fclose(output) != 0) return 1;
        std::printf("{\"nodes\":%" PRIu32 ",\"input_edge_rows\":%" PRIu32
                    ",\"self_loops_skipped\":%" PRIu32 ",\"total_weight\":%" PRId64
                    ",\"initialization_sec\":%.6f,\"peeling_sec\":%.6f"
                    ",\"weighted_density\":%.12g,\"cluster_nodes\":%zu}\n",
                    nodes, m, self_loops, total_weight, cluster == 0 ? setup : 0.0,
                    std::chrono::duration<double>(peel_end - peel_start).count(),
                    best_density, best_nodes.size());
        std::fflush(stdout);
    }
}
