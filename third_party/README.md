# Third-party code (downloaded by the user)

The engine calls **Let's Be Rational** by Peter Jäckel, compiled from his original C++ reference code. That code is
**not included in this repository**; it is available from the author's website.

1. Download `LetsBeRational.7z` from https://www.jaeckel.org (direct link: https://www.jaeckel.org/LetsBeRational.7z).
   The project used **revision 1520 (2024-02-16)**, archive SHA-256
   `da2f6870b213e04ef35b4d309269ee5ce12be5830d9733e5f29542bf7b652470`.
2. Extract it here (macOS `tar` reads `.7z`; elsewhere use `7z x`), which creates `third_party/LetsBeRational/`:

   ```bash
   tar -xf LetsBeRational.7z -C third_party
   ```

3. Compile the shared library used by `t1_lbr` (C++17 compiler; `CXX=g++` on Linux if clang is not installed):

   ```bash
   sh t1_lbr/build_r1520.sh
   ```

The build uses only `erf_cody.cpp`, `lets_be_rational.cpp`, `normaldistribution.cpp`, `rationalcubic.cpp` and their
headers, and checks them against `t1_lbr/LetsBeRational_r1520.sha256`; if the website now serves a newer revision, it
prints a warning, because results may then differ slightly from those reported. No binary from the archive is used.
The code is distributed by its author under his own terms (see `README.txt` in the archive).
