"""
Analisador de Logs de Servidor (Apache/Nginx)
Stack: stdlib apenas (re, collections, json)
"""
import re, json, random
from collections import Counter
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List

PATTERN = re.compile(
    r'(?P<ip>\d+\.\d+\.\d+\.\d+) - - \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\w+) (?P<path>[^ ]+)[^"]+" (?P<status>\d+) (?P<size>\d+)'
)

@dataclass
class Entry:
    ip: str; time: str; method: str; path: str; status: int; size: int

class LogAnalyzer:
    def __init__(self, path: str):
        self.path = path
        self.entries: List[Entry] = []

    def parse(self):
        with open(self.path, "r", errors="ignore") as f:
            for line in f:
                m = PATTERN.match(line)
                if m:
                    self.entries.append(Entry(m.group("ip"), m.group("time"),
                        m.group("method"), m.group("path"),
                        int(m.group("status")), int(m.group("size"))))
        print(f"✓ {len(self.entries)} entradas parseadas")
        return self

    def report(self) -> dict:
        e = self.entries
        if not e: return {}
        errors = [x for x in e if x.status >= 400]
        return {
            "total_requests": len(e),
            "total_mb": round(sum(x.size for x in e) / 1_048_576, 2),
            "error_rate": f"{len(errors)/len(e)*100:.1f}%",
            "status_codes": dict(Counter(x.status for x in e).most_common(10)),
            "top_ips": dict(Counter(x.ip for x in e).most_common(5)),
            "top_paths": dict(Counter(x.path for x in e).most_common(5)),
        }

    def save(self, out="log_report.json"):
        r = self.report()
        with open(out, "w") as f: json.dump(r, f, indent=2)
        print(f"✓ Relatório: {out}")
        return r

def gen_sample(n=500):
    ips = [f"10.0.{i//10}.{i%255+1}" for i in range(15)]
    paths = ["/", "/api/users", "/api/orders", "/login", "/static/app.js"]
    statuses = [200]*65 + [301]*5 + [404]*20 + [500]*10
    with open("sample.log", "w") as f:
        for _ in range(n):
            f.write(f'{random.choice(ips)} - - [27/Apr/2026:10:00:00 +0000] '
                    f'"GET {random.choice(paths)} HTTP/1.1" {random.choice(statuses)} {random.randint(100,50000)}\n')
    print("sample.log gerado!")

if __name__ == "__main__":
    gen_sample()
    r = LogAnalyzer("sample.log").parse().save()
    print(json.dumps(r, indent=2))
