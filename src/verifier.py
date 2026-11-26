import hashlib
import json
import sys
from decimal import Decimal


def verify_telemetry_batch(frames: list[dict[str, int]]) -> dict[str, object]:
    valid_count = 0
    total_mass_kg = Decimal(0)
    for f in frames:
        tick = int(f["mission_tick"])
        dv = int(f["delta_v_mm_s"])
        mass = int(f["mass_grams"])
        chk = int(f["checksum"])
        expected = (
            (((tick ^ (tick >> 32)) & 0xFFFFFFFF) * 2654435761 & 0xFFFFFFFF)
            ^ ((((dv & 0xFFFFFFFFFFFFFFFF) ^ ((dv & 0xFFFFFFFFFFFFFFFF) >> 32)) & 0xFFFFFFFF) * 2246822519 & 0xFFFFFFFF)
            ^ ((mass ^ (mass >> 32)) & 0xFFFFFFFF)
        )
        if mass > 0 and chk == expected:
            valid_count += 1
            total_mass_kg += Decimal(mass).scaleb(-3)

    status = "PASS" if valid_count == len(frames) and len(frames) > 0 else "BLOCK"
    payload = {"status": status, "frames_verified": valid_count, "total_mass_kg": str(total_mass_kg)}
    payload["sha256"] = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return payload


if __name__ == "__main__":
    sample = [{"mission_tick": 1, "delta_v_mm_s": 4200, "mass_grams": 1250000, "checksum": 2654435761 ^ ((4200 * 2246822519) & 0xFFFFFFFF) ^ 1250000}]
    res = verify_telemetry_batch(sample)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
