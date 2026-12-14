
import os
import json
import argparse
import urllib.request

parser = argparse.ArgumentParser()

parser.add_argument("--source", required=True)
parser.add_argument("--base-url", required=True)
parser.add_argument("--report", required=True)

args = parser.parse_args()

score = 0
results = []

def add_result(name, passed, points):
    global score

    earned = points if passed else 0
    score += earned

    results.append({
        "test": name,
        "status": "PASS" if passed else "FAIL",
        "earned": earned,
        "maximum": points
    })

def check_file(filename):
    return os.path.isfile(
        os.path.join(args.source, filename)
    )

def test_endpoint(path, expected_value=None):
    try:
        request = urllib.request.Request(
            args.base_url.rstrip("/") + path
        )

        with urllib.request.urlopen(
            request, timeout=5
        ) as response:

            data = json.loads(
                response.read().decode()
            )

            if response.status != 200:
                return False

            if expected_value:
                return expected_value(data)

            return True

    except Exception:
        return False


# Static code evaluation: 30 points

add_result(
    "Application source file",
    check_file("app.py"),
    15
)

add_result(
    "Requirements file",
    check_file("requirements.txt"),
    15
)


# Live application testing: 70 points

add_result(
    "Home endpoint",
    test_endpoint(
        "/",
        lambda d: d.get("status") == "running"
    ),
    10
)

add_result(
    "Health endpoint",
    test_endpoint(
        "/health",
        lambda d: d.get("status") == "healthy"
    ),
    25
)

add_result(
    "Status API",
    test_endpoint(
        "/api/status",
        lambda d: d.get("status") == "success"
    ),
    20
)

add_result(
    "Login endpoint",
    test_endpoint(
        "/login",
        lambda d: d.get("status") == "success"
    ),
    15
)


# Final score

decision = "APPROVED" if score >= 70 else "REJECTED"

report = {
    "total_score": score,
    "maximum_score": 100,
    "decision": decision,
    "tests": results
}

report_dir = os.path.dirname(
    os.path.abspath(args.report)
)

os.makedirs(report_dir, exist_ok=True)

with open(args.report, "w") as file:
    json.dump(report, file, indent=4)

print("\n========== EVALUATION REPORT ==========")

for result in results:
    print(
        result["test"],
        result["status"],
        f'{result["earned"]}/{result["maximum"]}'
    )

print("---------------------------------------")
print("TOTAL SCORE:", score, "/ 100")
print("DECISION:", decision)
print("=======================================")

