import type { MathTopic, MathTopicGroup, MathTopicIcon } from "./mathLibrary";

type TopicFamily =
  | "arithmetic"
  | "fractions"
  | "geometry"
  | "measurement"
  | "data"
  | "algebra"
  | "functions"
  | "trigonometry"
  | "calculus"
  | "linear"
  | "probability"
  | "discrete"
  | "optimization"
  | "dynamics"
  | "pde"
  | "signals"
  | "control"
  | "ai"
  | "research";

interface CurriculumBlock {
  level: number;
  title: string;
  modules: string[];
}

const CURRICULUM_BLOCKS: CurriculumBlock[] = [
  {
    level: 1,
    title: "Level 1: counting, quantity, and shape",
    modules: [
      "Counting from 0 to 10",
      "Counting from 10 to 100",
      "Greater-than and less-than comparisons",
      "Tens place value",
      "Addition as combining",
      "Subtraction as difference",
      "Number line",
      "Number pairs",
      "Simple word problems",
      "Shapes around us",
      "Length and comparison",
      "Telling time on a clock",
      "Money and counting coins",
      "Sorting and groups",
      "Pictographs and early data",
      "Patterns and repetition",
      "Halves and wholes",
      "First sense of coordinates",
    ],
  },
  {
    level: 2,
    title: "Level 2: confident arithmetic",
    modules: [
      "Addition up to 20",
      "Subtraction up to 20",
      "Addition up to 100",
      "Subtraction up to 100",
      "Addition up to 1000",
      "Subtraction up to 1000",
      "Estimation and rounding",
      "Hundreds and thousands place value",
      "Multiplication as equal groups",
      "Multiplication table",
      "Division as equal sharing",
      "Division with remainders",
      "Even and odd numbers",
      "Factors and multiples",
      "Visual fractions",
      "Equivalent fractions",
      "Comparing fractions",
      "Area of a rectangle",
      "Perimeter of shapes",
      "Measurements and units",
    ],
  },
  {
    level: 3,
    title: "Level 3: fractions, decimals, and ratios",
    modules: [
      "Adding fractions with like denominators",
      "Adding fractions with unlike denominators",
      "Subtracting fractions",
      "Multiplying fractions",
      "Dividing fractions",
      "Decimal notation",
      "Adding decimals",
      "Subtracting decimals",
      "Multiplying decimals",
      "Dividing decimals",
      "Percentages as shares",
      "Percentage change",
      "Ratios and proportions",
      "Rates and unit speeds",
      "Powers of ten",
      "Order of operations",
      "Coordinate plane",
      "Volume and surface area",
      "Line plots of data",
      "Properties of polygons",
      "Scaled copies",
      "Probability of simple events",
    ],
  },
  {
    level: 4,
    title: "Level 4: pre-algebra and school modeling",
    modules: [
      "Negative numbers",
      "Rational numbers",
      "Expressions with variables",
      "Equivalent expressions",
      "Linear equations",
      "Inequalities on the number line",
      "Graphing systems of equations",
      "Linear functions",
      "Slope and rate of change",
      "Proportional relationships",
      "Plane transformations",
      "Angles and parallel lines",
      "Areas of composite shapes",
      "Volumes of solids",
      "Sample statistics",
      "Scatter plots",
      "Median and quartiles",
      "Probability models",
      "Combinatorial trees",
      "Geometric transformations",
      "Pythagorean theorem",
      "Irrational numbers",
    ],
  },
  {
    level: 5,
    title: "Level 5: algebra, geometry, and precalculus",
    modules: [
      "Algebraic foundations",
      "Linear models",
      "Quadratic functions",
      "Factoring",
      "Polynomial functions",
      "Rational expressions",
      "Power functions",
      "Exponential growth",
      "Logarithms",
      "Systems of inequalities",
      "Analytic geometry of lines",
      "Circles and arcs",
      "Triangle similarity",
      "Right triangles",
      "Trigonometric ratios",
      "Unit circle",
      "Trigonometric graphs",
      "Polar coordinates",
      "Parametric curves",
      "Coordinate vectors",
      "Transformation matrices",
      "Conic sections",
    ],
  },
  {
    level: 6,
    title: "Level 6: calculus bridge",
    modules: [
      "Limits of functions",
      "Continuity",
      "Derivatives as rates of change",
      "Differentiation rules",
      "Tangent and normal lines",
      "Single-variable optimization",
      "Integrals as area",
      "Fundamental theorem of calculus",
      "Numerical integration",
      "Taylor series",
      "Power series",
      "Sequences and convergence",
      "Complex plane",
      "Vector-valued functions",
      "Partial derivatives",
      "Gradients and level curves",
      "Multiple integrals",
      "Probability densities",
      "Regression and residuals",
      "Statistical inference",
    ],
  },
  {
    level: 7,
    title: "Level 7: university foundations",
    modules: [
      "Vector spaces",
      "Basis and dimension",
      "Linear maps",
      "Eigenvalues",
      "SVD and PCA",
      "Numerical stability",
      "Ordinary differential equations",
      "Phase portraits",
      "Systems of ODEs",
      "Vector calculus",
      "Green's theorem",
      "Laplace and Poisson",
      "Discrete probability",
      "Continuous distributions",
      "Markov chains",
      "Bayesian updating",
      "Combinatorics",
      "Graph theory",
      "Number theory",
      "Formal logic",
    ],
  },
  {
    level: 8,
    title: "Level 8: advanced mathematics",
    modules: [
      "Abstract groups",
      "Rings and fields",
      "Finite fields",
      "Symmetry groups",
      "Topological spaces",
      "Loops and homotopy",
      "Manifolds",
      "Tangent spaces",
      "Measure and Lebesgue integration",
      "Sigma-algebras",
      "Function spaces",
      "Operators and spectra",
      "Convex optimization",
      "KKT conditions",
      "Duality",
      "Dynamic programming",
      "Game theory",
      "Information theory",
      "Coding theory",
      "Elliptic-curve cryptography",
    ],
  },
  {
    level: 9,
    title: "Level 9: scientific computing and engineering",
    modules: [
      "Iterative linear solvers",
      "Sparse matrices",
      "Interpolation and approximation",
      "Finite difference method",
      "Finite element method",
      "Heat equation",
      "Wave equation",
      "Advection and diffusion",
      "Signal spectrum",
      "Signal filtering",
      "Convolutions",
      "Sampling",
      "State-space models",
      "LQR control",
      "MPC control",
      "Kalman filter",
      "Kepler orbits",
      "Orbital rendezvous",
      "Robot kinematics",
      "Trajectory planning",
    ],
  },
  {
    level: 10,
    title: "Level 10: statistics, data, and ML",
    modules: [
      "Logistic regression",
      "Model regularization",
      "Cross-validation",
      "Bootstrap",
      "MCMC",
      "Nonparametric smoothing",
      "Hypothesis testing",
      "Classifier calibration",
      "Clustering",
      "Dimensionality reduction",
      "Probabilistic graphical models",
      "Hidden Markov Models",
      "Causal DAGs",
      "Confounding",
      "Experiment power",
      "A/B testing",
      "Risk and distribution tails",
      "Portfolio optimization",
    ],
  },
  {
    level: 11,
    title: "Level 11: mathematics of AI",
    modules: [
      "Softmax and log-sum-exp",
      "Cross-entropy",
      "Gradient descent",
      "Momentum and Adam",
      "Backpropagation",
      "Autodiff tape",
      "Jacobian-vector product",
      "Vector-Jacobian product",
      "Embeddings",
      "Attention weights",
      "Transformer geometry",
      "Loss landscape",
      "Neural tangent kernel",
      "Model generalization",
      "RL and MDPs",
      "Value iteration",
      "Policy evaluation",
      "Uncertainty calibration",
    ],
  },
  {
    level: 12,
    title: "Level 12: laboratory and research mathematics",
    modules: [
      "Scientific ML",
      "Physics-informed neural networks",
      "Neural ODE",
      "Sparse identification",
      "Surrogate modeling",
      "Optimal transport",
      "Wasserstein geometry",
      "Information geometry",
      "Causal representation learning",
      "Graph neural reasoning",
      "Spectral graph learning",
      "Probabilistic programming",
      "Differentiable simulation",
      "Uncertainty quantification",
      "Robust optimization",
      "Formal verification",
      "Algebraic geometry for crypto",
      "Lie groups for robotics",
    ],
  },
];

function familyForTitle(title: string): TopicFamily {
  if (/fraction|percent|ratio|proportion|decimal|rational|share/i.test(title)) return "fractions";
  if (/geometr|shape|angle|area|perimeter|volume|circle|triangle|coordinate|pythagor|similar|plane|symmetr|manifold|topolog|loop|curve|geodes|lie|robot|kinemat|trajector/i.test(title)) return "geometry";
  if (/time|money|length|measure|unit|scale|clock|coin/i.test(title)) return "measurement";
  if (/data|statist|scatter|sample|median|quartil|regress|residual|bootstrap|mcmc|hypothes|calibrat|cluster|dimensionality|a\/b|risk|portfolio/i.test(title)) return "data";
  if (/algebr|equation|inequalit|expression|linear|quadrat|polynom|logarithm|exponent|power function|function|factor/i.test(title)) return "algebra";
  if (/trig|sine|cos|polar|parametric|unit circle/i.test(title)) return "trigonometry";
  if (/limit|continuit|derivativ|differentiat|tangent|integral|series|converg|gradient|partial|multiple integral/i.test(title)) return "calculus";
  if (/matrix|matrices|vector|basis|eigen|svd|pca|sparse|solver|linear map|vector space/i.test(title)) return "linear";
  if (/probab|markov|bayes|distribut|random|hmm|hidden|graphical|uncertainty/i.test(title)) return "probability";
  if (/combinat|graph|logic|automat|verific|coding|crypto|finite field|group|ring|field|complexit|sat|smt/i.test(title)) return "discrete";
  if (/optim|kkt|dualit|simplex|cost|dynamic programming/i.test(title)) return "optimization";
  if (/ode|differential equation|dynamic|phase|state-space|lqr|mpc|kalman|orbit|kepler|rendezvous|control/i.test(title)) return "dynamics";
  if (/pde|laplace|poisson|heat|wave|advection|diffusion|finite element|finite difference|fem/i.test(title)) return "pde";
  if (/signal|spectrum|filter|convolut|sampling|fourier/i.test(title)) return "signals";
  if (/softmax|cross-entropy|gradient descent|momentum|adam|backprop|autodiff|embedding|attention|transformer|neural|rl|mdp|policy|value iteration|ai/i.test(title)) return "ai";
  if (/scientific|physics-informed|neural ode|sparse|surrogate|transport|wasserstein|information geometry|causal representation|probabilistic programming|differentiable|robust|formal/i.test(title)) return "research";
  return "arithmetic";
}

function iconForFamily(family: TopicFamily): MathTopicIcon {
  switch (family) {
    case "geometry":
    case "trigonometry":
      return "circle";
    case "measurement":
    case "discrete":
      return "network";
    case "linear":
      return "matrix";
    case "probability":
    case "data":
    case "ai":
      return "probability";
    case "dynamics":
    case "pde":
    case "signals":
    case "control":
    case "research":
      return "field";
    case "calculus":
    case "optimization":
    case "algebra":
    case "functions":
      return "braces";
    case "arithmetic":
    case "fractions":
      return "sigma";
  }
}

function slugPart(value: string) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 42);
}

function numericSeed(index: number) {
  return {
    a: (index % 5) + 1,
    b: (index % 7) + 2,
    c: (index % 4) + 3,
    d: (index % 6) + 4,
  };
}

function makeTopicInput(family: TopicFamily, index: number, variant: number) {
  const { a, b, c, d } = numericSeed(index + variant);

  switch (family) {
    case "fractions":
      return [
        `y = ${a}/${b} * x\ny = ${b}/${a + b} * x`,
        `bars ${a}, ${b}, ${a + b}, ${Math.max(1, b - a)}, ${a * 2}`,
        `sequence ${a} / (n + ${b}), n = 1..36\nsequence ${b} / (n + ${a}), n = 1..36`,
        `normal 0 ${1 + a / 5}\nuniform -${a} ${b}`,
      ][variant];
    case "geometry":
      return [
        `A = (-${d}, -${a})\nB = (${d}, -${a})\nC = (0, ${c})\ntriangle A B C\ncircle A ${1 + a / 4}\ncircle B ${1 + a / 4}`,
        `O = (0, 0)\nA = (${c}, 0)\nB = (0, ${c})\ncircle O ${c}\nsegment O A\nsegment O B`,
        `matrix [${1 + a / 10}, -${b / 10}; ${b / 10}, ${1 + a / 10}]\nvector (0, 0) (${c}, ${a})`,
        `x^2 / ${a + 9} + y^2 / ${b + 4} = 1\nx + y = ${c}`,
      ][variant];
    case "measurement":
      return [
        `sequence ${a} + ${b}n, n = 0..30`,
        `bars ${a}, ${a + b}, ${a + 2 * b}, ${a + 3 * b}`,
        `y = ${a}x\ny = ${a}x + ${b}`,
        `A = (-${c}, 0)\nB = (${c}, 0)\nC = (${c}, ${a})\nD = (-${c}, ${a})\npolygon A B C D`,
      ][variant];
    case "data":
      return [
        `dataset (-4,-${a}); (-2,-${Math.max(1, a - 1)}); (0,${b / 10}); (2,${a}); (4,${a + 1}) model = linear`,
        `normal 0 1\nnormal ${a / 2} ${1 + b / 10}`,
        `beta ${a + 2} ${b + 3}\nmontecarlo ${a / (a + b)} n = 120`,
        `bars ${a}, ${b}, ${c}, ${d}, ${a + c}, ${b + d}`,
      ][variant];
    case "algebra":
    case "functions":
      return [
        `y = ${a}x - ${b}\ny = x^2 - ${c}\ny = -0.5x^2 + ${d}`,
        `y = exp(${(a / 10).toFixed(1)}x)\ny = log(abs(x) + ${b})`,
        `x >= -${c}\ny >= -${a}\nx + y <= ${d}\ny <= -0.5x + ${c}`,
        `linearSystem [${a + 2}, 1; 1, -${b}] b = [${a + b}, ${a - b}]`,
      ][variant];
    case "trigonometry":
      return [
        `y = sin(${a}x / ${b})\ny = ${1 + a / 3} cos(x / ${c})`,
        `polar r = ${c} sin(${a + 2} theta)\npolar r = ${a + 2} cos(${b} theta)`,
        `param x = ${c} sin(${a}t), y = ${b} sin(${a + 1}t), t = 0..2*pi`,
        `y = sin(x)\ny = sin(3x) / 3\ny = sin(5x) / 5`,
      ][variant];
    case "calculus":
      return [
        `y = sin(x) / x\ny = (1 + 1 / abs(x))^abs(x)`,
        `y = x^2 - ${c}\ntangent y = x^2 - ${c} at ${a}`,
        `derivative y = sin(${a}x)`,
        `integral y = sin(x) + ${a} from 0 to pi n = ${24 + b}`,
      ][variant];
    case "linear":
      return [
        `matrix [${1 + a / 2}, -${b / 5}; ${b / 5}, ${1 + c / 3}]`,
        `covariance [${a + 2}, ${b / 2}; ${b / 2}, ${c + 1}]`,
        `linearSystem [${a + 3}, 1; 1, ${b + 2}] b = [${a + b}, ${c + d}]`,
        `matrix [2, 0.5; 0.5, 1]\ny = 0.414x\ny = -2.414x`,
      ][variant];
    case "probability":
      return [
        `normal 0 1\nnormal ${a / 2} ${1 + b / 10}`,
        `binomial ${10 + a + b} ${(a / (a + b + c)).toFixed(2)}`,
        `poisson ${a + 2}\nexponential ${(0.4 + b / 10).toFixed(1)}`,
        `markov [0.${7 + (a % 2)}, 0.${2 - (a % 2)}; 0.${b % 4 + 1}, 0.${9 - (b % 4 + 1)}]`,
      ][variant];
    case "discrete":
      return [
        `graph A-B:${a}, A-C:${b}, B-C:${c}, C-D:${d}, B-D:${a + b}`,
        `shortest A D | A-B:${a}, B-C:${b}, A-C:${a + b + 2}, C-D:${c}, B-D:${d + 3}`,
        `automaton q0->q1, q1->q2, q2->q0, q1->q1`,
        `complex roots ${6 + (index % 7)} ${2 + a / 2}`,
      ][variant];
    case "optimization":
      return [
        `x >= 0\ny >= 0\nx + ${a}y <= ${8 + b}\n${b}x + y <= ${9 + a}`,
        `contour x^2 + ${a}y^2 levels = 1, 3, 7, 12, 20\ndescent x^2 + ${a}y^2 start (${d}, ${c}) rate = 0.1 steps = 18`,
        `y = x^2 + ${a}\ntangent y = x^2 + ${a} at -${b}\ntangent y = x^2 + ${a} at ${b}`,
        `bars ${a}, ${a + b}, ${a + c}, ${a + d}`,
      ][variant];
    case "dynamics":
    case "control":
      return [
        `field u = y, v = -${a / 5}x - ${b / 10}y`,
        `ode dx = y, dy = -x start (${c}, 0) dt = 0.08 steps = ${72 + index % 40}`,
        `contour x^2 + ${a}y^2 levels = 1, 3, 6, 10\ndescent x^2 + ${a}y^2 start (${d}, ${c}) rate = 0.1 steps = 16`,
        `normal -${a} 1.${b}\nnormal ${a} 1.${c}\nnormal 0 0.${d}`,
      ][variant];
    case "pde":
      return [
        `pde heat u = sin(x) * sin(y) alpha = 0.${a + 1} t = 0.${b} grid = ${14 + (index % 5)}`,
        `heat z = sin(x) * cos(y)\ncontour sin(x) * cos(y) levels = -0.8, -0.4, 0, 0.4, 0.8`,
        `field u = -y, v = x\nheat z = x^2 - y^2`,
        `A = (-4, -2)\nB = (0, -2)\nC = (4, -2)\nD = (-4, 2)\nE = (0, 2)\nF = (4, 2)\nsegment A B\nsegment B C\nsegment D E\nsegment E F\nsegment A D\nsegment B E\nsegment C F`,
      ][variant];
    case "signals":
      return [
        `y = sin(x)\ny = sin(${a + 1}x) / ${a + 1}\ny = sin(${b + 2}x) / ${b + 2}`,
        `bars 0.1, ${a / 10}, 1, ${b / 10}, ${c / 10}, 0.1`,
        `normal -${a / 2} 0.${b + 4}\nnormal ${a / 2} 0.${c + 4}\nnormal 0 1.${a}`,
        `sequence sin(n / ${a + 2}), n = 0..80\nsequence sin(n / ${a + 2}) + 0.1sin(n), n = 0..80`,
      ][variant];
    case "ai":
      return [
        `softmax ${a / 10}, ${b / 5}, ${c / 4}, ${d / 3}`,
        `y = log(1 + exp(-x))\ny = max(0, 1 - x)\ny = x^2`,
        `contour x^2 + ${a / 2}y^2 + 0.4sin(2x) levels = 1, 2, 4, 7, 11\ngradient x^2 + ${a / 2}y^2 + 0.4sin(2x)`,
        `rl grid ${3 + (index % 3)}x${3 + (index % 2)} goal (${2 + (index % 3)},${2 + (index % 2)}) gamma = 0.9 steps = ${10 + (index % 8)}`,
      ][variant];
    case "research":
      return [
        `contour x^2 + y^2 + sin(x) levels = 1, 3, 6, 10\ndescent x^2 + y^2 + sin(x) start (${d}, ${c}) rate = 0.12 steps = 18`,
        `hmm trans [0.7,0.3;0.2,0.8] emit [0.9,0.1;0.25,0.75] obs 0,1,1`,
        `orbit ${3 + a / 2} 0.${b}`,
        `y^2 = x^3 - x + 1\ncomplex roots ${5 + (index % 6)} ${2 + a / 2}`,
      ][variant];
    case "arithmetic":
      return [
        `sequence ${a} + ${b}n, n = 0..40`,
        `sequence mod(n^2 + ${a}n + ${b}, ${11 + index % 13}), n = 0..50`,
        `bars ${a}, ${a + b}, ${a + 2 * b}, ${a + 3 * b}`,
        `y = ${a}x\ny = ${a}x + ${b}`,
      ][variant];
  }
}

function makeTopics(moduleTitle: string, level: number, index: number): MathTopic[] {
  const family = familyForTitle(moduleTitle);
  const icon = iconForFamily(family);
  const groupSlug = slugPart(moduleTitle) || `module-${index}`;
  const labels = ["See the idea", "Compare cases", "Change a parameter", "Check the model"];

  return labels.map((label, variant) => ({
    id: `khan-plus-l${String(level).padStart(2, "0")}-${String(index).padStart(3, "0")}-${variant + 1}`,
    title: `${label}: ${moduleTitle}`,
    icon,
    input: makeTopicInput(family, index, variant),
    coverage: [moduleTitle.toLowerCase(), family, groupSlug, `rpg-level-${level}`],
  }));
}

export const KHAN_PLUS_MATH_TOPIC_GROUPS: MathTopicGroup[] = CURRICULUM_BLOCKS.flatMap((block) =>
  block.modules.map((moduleTitle, moduleIndex) => {
    const globalIndex = block.level * 100 + moduleIndex + 1;

    return {
      title: moduleTitle,
      curriculumLevel: block.level,
      curriculumTier: block.title,
      items: makeTopics(moduleTitle, block.level, globalIndex),
    };
  }),
);

export const KHAN_PLUS_LEVEL_COUNT = CURRICULUM_BLOCKS.length;
