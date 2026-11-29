"""같은 키로 개별 체이닝과 선형 탐지의 탐색 비용을 비교한다."""

import csv
import random
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from hash_table import HashTable, LinearProbingHashTable  # noqa: E402

M = 4096
REPEATS = 10
SEED = 2026
ALPHAS = [value / 10 for value in range(1, 10)]
ALPHABET = string.ascii_letters + string.digits


def random_url(rng):
    token = "".join(rng.choices(ALPHABET, k=14))
    return f"https://experiment.example/{token}"


def make_unique_urls(rng, count, tables):
    urls = []
    while len(urls) < count:
        url = random_url(rng)
        if all(url not in table for table in tables):
            urls.append(url)
            for table in tables:
                table.put(url, len(urls))
    return urls


def misses(rng, count, tables):
    total = [0] * len(tables)
    found = 0
    while found < count:
        url = random_url(rng)
        if any(url in table for table in tables):
            continue
        for i, table in enumerate(tables):
            total[i] += table.find(url)[1]
        found += 1
    return [value / count for value in total]


def theory(alpha):
    return (
        1 + alpha / 2,
        alpha,
        (1 + 1 / (1 - alpha)) / 2,
        (1 + 1 / (1 - alpha) ** 2) / 2,
    )


def measure(alpha, rng):
    totals = [0.0] * 4
    n = int(alpha * M)
    for _ in range(REPEATS):
        chain = HashTable(capacity=M, max_load=None)
        linear = LinearProbingHashTable(capacity=M, max_load=None)
        tables = (chain, linear)
        keys = make_unique_urls(rng, n, tables)
        totals[0] += sum(chain.find(key)[1] for key in keys) / n
        totals[2] += sum(linear.find(key)[1] for key in keys) / n
        missing = misses(rng, n, tables)
        totals[1] += missing[0]
        totals[3] += missing[1]
    return [value / REPEATS for value in totals]


def write_csv(rows):
    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "alpha", "chaining_success", "chaining_success_theory",
            "chaining_failure", "chaining_failure_theory",
            "linear_success", "linear_success_theory",
            "linear_failure", "linear_failure_theory",
        ])
        for row in rows:
            writer.writerow([row[0]] + [f"{value:.4f}" for value in row[1:]])


def chart(rows):
    width, height = 920, 520
    left, right, top, bottom = 64, 220, 38, 58
    plot_width = width - left - right
    plot_height = height - top - bottom
    maximum = max(value for row in rows for value in row[1:])
    ymax = max(10, int(maximum / 10 + 1) * 10)

    def x(alpha):
        return left + (alpha - 0.1) / 0.8 * plot_width

    def y(value):
        return top + plot_height - min(value, ymax) / ymax * plot_height

    series = [
        ("체이닝 성공 실험", 1, "#1769e0", ""),
        ("체이닝 성공 이론", 2, "#1769e0", "6 4"),
        ("체이닝 실패 실험", 3, "#1c8c5e", ""),
        ("체이닝 실패 이론", 4, "#1c8c5e", "6 4"),
        ("선형 성공 실험", 5, "#e27919", ""),
        ("선형 성공 이론", 6, "#e27919", "6 4"),
        ("선형 실패 실험", 7, "#c53232", ""),
        ("선형 실패 이론", 8, "#c53232", "6 4"),
    ]
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="Arial, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        '<text x="64" y="22" font-size="17" font-weight="700">적재율에 따른 평균 탐색 비용</text>',
    ]
    for value in range(0, ymax + 1, 10):
        output.append(f'<line x1="{left}" x2="{left + plot_width}" y1="{y(value):.1f}" y2="{y(value):.1f}" stroke="#e1e6ec"/>')
        output.append(f'<text x="{left - 9}" y="{y(value) + 4:.1f}" text-anchor="end" fill="#66717f">{value}</text>')
    for alpha in ALPHAS:
        output.append(f'<text x="{x(alpha):.1f}" y="{top + plot_height + 22}" text-anchor="middle" fill="#66717f">{alpha:.1f}</text>')
    output.append(f'<text x="{left + plot_width / 2}" y="{height - 12}" text-anchor="middle">적재율 α</text>')
    output.append(f'<text x="16" y="{top + plot_height / 2}" text-anchor="middle" transform="rotate(-90 16 {top + plot_height / 2})">평균 비교 횟수</text>')
    for index, (name, column, color, dash) in enumerate(series):
        points = " ".join(f"{x(row[0]):.1f},{y(row[column]):.1f}" for row in rows)
        dash_attribute = f' stroke-dasharray="{dash}"' if dash else ""
        output.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.2"{dash_attribute}/>')
        legend_y = top + 14 + index * 25
        output.append(f'<line x1="{left + plot_width + 20}" x2="{left + plot_width + 48}" y1="{legend_y}" y2="{legend_y}" stroke="{color}" stroke-width="2.2"{dash_attribute}/>')
        output.append(f'<text x="{left + plot_width + 55}" y="{legend_y + 4}" font-size="12">{name}</text>')
    output.append("</svg>")
    return "\n".join(output) + "\n"


def main():
    rng = random.Random(SEED)
    rows = []
    print(f"M={M}, 반복={REPEATS}, 같은 키·같은 순서")
    for alpha in ALPHAS:
        measured = measure(alpha, rng)
        expected = theory(alpha)
        row = (
            alpha, measured[0], expected[0], measured[1], expected[1],
            measured[2], expected[2], measured[3], expected[3],
        )
        rows.append(row)
        print(
            f"α={alpha:.1f} | 체이닝 성공/실패 {measured[0]:.2f}/{measured[1]:.2f} | "
            f"선형 성공/실패 {measured[2]:.2f}/{measured[3]:.2f}"
        )
    write_csv(rows)
    (HERE / "comparison.svg").write_text(chart(rows), encoding="utf-8")
    print("저장: experiments/results.csv, experiments/comparison.svg")


if __name__ == "__main__":
    main()
