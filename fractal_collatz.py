from fractions import Fraction
import matplotlib.pyplot as plt
from datetime import datetime

# =============================================================================
# НАСТРОЙКИ
# =============================================================================
MAX_X = 2 ** 18
# =============================================================================
# 1. ЗЕРКАЛЬНЫЙ КОД
# =============================================================================
def get_mirror_prefix(x):
    """Возвращает зеркально развёрнутый двоичный код числа x."""
    if x <= 0:
        return []
    bin_str = bin(x)[2:]
    return [int(bit) for bit in bin_str[::-1]]


# =============================================================================
# 2. ФОРМУЛА
# =============================================================================
def compute_f(prefix):
    """
    Вычисляет f(X) по формуле:

    f(X) = (2^(L+1) - sum_{i=0}^{L-1} x_i * 2^i * 3^(s_{L-1} - s_i)) / 3^(s_L)

    где:
        L = len(prefix)
        x_i — биты зеркального кода
        s_i — число единиц до позиции i
        s_L — общее число единиц
    """
    L = len(prefix)
    if L == 0:
        return Fraction(0, 1)

    s_L = sum(prefix)

    # s_{L-1} — число единиц в первых L-1 битах
    s_L_minus_1 = s_L - prefix[-1] if L > 0 else 0

    total_sum = 0
    s_before = 0

    for i in range(L):
        if prefix[i] == 1:
            exponent = s_L_minus_1 - s_before
            total_sum += (1 << i) * (3 ** exponent)
            s_before += 1

    numerator = (1 << (L + 1)) - total_sum
    denominator = 3 ** s_L

    return Fraction(numerator, denominator)


# =============================================================================
# 3. ПОСТРОЕНИЕ ФРАКТАЛА
# =============================================================================
def build_fractal(limit):
    X_vals = []
    Y_vals = []
    Y_exact = []

    print(f"Расчёт фрактала до X = {limit}...")
    print("Прогресс: ", end="", flush=True)

    step = max(1, limit // 20)

    for x in range(1, limit + 1):
        prefix = get_mirror_prefix(x)
        y = compute_f(prefix)

        X_vals.append(x)
        Y_vals.append(float(y))
        Y_exact.append(y)

        if x % step == 0:
            print(f"{int(100 * x / limit)}% ", end="", flush=True)

    print("100% Готово!")
    return X_vals, Y_vals, Y_exact


# =============================================================================
# 4. ПОИСК целых значений
# =============================================================================
def find_havens(X_vals, Y_exact):
    havens = []
    for x, y in zip(X_vals, Y_exact):
        if y.denominator == 1:
            havens.append((x, y.numerator))
    return havens


# =============================================================================
# 5. ЭКСПОРТ
# =============================================================================
def export_havens(havens, filename=None):
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"havens_{timestamp}.txt"

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# Целочисленные гавани (правильная формула)\n")
        f.write(f"# Всего найдено: {len(havens)}\n")
        f.write("#" + "=" * 60 + "\n\n")
        f.write("X, Y\n")
        for x, y in havens:
            f.write(f"{x}, {y}\n")

    print(f"сохранено: {filename}")
    return filename


def export_samples(X_vals, Y_vals, sample_size=MAX_X, filename=None):
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"samples_{timestamp}.txt"

    total = len(X_vals)
    step = 1

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"# Выборка точек фрактала\n")
        f.write(f"# Всего точек: {total}, выборка: ~{sample_size}\n")
        f.write("#" + "=" * 60 + "\n\n")
        for i in range(0, total, step):
            f.write(f"{X_vals[i]}, {Y_vals[i]:.10f}\n")

    print(f"Выборка сохранена: {filename}")
    return filename


# =============================================================================
# 6. СТАТИСТИКА
# =============================================================================
def print_stats(X_vals, Y_vals, havens):
    total = len(X_vals)
    print("\n" + "=" * 70)
    print("СТАТИСТИКА")
    print("=" * 70)
    print(f"Всего точек: {total}")
    print(f"Целочисленных: {len(havens)}")
    print(f"Плотность: {len(havens) / total:.4%}")

    if havens:
        y_values = sorted(set(y for _, y in havens))
        print(f"Уникальных целых значений: {len(y_values)}")
        print(f"Первые 20: {y_values[:20]}")

        missing = [y for y in range(1, 101) if y not in y_values]
        if missing:
            print(f"Пропуски в [1..100]: {missing[:30]}")
        else:
            print("Все числа от 1 до 100 достигнуты!")

    print("=" * 70)


# =============================================================================
# 7. ГРАФИК
# =============================================================================
def plot_fractal(X_vals, Y_vals, havens, save=False):
    plt.figure(figsize=(14, 8))

    plt.scatter(X_vals, Y_vals, color='blue', s=1, alpha=0.5)

    if havens:
        hx = [x for x, _ in havens]
        hy = [y for _, y in havens]
        plt.scatter(hx, hy, color='red', s=8, alpha=0.8)

    plt.title(f"Фрактал Коллатца (формула, X до {len(X_vals)})", fontsize=14)
    plt.xlabel("X (зеркальный код)", fontsize=12)
    plt.ylabel("f(X)", fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.axhline(0, color='black', linewidth=0.8)

    if save:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plt.savefig(f"fractal_{timestamp}.png", dpi=150, bbox_inches='tight')

    plt.show()


# =============================================================================
# 8. ЗАПУСК
# =============================================================================
if __name__ == "__main__":
    # Расчёт
    X, Y, Y_exact = build_fractal(MAX_X)

    # Гавани
    havens = find_havens(X, Y_exact)

    # Статистика
    print_stats(X, Y, havens)

    # Экспорт
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_havens(havens, f"havens_{timestamp}.txt")
    export_samples(X, Y, sample_size=5000, filename=f"samples_{timestamp}.txt")

    # График
    plot_fractal(X, Y, havens, save=True)

    print("\nГотово!")