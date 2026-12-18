import { EXPANDED_MATH_TOPIC_GROUPS } from "./mathLibraryExpansion";
import { KHAN_PLUS_MATH_TOPIC_GROUPS } from "./mathLibraryKhanPlus";

export type MathTopicIcon =
  | "braces"
  | "circle"
  | "network"
  | "sigma"
  | "wave"
  | "matrix"
  | "probability"
  | "field";

export interface MathTopic {
  id: string;
  title: string;
  icon: MathTopicIcon;
  input: string;
  coverage?: string[];
}

export interface MathTopicGroup {
  title: string;
  items: MathTopic[];
  curriculumLevel?: number;
  curriculumTier?: string;
}

export const BASE_MATH_TOPIC_GROUPS: MathTopicGroup[] = [
  {
    title: "Numbers and Arithmetic",
    items: [
      { id: "arithmetic-progression", title: "Arithmetic progressions", icon: "sigma", input: "sequence 2 + 3n, n = 0..30" },
      { id: "geometric-progression", title: "Geometric progressions", icon: "sigma", input: "sequence 2 * 1.18^n, n = 0..30" },
      { id: "modular-residues", title: "Modular residues", icon: "sigma", input: "sequence mod(n^2, 17), n = 0..34" },
      { id: "fractions-ratios", title: "Fractions and ratios", icon: "braces", input: "y = 3/5 * x\ny = 5/3 * x" },
    ],
  },
  {
    title: "Algebra",
    items: [
      { id: "linear-quadratic", title: "Linear and quadratic", icon: "braces", input: "y = 2x - 1\ny = x^2 - 4\ny = -0.5x^2 + 3" },
      { id: "polynomial", title: "Polynomials", icon: "braces", input: "y = 0.08x^4 - x^2 + 2\ny = 0.12x^3 - x" },
      { id: "rational", title: "Rational functions", icon: "braces", input: "y = 4 / x\ny = (x^2 - 4) / (x - 1)" },
      { id: "systems-inequalities", title: "Systems and inequalities", icon: "braces", input: "y <= x^2 - 1\ny >= -0.6x + 1\nx^2 + y^2 <= 16" },
    ],
  },
  {
    title: "Functions and Graphs",
    items: [
      { id: "exponential-log", title: "Exponentials and logarithms", icon: "braces", input: "y = exp(0.35x)\ny = log(abs(x) + 1)\ny = 2^x / 8" },
      { id: "absolute-piecewise", title: "Absolute value and piecewise forms", icon: "braces", input: "y = abs(x - 2) + abs(x + 2)\ny = max(sin(x), cos(x))" },
      { id: "inverse-functions", title: "Inverse functions", icon: "braces", input: "y = x^3\ny = nthRoot(x, 3)\ny = x" },
      { id: "asymptotes", title: "Asymptotes", icon: "braces", input: "y = 1 / (x - 2)\ny = (2x + 1) / (x + 3)" },
    ],
  },
  {
    title: "Trigonometry",
    items: [
      { id: "waves", title: "Sine waves and oscillations", icon: "wave", input: "y = sin(x)\ny = 2 cos(x / 2)\ny = sin(x) + cos(2x)" },
      { id: "tangent-cotangent", title: "Tangent and cotangent", icon: "wave", input: "y = tan(x)\ny = 1 / tan(x)" },
      { id: "fourier-components", title: "Fourier components", icon: "wave", input: "y = sin(x)\ny = sin(3x) / 3\ny = sin(5x) / 5\ny = sin(x) + sin(3x)/3 + sin(5x)/5" },
      { id: "polar-rose", title: "Polar curves", icon: "circle", input: "polar r = 4 sin(5 theta)\npolar r = 2.5 cos(3 theta)" },
    ],
  },
  {
    title: "Euclidean Geometry",
    items: [
      { id: "triangle", title: "Triangles", icon: "network", input: "A = (-4, -2)\nB = (4, -2)\nC = (0, 3)\ntriangle A B C\ncircle A 1.4\ncircle B 1.4\ncircle C 1.4" },
      { id: "polygon", title: "Polygons", icon: "network", input: "A = (-4, -1)\nB = (-1, 3)\nC = (3, 2)\nD = (5, -2)\nE = (0, -3)\npolygon A B C D E" },
      { id: "circle-pack", title: "Circles and radii", icon: "circle", input: "O = (0, 0)\nA = (4, 0)\nB = (0, 3)\ncircle O 5\nsegment O A\nsegment O B" },
      { id: "vectors-geometry", title: "Plane vectors", icon: "field", input: "A = (-2, -1)\nB = (3, 2)\nC = (1, -3)\nvector A B\nvector A C" },
    ],
  },
  {
    title: "Analytic Geometry",
    items: [
      { id: "conics", title: "Conic sections", icon: "circle", input: "x^2 + y^2 = 9\nx^2 / 16 + y^2 / 4 = 1\ny^2 = 4x" },
      { id: "hyperbola-ellipse", title: "Ellipses and hyperbolas", icon: "circle", input: "x^2 / 25 + y^2 / 9 = 1\nx^2 / 16 - y^2 / 9 = 1" },
      { id: "parametric-lissajous", title: "Parametric curves", icon: "wave", input: "param x = 5 sin(3t), y = 3 sin(4t), t = 0..2*pi" },
      { id: "polar-spiral", title: "Spirals", icon: "wave", input: "polar r = 0.28 theta, theta = 0..8*pi\npolar r = 3 + sin(6 theta), theta = 0..2*pi" },
    ],
  },
  {
    title: "Linear Algebra",
    items: [
      { id: "matrix-basis", title: "2x2 matrices", icon: "matrix", input: "matrix [1.4, -0.6; 0.7, 1.1]" },
      { id: "linear-transform", title: "Linear transformations", icon: "matrix", input: "matrix [0.6, -1.1; 1.2, 0.5]\nvector (0, 0) (3, 1)" },
      { id: "eigen-directions", title: "Eigenvector directions", icon: "matrix", input: "matrix [2, 0.5; 0.5, 1]\ny = 0.414x\ny = -2.414x" },
      { id: "least-squares", title: "Projections and regression", icon: "probability", input: "A = (-4, -2)\nB = (-2, -1)\nC = (1, 1)\nD = (4, 3)\ny = 0.62x + 0.25" },
    ],
  },
  {
    title: "Complex Numbers",
    items: [
      { id: "complex-point", title: "Complex plane", icon: "circle", input: "complex z = 3 + 2i\ncomplex w = -2 + 1.5i" },
      { id: "complex-roots", title: "Roots of unity", icon: "circle", input: "complex roots 9 4" },
      { id: "complex-spiral", title: "Complex dynamics", icon: "wave", input: "param x = exp(0.08t) cos(t), y = exp(0.08t) sin(t), t = 0..8*pi" },
      { id: "mobius", title: "Mobius transformations", icon: "circle", input: "x^2 + y^2 = 4\nx^2 + y^2 = 9\ny = 1 / x" },
    ],
  },
  {
    title: "Calculus",
    items: [
      { id: "limits", title: "Limits", icon: "braces", input: "y = sin(x) / x\ny = (1 + 1 / abs(x))^abs(x)" },
      { id: "derivatives", title: "Derivatives", icon: "braces", input: "y = sin(x)\nderivative y = sin(x)" },
      { id: "tangent", title: "Tangents", icon: "braces", input: "y = x^2 - 3\ntangent y = x^2 - 3 at 2" },
      { id: "integrals", title: "Integrals and area", icon: "sigma", input: "integral y = sin(x) + 2 from 0 to pi n = 36" },
    ],
  },
  {
    title: "Series and Approximations",
    items: [
      { id: "taylor-sine", title: "Taylor series", icon: "sigma", input: "y = sin(x)\ny = x - x^3/6 + x^5/120" },
      { id: "power-series", title: "Power series", icon: "sigma", input: "y = exp(x)\ny = 1 + x + x^2/2 + x^3/6 + x^4/24" },
      { id: "harmonic", title: "Harmonic sums", icon: "sigma", input: "sequence log(n + 1), n = 1..40\nsequence 1 + log(n + 1), n = 1..40" },
      { id: "recurrence-growth", title: "Recurrence growth", icon: "sigma", input: "sequence (1.12)^n, n = 0..45\nsequence sqrt(n), n = 0..45" },
    ],
  },
  {
    title: "ODEs and Dynamical Systems",
    items: [
      { id: "slope-field", title: "Slope fields", icon: "field", input: "slope dy = x - y" },
      { id: "vector-field-rotation", title: "Vector fields", icon: "field", input: "field u = -y, v = x" },
      { id: "phase-portrait", title: "Phase portraits", icon: "field", input: "field u = y, v = -sin(x) - 0.18y" },
      { id: "logistic-dynamics", title: "Logistic dynamics", icon: "braces", input: "y = 1 / (1 + exp(-x))\nderivative y = 1 / (1 + exp(-x))" },
    ],
  },
  {
    title: "Multivariable Calculus",
    items: [
      { id: "scalar-field", title: "Scalar fields", icon: "field", input: "heat z = sin(x) * cos(y)" },
      { id: "gradient-field", title: "Gradients", icon: "field", input: "gradient x^2 + y^2" },
      { id: "level-curves", title: "Level curves", icon: "circle", input: "contour x^2 - y^2 levels = -8, -4, 0, 4, 8" },
      { id: "lagrange", title: "Constraints and contours", icon: "circle", input: "contour x^2 + y^2 levels = 4, 9, 16\nx + y = 3" },
    ],
  },
  {
    title: "Probability",
    items: [
      { id: "normal", title: "Normal distribution", icon: "probability", input: "normal 0 1\nnormal 1.5 0.7" },
      { id: "binomial", title: "Binomial distribution", icon: "probability", input: "binomial 24 0.42" },
      { id: "poisson", title: "Poisson distribution", icon: "probability", input: "poisson 6" },
      { id: "exponential", title: "Exponential distribution", icon: "probability", input: "exponential 0.9\nuniform -2 3" },
    ],
  },
  {
    title: "Statistics",
    items: [
      { id: "histogram", title: "Histograms", icon: "probability", input: "bars 2, 4, 7, 9, 8, 5, 3" },
      { id: "logistic-cauchy", title: "Heavy tails", icon: "probability", input: "normal 0 1\ncauchy 0 1\nlogistic 0 1" },
      { id: "confidence-shapes", title: "Errors and spread", icon: "probability", input: "normal 0 1\nnormal 0 1.8\nnormal 0 0.55" },
      { id: "regression-cloud", title: "Regression", icon: "probability", input: "A = (-4, -2)\nB = (-2, -0.8)\nC = (0, 0.2)\nD = (2, 1.4)\nE = (4, 2.2)\ny = 0.52x + 0.1" },
    ],
  },
  {
    title: "Discrete Mathematics",
    items: [
      { id: "graphs", title: "Graphs", icon: "network", input: "A = (-3, 2)\nB = (0, 3)\nC = (3, 2)\nD = (-2, -2)\nE = (2, -2)\nsegment A B\nsegment B C\nsegment C E\nsegment E D\nsegment D A\nsegment B D" },
      { id: "trees", title: "Trees", icon: "network", input: "R = (0, 3)\nA = (-3, 1)\nB = (3, 1)\nC = (-4, -2)\nD = (-2, -2)\nE = (2, -2)\nF = (4, -2)\nsegment R A\nsegment R B\nsegment A C\nsegment A D\nsegment B E\nsegment B F" },
      { id: "boolean-bars", title: "Boolean algebra", icon: "sigma", input: "bars 0, 1, 1, 0, 1, 0, 0, 1" },
      { id: "combinatorics", title: "Combinatorics", icon: "sigma", input: "sequence n * (n - 1) / 2, n = 1..28\nsequence 2^n / 1000, n = 1..20" },
    ],
  },
  {
    title: "Number Theory",
    items: [
      { id: "quadratic-residues", title: "Quadratic residues", icon: "sigma", input: "sequence mod(n^2, 31), n = 0..60" },
      { id: "divisor-growth", title: "Divisor growth", icon: "sigma", input: "sequence floor(sqrt(n)), n = 1..80\nsequence log(n), n = 1..80" },
      { id: "diophantine", title: "Diophantine curves", icon: "circle", input: "x^2 + y^2 = 25\nx^2 - 2y^2 = 1" },
      { id: "prime-density", title: "Prime density", icon: "sigma", input: "y = x / log(abs(x) + 2)\ny = sqrt(abs(x))" },
    ],
  },
  {
    title: "Logic and Foundations",
    items: [
      { id: "truth-table", title: "Truth tables", icon: "sigma", input: "bars 0, 1, 1, 1, 0, 0, 1, 0" },
      { id: "sets-venn", title: "Sets and Venn diagrams", icon: "circle", input: "A = (-1.5, 0)\nB = (1.5, 0)\ncircle A 2.4\ncircle B 2.4" },
      { id: "relations", title: "Relations", icon: "network", input: "A = (-3, 2)\nB = (0, 1)\nC = (3, 2)\nD = (-1, -2)\nvector A B\nvector B C\nvector B D" },
      { id: "lattices", title: "Lattices", icon: "network", input: "A = (0, 3)\nB = (-2, 1)\nC = (2, 1)\nD = (-3, -1)\nE = (0, -1)\nF = (3, -1)\nG = (0, -3)\nsegment A B\nsegment A C\nsegment B D\nsegment B E\nsegment C E\nsegment C F\nsegment D G\nsegment E G\nsegment F G" },
    ],
  },
  {
    title: "Optimization",
    items: [
      { id: "feasible-region", title: "Feasible regions", icon: "braces", input: "y >= 0\nx >= 0\nx + y <= 6\ny <= -0.5x + 4" },
      { id: "convex-function", title: "Convexity", icon: "braces", input: "y = x^2 + 1\ntangent y = x^2 + 1 at -2\ntangent y = x^2 + 1 at 2" },
      { id: "gradient-descent", title: "Gradient descent", icon: "field", input: "contour x^2 + 2y^2 levels = 2, 5, 10, 18\ngradient x^2 + 2y^2" },
      { id: "linear-programming", title: "Linear programming", icon: "braces", input: "x + 2y <= 8\n2x + y <= 8\nx >= 0\ny >= 0\ny = -0.5x + 4" },
    ],
  },
  {
    title: "Numerical Methods",
    items: [
      { id: "newton", title: "Newton's method", icon: "braces", input: "y = x^3 - 2x - 5\nderivative y = x^3 - 2x - 5" },
      { id: "interpolation", title: "Interpolation", icon: "braces", input: "A = (-4, 2)\nB = (-2, -1)\nC = (0, 1)\nD = (2, 0)\nE = (4, 3)\ny = 0.06x^3 - 0.1x^2 - 0.4x + 1" },
      { id: "riemann", title: "Numerical integration", icon: "sigma", input: "integral y = 0.2x^2 + sin(x) + 2 from -4 to 4 n = 40" },
      { id: "finite-difference", title: "Finite differences", icon: "sigma", input: "sequence sin(n / 3), n = 0..50\nsequence sin((n + 1) / 3) - sin(n / 3), n = 0..50" },
    ],
  },
  {
    title: "Topology and Shape Geometry",
    items: [
      { id: "loops", title: "Loops and cycles", icon: "circle", input: "param x = 4 cos(t), y = 2 sin(t), t = 0..2*pi\nparam x = 2 cos(t) + cos(3t), y = 2 sin(t) - sin(3t), t = 0..2*pi" },
      { id: "knots-projection", title: "Knot projections", icon: "wave", input: "param x = sin(t) + 2 sin(2t), y = cos(t) - 2 cos(2t), t = 0..2*pi" },
      { id: "manifold-chart", title: "Local charts", icon: "circle", input: "heat z = exp(-0.12*(x^2 + y^2))\ncontour exp(-0.12*(x^2 + y^2)) levels = 0.2, 0.4, 0.6, 0.8" },
      { id: "curvature", title: "Curvature", icon: "wave", input: "param x = t, y = sin(t), t = -8..8\nderivative y = sin(x)" },
    ],
  },
  {
    title: "Information and Cryptography",
    items: [
      { id: "entropy", title: "Entropy", icon: "probability", input: "y = -x * log(abs(x) + 0.001) - (1 - x) * log(abs(1 - x) + 0.001)" },
      { id: "coding-growth", title: "Codes and growth", icon: "sigma", input: "sequence 2^n, n = 0..14\nsequence n^2, n = 0..14" },
      { id: "hash-spread", title: "Hash distribution", icon: "probability", input: "bars 5, 7, 6, 8, 4, 7, 6, 5, 9, 6, 7, 5" },
      { id: "elliptic-curve", title: "Elliptic curves", icon: "circle", input: "y^2 = x^3 - x + 1" },
    ],
  },
  {
    title: "Mathematical Physics",
    items: [
      { id: "harmonic-oscillator", title: "Harmonic oscillator", icon: "wave", input: "param x = 4 cos(t), y = 2 sin(t), t = 0..2*pi" },
      { id: "potential-field", title: "Potential fields", icon: "field", input: "heat z = -1 / sqrt(x^2 + y^2 + 0.4)\ngradient -1 / sqrt(x^2 + y^2 + 0.4)" },
      { id: "wave-equation", title: "Waveforms", icon: "wave", input: "y = sin(x)\ny = sin(x - 1)\ny = sin(x - 2)" },
      { id: "phase-space", title: "Phase space", icon: "field", input: "field u = y, v = -x" },
    ],
  },
  {
    title: "Modern Applied Mathematics",
    items: [
      { id: "machine-learning-loss", title: "Loss functions", icon: "braces", input: "y = log(1 + exp(-x))\ny = max(0, 1 - x)\ny = x^2" },
      { id: "neural-activation", title: "Activations", icon: "braces", input: "y = 1 / (1 + exp(-x))\ny = max(0, x)\ny = tanh(x)" },
      { id: "networks-applied", title: "Networks and dependencies", icon: "network", input: "A = (-4, 0)\nB = (-2, 2)\nC = (-2, -2)\nD = (1, 1.5)\nE = (1, -1.5)\nF = (4, 0)\nvector A B\nvector A C\nvector B D\nvector C E\nvector D F\nvector E F" },
      { id: "stochastic-process", title: "Stochastic processes", icon: "probability", input: "sequence sin(n/4) + 0.12*mod(n^2, 7), n = 0..80" },
    ],
  },
];

const ALL_MATH_TOPIC_GROUPS: MathTopicGroup[] = [...BASE_MATH_TOPIC_GROUPS, ...EXPANDED_MATH_TOPIC_GROUPS, ...KHAN_PLUS_MATH_TOPIC_GROUPS];

export function getMathGroupCurriculumLevel(group: MathTopicGroup) {
  if (typeof group.curriculumLevel === "number") return group.curriculumLevel;

  const title = group.title.toLowerCase();
  const text = `${title} ${group.items.map((item) => `${item.title} ${item.id} ${(item.coverage ?? []).join(" ")}`).join(" ")}`.toLowerCase();

  if (/research|frontier|physics-informed|neural ode|optimal transport|wasserstein|formal verification|robust|probabilistic programming/.test(text)) return 12;
  if (/ml|neural|attention|transformer|autodiff|softmax|cross-entropy|rl|mdp|loss|ai/.test(text)) return 11;
  if (/bootstrap|mcmc|hypothesis|calibrat|cluster|causal|a\/b|portfolio|modern statistics/.test(text)) return 10;
  if (/numerical|pde|physics|signal|control|kalman|robot|orbit|finite|scientific/.test(text)) return 9;
  if (/abstract|topology|measure|functional|optimization|game theory|information|cryptography|algebraic geometry|lie/.test(text)) return 8;
  if (/linear algebra|matrix|matrices|vector|ode|dynamical|probability|discrete|graph|number theory|logic|bayes|markov/.test(text)) return 7;
  if (/limit|derivative|integral|series|complex|multivariable|gradient|statistics|regression/.test(text)) return 6;
  if (/algebra|function|quadratic|polynomial|logarithm|exponential|trigonometry|geometry|circle|conic|polar|parametric/.test(text)) return 5;
  if (/pre-algebra|negative|rational|linear equation|inequalit|coordinate plane|pythagor|irrational/.test(text)) return 4;
  if (/fraction|percent|ratio|proportion|decimal|measurement|perimeter|area|volume|multiplication|division/.test(title)) return 2;
  if (/count|arithmetic|addition|subtraction|place value|length|time|money|pictograph|pattern|shape/.test(title)) return 1;

  return 6;
}

export const MATH_TOPIC_GROUPS: MathTopicGroup[] = ALL_MATH_TOPIC_GROUPS.map((group, sourceIndex) => ({ group, sourceIndex }))
  .sort((left, right) => getMathGroupCurriculumLevel(left.group) - getMathGroupCurriculumLevel(right.group) || left.sourceIndex - right.sourceIndex)
  .map(({ group }) => group);
