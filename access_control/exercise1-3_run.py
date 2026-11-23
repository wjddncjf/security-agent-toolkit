from datetime import datetime
from policy import evaluate_access
from exception_policy import EXCEPTIONS

TODAY_LOG = [
    ("09:10", "seoyeon", "SETTLE", "QUERY"),
    ("10:00", "dami", "SALES", "QUERY"),
    ("11:40", "gaeun", "SETTLE", "QUERY"),
    ("12:30", "gaeun", "SETTLE", "QUERY"),
    ("13:00", "junho", "SETTLE", "QUERY"),
    ("14:00", "batch-night", "SALES", "QUERY"),
    ("15:00", "junho", "SALES", "CHANGE"),
    ("16:20", "seoyeon", "SETTLE", "QUERY"),
    ("18:05", "seoyeon", "SETTLE", "QUERY"),
]

counts = {}
used = {}

for time, user, resource, action in TODAY_LOG:
    now = datetime.strptime("2026-10-22 " + time, "%Y-%m-%d %H:%M")

    is_allowed, reason = evaluate_access(user, resource, action, now)

    print(time, user, resource, action, "->", is_allowed, reason)

    if is_allowed and reason == "역할 권한":
        count_key = "역할로 허용"
        old_count = counts.get(count_key, 0)
        counts[count_key] = old_count + 1

    elif is_allowed:
        count_key = "예외로 허용"
        old_count = counts.get(count_key, 0)
        counts[count_key] = old_count + 1

        old_count = used.get(reason, 0)
        used[reason] = old_count + 1

    else:
        count_key = "거부"
        old_count = counts.get(count_key, 0)
        counts[count_key] = old_count + 1

        if reason == "권한 없음":
            permission = resource + ":" + action

            for exception in EXCEPTIONS:
                if exception["user"] == user and exception["permission"] == permission:
                    print(
                        "[만료 뒤 시도]",
                        time, user, resource, action,
                        "-> 만료된 예외",
                        exception["id"],
                        exception["expires"]
                    )

print(counts)
print("예외 사용", used)
