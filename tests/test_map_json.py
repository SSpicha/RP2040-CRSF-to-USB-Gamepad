"""Host-side batch map command checks."""
from __future__ import annotations


def _read_int_from_json(json: str, key: str, start: int):
    key_quoted = f'"{key}"'
    key_pos = json.find(key_quoted, start)
    if key_pos < 0:
        return None, None, None
    colon = json.find(':', key_pos + len(key_quoted))
    if colon < 0:
        return None, None, None
    num_start = colon + 1
    while num_start < len(json) and json[num_start] in (' ', '\t'):
        num_start += 1
    num_end = num_start
    negative = False
    if num_end < len(json) and json[num_end] == '-':
        negative = True
        num_end += 1
    while num_end < len(json) and '0' <= json[num_end] <= '9':
        num_end += 1
    if num_end == num_start:
        return None, None, None
    value = int(json[num_start:num_end])
    if negative:
        value = -value
    return value, num_end, None


def parse_map_json(json: str):
    axes = [0] * 6
    buttons = [0] * 16
    thresholds = [1500] * 16
    mins = [172] * 6
    maxs = [1811] * 6
    invs = [0] * 6
    # Order-independent: every quoted key is looked up from the start.
    for i in range(6):
        v, _, _ = _read_int_from_json(json, f'a{i}', 0)
        if v is None or v < 0 or v >= 16:
            return None
        axes[i] = v
    for i in range(16):
        b, _, _ = _read_int_from_json(json, f'b{i}', 0)
        if b is None or b < 0 or b >= 16:
            return None
        buttons[i] = b
    for i in range(16):
        t, _, _ = _read_int_from_json(json, f't{i}', 0)
        if t is None:
            thresholds[i] = 1500
            continue
        if t < 900 or t > 1900:
            return None
        thresholds[i] = t
    for i in range(6):
        m, _, _ = _read_int_from_json(json, f'min{i}', 0)
        if m is None:
            mins[i] = 172
            continue
        if m < 0 or m > 3000:
            return None
        mins[i] = m
    for i in range(6):
        x, _, _ = _read_int_from_json(json, f'max{i}', 0)
        if x is None:
            maxs[i] = 1811
            continue
        if x < 0 or x > 3000:
            return None
        maxs[i] = x
    for i in range(6):
        v, _, _ = _read_int_from_json(json, f'inv{i}', 0)
        if v is None:
            invs[i] = 0
            continue
        invs[i] = 1 if v else 0
    return axes, buttons, thresholds, mins, maxs, invs


def run() -> int:
    failures = []

    payload = '{"a0":0,"a1":1,"a2":5,"a3":4,"a4":3,"a5":2,"b0":6,"b1":7,"b2":8,"b3":9,"b4":10,"b5":11,"b6":12,"b7":13,"b8":14,"b9":15,"b10":0,"b11":1,"b12":2,"b13":3,"b14":4,"b15":5,"t0":1500,"t15":1700}'
    parsed = parse_map_json(payload)
    if parsed is None:
        failures.append("valid map json failed to parse")
    else:
        axes, buttons, thresholds, mins, maxs, invs = parsed
        if axes != [0, 1, 5, 4, 3, 2] or buttons != [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0, 1, 2, 3, 4, 5]:
            failures.append("valid map parsing produced wrong mapping")
        if thresholds[0] != 1500 or thresholds[15] != 1700:
            failures.append("valid map parsing produced wrong thresholds")
        if mins != [172]*6 or maxs != [1811]*6 or invs != [0]*6:
            failures.append("defaults for missing calibration mins/maxs/invs failed")

    # test with custom calibration
    payload_cal = '{"a0":0,"a1":1,"a2":5,"a3":4,"a4":3,"a5":2,"b0":6,"b1":7,"b2":8,"b3":9,"b4":10,"b5":11,"b6":12,"b7":13,"b8":14,"b9":15,"b10":0,"b11":1,"b12":2,"b13":3,"b14":4,"b15":5,"t0":1500,"t15":1700,"min0":200,"max0":1800,"inv0":1}'
    parsed_cal = parse_map_json(payload_cal)
    if parsed_cal is None:
        failures.append("valid map with calibration json failed to parse")
    else:
        axes, buttons, thresholds, mins, maxs, invs = parsed_cal
        if mins[0] != 200 or maxs[0] != 1800 or invs[0] != 1:
            failures.append("calibration parameters parsing failed")
        if mins[1] != 172 or maxs[1] != 1811 or invs[1] != 0:
            failures.append("calibration parameters default fell back incorrectly for other axes")

    # Rust-release companion payload order (a_i, min_i, max_i, inv_i per axis,
    # then b_i, t_i per button) must apply thresholds/calibration/invert too.
    companion = '{"a0":2,"min0":205,"max0":1795,"inv0":1,"a1":1,"min1":172,"max1":1811,"inv1":0,' \
                '"a2":0,"min2":172,"max2":1811,"inv2":0,"a3":3,"min3":172,"max3":1811,"inv3":0,' \
                '"a4":4,"min4":172,"max4":1811,"inv4":0,"a5":5,"min5":172,"max5":1811,"inv5":0,' \
                '"b0":15,"t0":1650,"b1":7,"t1":1500,"b2":8,"t2":1500,"b3":9,"t3":1500,' \
                '"b4":10,"t4":1500,"b5":11,"t5":1500,"b6":12,"t6":1500,"b7":13,"t7":1500,' \
                '"b8":14,"t8":1500,"b9":15,"t9":1500,"b10":6,"t10":1500,"b11":7,"t11":1500,' \
                '"b12":8,"t12":1500,"b13":9,"t13":1500,"b14":10,"t14":1500,"b15":11,"t15":1700}'
    parsed_companion = parse_map_json(companion)
    if parsed_companion is None:
        failures.append("companion-order map json failed to parse")
    else:
        axes, buttons, thresholds, mins, maxs, invs = parsed_companion
        if axes != [2, 1, 0, 3, 4, 5] or buttons[:2] != [15, 7] or buttons[15] != 11:
            failures.append("companion-order mapping mismatch")
        if thresholds[0] != 1650 or thresholds[15] != 1700 or thresholds[1] != 1500:
            failures.append("companion-order thresholds not parsed")
        if mins[0] != 205 or maxs[0] != 1795 or invs[0] != 1:
            failures.append("companion-order calibration not parsed")
        if mins[1] != 172 or maxs[1] != 1811 or invs[1] != 0:
            failures.append("companion-order calibration defaults wrong")

    if parse_map_json('{"a0":0}') is not None:
        failures.append("partial map json should fail")
    if parse_map_json('{"a0":20}') is not None:
        failures.append("invalid axis value should fail")  # out of 0-15
    if parse_map_json('{"a0":0,"b0":16}') is not None:
        failures.append("invalid button value should fail")
    if parse_map_json('{"a0":0,"b0":0,"t0":500}') is not None:
        failures.append("invalid threshold value should fail")

    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1
    print("ok: batch map command behavior verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
