"""Compare read routes using explicit, hypothetical rates in decimal units."""

import argparse
import json
import math
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Scenario:
    pb: float = 100
    files: int = 1_000_000_000
    reuse_read_pb: float = 0
    reuse_requests: int = 0
    manifest_gb: float = 106
    manifest_requests: int = 1
    disk_gbs: float = 20
    link_gbps: float = 80
    cpu_gbs: float = 10
    gpu_gbs: float = 40
    device_gbs: float = 25
    requests_s: float = 10_000
    validate_gbs: float = 1
    cpu_usd_h: float = 2
    gpu_usd_h: float = 6
    egress_usd_gb: float = 0.02
    ingress_usd_gb: float = 0
    retrieval_usd_gb: float = 0
    usd_million_requests: float = 0.40
    publication_usd: float = 0

    def __post_init__(self):
        for name, value in asdict(self).items():
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError(name)
            if name in ("files", "reuse_requests", "manifest_requests") and type(value) is not int:
                raise ValueError(name)
            if name.endswith(("_gbs", "_gbps", "_s")) and not value:
                raise ValueError(name)
        if self.reuse_read_pb > self.pb or (self.reuse_read_pb and not self.reuse_requests):
            raise ValueError("Check the bytes and requests for the independent read.")
        if (self.pb and not self.files) or not self.manifest_gb or not self.manifest_requests:
            raise ValueError("Supply file count and manifest size and request count.")


def estimate(s, remote, gpu, reuse):
    """One pipelined data read followed by one manifest transfer and validation."""
    gb = (s.reuse_read_pb if reuse else s.pb) * 1e6
    calls = s.reuse_requests if reuse else s.files
    stages = {
        "storage": gb / s.disk_gbs,
        "requests": calls / s.requests_s,
        "gpu" if gpu else "cpu": gb / (s.gpu_gbs if gpu else s.cpu_gbs),
    }
    if remote:
        stages["link"] = gb * 8 / s.link_gbps
    if gpu:
        stages["device"] = gb / s.device_gbs
    seconds = max(stages.values())
    manifest_s = max(s.manifest_gb * 8 / s.link_gbps, s.manifest_gb / s.validate_gbs,
                     s.manifest_requests / s.requests_s)
    moved = (gb if remote else 0) + s.manifest_gb
    costs = {
        "read_compute": seconds / 3600 * (s.gpu_usd_h if gpu else s.cpu_usd_h),
        "manifest_compute": manifest_s / 3600 * s.cpu_usd_h,
        "requests": (calls + s.manifest_requests) / 1e6 * s.usd_million_requests,
        "retrieval": gb * s.retrieval_usd_gb,
        "egress": moved * s.egress_usd_gb,
        "ingress": moved * s.ingress_usd_gb,
        "publication": s.publication_usd,
    }
    total = sum(costs.values())
    return {
        "read_gb": gb, "transfer_gb": moved, "read_seconds": seconds,
        "bottlenecks": [k for k, t in stages.items() if t == seconds and seconds],
        "manifest_seconds": manifest_s, "elapsed_hours": (seconds + manifest_s) / 3600,
        "usd": costs, "total_usd": total,
        "usd_per_snapshot_tb": total / (s.pb * 1000) if s.pb else None,
        "usd_per_million_files": total * 1e6 / s.files if s.files else None,
    }


def compare(s):
    return {
        f"{source}-{route}-{device}": estimate(s, route == "remote", device == "gpu", source == "reuse")
        for source in ("full", "reuse")
        for route in ("local", "remote")
        for device in ("cpu", "gpu")
        if source == "full" or s.reuse_requests or (route, device) == ("local", "cpu")
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=argparse.FileType("r", encoding="utf-8"),
                        help="JSON object overriding the example assumptions")
    args = parser.parse_args()
    scenario = Scenario(**json.load(args.config)) if args.config else Scenario()
    print(json.dumps({"assumptions": asdict(scenario), "routes": compare(scenario)},
                     indent=2, allow_nan=False))
