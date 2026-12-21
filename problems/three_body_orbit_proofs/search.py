"""Pick run parameters for each free-fall orbit and record the ones verify.py certifies.

Run from the repo root:
    uv run python problems/three_body_orbit_proofs/search.py NAME [NAME ...] [--out PATH]
    uv run python problems/three_body_orbit_proofs/search.py all --out result.json

For each named seed it tries the parameter presets in order (precision, Taylor orders, box
radii, and for the brake test at T/2 the three velocity components) and keeps the first that
verify.py's certify() accepts. Seeds listed in SYMMETRY use the reflection test at T/4
instead of the brake test at T/2 (verify.py's docstring and RESULT.md state the lemma).
Seeds that no preset certifies are reported and left out of the output.
Runs the seeds in parallel processes. The seeds are copied from Hristov, Hristova,
Dmitrašinović and Tanikawa, arXiv:2308.16159, Tables 1 and 2 (35 significant digits).
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("three_body_verify", HERE / "verify.py")
verify = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verify)

# name: (x, y, T, where it comes from)
SEEDS = {
    "selfdual_1": (
        "0.26853656879186094505164950733431843e-2",
        "0.42051392341346323788698432377477461e0",
        "0.17803915330283836111234811629291376e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 1 (control: certified by Takimoto 2026 as Euler row 1)",
    ),
    "table1_ic2": (
        "0.20815094099721241496659892075009882e-4",
        "0.18872009777437048186293267026882646e0",
        "0.13906231911063024951694149536454744e1",
        "arXiv:2308.16159 Table 1, i.c. 2 (same orbit as i.c. 1)",
    ),
    "table1_ic4": (
        "0.61578935253763924971145321654327012e-3",
        "0.64969497713782767052402395395661754e-1",
        "0.14078864983457596220282927174180473e1",
        "arXiv:2308.16159 Table 1, i.c. 4 (same orbit as i.c. 3)",
    ),
    "selfdual_4": (
        "0.19608584373815407759186511872283212e0",
        "0.12660087703751815111408497535170496e0",
        "0.19217736055334080320628254532331719e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 4",
    ),
    "selfdual_5": (
        "0.21274288450316301296609635701735616e0",
        "0.17736655380296837596730716436202892e0",
        "0.19915034464414970230624542166422446e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 5",
    ),
    "selfdual_6": (
        "0.18896979078998075365597202763735798e0",
        "0.10009595939299847925976966044966423e0",
        "0.18986434607202684769707963605898842e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 6",
    ),
    "selfdual_7": (
        "0.15490107430442084270412195964824131e0",
        "0.64608703728749114087928822042577474e0",
        "0.47578526770531448171326235767256789e1",
        "arXiv:2308.16159 Table 2, self-dual orbit 7",
    ),
    "sol_10": (
        "0.11920380822489630525225357153043291744711014520928753410562282868418566575915761e-2",
        "0.31203404730450286386088703869590159290764900330014128051804211336920306821541891e0",
        "0.20828850119474765314051330036551128311673342599394605741327501099971214785323538e1",
        "arXiv:2308.16159 sol_80.txt row 10 (same orbit as row 11)",
    ),
    "sol_12": (
        "0.10113655432719647587475848922633013278828096584010428176164776234746369907874794e-2",
        "0.31115030607848101563990182786120589502030730736643273441119443301615155887445713e0",
        "0.20814373935141387575567805829640967849005108880469483248063821180166744987314437e1",
        "arXiv:2308.16159 sol_80.txt row 12 (same orbit as row 13)",
    ),
    "sol_15": (
        "0.34660020617049181169839829636393202129617912509755199881663345135449609533211247e-2",
        "0.19096947523868273608878292772769918203684859042160344837934290812465800435823412e0",
        "0.19400186434700712471056008817557396894918963220639817064965505903316388514302555e1",
        "arXiv:2308.16159 sol_80.txt row 15 (same orbit as row 14)",
    ),
    "sol_17": (
        "0.25745286001536340842615521129700856402769196123832468833008932122314604644960584e-1",
        "0.33483586189281477326220451054628133475614363548200458640154133753804488296173772e0",
        "0.22232297669029611983911904709171111895106953700539877806511470438533443930958568e1",
        "arXiv:2308.16159 sol_80.txt row 17 (same orbit as row 16)",
    ),
    "sol_19": (
        "0.20706715448515975223234692754938183644015895013591855441514504016308692920259302e-1",
        "0.31335503608590291448747503630219876466117861941354514841200899167116066415810667e0",
        "0.2174096926387179579533945504809132861709480704409315574356268759630355594852581e1",
        "arXiv:2308.16159 sol_80.txt row 19 (same orbit as row 18)",
    ),
    "selfdual_14": (
        "0.18467293553818342183342846652846145605784280941141330800021351713804098217718865e0",
        "0.57537407740739149143290858259986554170725739900459067822872673554912645497110879e0",
        "0.51586391029210441609113283818361716514004973834748425332263475006496873142312777e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 14",
    ),
    "selfdual_15": (
        "0.45390280229228905829052868084839085507017275468994750414080104237529458152100773e-2",
        "0.71424419267634721906897442200414638948713994288833644521171902755124728981335294e0",
        "0.6229116974469051188909246735223174530683920359359583749312379856682060438712631e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 15",
    ),
    "selfdual_23": (
        "0.42748982312219212620910573152911904018658577787246281501579605422735888443310151e-2",
        "0.66915394496405774560979593723771005083051205494119153932670352784670709665115148e0",
        "0.66211304254419106944575698827125253277809658799252951305476290480701866310293634e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 23",
    ),
    "selfdual_24": (
        "0.30896930080886846260162905908880814005601635087259375780747785810703391944871151e0",
        "0.42367276918219153614504577646070969686321716906467475132442001520918915844289177e0",
        "0.48914942162439230999063792869004062073219091219890637636124057158323438201309514e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 24",
    ),
    "selfdual_29": (
        "0.39085244055106547811283419081538857654021970738328317372116296657064831725416246e-2",
        "0.6403324120162729479448832163766879859682216689380922050262614749100665810215816e0",
        "0.70538691406084320645628753735255237012651617735330188777293777168394835471431921e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 29",
    ),
    "selfdual_33": (
        "0.31944518177602355061395930670855742233943320989354835848844763188134751886491177e0",
        "0.41685018835692024480688207738763220090987699854766089898915965975736063058491345e0",
        "0.5306401044198511594563736707156305079114598726263691961226756654088951756787441e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 33",
    ),
    "selfdual_43": (
        "0.36057501383447364314624969708971776909545628437387456948563273619331871135061462e-2",
        "0.61993606522134892438402489224927661264851870120528146427193208387596635400104175e0",
        "0.75028490601544064541571537628956914397065129839168838926246519861640083359882055e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 43",
    ),
    "selfdual_44": (
        "0.82532328300669336442758309019653392032306395054773890942754918352394700801240043e-1",
        "0.56506048982936284921643715261186655529325466306016515054095860497229513576757747e0",
        "0.7243865898816686666937201413228207710598906143345987369984683122729767623178048e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 44",
    ),
    "selfdual_45": (
        "0.64868210309314585938644014704773808526939824764310595793688916538972617789745446e-1",
        "0.48602552463708675005582468312819110607096910149574588152422696994334344804617036e0",
        "0.66522711775312700755238976027466281204835045895462465075392057933507245363776286e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 45",
    ),
    "selfdual_47": (
        "0.32468639721337103881844665839362498741256807111460010651937217302046396949064695e0",
        "0.41573187860835474556632676885909676180853205535724128093536599849138603623276792e0",
        "0.57511914008921782213147889156168274763768683110283615151487561499098469480993535e1",
        "arXiv:2308.16159 sd_80.txt, self-dual orbit 47",
    ),
}

# Reflection-type self-dual orbits: the symmetry that fixes the state at T/4 (a float check
# showed the conditions vanish there; verify.py proves it). Self-dual 5 also has the syzygy
# symmetry; it stays recorded with the brake test, and controls/verify/good/selfdual_5_syzygy.json
# checks it the other way.
SYMMETRY = {
    "selfdual_4": "syzygy",
    "selfdual_6": "syzygy",
    "selfdual_7": "isosceles",
    "selfdual_14": "isosceles_12",
    "selfdual_15": "syzygy",
    "selfdual_23": "syzygy",
    "selfdual_24": "syzygy",
    "selfdual_29": "syzygy",
    "selfdual_33": "syzygy",
    "selfdual_43": "syzygy",
    "selfdual_44": "isosceles",
    "selfdual_45": "isosceles",
    "selfdual_47": "syzygy",
}

# Cheapest first. order and var_order are the Taylor orders of the flow and of its derivative.
PRESETS = [
    {"bits": 192, "order": 28, "var_order": 10, "step_tol_bits": 140, "radius_exp": 90, "radius_T_exp": 90},
    {"bits": 192, "order": 28, "var_order": 12, "step_tol_bits": 150, "radius_exp": 90, "radius_T_exp": 90},
    {"bits": 192, "order": 24, "var_order": 12, "step_tol_bits": 150, "radius_exp": 90, "radius_T_exp": 90},
]
COMPONENTS = [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]]


def short_lower_bound(q: Fraction) -> Fraction:
    """A decimal lower bound for q > 0 within a factor 2."""
    k = 1
    while True:
        lb = Fraction((q.numerator * 10**k) // q.denominator, 10**k)
        if lb > 0 and 2 * lb > q:
            return lb
        k += 1


def attempt(name: str) -> tuple[str, dict | None, list[str]]:
    x, y, T, source = SEEDS[name]
    notes = []
    test = SYMMETRY.get(name)
    for preset in PRESETS:
        for comps in [None] if test else COMPONENTS:
            orb = {"name": name, "source": source, "x": x, "y": y, "T": T, **preset}
            if test:
                orb["test"] = test
            else:
                orb["components"] = comps
            t0 = time.monotonic()
            try:
                res = verify.certify(orb)
            except (verify.Fail, ArithmeticError) as exc:
                notes.append(f"{name} {preset} {comps or test}: {exc} ({time.monotonic() - t0:.0f} s)")
                if "nondegeneracy" in str(exc) or "singular" in str(exc):
                    continue  # another choice of components may work
                break  # a different preset is needed
            lb = short_lower_bound(res["min_sq_dist"])
            orb["min_sq_dist_at_least"] = f"{lb.numerator}/{lb.denominator}"
            notes.append(f"{name}: certified with {preset} {comps or test} in {time.monotonic() - t0:.0f} s")
            return name, orb, notes
    return name, None, notes


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    out = HERE / "result.json"
    workers = None
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i : i + 2]
    if "--workers" in args:
        i = args.index("--workers")
        workers = int(args[i + 1])
        del args[i : i + 2]
    names = list(SEEDS) if args in ([], ["all"]) else args
    unknown = [n for n in names if n not in SEEDS]
    if unknown:
        print(f"unknown seeds: {unknown}; known: {list(SEEDS)}", file=sys.stderr)
        return 2
    max_w = min(len(names), workers if workers is not None else (os.cpu_count() or 1))
    with ProcessPoolExecutor(max_workers=max_w) as pool:
        results = list(pool.map(attempt, names))
    orbits = []
    for _, orb, notes in results:
        for line in notes:
            print(line)
        if orb is not None:
            orbits.append(orb)
    out.write_text(json.dumps({"orbits": orbits}, indent=1) + "\n")
    print(f"wrote {len(orbits)} of {len(names)} orbits to {out}")
    return 0 if orbits else 1


if __name__ == "__main__":
    raise SystemExit(main())
