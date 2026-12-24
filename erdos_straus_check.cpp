// Независимая проверка итогового эксперимента на C++.
// Компиляция (GCC/Clang):
//   g++ -std=c++17 -O3 -Wall -Wextra erdos_straus_check.cpp -o erdos_straus_check
// Запуск:
//   ./erdos_straus_check
//
// Используем исходный перебор x и y, не алгоритм делителей.
// Простые числа получаем решетом Эратосфена.
// __int128 (расширение GCC/Clang) нужен для точной контрольной
// проверки больших произведений; вещественная арифметика не применяется.

#include <algorithm>
#include <iostream>
#include <map>
#include <optional>
#include <stdexcept>
#include <tuple>
#include <vector>

using ll = long long;
using Solution = std::tuple<ll, ll, ll>;

std::vector<bool> sieve(int limit) {
    std::vector<bool> prime(limit + 1, true);
    prime[0] = prime[1] = false;

    for (int p = 2; p * p <= limit; ++p) {
        if (prime[p]) {
            for (int k = p * p; k <= limit; k += p) {
                prime[k] = false;
            }
        }
    }

    return prime;
}

std::optional<Solution> find_by_y(ll n) {
    for (ll x = n / 4 + 1; x <= 3 * n / 4; ++x) {
        ll a = 4 * x - n;
        ll b = n * x;

        ll y_min = std::max(x, b / a + 1);
        ll y_max = 2 * b / a;

        for (ll y = y_min; y <= y_max; ++y) {
            ll numerator = b * y;
            ll denominator = a * y - b;

            if (numerator % denominator == 0) {
                ll z = numerator / denominator;
                return Solution{x, y, z};
            }
        }
    }

    return std::nullopt;
}

bool verify_solution(ll n, const Solution& solution) {
    auto [x, y, z] = solution;

    // Приводим к 128 битам до умножения, чтобы избежать переполнения.
    __int128 lhs = static_cast<__int128>(4) * x * y * z;
    __int128 rhs = static_cast<__int128>(n) * (
        static_cast<__int128>(x) * y +
        static_cast<__int128>(x) * z +
        static_cast<__int128>(y) * z
    );

    return x >= 1 && x <= y && y <= z && lhs == rhs;
}

int main() {
    constexpr int LIMIT = 10000;
    auto prime = sieve(LIMIT);

    std::map<ll, int> distribution;
    std::vector<std::pair<ll, Solution>> results;
    std::vector<ll> no_solution;
    int total = 0;

    for (ll n = 25; n <= LIMIT; n += 24) {
        if (!prime[n]) {
            continue;
        }

        ++total;
        auto solution = find_by_y(n);

        if (!solution) {
            no_solution.push_back(n);
            std::cout << "No solution for n = " << n << '\n';
            continue;
        }

        if (!verify_solution(n, *solution)) {
            throw std::runtime_error("Invalid solution");
        }

        auto [x, y, z] = *solution;
        ll d = x - n / 4;

        ++distribution[d];
        results.emplace_back(n, *solution);

        std::cout << "n = " << n << ": (" << x << ", "
                  << y << ", " << z << "), d(n) = " << d << '\n';
    }

    std::cout << "\nTotal: " << total << '\n';
    std::cout << "Found: " << results.size() << '\n';
    std::cout << "d(n) | Count\n";

    for (auto [d, count] : distribution) {
        std::cout << d << " | " << count << '\n';
    }

    if (!no_solution.empty()) {
        std::cout << "infinity | " << no_solution.size() << '\n';
        std::cout << "Max d(n): infinity\n";
        return 1;
    }

    if (!distribution.empty()) {
        ll max_d = distribution.rbegin()->first;
        std::cout << "Max d(n): " << max_d << '\n';
        std::cout << "Maximum attained at:\n";

        for (const auto& [n, solution] : results) {
            auto [x, y, z] = solution;
            if (x - n / 4 == max_d) {
                std::cout << n << ": (" << x << ", " << y
                          << ", " << z << ")\n";
            }
        }
    }
}
