
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


BASE_URL = "http://localhost:8080"

OUTPUT_DIR = (
        Path(__file__).resolve().parent.parent
        / "output"
        / "evaluation"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

USER_ID = 1
LIMIT = 8

WARMUP_REQUESTS = 5
TOTAL_REQUESTS = 50


APIS = [
    {
        "name": "Original Recommendations",
        "endpoint": (
            f"/api/recommendations/users/"
            f"{USER_ID}?limit={LIMIT}"
        ),
        "method": "GET",
        "body": None
    },
    {
        "name": "Adaptive Recommendations",
        "endpoint": (
            f"/api/adaptive/users/"
            f"{USER_ID}?limit={LIMIT}"
        ),
        "method": "GET",
        "body": None
    },
    {
        "name": "Shopping Assistant",
        "endpoint": "/api/assistant/search",
        "method": "POST",
        "body": {
            "query": (
                "Wireless headphones for running "
                "and exercising"
            ),
            "maxBudget": 100,
            "limit": LIMIT
        }
    }
]


def call_api(api):

    body = None

    if api["body"] is not None:
        body = json.dumps(
            api["body"]
        ).encode("utf-8")

    request = Request(
        BASE_URL + api["endpoint"],
        data=body,
        headers={
            "Content-Type": "application/json"
        },
        method=api["method"]
    )

    start = time.perf_counter()

    with urlopen(request, timeout=60) as response:

        raw = response.read()

        elapsed = (
                          time.perf_counter() - start
                  ) * 1000

        status = response.status

    data = json.loads(raw)

    if not isinstance(data, list):
        raise ValueError(
            "Expected a list of recommendations"
        )

    return elapsed, status, len(data)


all_requests = []
summaries = []


for api in APIS:

    print("\n" + "=" * 55)
    print(api["name"])
    print("=" * 55)

    print("Warming up API...")

    for i in range(WARMUP_REQUESTS):

        try:
            call_api(api)

        except Exception as error:

            print("Warmup failed:", error)

    print("\nStarting benchmark...")

    response_times = []
    result_counts = []
    failures = 0

    for i in range(TOTAL_REQUESTS):

        try:

            elapsed, status, count = call_api(api)

            response_times.append(elapsed)
            result_counts.append(count)

            all_requests.append({
                "api": api["name"],
                "request": i + 1,
                "responseTimeMs": elapsed,
                "status": status,
                "productsReturned": count,
                "success": True,
                "error": ""
            })

            print(
                f"Request {i + 1}: "
                f"{elapsed:.2f} ms | "
                f"{count} products"
            )

        except Exception as error:

            failures += 1

            all_requests.append({
                "api": api["name"],
                "request": i + 1,
                "responseTimeMs": None,
                "status": getattr(error, "code", None),
                "productsReturned": 0,
                "success": False,
                "error": str(error)
            })

            print(
                f"Request {i + 1} failed: {error}"
            )

    successful = len(response_times)

    summary = {
        "api": api["name"],
        "totalRequests": TOTAL_REQUESTS,
        "successfulRequests": successful,
        "failedRequests": failures,
        "successRate": (
                successful / TOTAL_REQUESTS * 100
        ),
        "averageMs": (
            float(np.mean(response_times))
            if successful else None
        ),
        "minimumMs": (
            float(np.min(response_times))
            if successful else None
        ),
        "maximumMs": (
            float(np.max(response_times))
            if successful else None
        ),
        "medianMs": (
            float(np.median(response_times))
            if successful else None
        ),
        "p95Ms": (
            float(np.percentile(response_times, 95))
            if successful else None
        ),
        "averageProductsReturned": (
            float(np.mean(result_counts))
            if successful else None
        )
    }

    summaries.append(summary)


# Save detailed request results

requests_df = pd.DataFrame(all_requests)

requests_df.to_csv(
    OUTPUT_DIR / "benchmark_requests.csv",
    index=False
)


# Save summary results

summary_df = pd.DataFrame(summaries)

summary_df.to_csv(
    OUTPUT_DIR / "benchmark_summary.csv",
    index=False
)

with open(
        OUTPUT_DIR / "benchmark_summary.json",
        "w",
        encoding="utf-8"
) as file:

    json.dump(summaries, file, indent=2)


print("\n===== FINAL BENCHMARK RESULTS =====")

print(
    summary_df.round(2).to_string(index=False)
)


# Generate response time comparison chart

chart_df = summary_df.dropna(
    subset=["averageMs", "p95Ms"]
)

if not chart_df.empty:

    x = np.arange(len(chart_df))

    width = 0.35

    plt.figure(figsize=(11, 6))

    plt.bar(
        x - width / 2,
        chart_df["averageMs"],
        width,
        label="Average latency"
    )

    plt.bar(
        x + width / 2,
        chart_df["p95Ms"],
        width,
        label="P95 latency"
    )

    plt.xticks(
        x,
        chart_df["api"],
        rotation=10
    )

    plt.ylabel("Response time (ms)")

    plt.title(
        "ShopSphere Recommendation API Performance"
    )

    plt.legend()
    plt.grid(axis="y", alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "response_time_comparison.png",
        dpi=200
    )

    plt.close()


print("\nAll benchmark results saved to:")

print(OUTPUT_DIR)
