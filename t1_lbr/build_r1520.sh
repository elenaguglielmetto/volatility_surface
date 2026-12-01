#!/bin/sh
# Compila il codice di riferimento C++ di Let's Be Rational (P. Jäckel, revisione 1520, 2024-02-16) come libreria
# condivisa per t1_lbr. Il codice di Jäckel NON è incluso nel repository: scaricare LetsBeRational.7z da www.jaeckel.org ed
# estrarlo in third_party/ (vedi third_party/README.md), oppure indicare la cartella con LBR_SRC=...
# Le impronte dei sorgenti della revisione 1520 usata nel progetto sono in t1_lbr/LetsBeRational_r1520.sha256.
# Nessun file del sorgente viene modificato.
# Copia GitHub: percorso dei sorgenti, compilatore ($CXX, default clang++) ed estensione (.dylib su macOS, .so altrove).
#
# Flag: quelli di base del Makefile dell'autore (-O3 -ffp-contract=fast -DNDEBUG) SENZA -Ofast/-ffast-math, per
# mantenere l'aritmetica IEEE (il Makefile stesso avverte che -Ofast può dare errori di arrotondamento eccessivi) e
# SENZA -march=native. NO_XL_API esclude l'interfaccia Excel. Decisione ENG-22 (docs/T1_DECISIONS.md).
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${LBR_SRC:-$ROOT/third_party/LetsBeRational}"
if [ ! -f "$SRC/lets_be_rational.cpp" ]; then
  echo "Sorgenti di Let's Be Rational non trovati in $SRC." >&2
  echo "Scaricare https://www.jaeckel.org/LetsBeRational.7z ed estrarlo con: tar -xf LetsBeRational.7z -C third_party" >&2
  exit 1
fi
# Controllo (non bloccante) che i sorgenti siano quelli della revisione 1520 usata nel progetto
( cd "$SRC" && shasum -a 256 -c "$ROOT/t1_lbr/LetsBeRational_r1520.sha256" >/dev/null 2>&1 ) \
  || echo "ATTENZIONE: i sorgenti non coincidono con la revisione 1520 (2024-02-16) usata nel progetto; i risultati possono differire." >&2
CXX="${CXX:-clang++}"
case "$(uname -s)" in Darwin) EXT=dylib ;; *) EXT=so ;; esac
OUT="$ROOT/t1_lbr/_lib"
mkdir -p "$OUT"
# Copia di lavoro: clang non accetta il carattere '½' in un identificatore (normaldistribution.cpp). Come fa il
# Makefile dell'autore per i compilatori senza UTF-8, lo si rinomina SOLO nella copia (½ -> _half), fuori dai commenti.
TMP="$(mktemp -d)"
cp "$SRC"/*.cpp "$SRC"/*.h "$TMP"/
sed '\:^[ \t]*//:!s/½/_half/g' "$SRC/normaldistribution.cpp" > "$TMP/normaldistribution.cpp"
SRC="$TMP"
"$CXX" -Wno-mathematical-notation-identifier-extension -std=c++17 -O3 -ffp-contract=fast -DNDEBUG -DNO_XL_API -fPIC -shared \
  -I"$SRC" "$SRC/erf_cody.cpp" "$SRC/lets_be_rational.cpp" "$SRC/normaldistribution.cpp" "$SRC/rationalcubic.cpp" \
  -o "$OUT/libletsberational_r1520.$EXT"
rm -rf "$TMP"
echo "OK: $OUT/libletsberational_r1520.$EXT"
