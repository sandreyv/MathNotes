import { MATH_TOPIC_GROUPS, type MathTopicGroup } from "./mathLibrary";

export interface ModernMathRequirement {
  id: string;
  label: string;
  keywords: string[];
}

export interface MathCoverageAudit {
  groupCount: number;
  topicCount: number;
  requirementCount: number;
  coveredRequirementCount: number;
  missingRequirements: ModernMathRequirement[];
  completionClaimAllowed: boolean;
  completionBlocker: string;
}

export const MODERN_MATH_REQUIREMENTS: ModernMathRequirement[] = [
  { id: "arithmetic-school", label: "School arithmetic and sequences", keywords: ["numbers", "arithmetic", "progression"] },
  { id: "algebra-functions", label: "Algebra and functions", keywords: ["algebra", "functions", "polynomial"] },
  { id: "trigonometry-fourier", label: "Trigonometry and Fourier", keywords: ["trigonometry", "fourier", "sine"] },
  { id: "euclidean-geometry", label: "Euclidean geometry", keywords: ["euclidean", "triangle", "polygon"] },
  { id: "analytic-geometry", label: "Analytic geometry", keywords: ["analytic geometry", "conic", "ellipse"] },
  { id: "linear-algebra", label: "Linear algebra", keywords: ["linear algebra", "matrix", "eigen"] },
  { id: "numerical-linear-algebra", label: "Numerical linear algebra", keywords: ["numerical linear algebra", "svd", "conditioning"] },
  { id: "complex-analysis", label: "Complex numbers and complex analysis", keywords: ["complex", "mobius", "roots"] },
  { id: "calculus", label: "Calculus", keywords: ["calculus", "derivative", "integral"] },
  { id: "series-approximation", label: "Series and approximations", keywords: ["series", "taylor", "approximation"] },
  { id: "ode-dynamical-systems", label: "ODEs and dynamical systems", keywords: ["ode", "dynamical", "phase"] },
  { id: "multivariable-calculus", label: "Multivariable calculus", keywords: ["multivariable", "scalar field", "gradient"] },
  { id: "vector-calculus", label: "Vector calculus", keywords: ["vector calculus", "circulation", "potential"] },
  { id: "pde-modeling", label: "PDEs and mathematical modeling", keywords: ["pde", "laplace", "grid"] },
  { id: "probability", label: "Probability", keywords: ["probability", "binomial", "poisson"] },
  { id: "statistics", label: "Statistics", keywords: ["statistics", "regression", "histogram"] },
  { id: "statistical-learning", label: "Statistical learning", keywords: ["statistical learning", "bayesian", "regularization"] },
  { id: "ml-deep-learning", label: "ML and deep learning", keywords: ["ml", "neural", "attention"] },
  { id: "matrix-calculus-autodiff", label: "Matrix calculus and autodiff", keywords: ["matrix calculus", "autodiff", "jacobian"] },
  { id: "optimization", label: "Optimization", keywords: ["optimization", "convex", "gradient descent"] },
  { id: "operations-research", label: "Operations research", keywords: ["operations research", "simplex", "flow"] },
  { id: "numerical-methods", label: "Numerical methods", keywords: ["numerical methods", "newton", "finite difference"] },
  { id: "stochastic-processes", label: "Stochastic processes", keywords: ["stochastic", "markov", "random walk"] },
  { id: "control-theory", label: "Control theory", keywords: ["control theory", "state space", "kalman"] },
  { id: "signals", label: "Signals and data processing", keywords: ["signals", "spectrum", "filter"] },
  { id: "space-mechanics", label: "Orbital and space mechanics", keywords: ["space", "kepler", "orbit"] },
  { id: "robotics-mechanics", label: "Robotics and mechanics", keywords: ["robotics", "kinematics", "manipulator"] },
  { id: "discrete-math", label: "Discrete mathematics", keywords: ["discrete", "combinatorics", "boolean"] },
  { id: "graph-network-science", label: "Graphs and network science", keywords: ["network science", "centrality", "bipartite"] },
  { id: "number-theory", label: "Number theory", keywords: ["number theory", "quadratic", "diophantine"] },
  { id: "logic-foundations", label: "Logic and foundations", keywords: ["logic", "truth table", "lattice"] },
  { id: "abstract-algebra", label: "Abstract algebra", keywords: ["abstract algebra", "finite field", "group"] },
  { id: "topology", label: "Topology", keywords: ["topology", "loop", "local charts"] },
  { id: "functional-analysis", label: "Functional analysis", keywords: ["functional analysis", "operator", "norm"] },
  { id: "measure-theory", label: "Measure and integration", keywords: ["measure", "sigma-algebra", "law of large numbers"] },
  { id: "differential-geometry", label: "Differential geometry", keywords: ["differential geometry", "geodesic", "curvature"] },
  { id: "information-theory", label: "Information theory", keywords: ["information theory", "entropy", "kl"] },
  { id: "cryptography-coding", label: "Coding and cryptography", keywords: ["cryptography", "error correction", "elliptic"] },
  { id: "math-physics", label: "Mathematical physics", keywords: ["mathematical physics", "oscillator", "phase space"] },
  { id: "finance-risk", label: "Financial math and risk", keywords: ["financial", "option", "portfolio"] },
  { id: "game-theory", label: "Game theory and decisions", keywords: ["game theory", "mixed strategies", "replicator"] },
  { id: "causality-experiments", label: "Causality and experiments", keywords: ["causality", "causal", "confounding"] },
  { id: "computational-complexity", label: "Computational complexity", keywords: ["computational complexity", "finite automata", "probabilistic computation"] },
  { id: "algebraic-geometry", label: "Algebraic geometry", keywords: ["algebraic geometry", "varieties", "singular points"] },
  { id: "lie-groups", label: "Lie groups and symmetries", keywords: ["lie groups", "so(2)", "quaternion"] },
  { id: "modern-statistics", label: "Modern statistics", keywords: ["modern statistics", "bootstrap", "mcmc"] },
  { id: "ml-optimization", label: "ML optimization", keywords: ["ml optimization", "cross-entropy", "descent trajectory"] },
  { id: "orbital-navigation", label: "Orbital navigation", keywords: ["orbital navigation", "orbit rendezvous", "orbit uncertainty"] },
  { id: "scientific-ml", label: "Scientific ML", keywords: ["scientific ml", "physics-informed", "neural ode"] },
  { id: "graph-algorithms", label: "Graph algorithms", keywords: ["graph algorithms", "shortest path", "weighted centrality"] },
  { id: "linear-solvers", label: "Linear systems and solvers", keywords: ["linear systems", "3x3 solve", "engineering balance"] },
  { id: "data-modeling", label: "Data and modeling", keywords: ["data modeling", "linear regression", "residual analysis"] },
  { id: "numerical-ode-solvers", label: "Numerical ODEs and simulations", keywords: ["numerical ode", "rk4", "nonlinear systems"] },
  { id: "pde-evolution", label: "PDE evolution and grids", keywords: ["pde evolution", "finite difference", "heat equation"] },
  { id: "hidden-probabilistic-models", label: "Hidden probabilistic models", keywords: ["hidden markov model", "hidden probabilistic", "bayesian filtering"] },
  { id: "reinforcement-learning", label: "Reinforcement learning", keywords: ["reinforcement learning", "mdp", "value iteration"] },
  { id: "scientific-server-stack", label: "Server scientific computing", keywords: ["scientific server", "scipy", "torch"] },
];

function librarySearchText(groups: MathTopicGroup[]) {
  return groups
    .flatMap((group) => [group.title, ...group.items.flatMap((item) => [item.title, item.id, item.input, ...(item.coverage ?? [])])])
    .join("\n")
    .toLowerCase();
}

export function auditModernMathCoverage(groups: MathTopicGroup[] = MATH_TOPIC_GROUPS): MathCoverageAudit {
  const searchText = librarySearchText(groups);
  const missingRequirements = MODERN_MATH_REQUIREMENTS.filter(
    (requirement) => !requirement.keywords.some((keyword) => searchText.includes(keyword.toLowerCase())),
  );
  const topicCount = groups.reduce((sum, group) => sum + group.items.length, 0);

  return {
    groupCount: groups.length,
    topicCount,
    requirementCount: MODERN_MATH_REQUIREMENTS.length,
    coveredRequirementCount: MODERN_MATH_REQUIREMENTS.length - missingRequirements.length,
    missingRequirements,
    completionClaimAllowed: false,
    completionBlocker:
      missingRequirements.length > 0
        ? "There are uncovered areas in the current coverage registry."
        : "Registry v5 is covered, though this is not a formal proof of 100% coverage of all modern mathematics.",
  };
}
