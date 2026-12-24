#!/bin/sh
# Builds every paper in papers/<name>/main.tex: papers/build/<name>.pdf, and <name>-arxiv.zip with the
# sources, claims.sty and the .bbl, which is itself compiled once more to show that it stands alone.
set -eu
cd "$(dirname "$0")"
root=$PWD
command -v pdflatex >/dev/null || { echo 'pdflatex is not on the PATH'; exit 1; }
tex() { pdflatex -interaction=nonstopmode -halt-on-error main.tex >log.txt 2>&1 || { grep -A4 '^!' log.txt; exit 1; }; }
for paper in ${*:-*/main.tex}; do
    name=$(basename "$(dirname "$paper")")
    work=$root/build/$name
    rm -rf "$work" "$root/build/$name-arxiv.zip"
    mkdir -p "$work"
    cp "$name"/*.tex claims.sty "$work"
    [ ! -f "$name/refs.bib" ] || cp "$name/refs.bib" "$work"
    cd "$work"
    tex
    if [ -f refs.bib ]; then bibtex main >bib.txt || { cat bib.txt; exit 1; }; fi
    tex; tex; tex
    if grep -E 'undefined (references|citations)|(Reference|Citation) .* undefined|multiply defined' log.txt; then exit 1; fi
    cp main.pdf "$root/build/$name.pdf"
    zip -q -X "$root/build/$name-arxiv.zip" ./*.tex claims.sty $([ ! -f main.bbl ] || echo main.bbl)
    rm -rf "$work/alone" && mkdir "$work/alone" && cd "$work/alone"
    unzip -q "$root/build/$name-arxiv.zip" && tex && tex && tex
    if grep -E 'undefined (references|citations)|(Reference|Citation) .* undefined' log.txt; then exit 1; fi
    echo "$name: $(grep -o '([0-9]* pages' log.txt | tr -d '(')$(grep -c '^Overfull' log.txt | sed 's/^/, overfull lines: /')"
    cd "$root"
done
