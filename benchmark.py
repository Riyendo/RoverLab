"""Run six deterministic missions and report CSV."""

from engine import Mission, SCENES


def rows():
    yield "layout,policy,coverage_pct,distance_m,coverage_at_40m_pct"
    for i, name in enumerate(SCENES):
        for nearest, policy in enumerate(("Gain", "Nearest")):
            m = Mission(i, bool(nearest))
            early = ""
            while m.step():
                if m.distance == 40:
                    early = f"{m.coverage:.2f}"
                if len(m.track) >= 2000:
                    raise RuntimeError("Step budget exceeded")
            yield f"{name},{policy},{m.coverage:.2f},{m.distance:g},{early}"


if __name__ == "__main__":
    print(*rows(), sep="\n")
