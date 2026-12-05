from collections import Counter, defaultdict
from itertools import combinations
import random
import time
import pytest

# TODO: Dopasuj import do swojego modułu:
from papers.proportional_rankings.proportional_rankings import (
    get_unique_ballots,
    get_closed_candidate_sets,
    compute_dp_counts_grouped,
)


class DummyBallot:
    def __init__(self, approvals):
        self.approvals = set(approvals)


class DummyProfile:
    def __init__(self, candidates, ballots):
        self.candidates = list(candidates)
        self.ballots = list(ballots)


def make_profile(candidates, ballots_approvals):
    return DummyProfile(
        candidates=candidates,
        ballots=[DummyBallot(app) for app in ballots_approvals],
    )


# =====================================================================
# 1. BRUTEFORCE (sprawdza każdy z 2^n - 1 podzbiorów wyborców osobno)
# =====================================================================
def run_bruteforce(profile, ranking):
    n = len(profile.ballots)
    m = len(profile.candidates)
    all_indices = list(range(n))

    non_empty_subsets = []
    for r in range(1, n + 1):
        non_empty_subsets.extend(combinations(all_indices, r))

    lambdas = {}
    for sub in non_empty_subsets:
        first_app = set(profile.ballots[sub[0]].approvals)
        if not first_app:
            lambdas[sub] = 0
            continue
        common = set(first_app)
        for idx in sub[1:]:
            common &= set(profile.ballots[idx].approvals)
        lambdas[sub] = len(common)

    points = defaultdict(int)
    for k in range(1, m + 1):
        top_k = set(ranking[:k])
        sats_per_voter = [len(set(b.approvals) & top_k) for b in profile.ballots]

        for sub in non_empty_subsets:
            lam = lambdas[sub]
            if lam == 0:
                continue
            s = len(sub)
            jd = min((s * k) // n, lam)
            if jd == 0:
                continue
            avg_sat = sum(sats_per_voter[i] for i in sub) / s
            if avg_sat < jd:
                points[(s / n, avg_sat / jd, k)] += 1

    return dict(points)


# =====================================================================
# 2. NOWY ALGORYTM (DP po zgrupowanych głosach + domknięte przecięcia)
# =====================================================================
def run_new_dp(profile, ranking):
    m = len(profile.candidates)
    n = len(profile.ballots)

    unique_ballots = get_unique_ballots(profile)
    closed_c_sets = get_closed_candidate_sets(unique_ballots)
    c_set_ballots = {
        c_set: [(b_set, mult) for b_set, mult in unique_ballots if c_set.issubset(b_set)]
        for c_set in closed_c_sets
    }
    supersets_map = {
        c_set: [other for other in closed_c_sets if len(other) > len(c_set) and c_set.issubset(other)]
        for c_set in closed_c_sets
    }

    point_counts = defaultdict(int)
    for k in range(1, m + 1):
        top_k = set(ranking[:k])
        exact_dp = {}
        for c_set in closed_c_sets:
            sat_groups = Counter()
            for b_set, mult in c_set_ballots[c_set]:
                sat_groups[len(b_set & top_k)] += mult

            total_counts = compute_dp_counts_grouped(list(sat_groups.items()))
            for sup in supersets_map[c_set]:
                for state, cnt in exact_dp[sup].items():
                    total_counts[state] -= cnt
                    if total_counts[state] == 0:
                        del total_counts[state]
            exact_dp[c_set] = total_counts

            lam = len(c_set)
            for (s, total_sat), count in total_counts.items():
                if count <= 0:
                    continue
                jd = min((s * k) // n, lam)
                if jd == 0:
                    continue
                avg_sat = total_sat / s
                if avg_sat < jd:
                    point_counts[(s / n, avg_sat / jd, k)] += count

    return dict(point_counts)


# =====================================================================
# FUNKCJA PORÓWNUJĄCA I WYŚWIETLAJĄCA SZCZEGÓŁOWY RAPORT
# =====================================================================
def compare_and_print(name, profile, ranking, max_rows=15):
    t0 = time.perf_counter()
    bf_res = run_bruteforce(profile, ranking)
    t_bf = time.perf_counter() - t0

    t0 = time.perf_counter()
    dp_res = run_new_dp(profile, ranking)
    t_dp = time.perf_counter() - t0

    speedup = (t_bf / t_dp) if t_dp > 0 else float("inf")
    all_keys = sorted(set(bf_res.keys()) | set(dp_res.keys()), key=lambda x: (x[2], x[0], x[1]))

    print(f"\n{'=' * 84}")
    print(f"TEST: {name}  |  n={len(profile.ballots)}, m={len(profile.candidates)}, 2^n - 1 = {2**len(profile.ballots) - 1}")
    print(f"{'=' * 84}")
    print(f"  Czas Bruteforce : {t_bf * 1000:8.2f} ms  |  Unikalne punkty: {len(bf_res):4d}  |  Suma count: {sum(bf_res.values())}")
    print(f"  Czas Nowy DP    : {t_dp * 1000:8.2f} ms  |  Unikalne punkty: {len(dp_res):4d}  |  Suma count: {sum(dp_res.values())}")
    print(f"  Przyspieszenie  : {speedup:8.1f}x      |  100% identyczne : {bf_res == dp_res}")
    print(f"{'-' * 84}")
    print(f"  {'k':>2} | {'a (s/n)':>10} | {'y_r':>10} | {'Bruteforce count':>16} | {'Nowy DP count':>14} | Status")
    print(f"{'-' * 84}")

    if not all_keys:
        print("  (Brak naruszeń — obie metody zwróciły 0 punktów)")
    else:
        for key in all_keys[:max_rows]:
            k_val = key[2]
            a_val = key[0]
            yr_val = key[1]
            c_bf = bf_res.get(key, 0)
            c_dp = dp_res.get(key, 0)
            status = "OK" if c_bf == c_dp else "RÓŻNICA!"
            print(f"  {k_val:>2} | {a_val:>10.4f} | {yr_val:>10.4f} | {c_bf:>16} | {c_dp:>14} | {status}")
        if len(all_keys) > max_rows:
            print(f"  ... oraz {len(all_keys) - max_rows} pozostałych identycznych wierszy.")

    assert bf_res == dp_res


# =====================================================================
# ZESTAW TESTÓW PORÓWNAWCZYCH: BRUTEFORCE vs NOWY DP
# =====================================================================

# def test_01_article_example_1():
#     """Example 1 & 2 z artykułu IJCAI-17."""
#     profile = make_profile(
#         ["a", "b", "c"],
#         [{"a"}, {"a", "b"}, {"b"}, {"b", "c"}, {"c"}, {"a", "c"}],
#     )
#     compare_and_print("Example 1 & 2 z artykułu", profile, ["a", "b", "c"])


# def test_02_many_duplicates_in_ballots():
#     """Dużo powtarzających się głosów (sprawdza współczynniki dwumianowe comb(mult, j))."""
#     profile = make_profile(
#         ["a", "b", "c", "d"],
#         [{"a", "b"}] * 5 + [{"b", "c"}] * 4 + [{"c", "d"}] * 3 + [{"d"}] * 2,
#     )
#     compare_and_print("Duplikaty głosów (n=14)", profile, ["d", "a", "b", "c"])


# def test_03_nested_coalitions():
#     """Zagnieżdżone koalicje {a,b,c,d} > {a,b,c} > {a,b} > {a} (test odejmowania nadzbiorów)."""
#     profile = make_profile(
#         ["a", "b", "c", "d", "x"],
#         [
#             {"a", "b", "c", "d"},
#             {"a", "b", "c", "d"},
#             {"a", "b", "c"},
#             {"a", "b", "c"},
#             {"a", "b"},
#             {"a", "b"},
#             {"a"},
#             {"a"},
#             {"x"},
#             {"x"},
#         ],
#     )
#     compare_and_print("Zagnieżdżone koalicje (n=10)", profile, ["x", "a", "b", "c", "d"])


# def test_04_empty_and_full_ballots():
#     """Głosy puste oraz głosy aprobujące wszystkich kandydatów."""
#     profile = make_profile(
#         ["a", "b", "c", "d"],
#         [set(), set(), {"a", "b", "c", "d"}, {"a", "b", "c", "d"}, {"c"}, {"d"}, {"c", "d"}],
#     )
#     compare_and_print("Puste i pełne głosy (n=7)", profile, ["a", "b", "c", "d"])


# def test_05_minority_completely_ignored():
#     """Spójna mniejszość 40% zepchnięta na sam koniec rankingu."""
#     profile = make_profile(
#         ["m1", "m2", "m3", "min1", "min2"],
#         [{"m1", "m2", "m3"}] * 6 + [{"min1", "min2"}] * 4,
#     )
#     compare_and_print("Mniejszość 40% na końcu rankingu (n=10)", profile, ["m1", "m2", "m3", "min1", "min2"])


# def test_06_zero_violations_case():
#     """Przypadek bez żadnych naruszeń — obie metody zwracają pusty wynik."""
#     profile = make_profile(
#         ["a", "b", "c"],
#         [{"a", "b", "c"}] * 8,
#     )
#     compare_and_print("Brak naruszeń (n=8)", profile, ["a", "b", "c"])


# @pytest.mark.parametrize("seed", [10, 20, 30, 40])
# def test_07_random_profiles_n15(seed):
#     """Losowe profile dla n=15 (32 767 podzbiorów na profil) — porównanie 1:1."""
#     rng = random.Random(seed)
#     n = 15
#     m = 6
#     candidates = [f"c{i}" for i in range(m)]
#     ballots = [set(rng.sample(candidates, rng.randint(1, 4))) for _ in range(n)]
#     ranking = list(candidates)
#     rng.shuffle(ranking)

#     profile = make_profile(candidates, ballots)
#     compare_and_print(f"Losowy profil n=15 (seed={seed})", profile, ranking)


# def test_08_heavy_bruteforce_n17():
#     """Większy test graniczny dla bruteforce'a: n=17 (131 071 podzbiorów) z duplikatami."""
#     rng = random.Random(99)
#     n = 17
#     m = 6
#     candidates = [f"c{i}" for i in range(m)]
#     templates = [set(rng.sample(candidates, rng.randint(1, 3))) for _ in range(6)]
#     ballots = [rng.choice(templates) for _ in range(n)]
#     ranking = list(candidates)
#     rng.shuffle(ranking)

#     profile = make_profile(candidates, ballots)
#     compare_and_print("Graniczny test n=17 (131 071 podzbiorów)", profile, ranking)

def test_08_heavy_bruteforce_x():
    """Większy test graniczny dla bruteforce'a: n=17 (131 071 podzbiorów) z duplikatami."""
    rng = random.Random(99)
    n = 25
    m = 15
    candidates = [f"c{i}" for i in range(m)]
    templates = [set(rng.sample(candidates, rng.randint(1, 3))) for _ in range(6)]
    ballots = [rng.choice(templates) for _ in range(n)]
    ranking = list(candidates)
    rng.shuffle(ranking)

    profile = make_profile(candidates, ballots)
    compare_and_print("Graniczny test n=17 (131 071 podzbiorów)", profile, ranking)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])