"""6단계: 개별 체이닝의 실험값을 이론값과 비교한다."""

import csv
import random
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from hash_table import HashTable  # noqa: E402

M = 4093
REPEATS = 10
MISS_COUNT = 2000
SEED = 2026
ALPHAS = (0.25, 0.5, 1.0, 2.0, 4.0)
ALPHABET = string.ascii_letters + string.digits


def random_url(rng):
    token = "".join(rng.choices(ALPHABET, k=14))
    return f"https://baseline.example/{token}"


def measure(alpha, rng):
    success_total = 0.0
    failure_total = 0.0
    count = int(alpha * M)
    for _ in range(REPEATS):
        table = HashTable(capacity=M, max_load=None)
        keys = []
        while len(keys) < count:
            url = random_url(rng)
            if url in table:
                continue
            table.put(url, len(keys))
            keys.append(url)

        success_total += sum(table.find(key)[1] for key in keys) / count
        misses = 0
        comparisons = 0
        while misses < MISS_COUNT:
            url = random_url(rng)
            if url in table:
                continue
            comparisons += table.find(url)[1]
            misses += 1
        failure_total += comparisons / MISS_COUNT

    return success_total / REPEATS, failure_total / REPEATS


def write_csv(rows):
    with (HERE / "chaining_baseline.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            "alpha", "success_experiment", "success_theory",
            "failure_experiment", "failure_theory",
        ])
        for row in rows:
            writer.writerow([row[0]] + [f"{value:.4f}" for value in row[1:]])


def chart(rows):
    width, height = 760, 460
    left, right, top, bottom = 68, 180, 42, 60
    plot_width = width - left - right
    plot_height = height - top - bottom
    ymax = 4.5

    def x(alpha):
        return left + (alpha - ALPHAS[0]) / (ALPHAS[-1] - ALPHAS[0]) * plot_width

    def y(value):
        return top + plot_height - value / ymax * plot_height

    series = [
        ("성공 실험", 1, "#1769e0", ""),
        ("성공 이론", 2, "#1769e0", "6 4"),
        ("실패 실험", 3, "#1c8c5e", ""),
        ("실패 이론", 4, "#1c8c5e", "6 4"),
    ]
    output = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" font-family="Arial, sans-serif">',
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
        '<text x="68" y="24" font-size="17" font-weight="700">개별 체이닝: 실험값과 이론값</text>',
    ]
    for value in range(5):
        output.append(f'<line x1="{left}" x2="{left + plot_width}" y1="{y(value):.1f}" y2="{y(value):.1f}" stroke="#e1e6ec"/>')
        output.append(f'<text x="{left - 9}" y="{y(value) + 4:.1f}" text-anchor="end" fill="#66717f">{value}</text>')
    for alpha in ALPHAS:
        output.append(f'<text x="{x(alpha):.1f}" y="{top + plot_height + 24}" text-anchor="middle" fill="#66717f">{alpha:g}</text>')
    output.append(f'<text x="{left + plot_width / 2}" y="{height - 12}" text-anchor="middle">적재율 α</text>')
    output.append(f'<text x="17" y="{top + plot_height / 2}" text-anchor="middle" transform="rotate(-90 17 {top + plot_height / 2})">평균 비교 노드 수</text>')
    for index, (name, column, color, dash) in enumerate(series):
        points = " ".join(f"{x(row[0]):.1f},{y(row[column]):.1f}" for row in rows)
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        output.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.4"{dash_attr}/>')
        legend_y = top + 20 + index * 28
        output.append(f'<line x1="{left + plot_width + 22}" x2="{left + plot_width + 54}" y1="{legend_y}" y2="{legend_y}" stroke="{color}" stroke-width="2.4"{dash_attr}/>')
        output.append(f'<text x="{left + plot_width + 62}" y="{legend_y + 4}" font-size="12">{name}</text>')
    output.append("</svg>")
    return "\n".join(output) + "\n"


def main():
    rng = random.Random(SEED)
    rows = []
    print(f"개별 체이닝 기준 실험: M={M}, 반복={REPEATS}, 실패 검색={MISS_COUNT}")
    for alpha in ALPHAS:
        success, failure = measure(alpha, rng)
        row = (alpha, success, 1 + alpha / 2, failure, alpha)
        rows.append(row)
        print(f"α={alpha:g} | 성공 {success:.2f} (이론 {row[2]:.2f}) | 실패 {failure:.2f} (이론 {row[4]:.2f})")
    write_csv(rows)
    (HERE / "chaining_baseline.svg").write_text(chart(rows), encoding="utf-8")
    print("저장: experiments/chaining_baseline.csv, experiments/chaining_baseline.svg")


if __name__ == "__main__":
    main()
