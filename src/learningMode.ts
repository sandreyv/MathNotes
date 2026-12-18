import { getMathGroupCurriculumLevel, MATH_TOPIC_GROUPS, type MathTopic, type MathTopicGroup } from "./mathLibrary";

export type LearningLevel = "start" | "school" | "undergrad" | "advanced" | "research";

export interface LearningExperiment {
  id: string;
  title: string;
  action: string;
  expected: string;
  hint: string;
  input: string;
}

export interface LearningGlossaryTerm {
  term: string;
  meaning: string;
  example: string;
}

export interface LearningLesson {
  id: string;
  order: number;
  title: string;
  stageTitle: string;
  rpgLevel: number;
  rpgLevelTitle: string;
  rpgLevelSummary: string;
  level: LearningLevel;
  domain: string;
  plainSummary: string;
  theory: string[];
  keyIdeas: string[];
  glossary: LearningGlossaryTerm[];
  misconception?: string;
  checkpoint?: string;
  practice: MathTopic[];
  experiments: LearningExperiment[];
  relatedCapabilities: string[];
  nextQuestion: string;
}

export interface ScienceCapabilityGuide {
  capability: string;
  plainName: string;
  domain: string;
  level: LearningLevel;
  what: string;
  howItWorks: string;
  tryThis: string;
}

export interface SciencePackageGuide {
  packageName: string;
  plainName: string;
  domain: string;
  level: LearningLevel;
  what: string;
  whyInApp: string;
}

export interface ScienceMethodTrack {
  id: string;
  title: string;
  domain: string;
  level: LearningLevel;
  plainSummary: string;
  lessonHint: string;
  capabilities: ScienceCapabilityGuide[];
}

interface LearningProfile {
  domain: string;
  level: LearningLevel;
  plainSummary: string;
  openingScene: string;
  mentalModel: string;
  whyItMatters: string;
  misconception?: string;
  checkpoint?: string;
  keyIdeas: string[];
  relatedCapabilities: string[];
}

interface ScienceRule {
  match: RegExp;
  domain: string;
  level: LearningLevel;
  what: string;
  howItWorks: string;
  tryThis: string;
}

interface ScienceMethodTrackRule {
  id: string;
  title: string;
  domain: string;
  level: LearningLevel;
  plainSummary: string;
  lessonHint: string;
  match: RegExp;
}

interface GlossaryRule {
  match: RegExp;
  meaning: string;
  example: string;
}

const STAGES: Array<{ rpgLevel: number; title: string; summary: string; level: LearningLevel }> = [
  {
    rpgLevel: 1,
    title: "Level 1: counting, comparison, and first shapes",
    summary: "Start from everyday questions: how many items, which side is larger, what was added or removed, and what shape is in front of you.",
    level: "start",
  },
  {
    rpgLevel: 2,
    title: "Level 2: confident arithmetic",
    summary: "Build fluency with numbers: fractions, units of measure, perimeter, area, and simple visual patterns.",
    level: "start",
  },
  {
    rpgLevel: 3,
    title: "Level 3: fractions, decimals, and ratios",
    summary: "Work with parts of a whole: halves, thirds, percentages, scale copies, coordinates, and first relationships between quantities.",
    level: "school",
  },
  {
    rpgLevel: 4,
    title: "Level 4: first equations",
    summary: "Introduce an unknown number. Name it with a letter, write the constraints, and solve systematically without guessing.",
    level: "school",
  },
  {
    rpgLevel: 5,
    title: "Level 5: formulas, graphs, and shapes",
    summary: "Every formula draws a concrete picture: a line, parabola, circle, wave, vector, matrix, or geometric figure.",
    level: "school",
  },
  {
    rpgLevel: 6,
    title: "Level 6: rates, areas, and approximation",
    summary: "Move into change: how fast a function grows, how much accumulates under a curve, and how to approximate complex behavior.",
    level: "undergrad",
  },
  {
    rpgLevel: 7,
    title: "Level 7: university foundations",
    summary: "Assemble the core toolkit: vectors, matrices, probability, graphs, logic, and systems evolving in time.",
    level: "undergrad",
  },
  {
    rpgLevel: 8,
    title: "Level 8: advanced mathematics",
    summary: "Reveal hidden structure: symmetries, spaces, measures, optimal decisions, cryptography, and formal models.",
    level: "advanced",
  },
  {
    rpgLevel: 9,
    title: "Level 9: scientific computing and engineering",
    summary: "Bring mathematics into the lab: heat, waves, orbits, robots, signals, control, and numerical simulation of physical systems.",
    level: "advanced",
  },
  {
    rpgLevel: 10,
    title: "Level 10: data, statistics, and machine learning",
    summary: "Draw conclusions from noisy data: separate signal from chance, measure confidence, and test hypotheses.",
    level: "research",
  },
  {
    rpgLevel: 11,
    title: "Level 11: mathematics of AI",
    summary: "See how models learn: loss, gradients, attention, parameters, calibration, and the geometry of modern neural networks.",
    level: "research",
  },
  {
    rpgLevel: 12,
    title: "Level 12: research frontier",
    summary: "Explore methods researchers use to combine mathematics, physics, probability, AI, and formal verification.",
    level: "research",
  },
];

export const LEARNING_STAGES = STAGES;

const DEFAULT_PROFILE: LearningProfile = {
  domain: "Mathematical Thinking",
  level: "undergrad",
  plainSummary: "This lesson turns an unfamiliar expression into a clear task: what is given, what rule applies, and what result we want.",
  openingScene:
    "Picture a blank page with an unfamiliar formula. The first step is not solving it immediately, but spotting what is fixed, what varies, and what outcome we expect to see.",
  mentalModel:
    "Mathematical notation is a compressed story. It states which quantities are involved, how they relate, and what follows when you apply the rule.",
  whyItMatters:
    "These ideas show up wherever plain calculation stops being enough: noisy data, constraints, uncertainty, large systems, and physical models.",
  misconception: "Do not start by memorizing terminology. Understand the scene first: what objects participate, what action happens, and what result matters.",
  checkpoint: "Quick check: could you explain in one or two plain sentences what problem this lesson solves?",
  keyIdeas: ["model", "structure", "example check"],
  relatedCapabilities: ["symbolic_calculus", "linear_solve", "regression"],
};

const PROFILE_RULES: Array<{ match: RegExp; profile: LearningProfile }> = [
  {
    match: /number|count|arithmet|sequence|progression|addition|subtraction|multiplication|division|place value|remainder|even|odd|factor|multiple|pair/i,
    profile: {
      domain: "Arithmetic",
      level: "start",
      plainSummary: "Arithmetic starts with everyday questions: how many, how much more, what remains, and how fast a quantity grows.",
      openingScene:
        "Picture apples on a table, a grocery receipt, or a step counter. Before any symbols appear, you can count items, split a share, and see what is left.",
      mentalModel: "A number holds a quantity in mind. An operation records what changed: added, removed, divided, or compared.",
      whyItMatters: "Everything later rests on this: percentages, graphs, probability, statistics, and data models all depend on fluent calculation and comparison.",
      keyIdeas: ["number", "step", "ratio", "remainder"],
      relatedCapabilities: ["linear_solve", "polynomial_resultant"],
    },
  },
  {
    match: /algebra|function|polynomial|rational|abstract|algebraic/i,
    profile: {
      domain: "Algebra",
      level: "school",
      plainSummary: "Algebra begins when the answer is not known yet. We give the unknown a name, state the constraints, and work toward the solution.",
      openingScene:
        "Suppose a ticket price is unknown, but three tickets plus a fixed fee equal a known total. Instead of guessing, we assign a letter and write an equation.",
      mentalModel: "A formula works like a rule of a game: plug in a value, follow the steps, and test whether the condition holds.",
      whyItMatters: "Algebra powers pricing, trajectories, cryptography, engineering constraints, machine learning, and any task with unknowns.",
      keyIdeas: ["variable", "equation", "polynomial", "constraint"],
      relatedCapabilities: ["groebner_basis", "polynomial_resultant", "finite_field_polynomial"],
    },
  },
  {
    match: /trigonometry|fourier|signal|wave|spectrum/i,
    profile: {
      domain: "Waves and Signals",
      level: "school",
      plainSummary: "These topics describe repetition: sound vibrates, light oscillates, seasons repeat, and signals rise and fall.",
      openingScene:
        "Picture a siren or ripples on water. Your eyes see motion, your ears hear pitch, and mathematics decomposes that motion into simple repeating parts.",
      mentalModel: "Sine and cosine are steady circular motion unrolled along time, which is why they describe waves so naturally.",
      whyItMatters: "Audio, communications, image processing, physics, Fourier analysis, and many data models rely on wave decompositions.",
      keyIdeas: ["period", "amplitude", "frequency", "decomposition"],
      relatedCapabilities: ["fft_spectrum", "fourier_series", "multitaper_psd", "roc_pr_curve"],
    },
  },
  {
    match: /geometry|circle|triangle|conic|topology|manifold|curvature|lie|symmetry|shape|polygon/i,
    profile: {
      domain: "Geometry and Shapes",
      level: "school",
      plainSummary: "Geometry starts with concrete questions: where a point lies, what shape an object has, and how to measure distance.",
      openingScene:
        "Look at a city map. It has points, roads, angles, circles, distances, and districts. Geometry turns all of those into a precise language for space.",
      mentalModel: "Algebra tells you what equals what. Geometry shows you where it sits and what it looks like.",
      whyItMatters: "Geometry underlies navigation, robotics, graphics, physics, topology, cryptography, and spatial modeling.",
      keyIdeas: ["point", "shape", "distance", "symmetry"],
      relatedCapabilities: ["spatial_triangulation", "convex_hull", "barycentric_coordinates", "elliptic_curve_point"],
    },
  },
  {
    match: /linear algebra|matrix|matrices|svd|eigen|solver|linear system|vector space/i,
    profile: {
      domain: "Linear Algebra",
      level: "undergrad",
      plainSummary: "Linear algebra steps in when one variable is no longer enough and many numbers transform together.",
      openingScene:
        "Think of rotating, stretching, shearing, or projecting an image on screen. Behind that transformation sits a matrix: a compact description of the entire action.",
      mentalModel: "A matrix acts on space. It rotates, scales, compresses, mixes coordinates, or isolates principal directions.",
      whyItMatters: "Linear algebra powers graphics, statistics, neural networks, physics, optimization, search, and scientific computing.",
      keyIdeas: ["vector", "matrix", "basis", "eigenvector"],
      relatedCapabilities: ["linear_solve", "linalg_decompose", "low_rank_svd", "sparse_solve"],
    },
  },
  {
    match: /calculus|limit|derivative|integral|series|taylor|measure|integration|functional|tangent|normal|continuity|differentiat/i,
    profile: {
      domain: "Calculus",
      level: "undergrad",
      plainSummary: "Calculus answers questions about motion: how fast a value changes, how much accumulates, and how a curve behaves near a point.",
      openingScene:
        "Picture a car on a highway. Knowing its current position is not enough: you also care about its speed, total distance traveled, and where it will be a second later.",
      mentalModel: "A derivative measures instantaneous rate of change. An integral totals accumulation along a path. A limit captures behavior right next to a point.",
      whyItMatters: "Physics, optimization, neural network training, differential equations, and engineering models all depend on calculus.",
      keyIdeas: ["change", "accumulation", "approximation", "smoothness"],
      relatedCapabilities: ["symbolic_calculus", "quad_integral", "gaussian_quadrature", "fractional_derivative"],
    },
  },
  {
    match: /ode|pde|differential|dynamical|modeling|physics|mechanics|heat|state-space|lqr|mpc|kalman|orbit|kepler|control|trajectory/i,
    profile: {
      domain: "Dynamics and Physical Models",
      level: "advanced",
      plainSummary: "Here mathematics tracks systems evolving over time: pendulums swing, heat spreads, satellites orbit, and robots hold balance.",
      openingScene:
        "Picture launching a satellite. Position alone is never enough: you track velocity, forces, sensor noise, and how a tiny change now shifts the future path.",
      mentalModel: "Write the local rule for a tiny step, then integrate forward to see the global trajectory that rule creates.",
      whyItMatters: "This drives aerospace, robotics, climate models, materials, circuits, biomedical modeling, and scientific ML.",
      keyIdeas: ["state", "rate of change", "trajectory", "grid"],
      relatedCapabilities: ["ode", "bvp_solve", "fem_poisson_2d", "advection_diffusion_2d"],
    },
  },
  {
    match: /probability|statist|bayes|mcmc|random|stochastic|hmm|data|distribution|bootstrap|hypothesis|a\/b|calibrat|cluster/i,
    profile: {
      domain: "Probability, Statistics, and Data",
      level: "undergrad",
      plainSummary: "This branch begins where exact certainty ends: noisy measurements, randomness, and deciding what evidence supports.",
      openingScene:
        "Think of a clinical trial or an A/B test. One variant scored higher, yet you still have to ask whether the gap is real or random noise.",
      mentalModel: "Instead of guessing one rigid answer, describe the full range of plausible outcomes and how strongly data supports each one.",
      whyItMatters: "Medicine, forecasting, risk analysis, machine learning, experimentation, and data science rely on probability and statistics.",
      keyIdeas: ["randomness", "distribution", "estimate", "confidence"],
      relatedCapabilities: ["regression", "stat_model", "bootstrap_ci", "mcmc_metropolis"],
    },
  },
  {
    match: /optim|operations research|simplex|control|mpc|lqr|programming/i,
    profile: {
      domain: "Optimization and Control",
      level: "advanced",
      plainSummary: "Optimization chooses the best option from many candidates: cheaper, faster, more accurate, or safer under constraints.",
      openingScene:
        "Think of city delivery routing. You have trucks, stops, traffic, deadlines, budgets, and constraints. Strong routes are computed, not guessed.",
      mentalModel: "Define an objective, error penalties, constraints, and actions. Optimization finds the best point, while control steers a system there.",
      whyItMatters: "Logistics, manufacturing, portfolios, robotics, energy grids, model training, and autonomous systems all rely on it.",
      keyIdeas: ["objective", "constraint", "cost", "solution"],
      relatedCapabilities: ["convex_qp", "linear_program", "mpc_quadratic", "control_lqr"],
    },
  },
  {
    match: /graph|discrete|logic|boolean|complexity|automata|lattice|coding|cryptography/i,
    profile: {
      domain: "Discrete Mathematics and Logic",
      level: "advanced",
      plainSummary: "Discrete math studies distinct items: nodes, edges, states, true/false conditions, codes, and algorithms.",
      openingScene:
        "Picture a subway map, social network, or contract rulebook. Smooth curves do not apply here; discrete vertices, links, and transition rules do.",
      mentalModel: "Where calculus studies smooth flow, discrete math studies networks: nodes joined by edges and logic deciding what is valid.",
      whyItMatters: "Software engineering, cryptography, routing, SAT/SMT solvers, databases, and complexity theory rest on discrete structures.",
      keyIdeas: ["node", "rule", "truth", "algorithm"],
      relatedCapabilities: ["graph_shortest_path", "max_flow_min_cut", "boolean_sat", "z3_linear_smt"],
    },
  },
  {
    match: /ml|neural|attention|autodiff|gradient|scientific ml|causality|experiment/i,
    profile: {
      domain: "Mathematics of AI",
      level: "research",
      plainSummary: "The mathematics of AI explains how a model measures error, computes feedback, and updates its parameters step by step.",
      openingScene:
        "Imagine a model predicting the next word. At first it misses, receives an error signal, and nudges its internal weights slightly in the right direction.",
      mentalModel: "A loss function quantifies error. The gradient shows which way to move parameters. Held-out data tests whether learning generalized.",
      whyItMatters: "Neural networks, LLMs, causal inference, scientific ML, automatic differentiation, and uncertainty calibration all build on this.",
      keyIdeas: ["parameter", "error", "gradient", "generalization"],
      relatedCapabilities: ["autodiff_local", "autodiff_jvp_vjp", "neural_tangent_kernel", "classifier_calibration"],
    },
  },
  {
    match: /space|orbit|navigation|robot/i,
    profile: {
      domain: "Applied Engineering Mathematics",
      level: "research",
      plainSummary: "Here equations become working systems with noisy sensors, physical motion, hard constraints, and feedback loops.",
      openingScene:
        "Think of a drone or spacecraft. Sensors carry noise, disturbances push it off course, and math fuses predictions with measurements to stay on target.",
      mentalModel: "Combine dynamics, maps, and noisy measurements to estimate the state and apply timely corrections.",
      whyItMatters: "Satellite navigation, orbital maneuvers, robotics, Kalman filtering, and flight simulators rely on these methods.",
      keyIdeas: ["trajectory", "measurement", "correction", "model"],
      relatedCapabilities: ["kepler_propagate", "relative_orbit_cw", "kalman_1d", "wahba_attitude_determination"],
    },
  },
];

const EXPLICIT_GUIDES: Record<string, Omit<ScienceCapabilityGuide, "capability">> = {
  groebner_basis: {
    plainName: "Groebner basis",
    domain: "Algebra and Algebraic Geometry",
    level: "advanced",
    what: "Rewrites a system of polynomials into a cleaner canonical form so common roots and algebraic dependencies stand out.",
    howItWorks: "The solver eliminates terms systematically under a chosen monomial order to expose shared solutions or hidden contradictions.",
    tryThis: "Run the preset system x^2 + y^2 - 1 and x - y to see the intersection of the unit circle with the diagonal line.",
  },
  polynomial_resultant: {
    plainName: "Polynomial resultant",
    domain: "Algebra",
    level: "advanced",
    what: "Tests whether two polynomials share a common root without solving for every root explicitly.",
    howItWorks: "It eliminates the variable from both polynomials and collapses the shared-root test into a single determinant value.",
    tryThis: "Compare x^2 - 1 and x - 1: they share the root x = 1, so the resultant equals 0.",
  },
  finite_field_polynomial: {
    plainName: "Finite field polynomial",
    domain: "Number Theory and Cryptography",
    level: "advanced",
    what: "Performs polynomial arithmetic inside a finite field where every coefficient wraps around modulo a prime.",
    howItWorks: "After each addition or multiplication, coefficients are reduced modulo the field characteristic so results stay inside GF(p).",
    tryThis: "In GF(5), multiply x + 2 by x + 1 and watch every coefficient stay in the range 0 to 4.",
  },
  elliptic_curve_point: {
    plainName: "Elliptic curve point arithmetic",
    domain: "Cryptography and Algebraic Geometry",
    level: "research",
    what: "Adds or scales points on an elliptic curve over a finite prime field using the chord-and-tangent group law.",
    howItWorks: "Point addition follows exact modular slope formulas, forming the finite abelian group used in modern elliptic-curve cryptography.",
    tryThis: "Add points (5, 1) and (6, 3) on y^2 = x^3 + 2x + 2 over GF(17).",
  },
  z3_linear_smt: {
    plainName: "Linear constraint solving (Z3 SMT)",
    domain: "Logic, Verification, and Optimization",
    level: "advanced",
    what: "Checks whether there exist numbers satisfying a set of linear equations and inequalities simultaneously.",
    howItWorks: "Z3 combines logical search with exact linear and integer arithmetic to return a concrete model or prove unsatisfiability.",
    tryThis: "Ask for integers x and y such that x + y = 7, x >= 3, and y >= 2.",
  },
  boolean_sat: {
    plainName: "Boolean satisfiability (SAT)",
    domain: "Logic and Computational Complexity",
    level: "advanced",
    what: "Determines whether a Boolean formula in conjunctive normal form can evaluate to true.",
    howItWorks: "Each variable is true or false, and the solver searches assignments systematically instead of brute-forcing every combination.",
    tryThis: "Test three clauses on variables a and b and inspect the satisfying truth assignment returned.",
  },
};

const PACKAGE_GUIDES: Record<string, SciencePackageGuide> = {
  numpy: {
    packageName: "numpy",
    plainName: "NumPy",
    domain: "arrays and numerical linear algebra",
    level: "undergrad",
    what: "Core numerical array engine in Python: vectors, matrices, numerical tables, and vectorized operations.",
    whyInApp: "Provides the foundation for nearly every computation, from linear systems to simulations and ML.",
  },
  scipy: {
    packageName: "scipy",
    plainName: "SciPy",
    domain: "scientific computing",
    level: "undergrad",
    what: "Broad library of proven scientific routines: optimization, integration, differential equations, signal processing, and statistics.",
    whyInApp: "Powers practical numerical methods when a formula must be solved accurately rather than just plotted.",
  },
  sympy: {
    packageName: "sympy",
    plainName: "SymPy",
    domain: "symbolic mathematics",
    level: "school",
    what: "Manipulates mathematical expressions symbolically rather than only via floating-point approximations.",
    whyInApp: "Enables exact differentiation, simplification, Groebner bases, and algebraic equation solving.",
  },
  galois: {
    packageName: "galois",
    plainName: "galois",
    domain: "finite fields and coding",
    level: "advanced",
    what: "Performs arithmetic over finite fields GF(p^m), polynomials, and algebraic coding structures.",
    whyInApp: "Supports cryptography, error-correcting codes, and finite-field algebra.",
  },
  z3: {
    packageName: "z3",
    plainName: "Z3",
    domain: "logic and constraint solving",
    level: "advanced",
    what: "SMT solver that checks whether logical and arithmetic constraints can be satisfied simultaneously.",
    whyInApp: "Brings practical SAT/SMT solving, verification, and constraint satisfaction into the workbench.",
  },
  mpmath: {
    packageName: "mpmath",
    plainName: "mpmath",
    domain: "arbitrary-precision arithmetic",
    level: "undergrad",
    what: "Computes special functions and numerical values to arbitrary decimal precision.",
    whyInApp: "Essential whenever standard 64-bit floating-point precision is not enough.",
  },
  pandas: {
    packageName: "pandas",
    plainName: "pandas",
    domain: "tabular data",
    level: "school",
    what: "DataFrame toolkit for labeled rows, columns, grouping, cleaning, and statistical summaries.",
    whyInApp: "Connects mathematical modeling with real tabular datasets and observation summaries.",
  },
  polars: {
    packageName: "polars",
    plainName: "Polars",
    domain: "fast DataFrames",
    level: "undergrad",
    what: "High-performance columnar DataFrame engine for fast aggregations and transformations.",
    whyInApp: "Handles larger datasets and responsive tabular statistics without slow loops.",
  },
  sklearn: {
    packageName: "sklearn",
    plainName: "scikit-learn",
    domain: "machine learning",
    level: "undergrad",
    what: "Classical ML algorithms: regression, classification, clustering, dimensionality reduction, and evaluation metrics.",
    whyInApp: "Exposes ML models as clear, testable mathematical routines.",
  },
  statsmodels: {
    packageName: "statsmodels",
    plainName: "statsmodels",
    domain: "statistical models",
    level: "undergrad",
    what: "Statistical inference toolkit covering regression diagnostics, confidence intervals, hypothesis tests, and time series.",
    whyInApp: "Provides not only point predictions but also uncertainty, p-values, and model diagnostics.",
  },
  networkx: {
    packageName: "networkx",
    plainName: "NetworkX",
    domain: "graphs and networks",
    level: "school",
    what: "Graph algorithms library for nodes, edges, shortest paths, flows, centrality, and community structure.",
    whyInApp: "Connects visual diagrams directly to discrete graph algorithms.",
  },
  numba: {
    packageName: "numba",
    plainName: "Numba",
    domain: "JIT numerical acceleration",
    level: "advanced",
    what: "Just-in-time compiler translating numerical Python loops into fast native machine code.",
    whyInApp: "Accelerates iterative simulations and custom numerical kernels.",
  },
  jax: {
    packageName: "jax",
    plainName: "JAX",
    domain: "autodiff and accelerated arrays",
    level: "research",
    what: "Combines NumPy-style array programming with composable automatic differentiation and JIT compilation.",
    whyInApp: "Demonstrates modern AI math: gradients, JVP/VJP, optimization, and differentiable models.",
  },
  torch: {
    packageName: "torch",
    plainName: "PyTorch",
    domain: "neural networks and tensors",
    level: "research",
    what: "Tensor computation and automatic differentiation framework for deep learning.",
    whyInApp: "Powers neural network layers, convolutions, loss landscapes, and gradient-based experiments.",
  },
  cvxpy: {
    packageName: "cvxpy",
    plainName: "CVXPY",
    domain: "convex optimization",
    level: "advanced",
    what: "Domain-specific language for writing convex optimization problems directly in mathematical form.",
    whyInApp: "Solves quadratic programs, SOCP, SDP, portfolio allocation, and constrained engineering problems.",
  },
  pulp: {
    packageName: "pulp",
    plainName: "PuLP",
    domain: "linear and integer programming",
    level: "advanced",
    what: "Modeling interface for linear and mixed-integer programs with integer or binary decision variables.",
    whyInApp: "Solves discrete allocation, knapsack, scheduling, and resource-planning tasks.",
  },
  ortools: {
    packageName: "ortools",
    plainName: "OR-Tools",
    domain: "operations research",
    level: "advanced",
    what: "Industrial-strength solvers for routing, network flows, scheduling, and combinatorial optimization.",
    whyInApp: "Demonstrates applied decision optimization on routing and assignment benchmarks.",
  },
  pyomo: {
    packageName: "pyomo",
    plainName: "Pyomo",
    domain: "optimization modeling",
    level: "advanced",
    what: "Structured algebraic modeling framework for large linear and nonlinear optimization models.",
    whyInApp: "Supports energy dispatch, logistics, and multi-period optimization formulations.",
  },
  casadi: {
    packageName: "casadi",
    plainName: "CasADi",
    domain: "nonlinear optimization and control",
    level: "research",
    what: "Symbolic framework for algorithmic differentiation, nonlinear programming, and optimal control.",
    whyInApp: "Connects calculus, gradients, dynamics, and nonlinear MPC in one workflow.",
  },
  control: {
    packageName: "control",
    plainName: "python-control",
    domain: "control theory",
    level: "advanced",
    what: "Analyzes linear dynamical systems, stability, LQR feedback, frequency responses, and transfer functions.",
    whyInApp: "Shows how feedback control stabilizes and shapes dynamical systems.",
  },
  filterpy: {
    packageName: "filterpy",
    plainName: "FilterPy",
    domain: "filtering and state estimation",
    level: "advanced",
    what: "Implements Kalman filters and Bayesian state-estimation routines for noisy sensors.",
    whyInApp: "Supports tracking, sensor fusion, navigation, and robotics state estimation.",
  },
  hmmlearn: {
    packageName: "hmmlearn",
    plainName: "hmmlearn",
    domain: "hidden Markov models",
    level: "advanced",
    what: "Models sequential data where the underlying state is hidden and only noisy observations are visible.",
    whyInApp: "Demonstrates regime switching, sequence decoding, and probabilistic filtering.",
  },
  pgmpy: {
    packageName: "pgmpy",
    plainName: "pgmpy",
    domain: "probabilistic graphical models",
    level: "advanced",
    what: "Builds and queries Bayesian networks and Markov random fields over random variables.",
    whyInApp: "Represents causal and probabilistic dependencies cleanly as structured graphs.",
  },
  astropy: {
    packageName: "astropy",
    plainName: "Astropy",
    domain: "astronomy and coordinates",
    level: "research",
    what: "Astronomy toolkit for celestial coordinates, time scales, physical units, and orbital calculations.",
    whyInApp: "Powers sky coordinate transforms and space-mechanics routines.",
  },
  skfem: {
    packageName: "skfem",
    plainName: "scikit-fem",
    domain: "finite element method",
    level: "research",
    what: "Solves partial differential equations on meshes via finite element discretization.",
    whyInApp: "Supports engineering PDE problems such as Poisson, heat, and elasticity on 2D meshes.",
  },
  meshio: {
    packageName: "meshio",
    plainName: "meshio",
    domain: "meshes and numerical geometry",
    level: "advanced",
    what: "Reads, writes, and converts finite-element mesh formats for numerical solvers.",
    whyInApp: "Bridges geometric domains with finite-element PDE routines.",
  },
  shapely: {
    packageName: "shapely",
    plainName: "Shapely",
    domain: "computational geometry",
    level: "undergrad",
    what: "Manipulates planar geometric objects: polygons, intersections, buffers, areas, and distances.",
    whyInApp: "Handles planar region overlays and geometric constraints.",
  },
};

const SCIENCE_RULES: ScienceRule[] = [
  {
    match: /graph|flow|path|tree|matching|cycle|core|resistance|louvain/i,
    domain: "Graphs and Networks",
    level: "advanced",
    what: "Analyzes a network of connected nodes and edges.",
    howItWorks: "It models the task as vertices and edges, then computes paths, flows, centrality, partitions, or structural properties.",
    tryThis: "Start with a small 4-to-6-node graph so you can verify the result by eye.",
  },
  {
    match: /regression|classifier|classification|calibration|forest|svm|kmeans|cluster|pca|embedding|mixture|bayesian|mcmc|bootstrap|anova|hypothesis|survival|copula|kde/i,
    domain: "Statistics and Machine Learning",
    level: "undergrad",
    what: "Extracts patterns from data or fits a predictive model.",
    howItWorks: "It takes observations, fits a model or distribution, and returns parameters, predictions, or uncertainty estimates.",
    tryThis: "Start with a small set of points and compare the numeric output against a plot.",
  },
  {
    match: /fft|fourier|spectr|signal|filter|wave|stft|coherence|hilbert|cepstrum|convolution/i,
    domain: "Signals and Frequencies",
    level: "undergrad",
    what: "Reveals which oscillatory frequencies make up a signal.",
    howItWorks: "It transforms time-domain samples into spectral or time-frequency representations.",
    tryThis: "Compare a pure sine wave against a sum of two or three sine waves.",
  },
  {
    match: /ode|pde|poisson|fem|heat|burgers|helmholtz|schrodinger|bvp|finite|mesh|lobpcg|gmres|cg|krylov/i,
    domain: "Differential Equations and Numerical Methods",
    level: "advanced",
    what: "Simulates a system evolving over time, space, or a numerical mesh.",
    howItWorks: "The continuous equation is discretized into steps or grid cells and solved numerically.",
    tryThis: "Start with a compact grid or short time horizon to see the shape of the solution clearly.",
  },
  {
    match: /optimiz|qp|lp|milp|nlp|convex|portfolio|assignment|knapsack|schedule|simplex|barrier|collocation|trust|sinkhorn|wasserstein/i,
    domain: "Optimization",
    level: "advanced",
    what: "Finds the best feasible point subject to constraints.",
    howItWorks: "You specify variables, an objective, and constraints, and the solver locates the optimal feasible solution.",
    tryThis: "Start with 2 or 3 variables and a few constraints so the geometry stays transparent.",
  },
  {
    match: /kalman|control|lqr|mpc|riccati|lyapunov|state|pid|hinf|observability|controllability/i,
    domain: "Control Theory",
    level: "advanced",
    what: "Steers a dynamical system or estimates its state from noisy measurements.",
    howItWorks: "It combines system dynamics, measurements, targets, and cost weights for error and control effort.",
    tryThis: "Try a damped oscillator or pendulum to see how feedback reshapes the trajectory.",
  },
  {
    match: /orbit|kepler|lambert|ecef|geodetic|attitude|wahba|hohmann|j2|eclipse/i,
    domain: "Space Mechanics and Navigation",
    level: "research",
    what: "Computes orbital motion, spacecraft attitude, or geographic and celestial coordinates.",
    howItWorks: "It applies astrodynamics, spherical geometry, and numerical propagators to physical parameters.",
    tryThis: "Start with a circular or mildly elliptical orbit before adding transfers or perturbations.",
  },
  {
    match: /galois|groebner|resultant|elliptic|z3|sat|boolean|logic|symbolic|calculus|roots|polynomial/i,
    domain: "Symbolic Math, Algebra, and Logic",
    level: "advanced",
    what: "Works directly with symbolic structure, exact algebra, or logical satisfiability.",
    howItWorks: "It preserves exact algebraic rules to simplify formulas, check constraints, or find exact solutions.",
    tryThis: "Keep expressions small at first since exact symbolic systems grow quickly.",
  },
  {
    match: /linear|linalg|matrix|svd|eigen|sparse|decompose|schur|sylvester|exponential|nnls|least/i,
    domain: "Linear Algebra and Matrices",
    level: "undergrad",
    what: "Solves or decomposes a system of linear relationships.",
    howItWorks: "The matrix encodes how variables interact, and the routine computes an exact solution, factorization, or stable approximation.",
    tryThis: "Start with a 2x2 or 3x3 matrix so you can verify the result by hand.",
  },
];

const SCIENCE_METHOD_TRACK_RULES: ScienceMethodTrackRule[] = [
  {
    id: "numbers-algebra-logic",
    title: "Exact Algebra, Numbers, and Logic",
    domain: "algebra, number theory, logic",
    level: "school",
    plainSummary: "Methods working with symbolic formulas, polynomials, finite fields, Boolean logic, and exact constraints.",
    lessonHint: "Pairs well with algebra, discrete math, cryptography, and logic topics.",
    match: /galois|groebner|resultant|elliptic|z3|sat|boolean|logic|symbolic|polynomial|roots|prime|modular|diophantine|number|crt|totient|field/i,
  },
  {
    id: "calculus-numerics",
    title: "Calculus, Integrals, and Numerical Approximation",
    domain: "calculus and numerical methods",
    level: "undergrad",
    plainSummary: "Methods for derivatives, integrals, interpolation, root finding, special functions, and accurate numerical approximations.",
    lessonHint: "Pairs well with functions, limits, derivatives, integrals, and series.",
    match: /calculus|derivative|integral|quad|gaussian|root|interpolation|finite_difference|newton|bisection|special|series|taylor|fractional|mpmath/i,
  },
  {
    id: "linear-algebra",
    title: "Matrices, Vectors, and Linear Systems",
    domain: "linear algebra",
    level: "undergrad",
    plainSummary: "Methods that solve linear equations, factorize matrices, and measure how transformations stretch or rotate space.",
    lessonHint: "Pairs well with vectors, matrices, eigenvectors, and linear solvers.",
    match: /linear|linalg|matrix|svd|eigen|sparse|decompose|schur|sylvester|exponential|least|nnls|krylov|gmres|cg|lobpcg/i,
  },
  {
    id: "probability-statistics-ml",
    title: "Probability, Statistics, and Machine Learning",
    domain: "data, uncertainty, ML",
    level: "undergrad",
    plainSummary: "Methods for drawing inferences from data: regression, classification, clustering, Bayesian inference, and ML.",
    lessonHint: "Pairs well with probability, statistics, data modeling, and ML topics.",
    match: /regression|classifier|classification|calibration|forest|svm|kmeans|cluster|pca|embedding|mixture|bayesian|mcmc|bootstrap|anova|hypothesis|survival|copula|kde|hmm|markov|wetgrass|stat|prob|montecarlo|rl|mdp|ntk|neural|autodiff|jvp|vjp|gradient/i,
  },
  {
    id: "signals-frequency",
    title: "Signals, Frequencies, and Waves",
    domain: "signals and spectra",
    level: "undergrad",
    plainSummary: "Methods for Fourier analysis, spectra, filters, convolutions, and decomposing signals into waves.",
    lessonHint: "Pairs well with trigonometry, waves, and signal processing topics.",
    match: /fft|fourier|spectr|signal|filter|wave|stft|coherence|hilbert|cepstrum|convolution|psd|multitaper/i,
  },
  {
    id: "differential-equations-physics",
    title: "Differential Equations, PDEs, and Physics",
    domain: "dynamics, fields, physical models",
    level: "advanced",
    plainSummary: "Methods simulating motion, heat, fields, meshes, FEM, and systems evolving in space and time.",
    lessonHint: "Pairs well with calculus, ODEs, PDEs, mechanics, and mathematical physics.",
    match: /ode|pde|poisson|fem|heat|burgers|helmholtz|schrodinger|bvp|mesh|advection|diffusion|dynamics|skfem/i,
  },
  {
    id: "optimization-control",
    title: "Optimization, Constraints, and Control",
    domain: "optimization and control theory",
    level: "advanced",
    plainSummary: "Methods that find optimal decisions under constraints or steer dynamical systems toward a target.",
    lessonHint: "Pairs well with optimization, operations research, control, robotics, and ML optimization.",
    match: /optimiz|qp|lp|milp|nlp|convex|portfolio|assignment|knapsack|schedule|simplex|barrier|collocation|trust|sinkhorn|wasserstein|pyomo|casadi|control|lqr|mpc|riccati|lyapunov|pid|observability|controllability|state/i,
  },
  {
    id: "graphs-discrete-networks",
    title: "Graphs, Networks, and Discrete Algorithms",
    domain: "graphs, networks, combinatorics",
    level: "advanced",
    plainSummary: "Methods for nodes and edges: shortest paths, network flows, trees, matchings, cycles, and communities.",
    lessonHint: "Pairs well with discrete mathematics, graph algorithms, and complexity.",
    match: /graph|flow|path|tree|matching|cycle|core|resistance|louvain|network|shortest|max_flow/i,
  },
  {
    id: "geometry-space-navigation",
    title: "Geometry, Space, Orbits, and Navigation",
    domain: "geometry, coordinates, space",
    level: "advanced",
    plainSummary: "Methods for planar shapes, meshes, celestial coordinates, attitude estimation, orbits, and spatial transforms.",
    lessonHint: "Pairs well with geometry, vector calculus, orbital navigation, and robotics.",
    match: /spatial|geometry|hull|triangulation|barycentric|voronoi|delaunay|shapely|polygon|orbit|kepler|lambert|ecef|geodetic|attitude|wahba|hohmann|j2|eclipse|rotation/i,
  },
  {
    id: "research-mixed",
    title: "Mixed Research Methods",
    domain: "modern applied mathematics",
    level: "research",
    plainSummary: "Specialized methods exposed through the Science API that span multiple domains.",
    lessonHint: "Use as an extended reference when looking for a specialized solver endpoint.",
    match: /.*/i,
  },
];

const GLOSSARY_RULES: GlossaryRule[] = [
  {
    match: /number|arithmet/i,
    meaning: "Numbers are not only for counting; they measure change, compare magnitudes, and reveal repeating patterns.",
    example: "In an arithmetic progression, focus on the constant step between neighboring terms rather than every individual number.",
  },
  {
    match: /sequence|progression|step/i,
    meaning: "A sequence is an ordered list of numbers, and a progression is a sequence with a simple rule from term to term.",
    example: "In an arithmetic progression, each next term adds the same fixed step.",
  },
  {
    match: /ratio|proportion|percent/i,
    meaning: "A ratio shows how many times larger or what share one quantity represents relative to another.",
    example: "If 3 out of 12 students pick an option, the ratio is 3/12, which is the same idea as 25%.",
  },
  {
    match: /remainder|modul/i,
    meaning: "A remainder is what is left after integer division. Modular arithmetic wraps numbers around a fixed cycle.",
    example: "On a 12-hour clock, 14 wraps back to 2 because counting restarts after 12.",
  },
  {
    match: /variable|equation|constraint/i,
    meaning: "A variable is a placeholder for a value, and an equation states the condition that makes the statement true.",
    example: "In y = 2x + 1, vary x and watch how y moves in lockstep.",
  },
  {
    match: /function|model|rule/i,
    meaning: "A function maps each input to an output. A model is a function or system of rules capturing a real situation.",
    example: "If x is time, a function can give height, velocity, price, or probability at that moment.",
  },
  {
    match: /polynomial|groebner|resultant/i,
    meaning: "A polynomial is a sum of powers of variables. Groebner bases and resultants analyze systems of polynomials.",
    example: "x^2 - 4 is a polynomial whose roots appear where the curve crosses the x-axis.",
  },
  {
    match: /finite field|galois|gf\(/i,
    meaning: "A finite field is arithmetic over a finite set of values where operations wrap around via remainders.",
    example: "In GF(5), 7 becomes 2 because 7 leaves remainder 2 when divided by 5.",
  },
  {
    match: /elliptic/i,
    meaning: "An elliptic curve defines a special algebraic addition rule on its points, making it foundational in cryptography.",
    example: "Adding two points on an elliptic curve follows exact modular formulas rather than ordinary vector addition.",
  },
  {
    match: /^point/i,
    meaning: "A point marks an exact position with zero size on a line, plane, or space.",
    example: "Point A = (2, 3) lies 2 units right and 3 units up from the origin.",
  },
  {
    match: /^shape/i,
    meaning: "Shape captures how an object occupies space: a line, circle, triangle, region, or surface.",
    example: "A circle and an ellipse are closely related, except the ellipse stretches further along one axis.",
  },
  {
    match: /distance/i,
    meaning: "Distance measures how far apart two points or objects lie.",
    example: "A circle's radius is the constant distance from its center to every point on its boundary.",
  },
  {
    match: /symmetry/i,
    meaning: "Symmetry means an object keeps the same structure after a rotation, reflection, or shift.",
    example: "A square looks unchanged after a 90-degree rotation.",
  },
  {
    match: /point|shape|distance|symmetry|geometr|triangle|circle|coordinate|convex|hull/i,
    meaning: "Geometric terms describe visible spatial properties: position, shape, distance, angle, symmetry, or region.",
    example: "Changing a circle's radius moves every boundary point further from or closer to the center.",
  },
  {
    match: /vector|matrix|matrices|basis|eigen|svd|linear|decompos|sparse/i,
    meaning: "A vector carries direction and magnitude, a matrix encodes a linear map, and a basis supplies coordinate axes.",
    example: "A matrix can stretch a grid along one axis and compress it along another.",
  },
  {
    match: /derivative|gradient|change|smooth/i,
    meaning: "A derivative gives the instantaneous rate of change, and a gradient points in the direction of steepest ascent.",
    example: "On y = x^2, the slope is flat near zero and grows steeper farther out.",
  },
  {
    match: /integral|accumulat|area|series|taylor|limit|quadrature/i,
    meaning: "An integral accumulates quantities, a series builds complex functions from simple terms, and a limit captures limiting behavior.",
    example: "The area under a velocity curve equals total distance traveled.",
  },
  {
    match: /period|amplitude|frequency|fourier|wave|signal|spectrum/i,
    meaning: "Wave terms describe oscillation: amplitude is height, frequency is rate of repetition, and spectrum lists component frequencies.",
    example: "A Fourier decomposition shows which simple sine waves sum together to form a complex tone.",
  },
  {
    match: /random/i,
    meaning: "Randomness means an individual outcome is uncertain even when long-run probabilities follow clear laws.",
    example: "Each coin toss is uncertain, yet across many tosses the fraction of heads settles near one half.",
  },
  {
    match: /distribution/i,
    meaning: "A distribution describes which outcomes can occur and how likely each one is.",
    example: "A normal bell curve puts high probability near the center and low probability in the far tails.",
  },
  {
    match: /^estimate/i,
    meaning: "An estimate infers an unknown quantity from observed data.",
    example: "A sample mean estimates the underlying center of a dataset.",
  },
  {
    match: /confidence|trust/i,
    meaning: "Confidence measures how much uncertainty remains around a data-driven conclusion.",
    example: "Small samples can produce flashy differences that carry wide uncertainty.",
  },
  {
    match: /probab|random|distribution|estimate|confidence|bayes|mcmc|bootstrap/i,
    meaning: "Probability works with distributions of plausible outcomes and degrees of certainty rather than a single rigid guess.",
    example: "A distribution shows both the average outcome and how widely results can scatter.",
  },
  {
    match: /regress|classif|cluster|pca|neural|attention|autodiff|ml|error|generaliz/i,
    meaning: "Machine learning methods extract predictive rules, groups, representations, or parameter updates from data.",
    example: "Regression fits a trend curve through noisy data points rather than memorizing each point.",
  },
  {
    match: /objective|constraint|cost|optim|solution|simplex|qp|control|lqr|mpc/i,
    meaning: "Optimization pairs an objective to improve with constraints that cannot be violated.",
    example: "To cut cost within a resource budget, an optimizer searches for the best feasible operating point.",
  },
  {
    match: /^state/i,
    meaning: "A state is the vector of numbers describing a system at one instant, such as position, velocity, or temperature.",
    example: "A satellite's state consists of its current position and velocity vectors.",
  },
  {
    match: /trajectory/i,
    meaning: "A trajectory traces how a system's state moves through space over time.",
    example: "A spacecraft orbit is a trajectory looping around a gravitational center.",
  },
  {
    match: /^grid|^mesh/i,
    meaning: "A grid or mesh divides continuous space into discrete cells so equations can be solved numerically.",
    example: "In heat diffusion, a grid tracks temperature at discrete sample points instead of infinitely many points.",
  },
  {
    match: /state|trajectory|rate|ode|boundary|pde|fem|grid|heat|dynamic|advect|diffus/i,
    meaning: "Dynamical models describe how state evolves step by step in time or across neighboring spatial points.",
    example: "In the heat equation, a grid shows temperature spreading smoothly across the domain.",
  },
  {
    match: /graph|node|edge|algorithm|discrete|truth|sat|smt|boolean|logic/i,
    meaning: "Discrete math operates on separate entities: vertices, edges, Boolean variables, and transition rules.",
    example: "Shortest-path search walks graph edges, while SAT checks whether logical clauses can all hold.",
  },
  {
    match: /orbit|kepler|navigation|measurement|correction|kalman|wahba/i,
    meaning: "Navigation methods blend motion models, noisy sensors, and corrections to estimate position or orientation.",
    example: "A Kalman filter smooths noisy sensor readings into a steadier state estimate.",
  },
  {
    match: /input/i,
    meaning: "The input is what you supply before computing: numbers, expressions, points, matrices, graphs, or data.",
    example: "In y = 2x, x is the input: change x and y responds immediately.",
  },
  {
    match: /result|output/i,
    meaning: "The output is what a rule or solver returns: a curve, number, region, trajectory, probability, or solution.",
    example: "An equation yields intersections, while a regression yields a trend line.",
  },
  {
    match: /plot|graph|diagram|visual/i,
    meaning: "A plot or diagram reveals what a formula does: where it rises, which region is shaded, or where arrows point.",
    example: "When symbols feel opaque, plotting exposes slopes, intersections, regions, and periodicity.",
  },
];

const DOMAIN_GLOSSARY_TERMS: Array<{ match: RegExp; terms: string[] }> = [
  { match: /Arithmetic/i, terms: ["sequence", "progression", "ratio", "remainder"] },
  { match: /Algebra/i, terms: ["variable", "equation", "polynomial", "finite field"] },
  { match: /Waves|Signals/i, terms: ["period", "amplitude", "frequency", "spectrum"] },
  { match: /Geometry|Shapes/i, terms: ["point", "shape", "distance", "symmetry"] },
  { match: /Linear/i, terms: ["vector", "matrix", "basis", "eigenvector"] },
  { match: /Calculus/i, terms: ["derivative", "integral", "limit", "approximation"] },
  { match: /Dynamics|Physical/i, terms: ["state", "trajectory", "grid", "rate of change"] },
  { match: /Probability|Statistics/i, terms: ["randomness", "distribution", "estimate", "confidence"] },
  { match: /Optimization|Control/i, terms: ["objective", "constraint", "cost", "solution"] },
  { match: /Discrete|Logic/i, terms: ["node", "edge", "truth", "algorithm"] },
  { match: /AI/i, terms: ["parameter", "error", "gradient", "generalization"] },
  { match: /Engineering/i, terms: ["trajectory", "measurement", "correction", "model"] },
];

const GENERIC_GLOSSARY_TERMS = ["input", "rule", "result", "plot"];

const CAPABILITY_GLOSSARY_TERMS: Record<string, string> = {
  symbolic_calculus: "symbolic calculus",
  linear_solve: "linear system",
  regression: "regression",
  groebner_basis: "Groebner basis",
  polynomial_resultant: "polynomial resultant",
  finite_field_polynomial: "finite field",
  fft_spectrum: "frequency spectrum",
  fourier_series: "Fourier series",
  multitaper_psd: "power spectrum",
  roc_pr_curve: "classification curve",
  spatial_triangulation: "triangulation",
  convex_hull: "convex hull",
  barycentric_coordinates: "barycentric coordinates",
  elliptic_curve_point: "elliptic curve",
  linalg_decompose: "matrix factorization",
  low_rank_svd: "low-rank SVD",
  sparse_solve: "sparse linear system",
  quad_integral: "numerical integral",
  gaussian_quadrature: "Gaussian quadrature",
  fractional_derivative: "fractional derivative",
  ode: "ordinary differential equation",
  bvp_solve: "boundary value problem",
  fem_poisson_2d: "finite element method",
  advection_diffusion_2d: "advection-diffusion",
  stat_model: "statistical model",
  bootstrap_ci: "bootstrap confidence interval",
  mcmc_metropolis: "MCMC",
  convex_qp: "convex quadratic programming",
  linear_program: "linear programming",
  mpc_quadratic: "model predictive control",
  control_lqr: "LQR control",
  graph_shortest_path: "shortest graph path",
  max_flow_min_cut: "maximum flow",
  boolean_sat: "Boolean SAT",
  z3_linear_smt: "SMT solver",
  autodiff_local: "automatic differentiation",
  autodiff_jvp_vjp: "JVP and VJP",
  neural_tangent_kernel: "neural tangent kernel",
  classifier_calibration: "classifier calibration",
  kepler_propagate: "Kepler orbit",
  relative_orbit_cw: "relative orbit",
  kalman_1d: "Kalman filter",
  wahba_attitude_determination: "attitude determination",
};

function stageForGroup(group: MathTopicGroup) {
  const curriculumLevel = Math.min(Math.max(Math.round(getMathGroupCurriculumLevel(group)), 1), STAGES.length);
  return STAGES.find((stage) => stage.rpgLevel === curriculumLevel) ?? STAGES[STAGES.length - 1];
}

function slugify(value: string) {
  return value
    .toLowerCase()
    .replace(/[^a-z0-9]+/gi, "-")
    .replace(/^-|-$/g, "");
}

function profileForGroup(group: MathTopicGroup, stage: (typeof STAGES)[number]) {
  const profile = PROFILE_RULES.find((rule) => rule.match.test(group.title))?.profile ?? DEFAULT_PROFILE;
  return { ...profile, level: stage.level };
}

function buildTheory(group: MathTopicGroup, profile: LearningProfile) {
  const topicList = group.items.map((item) => item.title).join(", ");
  return [
    profile.openingScene,
    profile.mentalModel,
    `This lesson starts from concrete examples in "${group.title}": ${topicList}. Open any example in Math Notes to see it rendered as a curve, region, points, arrows, bars, or diagram.`,
    `Next comes the core habit: change one number in the expression and watch what moves on screen. Notation stops looking cryptic once you can test it visually.`,
    `Terminology comes after observation. First see what happened, then attach a name to hold the idea.`,
    profile.whyItMatters,
  ];
}

function buildExperiments(group: MathTopicGroup, profile: LearningProfile, lessonId: string): LearningExperiment[] {
  const templates = [
    {
      title: "Scene: what is on screen",
      action: (topic: MathTopic) => `Open "${topic.title}" without editing anything first. Inspect the numbers given and what curve, region, or diagram appears.`,
      expected: `A topic from "${profile.domain}" turns from abstract prose into a concrete visual object on the canvas.`,
      hint: "Do not chase a textbook label right away. Describe what you see in plain words first.",
    },
    {
      title: "Contrast: what changed",
      action: (topic: MathTopic) => `Open "${topic.title}" and compare it with the previous example. Spot one change in the input and one matching change on screen.`,
      expected: "A clear cause-and-effect link appears between a small formula tweak and a specific visual change.",
      hint: "Watch slope, height, shaded region, bar count, arrow direction, or point placement.",
    },
    {
      title: "Action: tweak one number",
      action: (topic: MathTopic) => `Open "${topic.title}", change a single number or coefficient in the editor, and observe which part of the plot responds.`,
      expected: "The picture shifts for a clear, predictable reason rather than at random.",
      hint: "Change only one value at a time so cause and effect stay easy to trace.",
    },
    {
      title: "Wrap-up: explain without jargon",
      action: (topic: MathTopic) => `Run "${topic.title}" and explain the result in everyday language without naming the method.`,
      expected: "A plain explanation confirms the concept has become a working tool rather than a memorized phrase.",
      hint: "Try the pattern: we started with ..., the rule did ..., so the plot shows ...",
    },
  ];

  return group.items.map((topic, index) => {
    const template = templates[index % templates.length];

    return {
      id: `${lessonId}-experiment-${String(index + 1).padStart(2, "0")}`,
      title: template.title,
      action: template.action(topic),
      expected: template.expected,
      hint: template.hint,
      input: topic.input,
    };
  });
}

function extractGlossaryTerms(title: string) {
  const helperPhrases = new Set(["see the idea", "compare cases", "change a parameter", "check the model"]);
  const normalized = title
    .replace(/[{}[\]()]/g, " ")
    .replace(/\b(y|x|z|u|v|r|theta|sin|cos|tan)\b/gi, " ")
    .replace(/\s+/g, " ")
    .trim();

  return normalized
    .split(/[,;:·/]| and | with | for | via | over | from | to /i)
    .map((part) => part.trim())
    .filter((part) => !helperPhrases.has(part.toLowerCase()))
    .filter((part) => part.length >= 4 && part.length <= 42);
}

function explainGlossaryTerm(term: string, profile: LearningProfile): LearningGlossaryTerm {
  const rule = GLOSSARY_RULES.find((candidate) => candidate.match.test(term));
  if (rule) {
    return {
      term,
      meaning: rule.meaning,
      example: rule.example,
    };
  }

  return {
    term,
    meaning: `${term} is a working concept in "${profile.domain}". Rather than memorizing the label first, find which visual feature it names on screen.`,
    example: `Open an example from this lesson, change one number, and look for where "${term}" shows up in the plot or output.`,
  };
}

function buildGlossary(group: MathTopicGroup, profile: LearningProfile): LearningGlossaryTerm[] {
  const domainTerms = DOMAIN_GLOSSARY_TERMS.find((rule) => rule.match.test(profile.domain))?.terms ?? [];
  const candidates = [
    ...extractGlossaryTerms(group.title),
    ...profile.keyIdeas,
    ...domainTerms,
    ...group.items.flatMap((item) => extractGlossaryTerms(item.title)),
    ...profile.relatedCapabilities.map((capability) => CAPABILITY_GLOSSARY_TERMS[capability] ?? getScienceCapabilityGuide(capability).plainName),
  ];
  const uniqueTerms: string[] = [];
  const seen = new Set<string>();

  for (const candidate of candidates) {
    const term = candidate.replace(/\s+/g, " ").trim();
    const key = term.toLowerCase();
    if (!term || seen.has(key)) continue;
    seen.add(key);
    uniqueTerms.push(term);
  }

  const glossary: LearningGlossaryTerm[] = [];
  const meaningSeen = new Set<string>();

  for (const term of uniqueTerms) {
    const entry = explainGlossaryTerm(term, profile);
    const meaningKey = entry.meaning.toLowerCase();
    if (meaningSeen.has(meaningKey)) continue;
    meaningSeen.add(meaningKey);
    glossary.push(entry);
    if (glossary.length >= 6) break;
  }

  for (const fallbackTerm of [...domainTerms, ...GENERIC_GLOSSARY_TERMS]) {
    if (glossary.length >= 4) break;
    const entry = explainGlossaryTerm(fallbackTerm, profile);
    const meaningKey = entry.meaning.toLowerCase();
    if (meaningSeen.has(meaningKey)) continue;
    meaningSeen.add(meaningKey);
    glossary.push(entry);
  }

  while (glossary.length < 4) {
    glossary.push(explainGlossaryTerm(profile.domain, profile));
  }

  return glossary;
}

export const LEARNING_LESSONS: LearningLesson[] = MATH_TOPIC_GROUPS.map((group, index) => {
  const order = index + 1;
  const stage = stageForGroup(group);
  const profile = profileForGroup(group, stage);
  const keyIdeas = Array.from(new Set([...profile.keyIdeas, ...group.items.slice(0, 2).map((item) => item.title.toLowerCase())])).slice(0, 6);
  const lessonId = `lesson-${String(order).padStart(3, "0")}-${slugify(group.title)}`;

  return {
    id: lessonId,
    order,
    title: group.title,
    stageTitle: stage.title,
    rpgLevel: stage.rpgLevel,
    rpgLevelTitle: stage.title,
    rpgLevelSummary: stage.summary,
    level: stage.level,
    domain: profile.domain,
    plainSummary: profile.plainSummary,
    theory: buildTheory(group, profile),
    keyIdeas,
    glossary: buildGlossary(group, profile),
    misconception:
      profile.misconception ??
      `In "${group.title}", do not begin by memorizing labels. Run an example, change one number, and return to the terms afterward.`,
    checkpoint:
      profile.checkpoint ??
      `Comprehension check: explain in your own words what is the input, the rule, and the output in "${group.title}".`,
    practice: group.items,
    experiments: buildExperiments(group, profile, lessonId),
    relatedCapabilities: profile.relatedCapabilities,
    nextQuestion: `Open one example in "${group.title}", change a single number, and observe what shifts in the plot, diagram, or numbers.`,
  };
});

export const LEARNING_STATS = {
  lessonCount: LEARNING_LESSONS.length,
  practiceCount: LEARNING_LESSONS.reduce((sum, lesson) => sum + lesson.practice.length, 0),
  experimentCount: LEARNING_LESSONS.reduce((sum, lesson) => sum + lesson.experiments.length, 0),
  glossaryTermCount: LEARNING_LESSONS.reduce((sum, lesson) => sum + lesson.glossary.length, 0),
  stageCount: STAGES.length,
  packageGuideCount: Object.keys(PACKAGE_GUIDES).length,
};

export function getLearningLevelLabel(level: LearningLevel) {
  switch (level) {
    case "start":
      return "fundamentals";
    case "school":
      return "school level";
    case "undergrad":
      return "undergraduate";
    case "advanced":
      return "advanced";
    case "research":
      return "research";
  }
}

/** Plain-English descriptions of Science methods (src/scienceGuides.ts), lazy-loaded alongside sample payloads. */
export type ScienceMethodGuides = Record<string, Omit<ScienceCapabilityGuide, "capability">>;

export function getScienceCapabilityGuide(capability: string, methodGuides?: ScienceMethodGuides | null): ScienceCapabilityGuide {
  const explicit = EXPLICIT_GUIDES[capability] ?? methodGuides?.[capability];
  if (explicit) return { capability, ...explicit };

  const rule = SCIENCE_RULES.find((candidate) => candidate.match.test(capability)) ?? SCIENCE_RULES[SCIENCE_RULES.length - 1];
  const plainName = capability.replace(/_/g, " ");

  return {
    capability,
    plainName,
    domain: rule.domain,
    level: rule.level,
    what: `${plainName} — ${rule.what}`,
    howItWorks: rule.howItWorks,
    tryThis: rule.tryThis,
  };
}

export function getSciencePackageGuide(packageName: string): SciencePackageGuide {
  const guide = PACKAGE_GUIDES[packageName];
  if (guide) return guide;

  return {
    packageName,
    plainName: packageName,
    domain: "scientific computing",
    level: "undergrad",
    what: "Connected to the Python Science backend for computations better executed on a scientific server.",
    whyInApp: "Extends Math Notes with heavier numerical and symbolic solvers via HTTP.",
  };
}

export function buildScienceMethodTracks(capabilities: string[], methodGuides?: ScienceMethodGuides | null): ScienceMethodTrack[] {
  const uniqueCapabilities = Array.from(new Set(capabilities.filter(Boolean)));
  const tracks = SCIENCE_METHOD_TRACK_RULES.map((rule) => ({
    id: rule.id,
    title: rule.title,
    domain: rule.domain,
    level: rule.level,
    plainSummary: rule.plainSummary,
    lessonHint: rule.lessonHint,
    capabilities: [] as ScienceCapabilityGuide[],
  }));
  const trackById = new Map(tracks.map((track) => [track.id, track]));

  for (const capability of uniqueCapabilities) {
    const rule = SCIENCE_METHOD_TRACK_RULES.find((candidate) => candidate.match.test(capability)) ?? SCIENCE_METHOD_TRACK_RULES[SCIENCE_METHOD_TRACK_RULES.length - 1];
    const track = trackById.get(rule.id) ?? tracks[tracks.length - 1];
    track.capabilities.push(getScienceCapabilityGuide(capability, methodGuides));
  }

  // Sort alphabetically by human-readable English name shown in the method selector.
  for (const track of tracks) {
    track.capabilities.sort(
      (first, second) => first.plainName.localeCompare(second.plainName, "en") || first.capability.localeCompare(second.capability),
    );
  }

  return tracks.filter((track) => track.capabilities.length > 0);
}
