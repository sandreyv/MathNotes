import type { MathTopicGroup } from "./mathLibrary";

export const EXPANDED_MATH_TOPIC_GROUPS: MathTopicGroup[] = [
  {
    title: "Vector Calculus",
    items: [
      { id: "vector-calculus-gradient", title: "Gradient and flow", icon: "field", input: "gradient x^2 - y^2\nfield u = x, v = -y" },
      { id: "green-circulation", title: "Circulation around a contour", icon: "field", input: "O = (0, 0)\ncircle O 4\nfield u = -y, v = x" },
      { id: "conservative-potential", title: "Potentials", icon: "field", input: "contour x^2 + y^2 levels = 2, 5, 10, 18\ngradient x^2 + y^2" },
      { id: "saddle-flow", title: "Saddle fields", icon: "field", input: "heat z = x^2 - y^2\ngradient x^2 - y^2" },
    ],
  },
  {
    title: "PDEs and Modeling",
    items: [
      { id: "laplace-poisson", title: "Laplace and Poisson", icon: "field", input: "heat z = x^2 - y^2\ncontour x^2 - y^2 levels = -8, -4, 0, 4, 8" },
      { id: "wave-modes", title: "Wave modes", icon: "wave", input: "y = sin(x)\ny = sin(2x) / 2\ny = sin(3x) / 3" },
      { id: "transport-characteristics", title: "Transport characteristics", icon: "wave", input: "param x = t, y = t - 3, t = -8..8\nparam x = t, y = t, t = -8..8\nparam x = t, y = t + 3, t = -8..8" },
      { id: "mesh-discretization", title: "Computation grids", icon: "network", input: "A = (-4, -2)\nB = (0, -2)\nC = (4, -2)\nD = (-4, 2)\nE = (0, 2)\nF = (4, 2)\nsegment A B\nsegment B C\nsegment D E\nsegment E F\nsegment A D\nsegment B E\nsegment C F" },
    ],
  },
  {
    title: "Numerical Linear Algebra",
    items: [
      { id: "svd-ellipse", title: "SVD and stretching", icon: "matrix", input: "matrix [2, 0.4; 0.2, 0.8]\ncovariance [4, 1.2; 1.2, 1.4]" },
      { id: "condition-number", title: "Conditioning", icon: "matrix", input: "matrix [1, 0.98; 0.98, 0.96]\ny = x\ny = 0.96x" },
      { id: "power-iteration", title: "Power iteration", icon: "sigma", input: "sequence 1 - 0.72^n, n = 0..40\nsequence 1 - 0.42^n, n = 0..40" },
      { id: "least-squares-normal", title: "Normal equations", icon: "probability", input: "A = (-4, -2)\nB = (-1, -0.5)\nC = (1, 0.8)\nD = (4, 2.2)\ny = 0.5x + 0.15" },
    ],
  },
  {
    title: "Statistical Learning",
    items: [
      { id: "logistic-regression", title: "Logistic regression", icon: "probability", input: "y = 1 / (1 + exp(-x))\nA = (-3, 0.1)\nB = (-1, 0.25)\nC = (1, 0.72)\nD = (3, 0.92)" },
      { id: "regularization", title: "Regularization", icon: "braces", input: "y = x^2\ny = x^2 + 0.15abs(x)\ny = x^2 + 0.08x^2" },
      { id: "bayesian-update", title: "Bayesian updating", icon: "probability", input: "beta 2 5\nbeta 8 4\nbeta 15 6" },
      { id: "classification-boundary", title: "Classification boundary", icon: "braces", input: "x + y <= 1\nx + y >= 1\nA = (-3, 3)\nB = (3, -3)\nsegment A B" },
    ],
  },
  {
    title: "ML and Deep Learning",
    items: [
      { id: "neural-network-layers", title: "Neural network layers", icon: "network", input: "A = (-4, 2)\nB = (-4, -2)\nC = (0, 3)\nD = (0, 0)\nE = (0, -3)\nF = (4, 1.5)\nG = (4, -1.5)\nvector A C\nvector A D\nvector A E\nvector B C\nvector B D\nvector B E\nvector C F\nvector D F\nvector D G\nvector E G" },
      { id: "attention-weights", title: "Attention weights", icon: "probability", input: "softmax 0.4, 1.2, 2.6, 1.4, 0.7, 0.2" },
      { id: "embedding-space", title: "Embeddings", icon: "network", input: "A = (-3, -1)\nB = (-2, 2)\nC = (1, 1.5)\nD = (3, -0.8)\nE = (0, -2.5)\nvector A C\nvector B C\nvector E D" },
      { id: "loss-landscape", title: "Loss landscape", icon: "field", input: "contour x^2 + 0.35y^2 + 0.4sin(2x) levels = 1, 2, 4, 7, 11\ngradient x^2 + 0.35y^2 + 0.4sin(2x)" },
    ],
  },
  {
    title: "Matrix Calculus and Autodiff",
    items: [
      { id: "jacobian-linearization", title: "Jacobian", icon: "matrix", input: "matrix [1.2, -0.4; 0.6, 0.8]\nvector (0, 0) (3, 1)\nvector (0, 0) (-1, 2)" },
      { id: "chain-rule", title: "Chain rule", icon: "braces", input: "y = sin(x^2)\nderivative y = sin(x^2)" },
      { id: "hessian-contours", title: "Hessian", icon: "field", input: "contour x^2 + 3y^2 levels = 2, 5, 9, 14\ngradient x^2 + 3y^2" },
      { id: "autodiff-tape", title: "Computation graph", icon: "network", input: "A = (-4, 0)\nB = (-2, 2)\nC = (-2, -2)\nD = (1, 1)\nE = (1, -1)\nF = (4, 0)\nvector A B\nvector A C\nvector B D\nvector C E\nvector D F\nvector E F" },
    ],
  },
  {
    title: "Stochastic Processes",
    items: [
      { id: "markov-chain", title: "Markov chains", icon: "network", input: "markov [0.85, 0.15; 0.25, 0.75]" },
      { id: "random-walk", title: "Random walk", icon: "sigma", input: "sequence sin(n / 4) + 0.18mod(n^2, 11), n = 0..90" },
      { id: "variance-growth", title: "Variance growth", icon: "braces", input: "y = sqrt(abs(x))\ny = 0.45abs(x)" },
      { id: "queueing-laws", title: "Queues and flows", icon: "probability", input: "poisson 4\nexponential 0.7" },
    ],
  },
  {
    title: "Control Theory",
    items: [
      { id: "state-space-control", title: "State space", icon: "field", input: "field u = y, v = -x - 0.4y" },
      { id: "stability-control", title: "Stability", icon: "field", input: "field u = -0.5x + y, v = -x - 0.5y" },
      { id: "mpc-cost", title: "Control cost", icon: "field", input: "contour x^2 + 0.5y^2 levels = 1, 3, 6, 10\nx + y <= 5\nx >= -4" },
      { id: "kalman-shape", title: "Kalman estimation", icon: "probability", input: "normal -1 1.4\nnormal 1 1.1\nnormal 0.2 0.55" },
    ],
  },
  {
    title: "Signals and Data Processing",
    items: [
      { id: "frequency-spectrum", title: "Spectrum", icon: "probability", input: "bars 0.1, 0.5, 1, 0.35, 0.18, 0.1, 0.07" },
      { id: "sampling-aliasing", title: "Sampling", icon: "wave", input: "y = sin(2x)\nsequence sin(2n), n = 0..24" },
      { id: "filter-response", title: "Filters", icon: "braces", input: "y = 1 / sqrt(1 + x^2)\ny = abs(x) / sqrt(1 + x^2)" },
      { id: "convolution-shape", title: "Convolution", icon: "probability", input: "normal -1 0.8\nnormal 1 0.8\nnormal 0 1.15" },
    ],
  },
  {
    title: "Space Mechanics",
    items: [
      { id: "kepler-orbit", title: "Kepler orbits", icon: "circle", input: "O = (0, 0)\nF = (1.4, 0)\nx^2 / 25 + y^2 / 9 = 1\ncircle F 0.35" },
      { id: "transfer-orbit", title: "Transfer orbits", icon: "circle", input: "O = (0, 0)\ncircle O 2.2\ncircle O 4.6\nx^2 / 12 + y^2 / 4 = 1" },
      { id: "gravity-gradient", title: "Gravitational field", icon: "field", input: "heat z = -1 / sqrt(x^2 + y^2 + 0.5)\ngradient -1 / sqrt(x^2 + y^2 + 0.5)" },
      { id: "launch-trajectory", title: "Launch trajectory", icon: "wave", input: "param x = t, y = -0.08t^2 + 1.4t - 4, t = 0..12\nvector (0, -4) (2, -1.5)" },
    ],
  },
  {
    title: "Robotics and Mechanics",
    items: [
      { id: "robot-arm", title: "Manipulator kinematics", icon: "network", input: "A = (0, 0)\nB = (2.5, 1.2)\nC = (4, -0.8)\nD = (5, 1.1)\nsegment A B\nsegment B C\nsegment C D\ncircle A 0.4\ncircle B 0.4\ncircle C 0.4" },
      { id: "configuration-space", title: "Configuration space", icon: "circle", input: "x^2 + y^2 <= 9\nx^2 + y^2 >= 2\nx + y <= 5" },
      { id: "rigid-transform", title: "Rotation and translation", icon: "matrix", input: "matrix [0.7, -0.7; 0.7, 0.7]\nvector (0, 0) (3, 1)" },
      { id: "mechanics-phase", title: "Phase mechanics", icon: "field", input: "field u = y, v = -sin(x) - 0.25y" },
    ],
  },
  {
    title: "Operations Research",
    items: [
      { id: "network-flow", title: "Network flows", icon: "network", input: "S = (-4, 0)\nA = (-1, 2)\nB = (-1, -2)\nC = (2, 1)\nD = (2, -1)\nT = (5, 0)\nvector S A\nvector S B\nvector A C\nvector B D\nvector C T\nvector D T\nvector B C" },
      { id: "simplex-region", title: "Simplex region", icon: "braces", input: "x >= 0\ny >= 0\nx + 2y <= 8\n2x + y <= 9" },
      { id: "inventory-control", title: "Inventory and demand", icon: "sigma", input: "sequence 8 + 2sin(n / 2), n = 0..40\nsequence 10 - 0.15n, n = 0..40" },
      { id: "dynamic-programming", title: "Dynamic programming", icon: "network", input: "A = (-4, 0)\nB = (-1, 2)\nC = (-1, -2)\nD = (2, 1)\nE = (2, -1)\nF = (5, 0)\nvector A B\nvector A C\nvector B D\nvector B E\nvector C D\nvector C E\nvector D F\nvector E F" },
    ],
  },
  {
    title: "Abstract Algebra",
    items: [
      { id: "group-cycles", title: "Groups and cycles", icon: "circle", input: "complex roots 8 3" },
      { id: "finite-fields", title: "Finite fields", icon: "sigma", input: "sequence mod(n^2 + n + 1, 17), n = 0..60" },
      { id: "ring-ideals", title: "Rings and ideals", icon: "circle", input: "x^2 + y^2 = 9\nx^2 + y^2 = 4\nx^2 - y^2 = 0" },
      { id: "symmetry-actions", title: "Symmetries", icon: "network", input: "A = (0, 3)\nB = (2.6, 1.5)\nC = (2.6, -1.5)\nD = (0, -3)\nE = (-2.6, -1.5)\nF = (-2.6, 1.5)\npolygon A B C D E F" },
    ],
  },
  {
    title: "Functional Analysis",
    items: [
      { id: "function-basis", title: "Function bases", icon: "wave", input: "y = sin(x)\ny = cos(x)\ny = sin(2x)" },
      { id: "orthogonal-projection", title: "Orthogonal projections", icon: "matrix", input: "A = (0, 0)\nB = (4, 2)\nC = (4, 0)\nsegment A B\nsegment A C\nsegment B C" },
      { id: "operator-spectrum", title: "Operator spectrum", icon: "matrix", input: "matrix [2, 0.5; 0.5, 1]\ny = 0.414x\ny = -2.414x" },
      { id: "normed-spaces", title: "Norms", icon: "circle", input: "abs(x) + abs(y) = 4\nx^2 + y^2 = 16" },
    ],
  },
  {
    title: "Measure and Integration",
    items: [
      { id: "density-measure", title: "Measure densities", icon: "probability", input: "normal 0 1\nuniform -2 2" },
      { id: "step-functions", title: "Step functions", icon: "probability", input: "bars 1, 1, 2, 2, 2, 3, 3, 1" },
      { id: "sigma-algebras", title: "Sigma-algebras", icon: "circle", input: "A = (-1.6, 0)\nB = (1.6, 0)\nC = (0, 1.5)\ncircle A 2.2\ncircle B 2.2\ncircle C 2.2" },
      { id: "law-large-numbers", title: "Law of large numbers", icon: "sigma", input: "sequence 1 + sin(n) / sqrt(n + 1), n = 1..90\ny = 1" },
    ],
  },
  {
    title: "Differential Geometry",
    items: [
      { id: "tangent-space", title: "Tangent space", icon: "circle", input: "O = (0, 0)\ncircle O 4\nvector (2.8, 2.8) (5, 0.6)" },
      { id: "geodesic-curves", title: "Geodesics", icon: "wave", input: "param x = 4 cos(t), y = 2 sin(t), t = 0..2*pi\nparam x = t, y = 0.4sin(2t), t = -5..5" },
      { id: "curvature-field", title: "Surface curvature", icon: "field", input: "heat z = sin(x) * sin(y)\ncontour sin(x) * sin(y) levels = -0.7, -0.3, 0, 0.3, 0.7" },
      { id: "manifold-atlas", title: "Manifold atlas", icon: "circle", input: "heat z = exp(-0.12*(x^2 + y^2))\ncontour exp(-0.12*(x^2 + y^2)) levels = 0.2, 0.4, 0.6, 0.8" },
    ],
  },
  {
    title: "Information Theory",
    items: [
      { id: "binary-entropy", title: "Binary entropy", icon: "probability", input: "y = -x * log(abs(x) + 0.001) - (1 - x) * log(abs(1 - x) + 0.001)" },
      { id: "channel-capacity", title: "Channel capacity", icon: "braces", input: "y = log(1 + abs(x))\ny = 0.5log(1 + 2abs(x))" },
      { id: "kl-divergence", title: "KL divergence", icon: "probability", input: "normal -1 0.9\nnormal 1 1.25" },
      { id: "coding-rate", title: "Coding rate", icon: "sigma", input: "sequence n, n = 1..24\nsequence n * log(n + 1), n = 1..24" },
    ],
  },
  {
    title: "Coding and Cryptography",
    items: [
      { id: "error-correcting-codes", title: "Error correction", icon: "sigma", input: "bars 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0" },
      { id: "lattice-security", title: "Lattices", icon: "network", input: "A = (-3, -3)\nB = (-1, -3)\nC = (1, -3)\nD = (3, -3)\nE = (-2, 0)\nF = (0, 0)\nG = (2, 0)\nH = (-1, 3)\nI = (1, 3)\nsegment A F\nsegment B G\nsegment E H\nsegment F I" },
      { id: "elliptic-security", title: "Elliptic groups", icon: "circle", input: "y^2 = x^3 - x + 1\ncomplex roots 5 2.5" },
      { id: "proof-networks", title: "Proof circuits", icon: "network", input: "A = (-4, 0)\nB = (-1, 2)\nC = (-1, -2)\nD = (2, 0)\nE = (5, 0)\nvector A B\nvector A C\nvector B D\nvector C D\nvector D E" },
    ],
  },
  {
    title: "Financial Math and Risk",
    items: [
      { id: "option-payoff", title: "Option payoff", icon: "braces", input: "y = max(0, x - 2)\ny = max(0, 2 - x)" },
      { id: "portfolio-frontier", title: "Portfolio frontier", icon: "braces", input: "y = 0.18x^2 + 1\ny = 0.28x^2 + 0.5" },
      { id: "tail-risk", title: "Tail risk", icon: "probability", input: "normal 0 1\ncauchy 0 1\nlogistic 0 1" },
      { id: "rate-process", title: "Interest rate process", icon: "sigma", input: "sequence 3 + 0.2sin(n / 3) + 0.04n, n = 0..80" },
    ],
  },
  {
    title: "Graphs and Network Science",
    items: [
      { id: "centrality-network", title: "Centrality", icon: "network", input: "A = (0, 0)\nB = (-3, 2)\nC = (3, 2)\nD = (-3, -2)\nE = (3, -2)\nF = (0, 3.5)\nsegment A B\nsegment A C\nsegment A D\nsegment A E\nsegment A F\nsegment B C\nsegment D E" },
      { id: "bipartite-graph", title: "Bipartite graphs", icon: "network", input: "A = (-3, 2)\nB = (-3, 0)\nC = (-3, -2)\nD = (3, 2)\nE = (3, 0)\nF = (3, -2)\nsegment A D\nsegment A E\nsegment B E\nsegment B F\nsegment C D\nsegment C F" },
      { id: "spectral-graph", title: "Spectral graphs", icon: "matrix", input: "matrix [2, -1; -1, 2]\ny = x\ny = -x" },
      { id: "shortest-path", title: "Shortest paths", icon: "network", input: "A = (-4, -1)\nB = (-1, 2)\nC = (1, -2)\nD = (4, 1)\nsegment A B\nsegment B D\nsegment A C\nsegment C D\nsegment B C" },
    ],
  },
  {
    title: "Game Theory and Decisions",
    items: [
      { id: "payoff-matrix", title: "Payoff matrices", icon: "matrix", input: "matrix [3, -1; 2, 1]" },
      { id: "mixed-strategies", title: "Mixed strategies", icon: "braces", input: "x >= 0\ny >= 0\nx + y <= 1" },
      { id: "best-response", title: "Best responses", icon: "braces", input: "y = 1 - x\ny = 0.5 + 0.2x" },
      { id: "replicator-dynamics", title: "Replicator dynamics", icon: "field", input: "field u = x*(1 - x - y), v = y*(0.7 - x - y)" },
    ],
  },
  {
    title: "Causality and Experiments",
    items: [
      { id: "causal-dag", title: "Causal DAGs", icon: "network", input: "X = (-4, 0)\nZ = (-1, 2)\nT = (-1, -2)\nY = (3, 0)\nvector Z X\nvector Z Y\nvector X T\nvector T Y\nvector X Y" },
      { id: "confounding", title: "Confounding", icon: "network", input: "U = (0, 3)\nX = (-3, 0)\nY = (3, 0)\nvector U X\nvector U Y\nvector X Y" },
      { id: "experiment-power", title: "Experiment power", icon: "probability", input: "normal -0.8 1\nnormal 0.8 1\nbeta 8 8" },
      { id: "regression-discontinuity", title: "Regression discontinuity", icon: "braces", input: "y = 0.4x + 1\ny = 0.4x + 3\nx = 0" },
    ],
  },
  {
    title: "Computational Complexity",
    items: [
      { id: "complexity-classes", title: "Complexity class growth", icon: "sigma", input: "sequence n^2, n = 1..40\nsequence 2^n / 1000, n = 1..24\nsequence n * log(n + 1), n = 1..40" },
      { id: "automata-dfa", title: "Finite automata", icon: "network", input: "automaton q0->q1, q1->q2, q2->q0, q1->q1" },
      { id: "reduction-graph", title: "Problem reductions", icon: "network", input: "A = (-4, 2)\nB = (-1, 1)\nC = (2, 2)\nD = (-1, -2)\nE = (4, -1)\nvector A B\nvector B C\nvector B D\nvector D E\nvector C E" },
      { id: "probabilistic-computation", title: "Probabilistic computation", icon: "probability", input: "montecarlo 0.73 n = 120\nbeta 18 7" },
    ],
  },
  {
    title: "Algebraic Geometry",
    items: [
      { id: "algebraic-variety", title: "Algebraic varieties", icon: "circle", input: "x^3 - y^2 = 0\nx^2 + y^2 = 9" },
      { id: "singularities", title: "Singular points", icon: "circle", input: "y^2 = x^3\nx^2 - y^2 = 0" },
      { id: "elliptic-variety", title: "Elliptic curve", icon: "circle", input: "y^2 = x^3 - x + 1\ncomplex roots 6 2.2" },
      { id: "projective-slice", title: "Projective slices", icon: "circle", input: "x^2 + y^2 = 9\nx + y = 2\nx - y = -2" },
    ],
  },
  {
    title: "Lie Groups and Symmetries",
    items: [
      { id: "so2-rotation", title: "SO(2) rotation", icon: "matrix", input: "rotation 35\nO = (0, 0)\ncircle O 4" },
      { id: "lie-algebra-generator", title: "Lie algebra generator", icon: "field", input: "field u = -y, v = x\nrotation 12" },
      { id: "quaternion-projection", title: "Quaternion projection", icon: "probability", input: "bars 0.92, 0.22, 0.31, 0.08\nrotation 28" },
      { id: "symmetry-orbit", title: "Group action orbit", icon: "circle", input: "complex roots 12 3.5\nrotation 30" },
    ],
  },
  {
    title: "Modern Statistics",
    items: [
      { id: "bootstrap-estimate", title: "Bootstrap estimate", icon: "probability", input: "montecarlo 1.15 n = 160\nnormal 1.15 0.22" },
      { id: "mcmc-chain", title: "MCMC chain", icon: "sigma", input: "montecarlo 0.42 n = 180\nbeta 9 12" },
      { id: "nonparametric-smoothing", title: "Nonparametric smoothing", icon: "braces", input: "y = sin(x) + 0.15sin(7x)\ny = sin(x)" },
      { id: "hypothesis-testing", title: "Hypothesis testing", icon: "probability", input: "normal -0.6 1\nnormal 0.6 1\nbeta 5 5" },
    ],
  },
  {
    title: "ML Optimization",
    items: [
      { id: "gradient-descent-path", title: "Descent trajectory", icon: "field", input: "contour x^2 + 2y^2 levels = 1, 3, 7, 12, 20\ndescent x^2 + 2y^2 start (5, 4) rate = 0.12 steps = 20" },
      { id: "saddle-escape", title: "Saddle escape", icon: "field", input: "contour x^2 - y^2 + 0.08x^4 levels = -8, -3, 0, 3, 8\ndescent x^2 - y^2 + 0.08x^4 start (4, 1) rate = 0.08 steps = 16" },
      { id: "cross-entropy-softmax", title: "Cross-entropy and softmax", icon: "probability", input: "softmax 0.3, 1.7, 3.1, 0.8\nbars 0, 0, 1, 0" },
      { id: "regularized-landscape", title: "Regularized landscape", icon: "field", input: "contour x^2 + y^2 + 0.4abs(x) levels = 1, 3, 6, 10\ndescent x^2 + y^2 + 0.4abs(x) start (4, 3) rate = 0.11 steps = 18" },
    ],
  },
  {
    title: "Orbital Navigation",
    items: [
      { id: "kepler-command", title: "Orbit command", icon: "circle", input: "orbit 4.8 0.52" },
      { id: "rendezvous-orbits", title: "Orbit rendezvous", icon: "circle", input: "orbit 3.2 0.15\norbit 5.2 0.48" },
      { id: "guidance-correction", title: "Guidance correction", icon: "field", input: "orbit 4.5 0.4\ndescent x^2 + 0.7y^2 start (4, 3) rate = 0.1 steps = 14" },
      { id: "uncertain-orbit", title: "Orbit uncertainty", icon: "probability", input: "orbit 4.2 0.35\ncovariance [2.8, 0.9; 0.9, 1.1]" },
    ],
  },
  {
    title: "Scientific ML",
    items: [
      { id: "pinn-residual", title: "Physics-informed loss", icon: "field", input: "contour x^2 + y^2 + sin(x) levels = 1, 3, 6, 10\ndescent x^2 + y^2 + sin(x) start (4, 2) rate = 0.12 steps = 18" },
      { id: "neural-ode-phase", title: "Neural ODE", icon: "field", input: "field u = y + 0.2sin(x), v = -x + 0.2cos(y)" },
      { id: "surrogate-model", title: "Surrogate model", icon: "braces", input: "y = sin(x) + 0.2x\ny = sin(x) + 0.18x + 0.08sin(3x)" },
      { id: "sparse-regression", title: "Sparse regression", icon: "probability", input: "bars 0.8, 0.03, 0.0, 0.42, 0.01, 0.0, 0.15" },
    ],
  },
  {
    title: "Graph Algorithms",
    items: [
      { id: "weighted-graph", title: "Weighted graph", icon: "network", input: "graph A-B:2, A-C:5, B-C:1, C-D:3, B-D:6" },
      { id: "dijkstra-shortest", title: "Shortest path", icon: "network", input: "shortest A D | A-B:2, B-C:1, A-C:6, C-D:2, B-D:7" },
      { id: "routing-network", title: "Routing", icon: "network", input: "shortest S T | S-A:3, S-B:2, A-C:2, B-C:1, C-T:4, B-T:9" },
      { id: "weighted-centrality", title: "Weighted centrality", icon: "probability", input: "graph H-A:4, H-B:5, H-C:3, A-D:1, B-D:2, C-E:1" },
    ],
  },
  {
    title: "Linear Systems and Solvers",
    items: [
      { id: "linear-system-2x2", title: "2x2 solve", icon: "matrix", input: "linearSystem [2, 1; 1, -1] b = [5, 1]" },
      { id: "linear-system-3x3", title: "3x3 solve", icon: "matrix", input: "linearSystem [3, 1, -1; 2, 4, 1; -1, 2, 5] b = [4, 1, 1]" },
      { id: "ill-conditioned-solve", title: "Nearly singular system", icon: "matrix", input: "linearSystem [1, 0.98; 0.98, 0.97] b = [1.98, 1.95]\ncovariance [1, 0.98; 0.98, 0.97]" },
      { id: "engineering-balance", title: "Engineering balance", icon: "matrix", input: "linearSystem [4, -1, 0; -1, 4, -1; 0, -1, 3] b = [3, 2, 4]" },
    ],
  },
  {
    title: "Data and Modeling",
    items: [
      { id: "dataset-linear-regression", title: "Linear regression on data", icon: "probability", input: "dataset (-4,-2); (-2,-1); (0,0); (2,1); (4,2) model = linear" },
      { id: "residual-analysis", title: "Residual analysis", icon: "probability", input: "dataset (-5,-2.2); (-3,-1); (-1,-0.4); (1,0.8); (3,1.1); (5,2.6) model = linear" },
      { id: "calibration-line", title: "Calibration line", icon: "braces", input: "dataset (-4,3.8); (-2,2.2); (0,1.1); (2,-0.2); (4,-1.7) model = linear" },
      { id: "system-identification", title: "System identification", icon: "probability", input: "dataset (0,0.2); (1,0.9); (2,1.8); (3,2.7); (4,3.9); (5,4.8) model = linear\nmontecarlo 4.8 n = 90" },
    ],
  },
  {
    title: "Numerical ODEs and Simulations",
    items: [
      { id: "ode-harmonic", title: "Harmonic trajectory", icon: "field", input: "ode dx = y, dy = -x start (4, 0) dt = 0.08 steps = 96", coverage: ["numerical ode", "rk4", "scientific simulation"] },
      { id: "ode-damped", title: "Damped oscillator", icon: "field", input: "ode dx = y, dy = -0.35y - x start (4, 0) dt = 0.07 steps = 110", coverage: ["numerical ode", "dynamic simulation"] },
      { id: "ode-nonlinear", title: "Nonlinear dynamics", icon: "field", input: "ode dx = y, dy = x - x^3 - 0.25y start (2.4, 0.2) dt = 0.06 steps = 120", coverage: ["numerical ode", "nonlinear systems"] },
      { id: "ode-control-response", title: "Controlled system response", icon: "field", input: "field u = y, v = -0.6x - 0.4y\node dx = y, dy = -0.6x - 0.4y start (4, 1) dt = 0.08 steps = 90", coverage: ["control simulation", "numerical ode"] },
    ],
  },
  {
    title: "PDE Evolution and Grids",
    items: [
      { id: "pde-heat-mode", title: "Thermal mode evolution", icon: "field", input: "pde heat u = sin(x) * sin(y) alpha = 0.2 t = 0.4 grid = 16", coverage: ["pde evolution", "finite difference", "heat equation"] },
      { id: "pde-gaussian-diffusion", title: "Gaussian spot diffusion", icon: "field", input: "pde heat u = exp(-0.25*(x^2 + y^2)) alpha = 0.35 t = 0.5 grid = 18", coverage: ["pde evolution", "diffusion"] },
      { id: "pde-saddle-smoothing", title: "Saddle smoothing", icon: "field", input: "pde heat u = x^2 - y^2 + 0.4sin(x*y) alpha = 0.12 t = 0.35 grid = 18", coverage: ["pde evolution", "numerical grid"] },
      { id: "pde-engineering-thermal", title: "Engineering thermal map", icon: "field", input: "pde heat u = sin(x) + 0.5cos(y) alpha = 0.25 t = 0.6 grid = 20\ncontour sin(x) + 0.5cos(y) levels = -1, 0, 1", coverage: ["pde evolution", "engineering simulation"] },
    ],
  },
  {
    title: "Hidden Probabilistic Models",
    items: [
      { id: "hmm-forward-filter", title: "HMM forward filter", icon: "probability", input: "hmm trans [0.7,0.3;0.2,0.8] emit [0.9,0.1;0.25,0.75] obs 0,1,1", coverage: ["hidden markov model", "hidden probabilistic"] },
      { id: "hmm-noisy-sensor", title: "Noisy sensor", icon: "probability", input: "hmm trans [0.88,0.12;0.18,0.82] emit [0.82,0.18;0.28,0.72] obs 0,0,1,0,1", coverage: ["hmm", "bayesian filtering"] },
      { id: "hmm-regime-switch", title: "Regime switching", icon: "network", input: "hmm trans [0.92,0.08;0.16,0.84] emit [0.75,0.25;0.2,0.8] obs 1,1,0,1,0,0", coverage: ["hidden markov model", "regime models"] },
      { id: "hmm-ai-sequence", title: "Probabilistic sequence", icon: "probability", input: "hmm trans [0.65,0.35;0.22,0.78] emit [0.7,0.3;0.15,0.85] obs 0,1,1,1,0", coverage: ["ai probabilistic model", "hidden probabilistic"] },
    ],
  },
  {
    title: "Reinforcement Learning and MDPs",
    items: [
      { id: "rl-grid-policy", title: "Value iteration policy", icon: "network", input: "rl grid 4x3 goal (3,2) gamma = 0.9 steps = 12", coverage: ["reinforcement learning", "mdp", "value iteration"] },
      { id: "rl-small-mdp", title: "Small MDP grid", icon: "network", input: "rl grid 3x3 goal (2,2) gamma = 0.88 steps = 10", coverage: ["reinforcement learning", "mdp"] },
      { id: "rl-long-horizon", title: "Long horizon", icon: "network", input: "rl grid 6x4 goal (5,3) gamma = 0.95 steps = 18", coverage: ["reinforcement learning", "discounted control"] },
      { id: "rl-robot-routing", title: "Robot routing", icon: "network", input: "rl grid 5x5 goal (4,4) gamma = 0.92 steps = 16\nshortest S T | S-A:2, A-B:2, B-T:2, S-C:5, C-T:2", coverage: ["robotics", "rl planning"] },
    ],
  },
  {
    title: "Server Scientific Computing",
    items: [
      { id: "server-scipy-stack", title: "SciPy/JAX/Torch stack", icon: "matrix", input: "linearSystem [4, -1, 0; -1, 4, -1; 0, -1, 3] b = [3, 2, 4]", coverage: ["scientific server", "scipy", "jax", "torch"] },
      { id: "server-cvx-or-stack", title: "CVX/OR optimization", icon: "probability", input: "x >= 0\ny >= 0\nx + 2y <= 6\n2x + y <= 6", coverage: ["cvxpy", "ortools", "pyomo", "operations research"] },
      { id: "server-fem-mesh-stack", title: "FEM and mesh layer", icon: "network", input: "pde heat u = exp(-0.2*(x^2 + y^2)) alpha = 0.2 t = 0.5 grid = 20", coverage: ["scikit-fem", "meshio", "finite element"] },
      { id: "server-probabilistic-stack", title: "HMM/PGM stack", icon: "probability", input: "hmm trans [0.82,0.18;0.25,0.75] emit [0.78,0.22;0.3,0.7] obs 0,1,0,1", coverage: ["hmmlearn", "pgmpy", "probabilistic programming"] },
    ],
  },
];
