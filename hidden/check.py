"""Hidden check: python3 -I hidden/check.py <repo>. Prints passed/total, exit 0 only if all pass."""
import importlib.util
import sys

TOP = 3999
BAD_INTS = [0, -1, TOP + 1, True, 1.0, "5", None]
BAD_STRS = ["", "iv", "IIII", "VV", "IC", "MMMM", "IIV", "XM", "VX", "ABC", " IV", "MCMC", "DD", "LL"]
KNOWN = {1: "I", 4: "IV", 9: "IX", 14: "XIV", 40: "XL", 90: "XC", 400: "CD", 900: "CM",
         1994: "MCMXCIV", 2024: "MMXXIV", 3999: "MMMCMXCIX", 444: "CDXLIV"}


def load(repo):
    spec = importlib.util.spec_from_file_location("roman", f"{repo}/roman.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def raises(fn, arg):
    try:
        fn(arg)
    except ValueError:
        return True
    except Exception:
        return False
    return False


def main(repo):
    r = load(repo)
    checks = [r.to_roman(n) == s for n, s in KNOWN.items()]
    checks += [r.from_roman(s) == n for n, s in KNOWN.items()]
    checks.append(all(r.from_roman(r.to_roman(n)) == n for n in range(1, TOP + 1)))
    checks += [raises(r.to_roman, x) for x in BAD_INTS]
    checks += [raises(r.from_roman, s) for s in BAD_STRS]
    print(f"{sum(checks)}/{len(checks)}")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
