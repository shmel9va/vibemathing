"""Воспроизводимое исследование гипотезы Эрдёша — Штрауса.

Запуск: python erdos_straus_experiments.py
Требуется только стандартная библиотека Python 3.8+.

Все поиски используют точную целочисленную арифметику.
Измерения времени зависят от компьютера и нагрузки.
"""

from collections import Counter
from math import isqrt, inf
from time import perf_counter


def is_prime(n):
    """Проверка простоты пробным делением."""
    if n < 2:
        return False

    for d in range(2, isqrt(n) + 1):
        if n % d == 0:
            return False

    return True


def target_primes(limit):
    """Простые n = 24k + 1, где 2 <= n <= limit."""
    return [n for n in range(25, limit + 1, 24) if is_prime(n)]


def verify_solution(n, solution):
    """Точная проверка порядка, положительности и исходного равенства."""
    if solution is None:
        return False

    x, y, z = solution
    return (
        1 <= x <= y <= z
        and 4 * x * y * z == n * (x * y + x * z + y * z)
    )


def depth(n, solution):
    """Число проверяемых x; бесконечность, если полный поиск не дал решения.

    Для ограниченного поиска эту функцию не следует вызывать с None:
    отсутствие решения в первых нескольких x не означает его отсутствия вообще.
    """
    if solution is None:
        return inf

    x, _, _ = solution
    return x - n // 4


# ---------------------------------------------------------------------------
# Алгоритм 1: перебор x и y, вычисление z.
# ---------------------------------------------------------------------------

def find_by_y(n, limit=None):
    """Первое упорядоченное решение (x, y, z) или None.

    limit ограничивает только количество проверяемых значений x.
    Без limit поиск полный.
    """
    if n < 2:
        raise ValueError("n должно быть не меньше 2")

    x_min = n // 4 + 1
    x_max = 3 * n // 4

    if limit is not None:
        if limit < 0:
            raise ValueError("limit не может быть отрицательным")
        x_max = min(x_max, x_min + limit - 1)

    for x in range(x_min, x_max + 1):
        a = 4 * x - n
        b = n * x

        # a/b = 1/y + 1/z; x <= y <= z.
        y_min = max(x, b // a + 1)
        y_max = 2 * b // a

        for y in range(y_min, y_max + 1):
            numerator = b * y
            denominator = a * y - b

            # denominator > 0 благодаря нижней границе y.
            if numerator % denominator == 0:
                z = numerator // denominator
                return x, y, z

    return None


# ---------------------------------------------------------------------------
# Алгоритм 2: перебор x и делителей (nx)^2.
# ---------------------------------------------------------------------------

def factorize(n):
    """Возвращает список пар (простой множитель, показатель степени)."""
    factors = []
    p = 2

    while p * p <= n:
        exponent = 0

        while n % p == 0:
            exponent += 1
            n //= p

        if exponent:
            factors.append((p, exponent))

        p += 1

    if n > 1:
        factors.append((n, 1))

    return factors


def square_divisors(b):
    """Положительные делители b², не превосходящие b, по возрастанию."""
    divisors = [1]

    # Факторизуем b, а показатели степеней удваиваем для b².
    for p, exponent in factorize(b):
        divisors = [
            d * p ** i
            for d in divisors
            for i in range(2 * exponent + 1)
        ]

    return sorted(d for d in divisors if d <= b)


def find_by_divisors(n):
    """Первое упорядоченное решение (x, y, z) или None."""
    if n < 2:
        raise ValueError("n должно быть не меньше 2")

    for x in range(n // 4 + 1, 3 * n // 4 + 1):
        a = 4 * x - n
        b = n * x

        # (ay - b)(az - b) = b².
        # Перебираем t = ay - b; второй множитель u = az - b.
        # t <= b гарантирует t <= u и, следовательно, y <= z.
        for t in square_divisors(b):
            u = b * b // t

            # Для рассматриваемых простых n одной проверки достаточно,
            # но обе проверки позволяют работать и с составными n.
            if (t + b) % a != 0 or (u + b) % a != 0:
                continue

            y = (t + b) // a
            z = (u + b) // a

            if x <= y <= z:
                return x, y, z

    return None


def check_result(n, solution):
    """Проверяет найденную тройку, не скрывает случай отсутствия решения."""
    if solution is None:
        print(f"Внимание: полный поиск не нашёл решения для n = {n}")
    elif not verify_solution(n, solution):
        raise AssertionError(f"Некорректное решение для {n}: {solution}")


# ---------------------------------------------------------------------------
# Эксперимент 1: исходный алгоритм, простые n = 24k + 1 до 1000.
# ---------------------------------------------------------------------------

def experiment_1():
    print("\n=== Эксперимент 1. Перебор y, n <= 1000 ===")

    numbers = target_primes(1000)
    found = 0

    for n in numbers:
        solution = find_by_y(n)
        check_result(n, solution)

        if solution is not None:
            found += 1

        print(f"n = {n:4d}: {solution}, d(n) = {depth(n, solution)}")

    print(f"Найдено решений: {found} из {len(numbers)}")


# ---------------------------------------------------------------------------
# Эксперимент 2: первые два x, первый сбой до 5000.
# ---------------------------------------------------------------------------

def experiment_2():
    print("\n=== Эксперимент 2. Проверка только первых двух x ===")

    successes = 0

    for n in target_primes(5000):
        solution = find_by_y(n, limit=2)

        if solution is None:
            print(f"Первое число без решения в первых двух x: {n}")
            print(f"Не подошли x = {n // 4 + 1} и {n // 4 + 2}")
            print(f"Предыдущих успешных проверок: {successes}")

            full_solution = find_by_y(n)
            check_result(n, full_solution)
            print(f"Полный поиск: {full_solution}")
            print(f"d(n) = {depth(n, full_solution)}")

            # Независимая проверка условия на остатки делителей для
            # первых двух x. Перебор y здесь не используется.
            for x in (n // 4 + 1, n // 4 + 2):
                a = 4 * x - n
                b = n * x

                # Все возможные остатки делителей b² по модулю a:
                residues = {1 % a}
                for p, exp in factorize(b):
                    residues = {
                        (r * pow(p, i, a)) % a
                        for r in residues
                        for i in range(2 * exp + 1)
                    }

                target = (-b) % a
                print(
                    f"x = {x}: a = {a}, b = {b}, "
                    f"множители b = {factorize(b)}, "
                    f"остатки делителей b² = {sorted(residues)}, "
                    f"нужный остаток = {target}"
                )
                if target not in residues:
                    print("  Нужного остатка нет: решение невозможно.")
                else:
                    print("  Одних остатков недостаточно, нужна проверка.")

            return

        check_result(n, solution)
        successes += 1
        print(f"n = {n:4d}: {solution}")

    print("До 5000 число без решения в первых двух x не найдено.")


# ---------------------------------------------------------------------------
# Эксперимент 3: сравнение обоих алгоритмов до 2000.
# ---------------------------------------------------------------------------

def experiment_3():
    print("\n=== Эксперимент 3. Сравнение алгоритмов, n <= 2000 ===")

    numbers = target_primes(2000)

    start = perf_counter()
    by_y = [find_by_y(n) for n in numbers]
    time_y = perf_counter() - start

    start = perf_counter()
    by_divisors = [find_by_divisors(n) for n in numbers]
    time_divisors = perf_counter() - start

    matches = 0

    for n, first, second in zip(numbers, by_y, by_divisors):
        check_result(n, first)
        check_result(n, second)

        if first != second:
            raise AssertionError(
                f"Алгоритмы разошлись при n = {n}: {first} != {second}"
            )

        matches += 1
        print(f"n = {n:4d}: {first} == {second}")

    print(f"Совпадений: {matches} из {len(numbers)}")
    print(f"Время перебора y:       {time_y * 1000:.3f} мс")
    print(f"Время перебора делителей: {time_divisors * 1000:.3f} мс")

    if time_divisors > 0:
        print(f"Отношение времени: {time_y / time_divisors:.1f}x")

    print("Время и ускорение зависят от компьютера и нагрузки.")


# ---------------------------------------------------------------------------
# Эксперимент 4: распределение глубины поиска до 10000.
# ---------------------------------------------------------------------------

def experiment_4():
    print("\n=== Эксперимент 4. Распределение d(n), n <= 10000 ===")

    distribution = Counter()
    results = []
    numbers = target_primes(10000)

    for n in numbers:
        solution = find_by_divisors(n)
        check_result(n, solution)

        d = depth(n, solution)
        distribution[d] += 1
        results.append((n, d, solution))

    print(f"Всего простых чисел: {len(numbers)}")
    print("d(n) | Количество | Доля")

    for d, count in sorted(distribution.items()):
        print(f"{d!s:>4} | {count:>10} | {100 * count / len(numbers):6.2f}%")

    max_d = max(distribution)
    mean_d = sum(d * count for d, count in distribution.items()) / len(numbers)
    print(f"Среднее d(n): {mean_d:.6f}")
    print(f"Максимальное d(n): {max_d}")

    print("Числа, на которых достигается максимум:")
    for n, d, solution in results:
        if d == max_d:
            print(f"n = {n}: {solution}")

    print("\nМаксимум d(n) для разных верхних границ:")
    for bound in (100, 1000, 2000, 5000, 10000):
        subset = [d for n, d, _ in results if n <= bound]
        print(f"N = {bound:5d}: чисел = {len(subset):3d}, D(N) = {max(subset)}")

    print("\nНовые рекордные значения d(n):")
    record = 0
    for n, d, solution in results:
        if d > record:
            print(f"n = {n}, d(n) = {d}, решение = {solution}")
            record = d


def main():
    experiment_1()
    experiment_2()
    experiment_3()
    experiment_4()


if __name__ == "__main__":
    main()
