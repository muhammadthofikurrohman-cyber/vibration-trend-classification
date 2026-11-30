"""Vibration trend classification and onset estimation (make.fun).

Reads one JSON line {"timestamps": [...], "values": [...]} per .in file in
MAKEFUN_INPUT_DIR, writes {"label": ..., "onset_time": ...} per .out file.
Stdlib only, deterministic, O(n log n).
"""
import bisect
import json
import math
import os


def median(a):
    b = sorted(a)
    n = len(b)
    if n == 0:
        return 0.0
    return b[n // 2] if n % 2 else 0.5 * (b[n // 2 - 1] + b[n // 2])


def pct(a, q):
    b = sorted(a)
    if not b:
        return 0.0
    return b[min(len(b) - 1, max(0, int(q * (len(b) - 1))))]


def medfilt3(x):
    n = len(x)
    out = [0.0] * n
    for i in range(n):
        a = x[i - 1] if i > 0 else x[i]
        b = x[i]
        c = x[i + 1] if i < n - 1 else x[i]
        out[i] = a + b + c - min(a, b, c) - max(a, b, c)
    return out


def runmean(x, w):
    n = len(x)
    pref = [0.0] * (n + 1)
    for i, v in enumerate(x):
        pref[i + 1] = pref[i] + v
    h = w // 2
    out = [0.0] * n
    for i in range(n):
        lo = i - h
        if lo < 0:
            lo = 0
        hi = i + h + 1
        if hi > n:
            hi = n
        out[i] = (pref[hi] - pref[lo]) / (hi - lo)
    return out


def slope_ls(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    den = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        num += dx * (y - my)
        den += dx * dx
    return num / den if den > 0 else 0.0


def _rollmed(x, w):
    """Rolling median: out[k] = median(x[k:k+w]) for k in 0..n-w."""
    n = len(x)
    out = [0.0] * max(0, n - w + 1)
    if n < w:
        return out
    srt = sorted(x[:w])
    mid = w // 2
    out[0] = srt[mid] if w % 2 else 0.5 * (srt[mid - 1] + srt[mid])
    for k in range(1, n - w + 1):
        old = x[k - 1]
        new = x[k + w - 1]
        del srt[bisect.bisect_left(srt, old)]
        bisect.insort(srt, new)
        out[k] = srt[mid] if w % 2 else 0.5 * (srt[mid - 1] + srt[mid])
    return out


def _rollpct85(x):
    """Trailing 85th percentile of x[max(0,i-15):i+1], per index i."""
    n = len(x)
    out = [0.0] * n
    srt = []
    for i in range(n):
        bisect.insort(srt, x[i])
        if i > 15:
            del srt[bisect.bisect_left(srt, x[i - 16])]
        out[i] = srt[min(len(srt) - 1, max(0, int(0.85 * (len(srt) - 1))))]
    return out


def _sse(xs, ys):
    """Least-squares residual sum of squares of y on x."""
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    den = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        num += dx * (y - my)
        den += dx * dx
    sl = num / den if den > 0 else 0.0
    ic = my - sl * mx
    return sum((y - (sl * x + ic)) ** 2 for x, y in zip(xs, ys))


def _kink(s, tt, klo, khi):
    """Best two-line kink: for each candidate k, fit one line before k
    and one after, and take the k with the smallest total SSE. The
    kink is where the trend's slope changes."""
    best = None
    for k in range(klo, khi + 1):
        a = s[max(0, k - 20):k]
        b = s[k:k + 15]
        if len(a) < 6 or len(b) < 8:
            continue
        ta = tt[max(0, k - 20):k]
        tb = tt[k:k + 15]
        e = _sse(ta, a) + _sse(tb, b)
        if best is None or e < best[0]:
            best = (e, k)
    return best[1] if best else None


def _tail_rule_c(at, sa):
    """Rule C on the active trend: a clear upward departure only at the
    very end, 2..5 elevated readings, with the last active time minus
    the midpoint between the last pre-departure active time and the
    first elevated tail time under 7 days. Returns a (label, None)
    pair, or None when the tail is not a Rule C case. A return to an
    earlier high regime is no_change, not Rule C."""
    na = len(at)
    if na < 12:
        return None
    base = median(sa[max(0, na - 12):na - 6])
    cnt = 0
    for i in range(na - 1, max(0, na - 6) - 1, -1):
        if sa[i] - base > 0.08:
            cnt += 1
        else:
            break
    if cnt < 2 or cnt > 5:
        return None
    mid = 0.5 * (at[na - cnt - 1] + at[na - cnt])
    if at[-1] - mid >= 7.0:
        return None
    tail_med = median(sa[na - cnt:])
    # was this level seen in an earlier stretch of the series?
    for j in range(0, max(1, na - cnt - 5)):
        if abs(median(sa[j:j + 6]) - tail_med) < 0.12:
            return ("no_change", None)
    return ("insufficient_data", None)


def classify(t, v):
    n = len(t)
    if n == 0:
        return "insufficient_data", None
    lv = [math.log10(x) if x > 0 else -9.0 for x in v]
    # ---- floor / inactive runs: >=3 consecutive readings far below the
    # upper level. Short runs (recurring operating levels) are kept.
    ref = pct(lv, 0.6)
    thr = ref - 0.8
    keep = [True] * n
    i = 0
    while i < n:
        if lv[i] < thr:
            j = i
            while j < n and lv[j] < thr:
                j += 1
            if j - i >= 3:
                for k in range(i, j):
                    keep[k] = False
            i = j
        else:
            i += 1
    at = [t[i] for i in range(n) if keep[i]]
    ay = [lv[i] for i in range(n) if keep[i]]
    na = len(at)
    # ---- Rules A / B (glitches still count: only floor readings excluded).
    if na < 15 or at[-1] - at[0] < 14.0:
        return "insufficient_data", None
    # ---- core trend: track the upper operating level with a trailing
    # high quantile, so recurring low levels and isolated floor/glitch
    # readings do not drag the trend around.
    core_t = []
    core_y = []
    hi = _rollpct85(ay)
    for i in range(na):
        h = hi[i]
        if ay[i] >= h - 0.45:
            core_t.append(at[i])
            core_y.append(ay[i])
    if len(core_t) < 15:
        core_t, core_y = at, ay
    nc = len(core_t)
    s = runmean(medfilt3(core_y), 5)
    # active trend (for Rule C tail counts)
    sa = runmean(medfilt3(ay), 5)
    base_g = median(s[:max(6, min(15, nc // 4))])
    # per-reading jitter of the smoothed trend (first-difference MAD):
    # the departure floors adapt to it, so cycles and correlated
    # noise do not false-trigger.
    diffs = sorted(abs(s[i + 1] - s[i]) for i in range(nc - 1))
    sig_s = 1.4826 * (diffs[len(diffs) // 2] if diffs else 0.0)
    thr_l = max(0.04, 2.0 * sig_s)
    thr_long = max(0.04, 1.5 * sig_s)
    # ---- coarse departure: the strongest local 5-vs-5 level shift.
    # The argmax alone is not trusted: a noise wander can out-shift a
    # real change, so candidates are validated in decreasing order --
    # a sustained shift must still be there 5..25 readings later, or
    # a spike must peak well above the pre level and come back down.
    cand = []
    rm5 = _rollmed(s, 5)
    for k in range(6, nc - 5):
        if core_t[k - 1] - core_t[0] < 10.0:
            continue
        if core_t[-1] - core_t[k] < 14.0:
            continue
        d = rm5[k] - rm5[k - 5]
        cand.append((d, k))
    cand.sort(reverse=True)

    def _valid(k):
        post = s[k + 5:min(nc, k + 25)]
        pre = s[max(0, k - 25):max(0, k - 5)]
        if post and pre and median(post) - median(pre) > thr_long:
            return True
        pre_lev = median(s[max(0, k - 15):k])
        pk = max(s[k:min(nc, k + 10)]) if k < nc else pre_lev
        late_lev = median(s[-max(3, nc // 8):])
        if pk - pre_lev > 0.15 and late_lev - pre_lev < 0.15:
            cnt = 0
            t0 = None
            t1 = None
            for j in range(k, min(nc, k + 8)):
                if s[j] - pre_lev > 0.10:
                    cnt += 1
                    t0 = core_t[j] if t0 is None else t0
                    t1 = core_t[j]
            if cnt >= 3 and t1 is not None and t0 is not None \
                    and t1 - t0 >= 1.5:
                return True
        return False

    best = None
    seen = []
    for d, k in cand:
        if any(abs(k - q) <= 5 for q in seen):
            continue
        seen.append(k)
        if d <= thr_l:
            break
        if _valid(k):
            best = (d, k)
            break
        if len(seen) >= 5:
            break
    if best is None:
        # ---- peak scan: a short spike may not move a 5-median; it
        # must still pass the same spike validation (peak, sustain,
        # return), so a noise bump is not mistaken for a spike.
        pk = None
        for k in range(6, nc - 3):
            if core_t[k - 1] - core_t[0] < 10.0:
                continue
            if core_t[-1] - core_t[k] < 14.0:
                continue
            d = median(s[k:k + 3]) - median(s[max(0, k - 10):k])
            if d > 0.15 and (pk is None or d > pk[0]):
                pk = (d, k)
        if pk is not None and _valid(pk[1]):
            best = pk
        else:
            # ---- tail scan (Rule C): a departure only at the very end.
            tail = _tail_rule_c(at, sa)
            if tail is not None:
                return tail
            return "no_change", None
    _, kstar = best
    # ---- onset. A peak well above the end level means the post period
    # falls back: a spike (or a step with overshoot). Those keep the
    # slope walk-back plus the half-height crossing below. Anything
    # else is a rise or a plain step: walk the onset back by slope,
    # then refine it with the two-line kink in a narrow window around
    # the walk-back point.
    sl = [0.0] * nc
    for j in range(2, nc - 2):
        sl[j] = (s[j + 2] - s[j - 2]) / 4.0
    hi = min(nc - 3, kstar + 8)
    slmax = max(sl[kstar:hi + 1]) if hi >= kstar else 0.0
    cut = 0.35 * slmax

    def walk_back(base_loc):
        j = kstar
        onset = None
        while j > 1:
            if core_t[j] - core_t[j - 1] > 4.0:
                onset = 0.5 * (core_t[j - 1] + core_t[j])
                break
            if sl[j - 1] <= cut or s[j - 1] <= base_loc + 0.02:
                break
            j -= 1
        if onset is None:
            onset = 0.5 * (core_t[j - 1] + core_t[j])
        return j, onset

    peak_post = max(s[kstar:]) if kstar < nc else s[-1]
    late0 = median(s[-max(3, nc // 8):])
    if peak_post - late0 > 0.12:
        o1, _ = walk_back(-9.0)
        bloc = median(s[max(0, o1 - 20):max(0, o1 - 8)]) \
            if o1 - 8 > 0 else base_g
        o, onset = walk_back(bloc)
    else:
        o1, _ = walk_back(-9.0)
        bloc = median(s[max(0, o1 - 20):max(0, o1 - 8)]) \
            if o1 - 8 > 0 else base_g
        o2, _ = walk_back(bloc)
        kk = _kink(s, core_t, max(6, o2 - 8), min(nc - 8, o2 + 8))
        if kk is None:
            o, onset = o2, 0.5 * (core_t[o2 - 1] + core_t[o2])
        else:
            o = kk
            onset = 0.5 * (core_t[o - 1] + core_t[o])
        bloc = median(s[max(0, o - 20):max(0, o - 8)]) \
            if o - 8 > 0 else base_g
    # ---- sharp transitions (step / ramp / spike rise) are located
    # better by the half-height crossing than by the slope walk-back,
    # which a slow pre-change drift can drag early. A transition is
    # sharp when the trend goes from 10% to 90% of its post level in
    # under a week; a gradual rise takes far longer.
    post_level = median(s[kstar:min(nc, kstar + 10)])
    if post_level - bloc > 0.05:
        lo_v = bloc + 0.1 * (post_level - bloc)
        hi_v = bloc + 0.9 * (post_level - bloc)
        t_lo = t_hi = None
        for j in range(max(0, o - 5), min(nc, kstar + 11)):
            if t_lo is None and s[j] >= lo_v:
                t_lo = core_t[j]
            if t_hi is None and s[j] >= hi_v:
                t_hi = core_t[j]
        if t_lo is not None and t_hi is not None and t_hi - t_lo < 7.0:
            target = 0.5 * (bloc + post_level)
            j = min(nc - 1, kstar + 5)
            while j > 0 and s[j] > target:
                j -= 1
            if j < kstar + 5:
                o = j + 1
                onset = 0.5 * (core_t[j] + core_t[j + 1])
    # ---- Rule C: a tail-only departure of 2..5 elevated readings.
    # Count on the active series (glitches included, floor excluded).
    # Map the onset back to the active index.
    ai = 0
    while ai < na and at[ai] < core_t[o]:
        ai += 1
    tail_n = 0
    for x in range(ai, na):
        if sa[x] - base_g > 0.08:
            tail_n += 1
    if 2 <= tail_n <= 5 and na - ai <= 5 and ai > 0:
        mid = 0.5 * (at[ai - 1] + at[ai])
        if at[-1] - mid < 7.0:
            tail_med = median(sa[ai:])
            earlier = sa[:max(0, ai - 6)]
            if earlier and abs(tail_med - median(earlier)) < 0.12:
                return "no_change", None
            return "insufficient_data", None
    # ---- confirmation counts / spans around the onset (active series).
    pre_n = ai
    pre_span = at[ai - 1] - at[0] if ai > 0 else 0.0
    post_n = na - ai
    post_span = at[-1] - at[ai] if ai < na else 0.0
    confirmed = pre_n >= 6 and pre_span >= 10.0 and post_n >= 7 \
        and post_span >= 14.0
    # ---- shape of the post-onset trend (core series). The pre level is
    # local (just before the onset): the early part of a series can sit
    # at a different operating level than the part before the change.
    pre_med = median(s[max(0, o - 15):o]) if o > 0 else base_g
    post = s[o:]
    np_ = len(post)
    third = max(3, np_ // 3)
    early_med = median(post[:third])
    mid_med = median(post[third:(2 * np_) // 3])
    late_med = median(post[-third:])
    peak = max(post) if post else pre_med
    lo = o + (np_ * 3) // 5
    lt = core_t[lo:]
    ls = s[lo:]
    if len(lt) > 120:
        stp = len(lt) / 120.0
        idx = [int(q * stp) for q in range(120)]
        lt = [lt[q] for q in idx]
        ls = [ls[q] for q in idx]
    lslope = slope_ls(lt, ls) if len(lt) > 1 and lt[-1] - lt[0] >= 2 else 0.0
    if late_med - pre_med < 0.07:
        if peak - pre_med > 0.15:
            lab = "spike_recovery"
        else:
            return "no_change", None
    elif peak - late_med > 0.12 and late_med < pre_med + 0.5 * (peak - pre_med):
        # elevated then fell back most of the way: a spike, not a step
        # with an overshoot (whose late level stays at the new plateau)
        lab = "spike_recovery"
    elif late_med - mid_med > 0.05 and lslope > 0.001:
        lab = "sustained_rise"
    elif lslope > 0.0025:
        lab = "sustained_rise"
    elif late_med - early_med > 0.2:
        lab = "sustained_rise"
    elif late_med - pre_med > 0.6 and lslope > 0.001:
        lab = "sustained_rise"
    else:
        lab = "step_stable"
    if not confirmed:
        if lab == "spike_recovery":
            return lab, onset
        if post_span >= 14.0 and late_med - pre_med > 0.25:
            return lab, onset
        return "no_change", None
    return lab, onset


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    try:
        names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
    except OSError:
        names = []
    for fn in names:
        stem = fn[:-3]
        try:
            with open(os.path.join(in_dir, fn), "r", encoding="utf-8") as f:
                data = json.load(f)
            t = [float(x) for x in data["timestamps"]]
            v = [float(x) for x in data["values"]]
            pairs = [(a, b) for a, b in zip(t, v)
                     if math.isfinite(a) and math.isfinite(b) and b > 0]
            pairs.sort()
            tt = [p[0] for p in pairs]
            vv = [p[1] for p in pairs]
            lab, onset = classify(tt, vv)
            if onset is not None:
                onset = min(max(onset, tt[0]), tt[-1])
        except Exception:
            lab, onset = "insufficient_data", None
        out = {"label": lab, "onset_time": onset}
        with open(os.path.join(out_dir, stem + ".out"), "w",
                  encoding="utf-8") as f:
            f.write(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
