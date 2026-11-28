# 3D zeta visualisation — research survey and attribution record

Purpose: design reference for `zeta_3d.py` (the flyover in this folder).
Everything below is reference only — no image or code from any of these
sources is copied into this repository. Where a design element of ours is
borrowed from a source, that is stated in §3 so it can be credited in the
README.

## 1. What exists

### Wikipedia — "Riemann zeta function"
https://en.wikipedia.org/wiki/Riemann_zeta_function
- Hero image is **domain colouring** (file `Cplot_zeta.svg`): hue =
  arg ζ(s), brightness = |ζ(s)|. Zeros are the points where every hue
  meets — a phase singularity — and the pole at s = 1 is unmistakable.
- `Riemann-Zeta-Detail.png`: a zoom on the pole at z = 1 and two zeros
  on the critical line; the lesson is that a tight crop on the strip
  beats a wide plane view for legibility.
- `Zeta_polar.svg`: ζ(½ + it) drawn as a spiral in the value plane; each
  zero is a pass through the origin. `RiemannCriticalLine.svg`: Re ζ and
  Im ζ along the critical line as two curves; zeros are where both cross
  zero together, captioned with the heights (±14.135, ±21.022, ±25.011).

### Wikipedia — "Riemann hypothesis"
https://en.wikipedia.org/wiki/Riemann_hypothesis
- Lead image (`Riemann zeta function absolute value.png`): a **3D
  surface of |ζ(z)|** over a region reaching past the strip — trivial
  zeros, the pole, and the critical line of nontrivial zeros all read
  off one landscape.
- An actual **3D animation** is embedded in the article (file
  `Riemann3d_Re_0.1_to_0.9_Im_1_to_51.ogg`): the surface
  [Re ζ(r + it), Im ζ(r + it), t] for 0.1 ≤ r ≤ 0.9, 1 ≤ t ≤ 51, with
  the critical strip in blue, the critical line in red, and the zeros
  as the crosses where the red line meets orange markers. Proof that a
  moving 3D view with an on-surface line and marked zeros is the
  presentation mathematicians already accept from Wikipedia itself.

### Wolfram MathWorld — "Riemann Zeta Function"
https://mathworld.wolfram.com/RiemannZetaFunction.html
- Surfaces of Re ζ, Im ζ and |ζ| over part of the plane; the real and
  imaginary surfaces form "lobes separated by sharp ridges and deep
  troughs".
- The zero contours Re ζ = 0 (red) and Im ζ = 0 (blue) drawn together;
  they meet exactly at the zeros, which are marked with dots. Two
  encodings crossing at the point of interest is what makes the zeros
  findable at a glance.

### Janssen, "Improved Visualization of the Riemann Zeta Function" (2019)
https://www.researchgate.net/publication/332403418_Improved_Visualization_of_the_Riemann_Zeta_Function
- Builds the surface by stacking slices ζ(σ + it) for σ = 0.48 … 0.52,
  then **highlights the facets at σ = ½** on the 3D surface. The
  takeaway: over a narrow σ window the critical line's specialness is
  visible; over a wide plane it washes out. A surface alone does not
  privilege the line — the line must be drawn on it.

### Castillo, "The Riemann Zeta Function: Zeros, the Critical Line, and Computational Exploration"
https://sdcastillo.github.io/Riemann/The_Riemann_Zeta_Function_by_Sam_Castillo.pdf
- Systematically compares the three standard encodings: phase plots
  (hue = arg, brightness = |ζ|; zeros as phase singularities), contour
  plots (Re = 0 and Im = 0 curves intersecting at zeros), and 3D
  surfaces of **log(1 + |ζ(s)|)** whose minima are the zeros, with the
  critical line drawn dashed on the surface. Log compression is what
  keeps both the wells at the zeros and the pole in one frame.

### heyprof — "The Riemann hypothesis in 3D" (interactive)
https://www.heyprof.app/en/demo/riemann-zeta
- |ζ(s)| as a landscape, compressed logarithmically, coloured by
  phase. The zeros on the critical line are marked with **needles** —
  vertical markers that stay visible at any zoom — and clicking a zero
  in the list flies the camera to it. The needle is the fix for the
  classic failure of surface plots, ours included: at landscape scale
  the wells at the zeros shrink to specks, but a vertical marker does
  not.

### Baumann et al., series for evaluation and 3D visualisation of zeta functions, Informatica
https://informatica.vu.lt/journal/INFORMATICA/article/1201/text
- Re ζ and Im ζ as two intersecting 3D surfaces; nontrivial zeros as
  small cyan balls where the intersection ribs cross the critical line
  (red), inside the critical strip (green). Confirms the pattern:
  coloured line + explicit ball/marker at each zero, never the bare
  surface.

## 2. What makes the good ones instantly readable

1. **The critical line is drawn, not implied** — traced on the surface
   in a contrasting colour (red on Wikipedia's animation, dashed on
   Castillo's surface, highlighted facets in Janssen). Nobody finds
   σ = ½ in a bare landscape.
2. **Zeros carry a marker that survives scale** — needles (heyprof),
   balls (Informatica), crosses (Wikipedia animation), dots at contour
   crossings (MathWorld). The well in the surface alone is not enough.
3. **Log-compressed height** — log |ζ| (or log(1 + |ζ|)) so the zeros'
   wells and the pole at s = 1 coexist in one vertical range.
4. **A restrained viewpoint** — the strip fills the frame (Wikipedia's
   detail zoom, Janssen's narrow σ window); wide plane views with the
   strip as a sliver are the ones that fail.
5. **One encoding per channel** — height = log |ζ|, colour = height (or
   phase), markers = zeros, line = σ = ½. Nothing needs a legend
   because nothing is encoded twice.

## 3. What we borrow (attribution)

Our flyover (`zeta_3d.py`) is our own data (mpmath) and our own code,
in this repo's palette. The design elements borrowed from the survey:

- **Vertical light beams ("needles") at the zeros** — after heyprof's
  interactive 3D (https://www.heyprof.app/en/demo/riemann-zeta).
- **The critical line traced on the surface, zeros where it touches
  down** — after the 3D animation in Wikipedia's "Riemann hypothesis"
  article (https://en.wikipedia.org/wiki/Riemann_hypothesis) and the
  dashed line on Castillo's log surface
  (https://sdcastillo.github.io/Riemann/The_Riemann_Zeta_Function_by_Sam_Castillo.pdf).
- **Log-compressed height over the strip only** — the convention of
  Castillo (above) and of Wikipedia's |ζ| landscape
  (https://en.wikipedia.org/wiki/Riemann_hypothesis).

## 4. Consequences for our render

- Camera: a low tracking shot that travels along the critical line, so
  the line and the next zero are always large in frame (the fix for
  our earlier flat-vs-3D trial, where a wide establishing view shrank
  the zeros to specks).
- Labels in-frame, minimal: "σ = ½" riding the line, each zero's
  height beside its beam, and "log |ζ(σ + it)|" as a caption. No axes
  furniture, no legend box.
