const assert = require("node:assert/strict");
const { Mission, footprint, dirs, safe } = require("./engine");
console.log("layout,policy,coverage_pct,distance_m,coverage_at_40m_pct");
for (const id of [0, 1, 2])
  for (const nearest of [false, true]) {
    const robot = new Mission(id, nearest);
    let early;
    while (robot.route.length) {
      const p = robot.route[0];
      assert(dirs.includes(p - robot.p));
      assert(safe(robot.map, p));
      assert(footprint.every((d) => robot.truth[p + d] === 0));
      robot.step();
      if (robot.track.length === 161) early = robot.coverage();
      assert(robot.track.length < 2000);
    }
    robot.map.forEach((v, i) => assert(!v || v === 1 + robot.truth[i]));
    console.log(
      [
        ["Warehouse", "Office", "Switchbacks"][id],
        nearest ? "Nearest" : "Gain",
        robot.coverage().toFixed(2),
        (robot.track.length - 1) / 4,
        early?.toFixed(2),
      ].join(","),
    );
    assert(robot.coverage() > 95);
  }
