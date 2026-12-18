from __future__ import annotations

import math
import re
import time
import warnings
from typing import Any, Literal

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from scipy.fft import rfft, rfftfreq
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm, null_space
from scipy.optimize import OptimizeWarning, least_squares, minimize, root
from scipy.sparse import diags
from scipy.sparse.linalg import expm_multiply
from scipy.spatial.transform import Rotation
from sklearn.linear_model import LinearRegression
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

SCIENCE_IMPORTS = [
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("sympy", "sympy"),
    ("galois", "galois"),
    ("z3", "z3"),
    ("mpmath", "mpmath"),
    ("pandas", "pandas"),
    ("polars", "polars"),
    ("sklearn", "sklearn"),
    ("statsmodels", "statsmodels"),
    ("networkx", "networkx"),
    ("numba", "numba"),
    ("jax", "jax"),
    ("torch", "torch"),
    ("cvxpy", "cvxpy"),
    ("pulp", "pulp"),
    ("ortools", "ortools"),
    ("pyomo", "pyomo"),
    ("casadi", "casadi"),
    ("control", "control"),
    ("filterpy", "filterpy"),
    ("hmmlearn", "hmmlearn"),
    ("pgmpy", "pgmpy"),
    ("astropy", "astropy"),
    ("skfem", "skfem"),
    ("meshio", "meshio"),
    ("shapely", "shapely"),
]

MINUTE_CLASS_DEFAULT_SECONDS = 60.0
MINUTE_CLASS_MAX_SECONDS = 600.0
MINUTE_CLASS_DENSE_ELEMENTS = 250_000_000
MINUTE_CLASS_PAIRWISE_ELEMENTS = 250_000_000
MINUTE_CLASS_SOBOL_ELEMENTS = 120_000_000
MINUTE_CLASS_MONTE_CARLO_ELEMENTS = 250_000_000
MINUTE_CLASS_DENSE_CUBIC_ORDER = 1536


class LinearSolveRequest(BaseModel):
    matrix: list[list[float]]
    vector: list[float]


class RegressionRequest(BaseModel):
    points: list[tuple[float, float]]


class OdeRequest(BaseModel):
    system: Literal["harmonic", "damped", "lotka_volterra"] = "harmonic"
    initial: tuple[float, float] = (1.0, 0.0)
    t0: float = 0.0
    t1: float = 6.283185307179586
    steps: int = Field(default=120, ge=8, le=20_000)


class HmmForwardRequest(BaseModel):
    transition: list[list[float]]
    emission: list[list[float]]
    observations: list[int]


class RlGridRequest(BaseModel):
    width: int = Field(ge=2, le=256)
    height: int = Field(ge=2, le=256)
    goal: tuple[int, int]
    gamma: float = Field(default=0.9, ge=0.0, lt=1.0)
    iterations: int = Field(default=24, ge=1, le=10_000)


class SymbolicCalculusRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=2_000)
    variable: str = Field(default="x", pattern=r"^[A-Za-z]$")


class FftSpectrumRequest(BaseModel):
    samples: list[float] = Field(min_length=8, max_length=262_144)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    top_n: int = Field(default=5, ge=1, le=256)


class OptimizeQuadraticRequest(BaseModel):
    start: tuple[float, float] = (0.0, 0.0)
    center: tuple[float, float] = (2.0, -1.0)


class ConvexPortfolioRequest(BaseModel):
    expected_returns: list[float] = Field(min_length=2, max_length=512)
    covariance: list[list[float]]
    target_return: float


class ConvexQpRequest(BaseModel):
    p: list[list[float]] = Field(min_length=1, max_length=4096)
    q: list[float] = Field(min_length=1, max_length=4096)
    g: list[list[float]] = Field(min_length=1, max_length=250_000)
    h: list[float] = Field(min_length=1, max_length=250_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class AutodiffLocalRequest(BaseModel):
    function: Literal["rosenbrock", "sphere", "beale"] = "rosenbrock"
    point: list[float] = Field(min_length=1, max_length=100_000)
    order: int = Field(default=2, ge=1, le=2)


class ControlLqrRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    q: list[list[float]]
    r: list[list[float]]
    x0: list[float] = Field(min_length=1, max_length=1024)
    t1: float = Field(default=5.0, gt=0.0, le=3_600.0)
    steps: int = Field(default=80, ge=8, le=100_000)


class StatModelRequest(BaseModel):
    y: list[float] = Field(min_length=3, max_length=100_000)
    x: list[list[float]]
    add_intercept: bool = True


class LinearConstraint(BaseModel):
    coefficients: list[float] = Field(min_length=1, max_length=512)
    sense: Literal["<=", ">=", "="]
    rhs: float


class LinearProgramRequest(BaseModel):
    objective: list[float] = Field(min_length=1, max_length=512)
    constraints: list[LinearConstraint] = Field(min_length=1, max_length=10_000)
    maximize: bool = True


class IntegerLinearConstraint(BaseModel):
    coefficients: list[int] = Field(min_length=1, max_length=256)
    sense: Literal["<=", ">=", "="]
    rhs: int


class IntegerProgramRequest(BaseModel):
    objective: list[int] = Field(min_length=1, max_length=256)
    constraints: list[IntegerLinearConstraint] = Field(min_length=1, max_length=5_000)
    upper_bounds: list[int] = Field(min_length=1, max_length=256)
    maximize: bool = True
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class KnapsackItem(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    weight: float = Field(gt=0.0, le=1_000_000.0)
    value: float = Field(ge=-1_000_000.0, le=1_000_000.0)


class KnapsackRequest(BaseModel):
    capacity: float = Field(gt=0.0, le=1_000_000_000.0)
    items: list[KnapsackItem] = Field(min_length=1, max_length=5_000)


class GeneratorSpec(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    cost: float = Field(ge=0.0, le=1_000_000.0)
    min: float = Field(default=0.0, ge=0.0, le=1_000_000_000.0)
    max: float = Field(gt=0.0, le=1_000_000_000.0)


class EnergyDispatchRequest(BaseModel):
    demand: float = Field(ge=0.0, le=1_000_000_000.0)
    generators: list[GeneratorSpec] = Field(min_length=1, max_length=5_000)


class CasadiNlpRequest(BaseModel):
    function: Literal["rosenbrock", "sphere"] = "rosenbrock"
    start: tuple[float, float] = (-1.2, 1.0)
    x_plus_y_max: float = Field(default=1.5, ge=-1_000.0, le=1_000.0)


class WetGrassBayesRequest(BaseModel):
    wet_grass: Literal["dry", "wet"] = "wet"
    sprinkler: Literal["off", "on"] | None = None


class GaussianHmmRequest(BaseModel):
    observations: list[float] = Field(min_length=4, max_length=100_000)
    components: int = Field(default=2, ge=2, le=8)
    iterations: int = Field(default=50, ge=1, le=500)


class GeometryOverlayRequest(BaseModel):
    polygon: list[tuple[float, float]] = Field(min_length=3, max_length=10_000)
    clip: list[tuple[float, float]] = Field(min_length=3, max_length=10_000)


class DataFrameRow(BaseModel):
    group: str = Field(min_length=1, max_length=128)
    value: float


class DataFrameStatsRequest(BaseModel):
    rows: list[DataFrameRow] = Field(min_length=1, max_length=100_000)
    engine: Literal["pandas", "polars"] = "polars"


class NumbaLogisticRequest(BaseModel):
    r: float = Field(gt=0.0, le=4.0)
    x0: float = Field(gt=0.0, lt=1.0)
    steps: int = Field(default=256, ge=1, le=1_000_000)


class WeightedEdge(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)
    weight: float = Field(gt=0.0, le=1_000_000.0)


class GraphShortestPathRequest(BaseModel):
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)


class GraphAnalysisRequest(BaseModel):
    directed: bool = False
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)
    source: str | None = Field(default=None, min_length=1, max_length=64)
    target: str | None = Field(default=None, min_length=1, max_length=64)
    metrics: list[Literal["shortest_path", "pagerank", "betweenness"]] = Field(default_factory=lambda: ["shortest_path"])


class Kalman1dRequest(BaseModel):
    measurements: list[float] = Field(min_length=1, max_length=100_000)
    initial_position: float = 0.0
    initial_velocity: float = 1.0
    dt: float = Field(default=1.0, gt=0.0, le=60.0)
    measurement_variance: float = Field(default=0.1, gt=0.0, le=1_000.0)
    process_variance: float = Field(default=0.01, ge=0.0, le=1_000.0)


class CircularOrbitRequest(BaseModel):
    body: Literal["earth", "mars"] = "earth"
    altitude_km: float = Field(default=400.0, ge=0.0, le=1_000_000.0)


class FemPoisson1dRequest(BaseModel):
    elements: int = Field(default=8, ge=2, le=20_000)
    load: float = Field(default=1.0, ge=-1_000.0, le=1_000.0)


class LinalgDecomposeRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=2048)
    symmetric: bool | None = None
    include_vectors: bool = False


class SparseEntry(BaseModel):
    row: int = Field(ge=0)
    col: int = Field(ge=0)
    value: float


class SparseSolveRequest(BaseModel):
    size: int = Field(ge=1, le=200_000)
    entries: list[SparseEntry] = Field(min_length=1, max_length=2_000_000)
    vector: list[float] = Field(min_length=1, max_length=200_000)


class QuadIntegralRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=2_000)
    variable: str = Field(default="x", pattern=r"^[A-Za-z]$")
    lower: float
    upper: float
    eps_abs: float = Field(default=1e-9, gt=0.0, le=1e-3)
    eps_rel: float = Field(default=1e-9, gt=0.0, le=1e-3)
    limit: int = Field(default=200, ge=50, le=5_000)


class LowRankSvdRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=100_000)
    rank: int = Field(default=2, ge=1, le=2048)


class EntropyDivergenceRequest(BaseModel):
    p: list[float] = Field(min_length=2, max_length=1_000_000)
    q: list[float] | None = Field(default=None, min_length=2, max_length=1_000_000)
    joint: list[list[float]] | None = Field(default=None, min_length=2, max_length=4096)
    base: Literal["bits", "nats"] = "bits"


class CtmcTransitionRequest(BaseModel):
    generator: list[list[float]] = Field(min_length=2, max_length=2048)
    t: float = Field(gt=0.0, le=1_000_000.0)


class MarkovAbsorptionRequest(BaseModel):
    transition: list[list[float]] = Field(min_length=2, max_length=4096)
    absorbing: list[int] = Field(min_length=1, max_length=4096)
    start: int = Field(ge=0)


class SparsePoisson2dCgRequest(BaseModel):
    nx: int = Field(default=32, ge=2, le=512)
    ny: int = Field(default=32, ge=2, le=512)
    rhs: Literal["ones", "center"] = "ones"
    tolerance: float = Field(default=1e-9, gt=0.0, le=1e-3)
    max_iterations: int = Field(default=100_000, ge=10, le=1_000_000)


class SparseEigenmodes2dRequest(BaseModel):
    nx: int = Field(default=16, ge=2, le=256)
    ny: int = Field(default=16, ge=2, le=256)
    k: int = Field(default=4, ge=1, le=64)
    tolerance: float = Field(default=1e-9, gt=0.0, le=1e-3)


class FemPoisson2dRequest(BaseModel):
    refinement: int = Field(default=2, ge=0, le=7)
    load: float = Field(default=1.0, ge=-1_000.0, le=1_000.0)


class NonlinearLeastSquaresRequest(BaseModel):
    model: Literal["exp", "logistic", "sin"] = "exp"
    x: list[float] = Field(min_length=2, max_length=100_000)
    y: list[float] = Field(min_length=2, max_length=100_000)
    initial: list[float] = Field(min_length=2, max_length=4)
    max_evaluations: int = Field(default=20_000, ge=10, le=1_000_000)


class RootSystemRequest(BaseModel):
    system: Literal["circle_line", "rosenbrock_stationary"] = "circle_line"
    start: list[float] = Field(min_length=2, max_length=2)


class InterpolationRequest(BaseModel):
    x: list[float] = Field(min_length=2, max_length=1_000_000)
    y: list[float] = Field(min_length=2, max_length=1_000_000)
    query: list[float] = Field(min_length=1, max_length=100_000)
    method: Literal["linear", "cubic", "pchip"] = "cubic"


class DistributionEvalRequest(BaseModel):
    distribution: Literal["normal", "poisson", "binomial", "beta", "gamma"] = "normal"
    parameters: dict[str, float] = Field(default_factory=dict)
    points: list[float] = Field(default_factory=list, max_length=100_000)
    quantiles: list[float] = Field(default_factory=list, max_length=100_000)


class QuasiMonteCarloRequest(BaseModel):
    function: Literal["sum_squares", "unit_ball_indicator"] = "sum_squares"
    dimensions: int = Field(default=2, ge=1, le=64)
    samples_power: int = Field(default=8, ge=1, le=22)


class SignalFilterRequest(BaseModel):
    samples: list[float] = Field(min_length=16, max_length=1_000_000)
    sample_rate: float = Field(gt=0.0, le=10_000_000.0)
    cutoff: float = Field(gt=0.0)
    order: int = Field(default=4, ge=1, le=12)


class StateSpaceDiscretizeRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    c: list[list[float]]
    d: list[list[float]]
    dt: float = Field(gt=0.0, le=1_000_000.0)
    method: Literal["zoh", "bilinear", "euler", "backward_diff"] = "zoh"


class MlClassifierRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    labels: list[int] = Field(min_length=2, max_length=1_000_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)


class TimeSeriesForecastRequest(BaseModel):
    series: list[float] = Field(min_length=4, max_length=1_000_000)
    lags: int = Field(default=1, ge=1, le=256)
    steps: int = Field(default=1, ge=1, le=10_000)
    trend: Literal["n", "c", "t", "ct"] = "ct"


class SpatialTriangulationRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=1_000_000)


class TensorContractRequest(BaseModel):
    equation: str = Field(min_length=1, max_length=256, pattern=r"^[A-Za-z,.\-\s>]+$")
    operands: list[Any] = Field(min_length=1, max_length=64)


class SpecialFunctionsRequest(BaseModel):
    functions: list[Literal["gamma", "erf", "j0", "j1", "airy_ai"]] = Field(min_length=1, max_length=8)
    x: list[float] = Field(min_length=1, max_length=1_000_000)


class ClusterKMeansRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    k: int = Field(ge=1, le=1024)
    init_centers: list[list[float]] | None = Field(default=None, max_length=1024)


class SvmMarginClassifierRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[int] = Field(min_length=2, max_length=1_000_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    c: float = Field(default=1_000_000.0, gt=0.0, le=1_000_000_000.0)


class GaussianProcessSurrogateRequest(BaseModel):
    x: list[list[float]] = Field(min_length=1, max_length=100_000)
    y: list[float] = Field(min_length=1, max_length=100_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    length_scale: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    alpha: float = Field(default=1e-10, gt=0.0, le=1.0)


class TorchConv2dRequest(BaseModel):
    image: Any
    kernel: Any
    stride: int = Field(default=1, ge=1, le=64)
    padding: int = Field(default=0, ge=0, le=128)


class BayesianLinearUpdateRequest(BaseModel):
    prior_mean: list[float] = Field(min_length=1, max_length=4096)
    prior_cov: list[list[float]] = Field(min_length=1, max_length=4096)
    x: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    y: list[float] = Field(min_length=1, max_length=1_000_000)
    noise_variance: float = Field(gt=0.0, le=1_000_000.0)


class OptimalTransportSinkhornRequest(BaseModel):
    a: list[float] = Field(min_length=1, max_length=100_000)
    b: list[float] = Field(min_length=1, max_length=100_000)
    cost: list[list[float]] = Field(min_length=1, max_length=100_000)
    epsilon: float = Field(default=0.1, gt=0.0, le=1_000_000.0)
    max_iterations: int = Field(default=10_000, ge=1, le=1_000_000)
    tolerance: float = Field(default=1e-9, gt=0.0, le=1e-3)


class KeplerPropagateRequest(BaseModel):
    mu: float = Field(gt=0.0)
    a_km: float = Field(gt=0.0)
    e: float = Field(ge=0.0, lt=1.0)
    i_deg: float = 0.0
    raan_deg: float = 0.0
    argp_deg: float = 0.0
    nu_deg: float = 0.0
    dt_s: float = Field(default=0.0, ge=-1_000_000_000.0, le=1_000_000_000.0)


class RigidBodyAttitudeRequest(BaseModel):
    euler_deg: tuple[float, float, float]
    sequence: Literal["xyz", "zyx", "zxz", "zyz"] = "zyx"
    dt_s: float = Field(ge=0.0, le=1_000_000.0)
    body_rate: tuple[float, float, float]


class HeatEquation1dRequest(BaseModel):
    nx: int = Field(default=33, ge=3, le=100_000)
    alpha: float = Field(gt=0.0, le=1_000_000.0)
    length: float = Field(default=1.0, gt=0.0)
    dt: float = Field(gt=0.0, le=1_000_000.0)
    steps: int = Field(ge=1, le=1_000_000)
    initial: Literal["sin_pi", "center_pulse"] = "sin_pi"


class BeamDeflectionEulerRequest(BaseModel):
    beam: Literal["simply_supported"] = "simply_supported"
    load: Literal["uniform"] = "uniform"
    L: float = Field(gt=0.0)
    w: float = Field(ge=0.0)
    E: float = Field(gt=0.0)
    I: float = Field(gt=0.0)


class LatinHypercubeDesignRequest(BaseModel):
    dimensions: int = Field(ge=1, le=1024)
    samples: int = Field(ge=1, le=1_000_000)
    scramble: bool = False
    seed: int | None = None


class NearestNeighborsRequest(BaseModel):
    points: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    k: int = Field(default=1, ge=1, le=10_000)


class ClassificationMetricsRequest(BaseModel):
    y_true: list[int] = Field(min_length=2, max_length=1_000_000)
    y_score: list[float] = Field(min_length=2, max_length=1_000_000)
    threshold: float = Field(default=0.5)
    positive_label: int = 1


class CovarianceShrinkageRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    method: Literal["ledoit_wolf", "oas"] = "ledoit_wolf"


class BvpSolveRequest(BaseModel):
    problem: Literal["sin_dirichlet"] = "sin_dirichlet"
    x0: float = 0.0
    x1: float = Field(default=1.5707963267948966)
    ya: float = 0.0
    yb: float = 1.0
    nodes: int = Field(default=16, ge=4, le=20_000)
    tolerance: float = Field(default=1e-6, gt=0.0, le=1e-2)
    max_nodes: int = Field(default=100_000, ge=10, le=1_000_000)


class MatrixExponentialActionRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=4096)
    vector: list[float] = Field(min_length=1, max_length=4096)
    t: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)


class ModalAnalysisRequest(BaseModel):
    mass: list[list[float]] = Field(min_length=1, max_length=2048)
    stiffness: list[list[float]] = Field(min_length=1, max_length=2048)


class ControllabilityObservabilityRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    c: list[list[float]]
    tolerance: float | None = Field(default=None, gt=0.0)


class GeodeticEcefRequest(BaseModel):
    lat_deg: float = Field(ge=-90.0, le=90.0)
    lon_deg: float = Field(ge=-180.0, le=180.0)
    height_m: float = Field(default=0.0, ge=-10_000_000.0, le=100_000_000.0)


class ProcrustesAlignRequest(BaseModel):
    source: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    target: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    allow_reflection: bool = False


class LinearAssignmentRequest(BaseModel):
    cost: list[list[float]] = Field(min_length=1, max_length=100_000)


class NnlsFitRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    b: list[float] = Field(min_length=1, max_length=1_000_000)


class UnscentedTransformRequest(BaseModel):
    mean: list[float] = Field(min_length=1, max_length=4096)
    covariance: list[list[float]] = Field(min_length=1, max_length=4096)
    function: Literal["identity", "square", "sin"] = "square"
    alpha: float = Field(default=1.0, gt=0.0, le=10.0)
    beta: float = Field(default=2.0, ge=0.0, le=10.0)
    kappa: float = Field(default=0.0, ge=-4096.0, le=4096.0)


class FrequencyResponseBodeRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    c: list[list[float]]
    d: list[list[float]]
    w: list[float] = Field(min_length=1, max_length=100_000)


class MpcQuadraticRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    x0: list[float] = Field(min_length=1, max_length=1024)
    horizon: int = Field(default=8, ge=1, le=10_000)
    u_max: float = Field(gt=0.0, le=1_000_000.0)
    q_weight: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    r_weight: float = Field(default=0.1, ge=0.0, le=1_000_000.0)
    terminal_weight: float = Field(default=10.0, ge=0.0, le=1_000_000.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class SystemIdentificationArxRequest(BaseModel):
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    u: list[float] = Field(min_length=3, max_length=1_000_000)
    na: int = Field(default=1, ge=1, le=256)
    nb: int = Field(default=1, ge=1, le=256)
    include_intercept: bool = True


class ParticleFilter1dRequest(BaseModel):
    measurements: list[float] = Field(min_length=1, max_length=100_000)
    particles: int = Field(default=512, ge=64, le=1_000_000)
    seed: int | None = 7
    process_std: float = Field(default=0.05, gt=0.0, le=1_000_000.0)
    measurement_std: float = Field(default=0.25, gt=0.0, le=1_000_000.0)
    prior_mean: float = 0.0
    prior_std: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class NBodyPropagateRequest(BaseModel):
    masses: list[float] = Field(min_length=2, max_length=256)
    positions: list[list[float]] = Field(min_length=2, max_length=256)
    velocities: list[list[float]] = Field(min_length=2, max_length=256)
    t1: float = Field(gt=0.0, le=1_000_000.0)
    gravitational_constant: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    steps: int = Field(default=64, ge=2, le=10_000)


class HohmannTransferRequest(BaseModel):
    r1_km: float = Field(gt=0.0)
    r2_km: float = Field(gt=0.0)
    mu: float = Field(gt=0.0)


class SiteAltAzRequest(BaseModel):
    lat_deg: float = Field(ge=-90.0, le=90.0)
    lon_deg: float = Field(ge=-180.0, le=180.0)
    height_m: float = 0.0
    ra_deg: float = Field(ge=0.0, lt=360.0)
    dec_deg: float = Field(ge=-90.0, le=90.0)
    time: str = Field(min_length=4, max_length=64)


class DbscanClusterRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    eps: float = Field(gt=0.0, le=1_000_000.0)
    min_samples: int = Field(default=5, ge=1, le=100_000)


class GaussianMixtureFitRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    components: int = Field(default=2, ge=1, le=256)
    seed: int | None = 7
    iterations: int = Field(default=100, ge=1, le=10_000)


class IsolationForestAnomalyRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    contamination: float = Field(default=0.1, gt=0.0, lt=0.5)
    seed: int | None = 7


class KernelPcaEmbedRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=20_000)
    kernel: Literal["linear", "rbf", "poly", "cosine"] = "rbf"
    components: int = Field(default=2, ge=1, le=256)
    gamma: float | None = Field(default=None, gt=0.0)


class SpectralCoherenceRequest(BaseModel):
    x: list[float] = Field(min_length=4, max_length=1_000_000)
    y: list[float] = Field(min_length=4, max_length=1_000_000)
    fs: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    nperseg: int | None = Field(default=None, ge=2, le=1_000_000)


class HilbertEnvelopeRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=1_000_000)
    fs: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)


class LambertTransferRequest(BaseModel):
    mu: float = Field(gt=0.0, le=1_000_000_000.0)
    r1_km: list[float] = Field(min_length=3, max_length=3)
    r2_km: list[float] = Field(min_length=3, max_length=3)
    tof_s: float = Field(gt=0.0, le=10_000_000.0)
    max_evaluations: int = Field(default=80, ge=10, le=1_000)


class GroundTrackGeodeticRequest(BaseModel):
    a_km: float = Field(gt=0.0, le=10_000_000.0)
    e: float = Field(default=0.0, ge=0.0, lt=1.0)
    i_deg: float = Field(default=0.0, ge=0.0, le=180.0)
    raan_deg: float = Field(default=0.0, ge=0.0, lt=360.0)
    argp_deg: float = Field(default=0.0, ge=0.0, lt=360.0)
    nu_deg: float = Field(default=0.0, ge=0.0, lt=360.0)
    epochs_s: list[float] = Field(min_length=1, max_length=100_000)
    epoch: str = Field(default="2026-01-01T00:00:00", min_length=4, max_length=64)
    mu: float = Field(default=398600.4418, gt=0.0)


class EclipseGeometryRequest(BaseModel):
    sat_eci_km: list[float] = Field(min_length=3, max_length=3)
    sun_eci_km: list[float] = Field(min_length=3, max_length=3)
    earth_radius_km: float = Field(default=6378.137, gt=0.0)


class PidStepResponseRequest(BaseModel):
    num: list[float] = Field(min_length=1, max_length=256)
    den: list[float] = Field(min_length=1, max_length=256)
    kp: float = Field(ge=-1_000_000.0, le=1_000_000.0)
    ki: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    kd: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    t_final: float = Field(default=10.0, gt=0.0, le=100_000.0)
    steps: int = Field(default=512, ge=16, le=100_000)


class LyapunovSolveRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=4096)
    q: list[list[float]] = Field(min_length=1, max_length=4096)


class WaveEquation1dRequest(BaseModel):
    nx: int = Field(default=33, ge=3, le=200_000)
    c: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    length: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dt: float = Field(default=0.002, gt=0.0, le=1_000.0)
    steps: int = Field(default=100, ge=1, le=1_000_000)
    initial: Literal["sin_pi", "pluck"] = "sin_pi"


class FlowEdge(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)
    capacity: float = Field(ge=0.0, le=1_000_000_000.0)


class MaxFlowMinCutRequest(BaseModel):
    edges: list[FlowEdge] = Field(min_length=1, max_length=1_000_000)
    source: str = Field(min_length=1, max_length=64)
    sink: str = Field(min_length=1, max_length=64)


class CommunityEdge(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)
    weight: float = Field(default=1.0, ge=0.0, le=1_000_000_000.0)


class GraphCommunityLouvainRequest(BaseModel):
    edges: list[CommunityEdge] = Field(min_length=1, max_length=1_000_000)
    seed: int | None = 7
    resolution: float = Field(default=1.0, gt=0.0, le=100.0)


class PersistentHomologyH0Request(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=20_000)


class LassoRegressionRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[float] = Field(min_length=2, max_length=1_000_000)
    alpha: float = Field(default=0.01, ge=0.0, le=1_000_000.0)
    fit_intercept: bool = True


class PermutationImportanceRequest(BaseModel):
    x: list[list[float]] = Field(min_length=4, max_length=1_000_000)
    y: list[int] = Field(min_length=4, max_length=1_000_000)
    repeats: int = Field(default=20, ge=2, le=1_000)
    seed: int | None = 7


class TsneEmbedRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=20_000)
    perplexity: float = Field(default=2.0, gt=0.0)
    seed: int | None = 7
    iterations: int = Field(default=500, ge=250, le=10_000)


class BayesianNetworkInferenceRequest(BaseModel):
    edges: list[tuple[str, str]] = Field(min_length=0, max_length=1024)
    query: str = Field(min_length=1, max_length=64)
    evidence: dict[str, int] = Field(default_factory=dict)
    cpds: dict[str, Any] | None = None


class McmcMetropolisRequest(BaseModel):
    target: Literal["normal", "bimodal"] = "normal"
    mean: float = 0.0
    std: float = Field(default=1.0, gt=0.0)
    steps: int = Field(default=2_000, ge=100, le=5_000_000)
    burn_in: int = Field(default=200, ge=0, le=1_000_000)
    proposal_std: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    seed: int | None = 7


class WelchPsdRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=1_000_000)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    nperseg: int | None = Field(default=None, ge=2, le=1_000_000)


class PcaDecomposeRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    components: int = Field(default=2, ge=1, le=1024)
    whiten: bool = False


class NmfFactorizationRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    rank: int = Field(default=2, ge=1, le=512)
    iterations: int = Field(default=1_000, ge=50, le=100_000)
    seed: int | None = 7


class CcaAnalysisRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    components: int = Field(default=1, ge=1, le=128)


class LogisticRegressionFitRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[int] = Field(min_length=2, max_length=1_000_000)
    query: list[list[float]] = Field(default_factory=list, max_length=100_000)
    c: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class RandomForestClassifierRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[int] = Field(min_length=2, max_length=1_000_000)
    query: list[list[float]] = Field(default_factory=list, max_length=100_000)
    trees: int = Field(default=100, ge=1, le=10_000)
    max_depth: int | None = Field(default=None, ge=1, le=1_000)
    seed: int | None = 7


class GaussianKdeRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    points: list[list[float]] = Field(min_length=1, max_length=100_000)
    bandwidth: float | Literal["scott", "silverman"] | None = None


class HypothesisTestRequest(BaseModel):
    test: Literal["ttest_1samp", "ttest_ind", "ks_normal", "chi_square"] = "ttest_1samp"
    sample: list[float] = Field(min_length=2, max_length=1_000_000)
    other: list[float] | None = Field(default=None, max_length=1_000_000)
    popmean: float = 0.0
    expected: list[float] | None = Field(default=None, max_length=1_000_000)


class BootstrapCiRequest(BaseModel):
    sample: list[float] = Field(min_length=2, max_length=1_000_000)
    statistic: Literal["mean", "median"] = "mean"
    resamples: int = Field(default=1_000, ge=100, le=1_000_000)
    confidence: float = Field(default=0.95, gt=0.0, lt=1.0)
    seed: int | None = 7


class AnovaOnewayRequest(BaseModel):
    groups: list[list[float]] = Field(min_length=2, max_length=10_000)


class StftSpectrogramRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=1_000_000)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    nperseg: int | None = Field(default=None, ge=2, le=1_000_000)


class CrossCorrelationRequest(BaseModel):
    x: list[float] = Field(min_length=1, max_length=1_000_000)
    y: list[float] = Field(min_length=1, max_length=1_000_000)
    mode: Literal["full", "same", "valid"] = "full"


class PeakDetectionRequest(BaseModel):
    samples: list[float] = Field(min_length=3, max_length=1_000_000)
    height: float | None = None
    distance: int | None = Field(default=None, ge=1, le=1_000_000)
    prominence: float | None = Field(default=None, ge=0.0)


class ConvexHullRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=200_000)


class VoronoiDiagramRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=50_000)


class PolePlacementRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    poles: list[float] = Field(min_length=1, max_length=1024)


class RiccatiSolveRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    q: list[list[float]]
    r: list[list[float]]


class QuantileRegressionRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[float] = Field(min_length=2, max_length=1_000_000)
    quantile: float = Field(default=0.5, gt=0.0, lt=1.0)
    add_intercept: bool = True


class StlDecomposeRequest(BaseModel):
    series: list[float] = Field(min_length=5, max_length=1_000_000)
    period: int = Field(ge=2, le=100_000)
    robust: bool = False


class KaplanMeierSurvivalRequest(BaseModel):
    durations: list[float] = Field(min_length=1, max_length=1_000_000)
    events: list[int] = Field(min_length=1, max_length=1_000_000)


class GaussianCopulaFitRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=3, max_length=1_000_000)


class IcaUnmixRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    components: int = Field(default=2, ge=1, le=512)
    seed: int | None = 7


class NearestCorrelationSdpRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=2, max_length=4096)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class TspRouteOrtoolsRequest(BaseModel):
    distance: list[list[int]] = Field(min_length=2, max_length=1024)
    start: int = Field(default=0, ge=0)
    time_limit_seconds: int = Field(default=int(MINUTE_CLASS_DEFAULT_SECONDS), ge=1, le=int(MINUTE_CLASS_MAX_SECONDS))


class JobShopScheduleRequest(BaseModel):
    jobs: list[list[tuple[int, int]]] = Field(min_length=1, max_length=1000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class MinCostFlowEdge(BaseModel):
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)
    capacity: float = Field(ge=0.0, le=1_000_000_000.0)
    cost: float = Field(ge=-1_000_000.0, le=1_000_000.0)


class MinCostFlowRequest(BaseModel):
    supplies: dict[str, float] = Field(min_length=2, max_length=200_000)
    edges: list[MinCostFlowEdge] = Field(min_length=1, max_length=1_000_000)


class VoronoiCellAreasRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=10_000)
    bbox: tuple[float, float, float, float]


class BlackScholesGreeksRequest(BaseModel):
    spot: float = Field(gt=0.0)
    strike: float = Field(gt=0.0)
    rate: float = Field(ge=-1.0, le=1.0)
    vol: float = Field(gt=0.0, le=10.0)
    time: float = Field(gt=0.0, le=1_000.0)
    dividend: float = Field(default=0.0, ge=-1.0, le=1.0)


class CvarRiskRequest(BaseModel):
    losses: list[float] = Field(min_length=2, max_length=1_000_000)
    alpha: float = Field(gt=0.0, lt=1.0)


class ReactionDiffusion1dRequest(BaseModel):
    nx: int = Field(default=21, ge=3, le=200_000)
    diffusion: float = Field(default=0.01, ge=0.0, le=1_000_000.0)
    reaction: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    length: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    t1: float = Field(default=0.1, gt=0.0, le=10_000.0)
    initial: Literal["pulse", "sin_pi"] = "pulse"
    steps: int = Field(default=200, ge=1, le=1_000_000)


class SobolSensitivityRequest(BaseModel):
    function: Literal["linear_1_2", "ishigami"] = "linear_1_2"
    bounds: list[tuple[float, float]] = Field(min_length=1, max_length=64)
    samples_power: int = Field(default=8, ge=4, le=22)
    seed: int | None = 7


class GlobalOptimizationRequest(BaseModel):
    function: Literal["rastrigin", "sphere", "rosenbrock"] = "rastrigin"
    bounds: list[tuple[float, float]] = Field(min_length=1, max_length=128)
    seed: int | None = 7
    max_iterations: int = Field(default=1_000, ge=10, le=100_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class ViterbiDecodeRequest(BaseModel):
    transition: list[list[float]] = Field(min_length=2, max_length=4096)
    emission: list[list[float]] = Field(min_length=2, max_length=4096)
    observations: list[int] = Field(min_length=1, max_length=1_000_000)
    start: list[float] | None = Field(default=None, min_length=2, max_length=4096)


class KalmanRtsSmoother1dRequest(BaseModel):
    measurements: list[float] = Field(min_length=1, max_length=1_000_000)
    initial_position: float = 0.0
    initial_velocity: float = 0.0
    dt: float = Field(default=1.0, gt=0.0, le=60.0)
    measurement_variance: float = Field(default=0.1, gt=0.0, le=1_000.0)
    process_variance: float = Field(default=0.01, ge=0.0, le=1_000.0)


class DynamicTimeWarpingRequest(BaseModel):
    x: list[float] = Field(min_length=1, max_length=100_000)
    y: list[float] = Field(min_length=1, max_length=100_000)
    window: int | None = Field(default=None, ge=0, le=100_000)


class ChebyshevApproximationRequest(BaseModel):
    function: Literal["sin", "exp", "abs"] = "sin"
    degree: int = Field(default=8, ge=1, le=512)
    domain: tuple[float, float] = (-1.0, 1.0)
    samples: int = Field(default=257, ge=32, le=100_000)


class SpectralDifferentiationRequest(BaseModel):
    function: Literal["sin_pi", "cos_pi", "exp"] = "sin_pi"
    nodes: int = Field(default=33, ge=3, le=2048)


class FourierSeriesRequest(BaseModel):
    function: Literal["sin_plus_cos", "square", "sawtooth"] = "sin_plus_cos"
    harmonics: int = Field(default=8, ge=1, le=512)
    samples: int = Field(default=4096, ge=256, le=1_000_000)


class RobustRegressionRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    epsilon: float = Field(default=1.35, gt=1.0, le=10.0)


class TheilSenRegressionRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    seed: int | None = 7


class PropensityScoreMatchingRequest(BaseModel):
    treatment: list[int] = Field(min_length=4, max_length=1_000_000)
    outcome: list[float] = Field(min_length=4, max_length=1_000_000)
    covariates: list[list[float]] = Field(min_length=4, max_length=1_000_000)


class DifferenceInDifferencesRequest(BaseModel):
    treated_pre: list[float] = Field(min_length=1, max_length=1_000_000)
    treated_post: list[float] = Field(min_length=1, max_length=1_000_000)
    control_pre: list[float] = Field(min_length=1, max_length=1_000_000)
    control_post: list[float] = Field(min_length=1, max_length=1_000_000)


class TwoStageLeastSquaresRequest(BaseModel):
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    x_endog: list[float] = Field(min_length=3, max_length=1_000_000)
    instruments: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    controls: list[list[float]] = Field(default_factory=list, max_length=1_000_000)


class SpectralGraphPartitionRequest(BaseModel):
    edges: list[CommunityEdge] = Field(min_length=1, max_length=1_000_000)


class MatrixCompletionEntry(BaseModel):
    row: int = Field(ge=0)
    col: int = Field(ge=0)
    value: float


class MatrixCompletionLowRankRequest(BaseModel):
    rows: int = Field(ge=1, le=10_000)
    cols: int = Field(ge=1, le=10_000)
    observations: list[MatrixCompletionEntry] = Field(min_length=1, max_length=1_000_000)
    rank: int = Field(default=1, ge=1, le=256)
    iterations: int = Field(default=50, ge=1, le=10_000)
    regularization: float = Field(default=1e-6, ge=0.0, le=1_000.0)
    seed: int | None = 7


class LieBracket2dRequest(BaseModel):
    f: Literal["rotation", "radial", "shear_x", "constant_x"] = "rotation"
    g: Literal["rotation", "radial", "shear_x", "constant_x"] = "shear_x"
    point: tuple[float, float] = (1.0, 0.0)
    step: float = Field(default=1e-5, gt=0.0, le=1e-2)


class DiscreteRiccatiSolveRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    q: list[list[float]]
    r: list[list[float]]


class AutodiffJvpVjpRequest(BaseModel):
    function: Literal["square_sum", "rosenbrock", "sin_vector"] = "square_sum"
    point: list[float] = Field(min_length=1, max_length=100_000)
    direction: list[float] = Field(min_length=1, max_length=100_000)
    cotangent: list[float] | None = Field(default=None, max_length=100_000)


class NeuralTangentKernelRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=1, max_length=2048)
    hidden_units: int = Field(default=32, ge=1, le=2048)
    seed: int | None = 7


class OdeParameterSensitivityRequest(BaseModel):
    model: Literal["exponential", "logistic"] = "exponential"
    parameter: float = Field(default=0.5, ge=-100.0, le=100.0)
    initial: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    carrying_capacity: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    t1: float = Field(default=2.0, gt=0.0, le=3_600.0)
    steps: int = Field(default=100, ge=8, le=100_000)


class ExtendedKalmanFilterRequest(BaseModel):
    measurements: list[float] = Field(min_length=1, max_length=1_000_000)
    initial_state: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    initial_variance: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    process_variance: float = Field(default=1e-4, ge=0.0, le=1_000_000.0)
    measurement_variance: float = Field(default=1e-2, gt=0.0, le=1_000_000.0)


class RelativeOrbitCwRequest(BaseModel):
    mean_motion: float = Field(default=0.001027, gt=0.0, le=1.0)
    state0: list[float] = Field(default_factory=lambda: [100.0, 0.0, 0.0, 0.0, -0.2, 0.0], min_length=6, max_length=6)
    t1: float = Field(default=3600.0, ge=0.0, le=604_800.0)
    steps: int = Field(default=120, ge=2, le=100_000)


class WahbaAttitudeDeterminationRequest(BaseModel):
    reference_vectors: list[list[float]] = Field(min_length=2, max_length=100_000)
    body_vectors: list[list[float]] = Field(min_length=2, max_length=100_000)
    weights: list[float] | None = Field(default=None, max_length=100_000)


class DmdModesRequest(BaseModel):
    snapshots: list[list[float]] = Field(min_length=3, max_length=100_000)
    rank: int | None = Field(default=None, ge=1, le=4096)


class SecondOrderConeProgramRequest(BaseModel):
    objective: list[float] = Field(min_length=1, max_length=4096)
    equalities: list[list[float]] = Field(default_factory=list, max_length=250_000)
    rhs: list[float] = Field(default_factory=list, max_length=250_000)
    norm_bound: float = Field(default=1.0, ge=0.0, le=1_000_000_000.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class GmresSolveRequest(BaseModel):
    matrix: list[list[float]]
    vector: list[float] = Field(min_length=1, max_length=1_000_000)
    rtol: float = Field(default=1e-8, gt=0.0, le=1.0)
    atol: float = Field(default=0.0, ge=0.0, le=1.0)
    restart: int | None = Field(default=None, ge=1, le=10_000)
    maxiter: int | None = Field(default=None, ge=1, le=1_000_000)


class MatrixFunctionsRequest(BaseModel):
    matrix: list[list[float]]
    function: Literal["sqrt", "log", "fractional_power"] = "sqrt"
    power: float = Field(default=0.5, ge=-10.0, le=10.0)


class MultitaperPsdRequest(BaseModel):
    samples: list[float] = Field(min_length=8, max_length=1_048_576)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    time_bandwidth: float = Field(default=3.5, gt=1.0, le=32.0)
    tapers: int = Field(default=4, ge=1, le=128)


class ChangePointCusumRequest(BaseModel):
    series: list[float] = Field(min_length=4, max_length=1_000_000)
    min_segment: int = Field(default=2, ge=1, le=100_000)


class MultipleTestingFdrRequest(BaseModel):
    p_values: list[float] = Field(min_length=1, max_length=1_000_000)
    alpha: float = Field(default=0.05, gt=0.0, lt=1.0)
    method: Literal["fdr_bh", "fdr_by"] = "fdr_bh"


class CausalAipwRequest(BaseModel):
    treatment: list[int] = Field(min_length=4, max_length=1_000_000)
    outcome: list[float] = Field(min_length=4, max_length=1_000_000)
    covariates: list[list[float]] = Field(min_length=4, max_length=1_000_000)
    clip: float = Field(default=0.01, gt=0.0, lt=0.5)


class HankelSingularValuesRequest(BaseModel):
    a: list[list[float]]
    b: list[list[float]]
    c: list[list[float]]


class GraphicalLassoPrecisionRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    alpha: float = Field(default=0.01, ge=0.0, le=10.0)
    max_iter: int = Field(default=200, ge=1, le=10_000)


class SparseLsmrLeastSquaresRequest(BaseModel):
    matrix: list[list[float]]
    vector: list[float] = Field(min_length=1, max_length=1_000_000)
    damp: float = Field(default=0.0, ge=0.0, le=1_000_000.0)
    atol: float = Field(default=1e-8, gt=0.0, le=1.0)
    btol: float = Field(default=1e-8, gt=0.0, le=1.0)
    maxiter: int | None = Field(default=None, ge=1, le=1_000_000)


class BayesianOptimizationAcquisitionRequest(BaseModel):
    observed_x: list[list[float]] = Field(min_length=2, max_length=100_000)
    observed_y: list[float] = Field(min_length=2, max_length=100_000)
    candidates: list[list[float]] = Field(min_length=1, max_length=100_000)
    kind: Literal["expected_improvement", "probability_improvement", "upper_confidence_bound"] = "expected_improvement"
    xi: float = Field(default=0.01, ge=0.0, le=10.0)
    kappa: float = Field(default=2.0, ge=0.0, le=100.0)


class BasisPursuitL1Request(BaseModel):
    dictionary: list[list[float]]
    observation: list[float] = Field(min_length=1, max_length=1_000_000)
    tolerance: float = Field(default=1e-6, ge=0.0, le=1.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class OrthogonalMatchingPursuitRequest(BaseModel):
    dictionary: list[list[float]]
    observation: list[float] = Field(min_length=1, max_length=1_000_000)
    nonzero_count: int = Field(default=1, ge=1, le=10_000)


class RandomizedSvdRequest(BaseModel):
    matrix: list[list[float]]
    components: int = Field(default=2, ge=1, le=4096)
    oversamples: int = Field(default=10, ge=0, le=512)
    power_iterations: int = Field(default=2, ge=0, le=20)
    seed: int | None = 7


class IsomapEmbeddingRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=100_000)
    neighbors: int = Field(default=5, ge=1, le=1_000)
    components: int = Field(default=2, ge=1, le=512)


class BayesianGaussianMixtureRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=3, max_length=100_000)
    components: int = Field(default=3, ge=1, le=128)
    max_iter: int = Field(default=200, ge=1, le=10_000)
    seed: int | None = 7


class GaussianQuadratureRequest(BaseModel):
    rule: Literal["legendre", "hermite", "laguerre"] = "legendre"
    order: int = Field(default=8, ge=1, le=10_000)


class StochasticDifferentialEquationRequest(BaseModel):
    model: Literal["geometric_brownian", "ornstein_uhlenbeck"] = "geometric_brownian"
    x0: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    drift: float = Field(default=0.05, ge=-100.0, le=100.0)
    volatility: float = Field(default=0.2, ge=0.0, le=100.0)
    theta: float = Field(default=1.0, ge=0.0, le=100.0)
    mean_level: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    t1: float = Field(default=1.0, gt=0.0, le=3_600.0)
    steps: int = Field(default=252, ge=1, le=200_000)
    paths: int = Field(default=1_000, ge=1, le=100_000)
    seed: int | None = 7


class GaussianProcessClassifierRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=20_000)
    y: list[int] = Field(min_length=3, max_length=20_000)
    predict: list[list[float]] = Field(min_length=1, max_length=20_000)


class NonlinearMpcCasadiRequest(BaseModel):
    x0: float = Field(default=1.0, ge=-100.0, le=100.0)
    target: float = Field(default=0.0, ge=-100.0, le=100.0)
    horizon: int = Field(default=8, ge=1, le=2_000)
    dt: float = Field(default=0.1, gt=0.0, le=10.0)
    u_bound: float = Field(default=2.0, gt=0.0, le=1_000.0)
    state_weight: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    control_weight: float = Field(default=0.1, ge=0.0, le=1_000_000.0)
    terminal_weight: float = Field(default=2.0, ge=0.0, le=1_000_000.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class J2OrbitPrecessionRequest(BaseModel):
    semi_major_axis_m: float = Field(default=7_000_000.0, gt=1_000_000.0, le=1_000_000_000.0)
    eccentricity: float = Field(default=0.001, ge=0.0, lt=1.0)
    inclination_deg: float = Field(default=98.0, ge=0.0, le=180.0)
    mu_m3_s2: float = Field(default=3.986004418e14, gt=0.0)
    earth_radius_m: float = Field(default=6_378_137.0, gt=0.0)
    j2: float = Field(default=1.08262668e-3, ge=0.0, le=1.0)


class UnscentedKalmanFilterRequest(BaseModel):
    measurements: list[float] = Field(min_length=1, max_length=1_000_000)
    initial_state: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    initial_variance: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    process_variance: float = Field(default=1e-4, ge=0.0, le=1_000_000.0)
    measurement_variance: float = Field(default=1e-2, gt=0.0, le=1_000_000.0)


class TrussElement(BaseModel):
    node_i: int = Field(ge=0)
    node_j: int = Field(ge=0)
    area: float = Field(gt=0.0, le=1_000_000.0)
    young_modulus: float = Field(gt=0.0, le=1.0e15)


class TrussStaticAnalysisRequest(BaseModel):
    nodes: list[list[float]] = Field(min_length=2, max_length=100_000)
    elements: list[TrussElement] = Field(min_length=1, max_length=500_000)
    fixed_dofs: list[int] = Field(min_length=1, max_length=200_000)
    loads: list[float] = Field(min_length=4, max_length=200_000)


class ExtremeValueFitRequest(BaseModel):
    samples: list[float] = Field(min_length=5, max_length=1_000_000)
    distribution: Literal["genextreme", "genpareto"] = "genextreme"
    probability: float = Field(default=0.99, gt=0.0, lt=1.0)


class TrustConstrNlpRequest(BaseModel):
    problem: Literal["sphere_linear", "rosenbrock_circle"] = "sphere_linear"
    start: list[float] = Field(default_factory=lambda: [0.0, 0.0], min_length=2, max_length=2)
    maxiter: int = Field(default=200, ge=1, le=10_000)


class WassersteinBarycenterSinkhornRequest(BaseModel):
    histograms: list[list[float]] = Field(min_length=2, max_length=10_000)
    weights: list[float] | None = Field(default=None, max_length=10_000)
    support: list[float] | None = Field(default=None, max_length=100_000)
    regularization: float = Field(default=0.1, gt=0.0, le=1_000.0)
    iterations: int = Field(default=200, ge=1, le=10_000)


class HamiltonianMonteCarloRequest(BaseModel):
    target: Literal["standard_normal", "banana"] = "standard_normal"
    initial: list[float] = Field(min_length=1, max_length=100_000)
    samples: int = Field(default=1_000, ge=1, le=1_000_000)
    burn_in: int = Field(default=100, ge=0, le=1_000_000)
    step_size: float = Field(default=0.1, gt=0.0, le=10.0)
    leapfrog_steps: int = Field(default=8, ge=1, le=10_000)
    seed: int | None = 7


class FisherInformationMetricRequest(BaseModel):
    model: Literal["bernoulli_probability", "normal_mu_log_sigma"] = "bernoulli_probability"
    observations: list[float] = Field(min_length=1, max_length=1_000_000)
    parameter: list[float] = Field(min_length=1, max_length=2)


class Se3ExpLogRequest(BaseModel):
    twist: list[float] = Field(min_length=6, max_length=6)


class SavitzkyGolaySmoothRequest(BaseModel):
    samples: list[float] = Field(min_length=3, max_length=1_000_000)
    window_length: int = Field(default=5, ge=3, le=100_001)
    polyorder: int = Field(default=2, ge=0, le=128)
    derivative: int = Field(default=0, ge=0, le=128)
    delta: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class SplineSmoothingRegressionRequest(BaseModel):
    x: list[float] = Field(min_length=3, max_length=1_000_000)
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    query: list[float] = Field(min_length=1, max_length=1_000_000)
    smoothing: float | None = Field(default=None, ge=0.0, le=1_000_000_000.0)
    derivative: int = Field(default=0, ge=0, le=5)


class KalmanEm1dRequest(BaseModel):
    measurements: list[float] = Field(min_length=2, max_length=1_000_000)
    iterations: int = Field(default=10, ge=1, le=1_000)
    initial_state: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    initial_variance: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    initial_process_variance: float = Field(default=0.1, gt=0.0, le=1_000_000.0)
    initial_measurement_variance: float = Field(default=0.1, gt=0.0, le=1_000_000.0)


class FractionalDerivativeRequest(BaseModel):
    samples: list[float] = Field(min_length=1, max_length=1_000_000)
    order: float = Field(default=0.5, ge=0.0, le=2.0)
    dt: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    terms: int | None = Field(default=None, ge=1, le=1_000_000)


class PolynomialChaosExpansionRequest(BaseModel):
    samples: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    values: list[float] = Field(min_length=2, max_length=1_000_000)
    basis: Literal["legendre", "hermite"] = "legendre"
    order: int = Field(default=2, ge=0, le=64)
    regularization: float = Field(default=0.0, ge=0.0, le=1_000_000.0)


class MorletScalogramRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=1_000_000)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    scales: list[float] = Field(min_length=1, max_length=10_000)
    omega0: float = Field(default=6.0, gt=0.0, le=100.0)


class KoopmanEdmdRequest(BaseModel):
    states: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    next_states: list[list[float]] | None = Field(default=None, min_length=1, max_length=1_000_000)
    basis: Literal["polynomial"] = "polynomial"
    degree: int = Field(default=2, ge=1, le=64)
    regularization: float = Field(default=1e-8, ge=0.0, le=1_000_000.0)


class SphericalHarmonicsRequest(BaseModel):
    degree: int = Field(ge=0, le=512)
    order: int = Field(ge=-512, le=512)
    theta: list[float] = Field(min_length=1, max_length=1_000_000)
    phi: list[float] = Field(min_length=1, max_length=1_000_000)


class SphereGeodesicRequest(BaseModel):
    point: list[float] = Field(min_length=3, max_length=3)
    target: list[float] = Field(min_length=3, max_length=3)


class QuaternionSlerpRequest(BaseModel):
    start_xyzw: list[float] = Field(min_length=4, max_length=4)
    end_xyzw: list[float] = Field(min_length=4, max_length=4)
    times: list[float] = Field(min_length=1, max_length=1_000_000)


class FiniteVolumeAdvection1dRequest(BaseModel):
    initial: list[float] = Field(min_length=3, max_length=1_000_000)
    velocity: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dt: float = Field(default=0.1, gt=0.0, le=1_000_000.0)
    steps: int = Field(default=1, ge=1, le=1_000_000)
    boundary: Literal["periodic", "outflow"] = "periodic"


class RadialBasisInterpolationRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=100_000)
    values: list[float] = Field(min_length=2, max_length=100_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    kernel: Literal["linear", "thin_plate_spline", "cubic", "quintic", "multiquadric", "inverse_multiquadric", "inverse_quadratic", "gaussian"] = "thin_plate_spline"
    epsilon: float | None = Field(default=None, gt=0.0, le=1_000_000.0)
    smoothing: float = Field(default=0.0, ge=0.0, le=1_000_000.0)


class GrangerCausalityRequest(BaseModel):
    cause: list[float] = Field(min_length=5, max_length=1_000_000)
    effect: list[float] = Field(min_length=5, max_length=1_000_000)
    max_lag: int = Field(default=1, ge=1, le=10_000)


class VarImpulseResponseRequest(BaseModel):
    series: list[list[float]] = Field(min_length=4, max_length=1_000_000)
    lags: int = Field(default=1, ge=1, le=1000)
    steps: int = Field(default=8, ge=1, le=10_000)


class RobustPcaDecomposeRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    lambda_value: float | None = Field(default=None, gt=0.0, le=1_000_000.0)
    iterations: int = Field(default=200, ge=1, le=10_000)
    tolerance: float = Field(default=1e-7, gt=0.0, le=1.0)


class SymplecticVerletRequest(BaseModel):
    system: Literal["harmonic_oscillator"] = "harmonic_oscillator"
    position: list[float] = Field(min_length=1, max_length=100_000)
    momentum: list[float] = Field(min_length=1, max_length=100_000)
    dt: float = Field(default=0.01, gt=0.0, le=1_000.0)
    steps: int = Field(default=100, ge=1, le=1_000_000)


class BesselZerosRequest(BaseModel):
    function: Literal["jv", "jvp"] = "jv"
    order: int = Field(default=0, ge=0, le=10_000)
    count: int = Field(default=4, ge=1, le=100_000)


class StiffOdeBdfRequest(BaseModel):
    problem: Literal["robertson"] = "robertson"
    t1: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    points: int = Field(default=100, ge=2, le=20_000)
    rtol: float = Field(default=1e-6, gt=0.0, le=1e-2)
    atol: float = Field(default=1e-10, gt=0.0, le=1e-2)


class EnsembleKalmanFilterRequest(BaseModel):
    measurements: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    transition: list[list[float]]
    observation: list[list[float]]
    initial_mean: list[float] = Field(min_length=1, max_length=10_000)
    initial_covariance: list[list[float]] = Field(min_length=1, max_length=10_000)
    process_covariance: list[list[float]] = Field(min_length=1, max_length=10_000)
    measurement_covariance: list[list[float]] = Field(min_length=1, max_length=10_000)
    ensemble_size: int = Field(default=128, ge=4, le=10_000)
    inflation: float = Field(default=1.0, gt=0.0, le=10.0)
    seed: int | None = 7


class LmiStabilityCertifyRequest(BaseModel):
    matrices: list[list[list[float]]] = Field(min_length=1, max_length=32)
    alpha: float = Field(default=1e-3, ge=0.0, le=1_000_000.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class HinfNormEstimateRequest(BaseModel):
    numerator: list[float] = Field(default_factory=lambda: [1.0], min_length=1, max_length=512)
    denominator: list[float] = Field(default_factory=lambda: [1.0, 1.0], min_length=2, max_length=512)
    w_min: float = Field(default=1e-3, gt=0.0, le=1_000_000_000.0)
    w_max: float = Field(default=1e3, gt=0.0, le=1_000_000_000.0)
    grid: int = Field(default=512, ge=8, le=100_000)


class ConformalPredictionCalibrateRequest(BaseModel):
    calibration_scores: list[float] = Field(min_length=1, max_length=1_000_000)
    test_scores: list[float] = Field(default_factory=list, max_length=1_000_000)
    alpha: float = Field(default=0.1, gt=0.0, lt=1.0)


class ShapleyKernelExplainRequest(BaseModel):
    coefficients: list[float] = Field(min_length=1, max_length=20)
    intercept: float = 0.0
    instance: list[float] = Field(min_length=1, max_length=20)
    baseline: list[float] = Field(min_length=1, max_length=20)


class SparseLuFactorRequest(BaseModel):
    size: int = Field(ge=1, le=200_000)
    entries: list[SparseEntry] = Field(min_length=1, max_length=5_000_000)
    vector: list[float] = Field(min_length=1, max_length=200_000)


class TrajectoryCollocationRequest(BaseModel):
    x0: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    v0: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    x1: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    v1: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    horizon: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    nodes: int = Field(default=16, ge=2, le=1_000)
    control_bound: float = Field(default=100.0, gt=0.0, le=1_000_000.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class PersistentHomologyH1Request(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=256)
    max_radius: float = Field(default=2.0, gt=0.0, le=1_000_000.0)


class BalancedTruncationReduceRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=100_000)
    b: list[list[float]] = Field(min_length=1, max_length=100_000)
    c: list[list[float]] = Field(min_length=1, max_length=100_000)
    d: list[list[float]] | None = Field(default=None, max_length=100_000)
    order: int = Field(default=1, ge=1, le=4096)


class FiniteHorizonLqrRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=100_000)
    b: list[list[float]] = Field(min_length=1, max_length=100_000)
    q: list[list[float]] = Field(min_length=1, max_length=100_000)
    r: list[list[float]] = Field(min_length=1, max_length=100_000)
    q_terminal: list[list[float]] | None = Field(default=None, max_length=100_000)
    horizon: int = Field(default=8, ge=1, le=1_000_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class ControlBarrierFilterRequest(BaseModel):
    system: Literal["single_integrator_1d"] = "single_integrator_1d"
    state: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    nominal_control: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    lower_bound: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    alpha: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class AdjointOdeGradientRequest(BaseModel):
    model: Literal["exponential_decay"] = "exponential_decay"
    theta: float = Field(default=0.5, ge=-100.0, le=100.0)
    initial: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)
    target: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    t1: float = Field(default=1.0, gt=0.0, le=3_600.0)


class ImplicitFunctionSensitivityRequest(BaseModel):
    problem: Literal["sqrt_parameter"] = "sqrt_parameter"
    parameter: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)
    constant: float = Field(default=4.0, gt=0.0, le=1_000_000.0)
    initial: float = Field(default=1.0, ge=-1_000_000.0, le=1_000_000.0)


class PseudospectrumGridRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=100_000)
    real: list[float] = Field(min_length=1, max_length=1_000_000)
    imag: list[float] = Field(default_factory=lambda: [0.0], min_length=1, max_length=1_000_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class ReachabilityZonotopeLinearRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=100_000)
    center: list[float] = Field(min_length=1, max_length=100_000)
    generators: list[list[float]] = Field(min_length=1, max_length=5_000_000)
    t: float = Field(default=1.0, ge=0.0, le=1_000_000.0)


class ChanceConstrainedQpRequest(BaseModel):
    objective_linear: list[float] = Field(min_length=1, max_length=100_000)
    constraint_normal: list[float] = Field(min_length=1, max_length=100_000)
    bound: float = Field(default=1.0, ge=-1_000_000_000.0, le=1_000_000_000.0)
    sigma: float = Field(default=0.1, ge=0.0, le=1_000_000.0)
    probability: float = Field(default=0.95, gt=0.5, lt=1.0)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class MeshQuality2dRequest(BaseModel):
    vertices: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    triangles: list[list[int]] = Field(min_length=1, max_length=1_000_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class PrincipalInertiaAxesRequest(BaseModel):
    points: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    masses: list[float] | None = Field(default=None, max_length=1_000_000)


class MonteCarloUncertaintyPropagationRequest(BaseModel):
    function: Literal["linear_sum", "product"] = "linear_sum"
    means: list[float] = Field(min_length=1, max_length=100_000)
    stds: list[float] = Field(min_length=1, max_length=100_000)
    samples: int = Field(default=10_000, ge=1, le=10_000_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)
    seed: int | None = 7


class NewtonKrylovSystemRequest(BaseModel):
    problem: Literal["square_minus_target"] = "square_minus_target"
    initial: list[float] = Field(min_length=1, max_length=100_000)
    target: list[float] = Field(min_length=1, max_length=100_000)
    maxiter: int = Field(default=50, ge=1, le=100_000)
    tolerance: float = Field(default=1e-8, gt=0.0, le=1.0)


class SylvesterSolveRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=100_000)
    b: list[list[float]] = Field(min_length=1, max_length=100_000)
    c: list[list[float]] = Field(min_length=1, max_length=100_000)


class SchurDecomposeRequest(BaseModel):
    matrix: list[list[float]] = Field(min_length=1, max_length=100_000)
    output: Literal["real", "complex"] = "real"


class SparseLobpcgEigenpairsRequest(BaseModel):
    size: int = Field(ge=2, le=200_000)
    entries: list[SparseEntry] = Field(min_length=1, max_length=5_000_000)
    k: int = Field(default=2, ge=1, le=128)
    largest: bool = False
    tolerance: float = Field(default=1e-8, gt=0.0, le=1.0)
    maxiter: int = Field(default=200, ge=10, le=10_000)
    seed: int | None = 7


class MeshLaplacianSmooth2dRequest(BaseModel):
    vertices: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    edges: list[tuple[int, int]] = Field(min_length=1, max_length=2_000_000)
    iterations: int = Field(default=1, ge=1, le=100_000)
    alpha: float = Field(default=0.5, ge=0.0, le=1.0)
    fixed: list[int] = Field(default_factory=list, max_length=1_000_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class LevelSetMarchingSquaresRequest(BaseModel):
    values: list[list[float]] = Field(min_length=2, max_length=20_000)
    level: float = 0.0
    x0: float = 0.0
    y0: float = 0.0
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dy: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class DistanceTransformGridRequest(BaseModel):
    mask: list[list[int]] = Field(min_length=1, max_length=100_000)
    sampling: tuple[float, float] = (1.0, 1.0)


class OrdinaryKrigingPredictRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=2_000)
    values: list[float] = Field(min_length=2, max_length=2_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    range: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    sill: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    nugget: float = Field(default=0.0, ge=0.0, le=1_000_000.0)


class ReliabilityFormIndexRequest(BaseModel):
    mean: list[float] = Field(min_length=1, max_length=100_000)
    covariance: list[list[float]] = Field(min_length=1, max_length=100_000)
    coefficients: list[float] = Field(min_length=1, max_length=100_000)
    threshold: float


class GraphMinimumSpanningTreeRequest(BaseModel):
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)


class PolynomialRootsCompanionRequest(BaseModel):
    coefficients: list[float] = Field(min_length=2, max_length=10_000)


class DistributionShiftMmdRequest(BaseModel):
    reference: list[list[float]] = Field(min_length=1, max_length=100_000)
    candidate: list[list[float]] = Field(min_length=1, max_length=100_000)
    gamma: float | None = Field(default=None, gt=0.0, le=1_000_000.0)


class ClassifierCalibrationRequest(BaseModel):
    y_true: list[int] = Field(min_length=2, max_length=1_000_000)
    y_prob: list[float] = Field(min_length=2, max_length=1_000_000)
    bins: int = Field(default=10, ge=2, le=10_000)
    positive_label: int = 1


class NystroemKernelRidgeSurrogateRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=100_000)
    y: list[float] = Field(min_length=2, max_length=100_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    components: int = Field(default=32, ge=1, le=10_000)
    gamma: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    alpha: float = Field(default=1e-6, ge=0.0, le=1_000_000.0)
    seed: int | None = 7


class GraphMessagePassingRequest(BaseModel):
    features: dict[str, list[float]] = Field(min_length=1, max_length=200_000)
    edges: list[WeightedEdge] = Field(default_factory=list, max_length=1_000_000)
    steps: int = Field(default=1, ge=1, le=10_000)
    self_loop_weight: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    directed: bool = False
    normalize: bool = True


class ActiveSubspaceSensitivityRequest(BaseModel):
    function: Literal["linear", "quadratic_sum", "ishigami"] = "linear"
    points: list[list[float]] = Field(min_length=1, max_length=100_000)
    coefficients: list[float] | None = Field(default=None, max_length=100_000)


class DOptimalDesignRequest(BaseModel):
    candidates: list[list[float]] = Field(min_length=2, max_length=100_000)
    select: int = Field(ge=1, le=10_000)
    add_intercept: bool = True
    ridge: float = Field(default=1e-9, ge=0.0, le=1_000_000.0)


class SubspaceSystemIdentificationRequest(BaseModel):
    outputs: list[float] = Field(min_length=4, max_length=1_000_000)
    order: int = Field(default=1, ge=1, le=256)


class IncompressibleFlowProjection2dRequest(BaseModel):
    u: list[list[float]] = Field(min_length=2, max_length=100_000)
    v: list[list[float]] = Field(min_length=2, max_length=100_000)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dy: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    iterations: int = Field(default=200, ge=10, le=100_000)
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class AstropyCoordinateTransformRequest(BaseModel):
    ra_deg: float = Field(ge=0.0, lt=360.0)
    dec_deg: float = Field(ge=-90.0, le=90.0)
    target_frame: Literal["galactic", "icrs"] = "galactic"


class CvarPortfolioOptimizeRequest(BaseModel):
    returns: list[list[float]] = Field(min_length=2, max_length=100_000)
    alpha: float = Field(default=0.95, gt=0.0, lt=1.0)
    target_return: float | None = None
    long_only: bool = True
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class FemElasticity2dRequest(BaseModel):
    nodes: list[list[float]] = Field(min_length=3, max_length=100_000)
    elements: list[tuple[int, int, int]] = Field(min_length=1, max_length=1_000_000)
    young: float = Field(gt=0.0, le=1_000_000_000_000.0)
    poisson: float = Field(ge=-0.99, lt=0.5)
    thickness: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    fixed_dofs: list[tuple[int, int]] = Field(default_factory=list, max_length=1_000_000)
    forces: list[tuple[int, int, float]] = Field(default_factory=list, max_length=1_000_000)


class OrbitBatchLeastSquaresRequest(BaseModel):
    mu: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    initial_guess: list[float] = Field(min_length=4, max_length=4)
    epochs: list[float] = Field(min_length=2, max_length=10_000)
    observed_positions: list[list[float]] = Field(min_length=2, max_length=10_000)
    max_evaluations: int = Field(default=100, ge=10, le=10_000)


class EulerBucklingLoadRequest(BaseModel):
    young: float = Field(gt=0.0, le=1_000_000_000_000.0)
    inertia: float = Field(gt=0.0, le=1_000_000_000.0)
    length: float = Field(gt=0.0, le=1_000_000.0)
    effective_length_factor: float = Field(default=1.0, gt=0.0, le=100.0)
    modes: int = Field(default=3, ge=1, le=1_000)


class MatrixPencilModesRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=100_000)
    order: int = Field(default=1, ge=1, le=256)
    dt: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class IsotonicRegressionCalibrateRequest(BaseModel):
    x: list[float] = Field(min_length=2, max_length=1_000_000)
    y: list[float] = Field(min_length=2, max_length=1_000_000)
    query: list[float] = Field(default_factory=list, max_length=100_000)
    increasing: bool = True


class CrossValidateModelRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    folds: int = Field(default=3, ge=2, le=100)
    model: Literal["linear_regression", "ridge"] = "linear_regression"
    alpha: float = Field(default=1.0, ge=0.0, le=1_000_000.0)


class GraphLaplacianEigenmapsRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=100_000)
    neighbors: int = Field(default=5, ge=1, le=1_000)
    components: int = Field(default=2, ge=1, le=512)
    gamma: float | None = Field(default=None, gt=0.0, le=1_000_000.0)


class EmpiricalModeDecompositionRequest(BaseModel):
    samples: list[float] = Field(min_length=5, max_length=100_000)
    siftings: int = Field(default=8, ge=1, le=1_000)


class HausdorffDistanceRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    b: list[list[float]] = Field(min_length=1, max_length=1_000_000)


class BayesianAbTestRequest(BaseModel):
    a_successes: int = Field(ge=0)
    a_failures: int = Field(ge=0)
    b_successes: int = Field(ge=0)
    b_failures: int = Field(ge=0)
    prior_alpha: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    prior_beta: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    samples: int = Field(default=100_000, ge=1, le=2_000_000)
    seed: int | None = 7


class GeneralizedEigenSolveRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=4096)
    b: list[list[float]] | None = Field(default=None, min_length=1, max_length=4096)
    symmetric: bool = False
    include_vectors: bool = True


class PreconditionedCgSolveRequest(BaseModel):
    size: int = Field(ge=1, le=1_000_000)
    entries: list[SparseEntry] = Field(min_length=1, max_length=5_000_000)
    vector: list[float] = Field(min_length=1, max_length=1_000_000)
    tolerance: float = Field(default=1e-9, gt=0.0, le=1e-3)
    max_iterations: int = Field(default=100_000, ge=1, le=1_000_000)
    preconditioner: Literal["none", "jacobi"] = "jacobi"


class NewmarkBetaResponseRequest(BaseModel):
    mass: list[list[float]] = Field(min_length=1, max_length=4096)
    damping: list[list[float]] = Field(min_length=1, max_length=4096)
    stiffness: list[list[float]] = Field(min_length=1, max_length=4096)
    force: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    dt: float = Field(gt=0.0, le=1_000_000.0)
    beta: float = Field(default=0.25, gt=0.0, le=1.0)
    gamma: float = Field(default=0.5, gt=0.0, le=1.0)
    initial_displacement: list[float] | None = Field(default=None, max_length=4096)
    initial_velocity: list[float] | None = Field(default=None, max_length=4096)


class FatigueRainflowDamageRequest(BaseModel):
    series: list[float] = Field(min_length=3, max_length=1_000_000)
    sn_intercept: float = Field(default=1_000_000.0, gt=0.0, le=1_000_000_000_000.0)
    sn_slope: float = Field(default=3.0, gt=0.0, le=20.0)


class FemHeat2dTransientRequest(BaseModel):
    nodes: list[list[float]] = Field(min_length=3, max_length=100_000)
    elements: list[tuple[int, int, int]] = Field(min_length=1, max_length=1_000_000)
    initial_temperature: list[float] = Field(min_length=3, max_length=100_000)
    diffusivity: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    dt: float = Field(default=0.01, gt=0.0, le=1_000_000.0)
    steps: int = Field(default=1, ge=1, le=100_000)
    theta: float = Field(default=1.0, ge=0.0, le=1.0)
    boundary_temperatures: list[tuple[int, float]] = Field(default_factory=list, max_length=1_000_000)
    source: float = Field(default=0.0, ge=-1_000_000.0, le=1_000_000.0)


class FiniteVolumeBurgers1dRequest(BaseModel):
    cells: int = Field(default=128, ge=8, le=1_000_000)
    length: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dt: float = Field(default=0.001, gt=0.0, le=1_000_000.0)
    steps: int = Field(default=100, ge=1, le=1_000_000)
    initial: Literal["sine", "step"] = "sine"
    time_limit_seconds: float = Field(default=MINUTE_CLASS_DEFAULT_SECONDS, gt=0.0, le=MINUTE_CLASS_MAX_SECONDS)


class LombScarglePeriodogramRequest(BaseModel):
    times: list[float] = Field(min_length=4, max_length=1_000_000)
    values: list[float] = Field(min_length=4, max_length=1_000_000)
    min_frequency: float = Field(gt=0.0, le=1_000_000_000.0)
    max_frequency: float = Field(gt=0.0, le=1_000_000_000.0)
    samples: int = Field(default=512, ge=8, le=1_000_000)


class ArimaSarimaxForecastRequest(BaseModel):
    series: list[float] = Field(min_length=8, max_length=100_000)
    order: tuple[int, int, int] = (1, 0, 0)
    seasonal_order: tuple[int, int, int, int] = (0, 0, 0, 0)
    trend: Literal["n", "c", "t", "ct"] = "c"
    steps: int = Field(default=3, ge=1, le=10_000)
    max_iterations: int = Field(default=100, ge=10, le=10_000)


class CoxProportionalHazardsRequest(BaseModel):
    durations: list[float] = Field(min_length=3, max_length=100_000)
    events: list[int] = Field(min_length=3, max_length=100_000)
    x: list[list[float]] = Field(min_length=3, max_length=100_000)


class MixedEffectsRegressionRequest(BaseModel):
    y: list[float] = Field(min_length=4, max_length=100_000)
    x: list[list[float]] = Field(min_length=4, max_length=100_000)
    groups: list[str] = Field(min_length=4, max_length=100_000)
    add_intercept: bool = True


class PartialLeastSquaresRegressionRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    query: list[list[float]] = Field(default_factory=list, max_length=100_000)
    components: int = Field(default=2, ge=1, le=512)


class PartialDependenceIceRequest(BaseModel):
    x: list[list[float]] = Field(min_length=4, max_length=100_000)
    y: list[float] = Field(min_length=4, max_length=100_000)
    feature: int = Field(ge=0)
    grid: list[float] = Field(min_length=2, max_length=10_000)
    model: Literal["linear_regression", "random_forest"] = "random_forest"
    seed: int | None = 7


class GlmFamilyFitRequest(BaseModel):
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    family: Literal["gaussian", "poisson", "binomial"] = "gaussian"
    add_intercept: bool = True


class TensorCpDecompositionRequest(BaseModel):
    tensor: Any
    rank: int = Field(default=1, ge=1, le=128)
    iterations: int = Field(default=50, ge=1, le=10_000)
    seed: int | None = 7


class TuckerHosvdRequest(BaseModel):
    tensor: Any
    ranks: list[int] = Field(min_length=1, max_length=8)


class GraphMaximumMatchingRequest(BaseModel):
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)
    maxcardinality: bool = True


class MinimumCycleBasisRequest(BaseModel):
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)


class ParetoFrontFilterRequest(BaseModel):
    objectives: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    directions: list[Literal["min", "max"]] = Field(min_length=1, max_length=1024)


class Poisson3dSparseSolveRequest(BaseModel):
    nx: int = Field(default=8, ge=2, le=128)
    ny: int = Field(default=8, ge=2, le=128)
    nz: int = Field(default=8, ge=2, le=128)
    rhs: Literal["ones", "center"] = "ones"
    tolerance: float = Field(default=1e-9, gt=0.0, le=1e-3)
    max_iterations: int = Field(default=200_000, ge=10, le=1_000_000)


class SurfaceCurvatureGridRequest(BaseModel):
    z: list[list[float]] = Field(min_length=3, max_length=100_000)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dy: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class HomographyDltEstimateRequest(BaseModel):
    source: list[list[float]] = Field(min_length=4, max_length=100_000)
    target: list[list[float]] = Field(min_length=4, max_length=100_000)


class IcpRigidAlignRequest(BaseModel):
    source: list[list[float]] = Field(min_length=2, max_length=100_000)
    target: list[list[float]] = Field(min_length=2, max_length=100_000)
    iterations: int = Field(default=20, ge=1, le=1_000)


class ThompsonSamplingBanditRequest(BaseModel):
    true_rates: list[float] = Field(min_length=2, max_length=10_000)
    pulls: int = Field(default=1_000, ge=1, le=5_000_000)
    prior_alpha: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    prior_beta: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    seed: int | None = 7


class BayesianLogisticLaplaceRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[int] = Field(min_length=3, max_length=1_000_000)
    add_intercept: bool = True
    prior_variance: float = Field(default=100.0, gt=0.0, le=1_000_000.0)
    max_iterations: int = Field(default=200, ge=10, le=10_000)


class McmcDiagnosticsRequest(BaseModel):
    chains: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    max_lag: int = Field(default=1_000, ge=1, le=100_000)
    split_chains: bool = True


class EffectiveResistanceGraphRequest(BaseModel):
    edges: list[WeightedEdge] = Field(min_length=1, max_length=1_000_000)
    source: str = Field(min_length=1, max_length=64)
    target: str = Field(min_length=1, max_length=64)


class KCoreDecompositionRequest(BaseModel):
    edges: list[CommunityEdge] = Field(min_length=1, max_length=1_000_000)


class SimplexProjectionRequest(BaseModel):
    vector: list[float] = Field(min_length=1, max_length=1_000_000)
    radius: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)


class RansacLineFitRequest(BaseModel):
    points: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    residual_threshold: float = Field(default=0.1, gt=0.0, le=1_000_000.0)
    trials: int = Field(default=256, ge=1, le=100_000)
    seed: int | None = 7


class Helmholtz2dSolveRequest(BaseModel):
    nx: int = Field(default=16, ge=2, le=1024)
    ny: int = Field(default=16, ge=2, le=1024)
    k: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    source: Literal["center", "ones"] = "center"


class FourierOpticsFraunhoferRequest(BaseModel):
    aperture: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    normalize: bool = True


class PhaseCorrelationShiftRequest(BaseModel):
    reference: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    shifted: list[list[float]] = Field(min_length=2, max_length=1_000_000)


class WassersteinDistance1dRequest(BaseModel):
    a: list[float] = Field(min_length=1, max_length=1_000_000)
    b: list[float] = Field(min_length=1, max_length=1_000_000)
    weights_a: list[float] | None = Field(default=None, max_length=1_000_000)
    weights_b: list[float] | None = Field(default=None, max_length=1_000_000)


class BarycentricCoordinatesRequest(BaseModel):
    simplex: list[list[float]] = Field(min_length=2, max_length=1536)
    point: list[float] = Field(min_length=1, max_length=1535)


class MarkovStationaryMixingRequest(BaseModel):
    transition: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    initial: list[float] | None = Field(default=None, min_length=2, max_length=1_000_000)
    steps: int = Field(default=32, ge=1, le=1_000_000)
    tolerance: float = Field(default=1e-10, gt=0.0, le=1.0)
    max_iterations: int = Field(default=100_000, ge=1, le=1_000_000)


class DirichletMultinomialUpdateRequest(BaseModel):
    prior_alpha: list[float] = Field(min_length=2, max_length=1_000_000)
    counts: list[float] = Field(min_length=2, max_length=1_000_000)


class PowerAnalysisTestRequest(BaseModel):
    test: Literal["one_sample_t", "two_sample_t"] = "one_sample_t"
    effect_size: float = Field(gt=0.0, le=1_000_000.0)
    alpha: float = Field(default=0.05, gt=0.0, lt=1.0)
    n: int = Field(default=30, ge=2, le=10_000_000)
    alternative: Literal["two_sided", "greater", "less"] = "two_sided"
    target_power: float | None = Field(default=None, gt=0.0, lt=1.0)
    max_n: int = Field(default=100_000, ge=2, le=10_000_000)


class MutualInformationKnnRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=1_000_000)
    y: list[float] = Field(min_length=3, max_length=1_000_000)
    task: Literal["regression", "classification"] = "regression"
    neighbors: int = Field(default=3, ge=1, le=1_000)
    seed: int | None = 7


class VariogramFitRequest(BaseModel):
    points: list[list[float]] = Field(min_length=3, max_length=100_000)
    values: list[float] = Field(min_length=3, max_length=100_000)
    bins: int = Field(default=8, ge=2, le=512)
    model: Literal["exponential", "spherical", "gaussian"] = "exponential"


class MoranISpatialAutocorrelationRequest(BaseModel):
    values: list[float] = Field(min_length=3, max_length=10_000)
    weights: list[list[float]] = Field(min_length=3, max_length=10_000)
    permutations: int = Field(default=0, ge=0, le=100_000)
    seed: int | None = 7


class GearyCSpatialAutocorrelationRequest(BaseModel):
    values: list[float] = Field(min_length=3, max_length=10_000)
    weights: list[list[float]] = Field(min_length=3, max_length=10_000)
    permutations: int = Field(default=0, ge=0, le=100_000)
    seed: int | None = 7


class IdwInterpolationRequest(BaseModel):
    points: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    values: list[float] = Field(min_length=1, max_length=1_000_000)
    query: list[list[float]] = Field(min_length=1, max_length=100_000)
    power: float = Field(default=2.0, gt=0.0, le=32.0)
    epsilon: float = Field(default=1e-12, gt=0.0, le=1.0)


class TotalLeastSquaresRequest(BaseModel):
    x: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    y: list[float] = Field(min_length=2, max_length=1_000_000)
    add_intercept: bool = True


class BoundedLinearLeastSquaresRequest(BaseModel):
    a: list[list[float]] = Field(min_length=1, max_length=1_000_000)
    b: list[float] = Field(min_length=1, max_length=1_000_000)
    lower: float | list[float] = -1_000_000_000.0
    upper: float | list[float] = 1_000_000_000.0
    tolerance: float = Field(default=1e-10, gt=0.0, le=1e-3)
    max_iterations: int | None = Field(default=None, ge=1, le=1_000_000)


class TotalVariationDenoise1dRequest(BaseModel):
    samples: list[float] = Field(min_length=2, max_length=1_000_000)
    regularization: float = Field(default=1.0, ge=0.0, le=1_000_000.0)
    rho: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    iterations: int = Field(default=200, ge=1, le=100_000)
    tolerance: float = Field(default=1e-6, gt=0.0, le=1.0)


class FftConvolutionNdRequest(BaseModel):
    signal: Any
    kernel: Any
    mode: Literal["full", "same", "valid"] = "full"


class FftPoissonPeriodic2dRequest(BaseModel):
    rhs: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dy: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class AdvectionDiffusion2dRequest(BaseModel):
    initial: list[list[float]] = Field(min_length=2, max_length=1_000_000)
    velocity: tuple[float, float] = (0.0, 0.0)
    diffusivity: float = Field(default=0.0, ge=0.0, le=1_000_000.0)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dy: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    dt: float = Field(default=0.01, gt=0.0, le=1_000_000.0)
    steps: int = Field(default=1, ge=1, le=1_000_000)


class Schrodinger1dEigenstatesRequest(BaseModel):
    potential: list[float] = Field(min_length=3, max_length=100_000)
    dx: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    states: int = Field(default=3, ge=1, le=512)
    mass: float = Field(default=1.0, gt=0.0, le=1_000_000.0)
    hbar: float = Field(default=1.0, gt=0.0, le=1_000_000.0)


class CepstrumAnalysisRequest(BaseModel):
    samples: list[float] = Field(min_length=4, max_length=1_000_000)
    sample_rate: float = Field(default=1.0, gt=0.0, le=1_000_000_000.0)
    epsilon: float = Field(default=1e-12, gt=0.0, le=1.0)


class SobolSequenceIntegralRequest(BaseModel):
    function: Literal["constant", "sum", "product", "sum_squares", "unit_ball_indicator"] = "constant"
    bounds: list[list[float]] = Field(min_length=1, max_length=64)
    samples_power: int = Field(default=8, ge=1, le=24)
    scramble: bool = False
    seed: int | None = 7


class HsicKernelDependenceRequest(BaseModel):
    x: list[list[float]] = Field(min_length=3, max_length=100_000)
    y: list[list[float]] = Field(min_length=3, max_length=100_000)
    gamma_x: float | None = Field(default=None, gt=0.0, le=1_000_000.0)
    gamma_y: float | None = Field(default=None, gt=0.0, le=1_000_000.0)


class BrierScoreDecompositionRequest(BaseModel):
    y_true: list[int] = Field(min_length=2, max_length=1_000_000)
    y_prob: list[float] = Field(min_length=2, max_length=1_000_000)
    bins: int = Field(default=10, ge=2, le=10_000)


class RocPrCurveRequest(BaseModel):
    y_true: list[int] = Field(min_length=2, max_length=1_000_000)
    scores: list[float] = Field(min_length=2, max_length=1_000_000)


class GroebnerBasisRequest(BaseModel):
    polynomials: list[str] = Field(min_length=1, max_length=32)
    variables: list[str] = Field(min_length=1, max_length=8)
    order: Literal["lex", "grlex", "grevlex"] = "lex"


class PolynomialResultantRequest(BaseModel):
    first: str = Field(min_length=1, max_length=2_000)
    second: str = Field(min_length=1, max_length=2_000)
    variable: str = Field(default="x", pattern=r"^[A-Za-z]$")


class FiniteFieldPolynomialRequest(BaseModel):
    characteristic: int = Field(ge=2, le=65_521)
    extension_degree: int = Field(default=1, ge=1, le=8)
    first: list[int] = Field(min_length=1, max_length=256)
    second: list[int] = Field(default_factory=lambda: [1], min_length=1, max_length=256)
    operation: Literal["add", "subtract", "multiply", "divide", "gcd", "evaluate"] = "multiply"
    x: int = 0


class EllipticCurvePointRequest(BaseModel):
    prime: int = Field(ge=3, le=2_147_483_647)
    a: int
    b: int
    p: tuple[int, int] | None = None
    q: tuple[int, int] | None = None
    operation: Literal["add", "double", "negate", "multiply"] = "add"
    scalar: int = Field(default=2, ge=0, le=10_000_000)


class Z3LinearConstraint(BaseModel):
    coefficients: list[float] = Field(min_length=1, max_length=64)
    sense: Literal["<=", ">=", "=", "<", ">"]
    rhs: float


class Z3LinearSmtRequest(BaseModel):
    variables: list[str] = Field(min_length=1, max_length=64)
    constraints: list[Z3LinearConstraint] = Field(min_length=1, max_length=10_000)
    integer: bool = False
    timeout_ms: int = Field(default=10_000, ge=100, le=600_000)


class BooleanSatRequest(BaseModel):
    variables: list[str] = Field(min_length=1, max_length=512)
    clauses: list[list[int]] = Field(min_length=1, max_length=100_000)
    timeout_ms: int = Field(default=10_000, ge=100, le=600_000)


def _as_square_matrix(matrix: list[list[float]], vector_len: int | None = None) -> np.ndarray:
    array = np.asarray(matrix, dtype=float)
    if array.ndim != 2 or array.shape[0] != array.shape[1]:
        raise HTTPException(status_code=400, detail="matrix must be square")
    if vector_len is not None and array.shape[0] != vector_len:
        raise HTTPException(status_code=400, detail="matrix and vector sizes differ")
    return array


def _finite_vector(values: list[float], name: str) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or not np.all(np.isfinite(array)):
        raise HTTPException(status_code=400, detail=f"{name} must be a finite numeric vector")
    return array


def _finite_2d(values: list[list[float]], name: str) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 2 or not np.all(np.isfinite(array)):
        raise HTTPException(status_code=400, detail=f"{name} must be a finite numeric matrix")
    return array


def _finite_nd(values: Any, name: str) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim == 0 or not np.all(np.isfinite(array)):
        raise HTTPException(status_code=400, detail=f"{name} must be a finite numeric tensor")
    return array


def _expect_matrix_shape(array: np.ndarray, name: str, rows: int | None = None, columns: int | None = None) -> None:
    if rows is not None and array.shape[0] != rows:
        raise HTTPException(status_code=400, detail=f"{name} row count mismatch")
    if columns is not None and array.shape[1] != columns:
        raise HTTPException(status_code=400, detail=f"{name} column count mismatch")


def _require_same_length(values: list[Any], expected: int, name: str) -> None:
    if len(values) != expected:
        raise HTTPException(status_code=400, detail=f"{name} length mismatch")


def _enforce_time_budget(started: float, seconds: float, task: str) -> None:
    if time.monotonic() - started > seconds:
        raise HTTPException(status_code=408, detail=f"{task} exceeded {seconds:g}s server time budget")


def _float(value: Any) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise HTTPException(status_code=400, detail="non-finite result")
    return number


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    if matrix.ndim != 2 or np.any(matrix < 0):
        raise HTTPException(status_code=400, detail="probability matrix must be non-negative 2D")
    totals = matrix.sum(axis=1)
    if np.any(totals <= 0):
        raise HTTPException(status_code=400, detail="probability matrix rows must have positive mass")
    return matrix / totals[:, None]


def _normalize_probability_vector(values: list[float] | np.ndarray, name: str) -> np.ndarray:
    vector = np.asarray(values, dtype=float)
    if vector.ndim != 1 or vector.size < 2 or not np.all(np.isfinite(vector)):
        raise HTTPException(status_code=400, detail=f"{name} must be a finite probability vector")
    if np.any(vector < 0):
        raise HTTPException(status_code=400, detail=f"{name} must be non-negative")
    total = vector.sum()
    if total <= 0:
        raise HTTPException(status_code=400, detail=f"{name} must have positive mass")
    return vector / total


def _complex_response(values: np.ndarray) -> list[dict[str, float]]:
    flattened = np.asarray(values).ravel()
    return [{"real": _float(np.real(value)), "imag": _float(np.imag(value))} for value in flattened]


def _sample_response(array: np.ndarray, limit: int = 1024) -> dict[str, Any]:
    values = np.asarray(array, dtype=float)
    return {
        "values": values.ravel()[: min(limit, values.size)].tolist(),
        "shape": list(values.shape),
        "truncated": values.size > limit,
    }


def _skew(vector: np.ndarray) -> np.ndarray:
    x, y, z = np.asarray(vector, dtype=float)
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]], dtype=float)


def _se3_exp(twist: np.ndarray) -> np.ndarray:
    v = np.asarray(twist[:3], dtype=float)
    omega = np.asarray(twist[3:], dtype=float)
    omega_hat = _skew(omega)
    theta = float(np.linalg.norm(omega))
    rotation = Rotation.from_rotvec(omega).as_matrix()
    if theta < 1e-10:
        v_matrix = np.eye(3) + 0.5 * omega_hat + (omega_hat @ omega_hat) / 6.0
    else:
        v_matrix = (
            np.eye(3)
            + ((1.0 - math.cos(theta)) / theta**2) * omega_hat
            + ((theta - math.sin(theta)) / theta**3) * (omega_hat @ omega_hat)
        )
    transform = np.eye(4, dtype=float)
    transform[:3, :3] = rotation
    transform[:3, 3] = v_matrix @ v
    return transform


def _se3_log(transform: np.ndarray) -> np.ndarray:
    rotation = np.asarray(transform[:3, :3], dtype=float)
    translation = np.asarray(transform[:3, 3], dtype=float)
    omega = Rotation.from_matrix(rotation).as_rotvec()
    omega_hat = _skew(omega)
    theta = float(np.linalg.norm(omega))
    if theta < 1e-10:
        v_inv = np.eye(3) - 0.5 * omega_hat + (omega_hat @ omega_hat) / 12.0
    else:
        coefficient = (1.0 / theta**2) - ((1.0 + math.cos(theta)) / (2.0 * theta * math.sin(theta)))
        v_inv = np.eye(3) - 0.5 * omega_hat + coefficient * (omega_hat @ omega_hat)
    v = v_inv @ translation
    return np.concatenate([v, omega])


def _total_degree_indices(dimensions: int, order: int) -> list[tuple[int, ...]]:
    indices: list[tuple[int, ...]] = []

    def build(prefix: tuple[int, ...], remaining_dimensions: int, remaining_order: int) -> None:
        if remaining_dimensions == 1:
            for degree in range(remaining_order + 1):
                indices.append(prefix + (degree,))
            return
        for degree in range(remaining_order + 1):
            build(prefix + (degree,), remaining_dimensions - 1, remaining_order - degree)

    build((), dimensions, order)
    return indices


def _nonzero_flow_sample(flow: dict[Any, dict[Any, Any]], limit: int = 1024) -> dict[str, Any]:
    values = []
    nonzero = 0
    for source, targets in flow.items():
        for target, amount in targets.items():
            if abs(float(amount)) <= 1e-12:
                continue
            nonzero += 1
            if len(values) < limit:
                values.append({"source": source, "target": target, "flow": _float(amount)})
    return {"values": values, "nonzero_count": nonzero, "truncated": nonzero > limit}


def _sparse_poisson_2d_matrix(nx: int, ny: int):
    from scipy.sparse import diags, eye, kron

    tx = diags([-np.ones(nx - 1), 2.0 * np.ones(nx), -np.ones(nx - 1)], [-1, 0, 1], dtype=float)
    ty = diags([-np.ones(ny - 1), 2.0 * np.ones(ny), -np.ones(ny - 1)], [-1, 0, 1], dtype=float)
    return (kron(eye(ny, dtype=float), tx) + kron(ty, eye(nx, dtype=float))).tocsr()


_SYMPY_ALLOWED = re.compile(r"^[0-9A-Za-z_+\-*/^()., \t]+$")
_SYMPY_TRANSFORMS = standard_transformations + (implicit_multiplication_application,)


def _safe_sympy_expression(expression: str, variable: str):
    import sympy as sp

    normalized = expression.replace("^", "**").strip()
    if "__" in normalized or not _SYMPY_ALLOWED.match(normalized):
        raise HTTPException(status_code=400, detail="expression contains unsupported syntax")
    symbols = {name: sp.symbols(name) for name in ["x", "y", "z", "t", variable]}
    functions = {
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "exp": sp.exp,
        "log": sp.log,
        "sqrt": sp.sqrt,
        "pi": sp.pi,
        "E": sp.E,
    }
    try:
        return parse_expr(
            normalized,
            local_dict={**symbols, **functions},
            transformations=_SYMPY_TRANSFORMS,
            evaluate=True,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"symbolic parse failed: {exc}") from exc


def _validate_symbol_names(names: list[str]) -> None:
    if len(set(names)) != len(names):
        raise HTTPException(status_code=400, detail="symbol names must be unique")
    for name in names:
        if not re.match(r"^[A-Za-z][A-Za-z0-9_]*$", name):
            raise HTTPException(status_code=400, detail=f"unsupported symbol name: {name}")


def _safe_sympy_expression_multi(expression: str, variables: list[str]):
    import sympy as sp

    _validate_symbol_names(variables)
    normalized = expression.replace("^", "**").strip()
    if "__" in normalized or not _SYMPY_ALLOWED.match(normalized):
        raise HTTPException(status_code=400, detail="expression contains unsupported syntax")
    symbols = {name: sp.symbols(name) for name in variables}
    functions = {
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "exp": sp.exp,
        "log": sp.log,
        "sqrt": sp.sqrt,
        "pi": sp.pi,
        "E": sp.E,
    }
    try:
        return parse_expr(
            normalized,
            local_dict={**symbols, **functions},
            transformations=_SYMPY_TRANSFORMS,
            evaluate=True,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"symbolic parse failed: {exc}") from exc


def _finite_field_poly_response(poly: Any) -> dict[str, Any]:
    coefficients = [int(value) for value in poly.coeffs.tolist()]
    return {
        "degree": int(poly.degree),
        "coefficients": coefficients,
        "text": str(poly),
    }


def _mod_inverse(value: int, prime: int) -> int:
    value %= prime
    if value == 0:
        raise HTTPException(status_code=400, detail="point operation requires inverse of zero")
    return pow(value, -1, prime)


def _ec_point(point: tuple[int, int] | None, prime: int) -> tuple[int, int] | None:
    if point is None:
        return None
    return (int(point[0]) % prime, int(point[1]) % prime)


def _ec_check(point: tuple[int, int] | None, a: int, b: int, prime: int, name: str) -> None:
    if point is None:
        return
    x, y = point
    if (y * y - (x * x * x + a * x + b)) % prime != 0:
        raise HTTPException(status_code=400, detail=f"{name} is not on the elliptic curve")


def _ec_add(
    first: tuple[int, int] | None,
    second: tuple[int, int] | None,
    a: int,
    prime: int,
) -> tuple[int, int] | None:
    if first is None:
        return second
    if second is None:
        return first
    x1, y1 = first
    x2, y2 = second
    if x1 == x2 and (y1 + y2) % prime == 0:
        return None
    if first == second:
        slope = ((3 * x1 * x1 + a) * _mod_inverse(2 * y1, prime)) % prime
    else:
        slope = ((y2 - y1) * _mod_inverse(x2 - x1, prime)) % prime
    x3 = (slope * slope - x1 - x2) % prime
    y3 = (slope * (x1 - x3) - y1) % prime
    return (x3, y3)


def _ec_multiply(point: tuple[int, int] | None, scalar: int, a: int, prime: int) -> tuple[int, int] | None:
    result: tuple[int, int] | None = None
    addend = point
    k = scalar
    while k:
        if k & 1:
            result = _ec_add(result, addend, a, prime)
        addend = _ec_add(addend, addend, a, prime)
        k >>= 1
    return result


def create_app() -> FastAPI:
    app = FastAPI(title="Math Notes Server Science", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "ok": True,
            "layer": "server-science",
            "dependencyProbe": "deferred",
            "imports": {public_name: "available-on-demand" for public_name, _ in SCIENCE_IMPORTS},
            "capabilities": [
                "linear_solve",
                "regression",
                "ode",
                "hmm_forward",
                "rl_grid",
                "symbolic_calculus",
                "fft_spectrum",
                "optimize_quadratic",
                "convex_portfolio",
                "convex_qp",
                "autodiff_local",
                "control_lqr",
                "stat_model",
                "linear_program",
                "integer_program",
                "milp_knapsack",
                "pyomo_energy_dispatch",
                "casadi_nlp",
                "wetgrass_bayes",
                "gaussian_hmm_fit",
                "geometry_overlay",
                "dataframe_stats",
                "numba_logistic",
                "graph_shortest_path",
                "graph_analysis",
                "kalman_1d",
                "circular_orbit",
                "fem_poisson_1d",
                "linalg_decompose",
                "sparse_solve",
                "quad_integral",
                "low_rank_svd",
                "entropy_divergence",
                "ctmc_transition",
                "markov_absorption",
                "sparse_poisson_2d_cg",
                "sparse_eigenmodes_2d",
                "fem_poisson_2d",
                "nonlinear_least_squares",
                "root_system",
                "interpolation",
                "distribution_eval",
                "quasi_monte_carlo",
                "signal_filter",
                "state_space_discretize",
                "ml_classifier",
                "time_series_forecast",
                "spatial_triangulation",
                "tensor_contract",
                "special_functions",
                "cluster_kmeans",
                "svm_margin_classifier",
                "gaussian_process_surrogate",
                "torch_conv2d",
                "bayesian_linear_update",
                "optimal_transport_sinkhorn",
                "kepler_propagate",
                "rigid_body_attitude",
                "heat_equation_1d",
                "beam_deflection_euler",
                "latin_hypercube_design",
                "nearest_neighbors",
                "classification_metrics",
                "covariance_shrinkage",
                "bvp_solve",
                "matrix_exponential_action",
                "modal_analysis",
                "controllability_observability",
                "geodetic_ecef",
                "procrustes_align",
                "linear_assignment",
                "nnls_fit",
                "unscented_transform",
                "frequency_response_bode",
                "mpc_quadratic",
                "system_identification_arx",
                "particle_filter_1d",
                "nbody_propagate",
                "hohmann_transfer",
                "site_altaz",
                "dbscan_cluster",
                "gaussian_mixture_fit",
                "isolation_forest_anomaly",
                "kernel_pca_embed",
                "spectral_coherence",
                "hilbert_envelope",
                "lambert_transfer",
                "ground_track_geodetic",
                "eclipse_geometry",
                "pid_step_response",
                "lyapunov_solve",
                "wave_equation_1d",
                "max_flow_min_cut",
                "graph_community_louvain",
                "persistent_homology_h0",
                "lasso_regression",
                "permutation_importance",
                "tsne_embed",
                "bayesian_network_inference",
                "mcmc_metropolis",
                "welch_psd",
                "pca_decompose",
                "nmf_factorization",
                "cca_analysis",
                "logistic_regression_fit",
                "random_forest_classifier",
                "gaussian_kde_density",
                "hypothesis_test",
                "bootstrap_ci",
                "anova_oneway",
                "stft_spectrogram",
                "cross_correlation",
                "peak_detection",
                "convex_hull",
                "voronoi_diagram",
                "pole_placement",
                "riccati_solve",
                "quantile_regression",
                "stl_decompose",
                "kaplan_meier_survival",
                "gaussian_copula_fit",
                "ica_unmix",
                "nearest_correlation_sdp",
                "tsp_route_ortools",
                "job_shop_schedule",
                "min_cost_flow",
                "voronoi_cell_areas",
                "black_scholes_greeks",
                "cvar_risk",
                "reaction_diffusion_1d",
                "sobol_sensitivity",
                "global_optimization",
                "viterbi_decode",
                "kalman_rts_smoother_1d",
                "dynamic_time_warping",
                "chebyshev_approximation",
                "spectral_differentiation",
                "fourier_series",
                "robust_regression_huber",
                "theil_sen_regression",
                "propensity_score_matching",
                "difference_in_differences",
                "two_stage_least_squares",
                "spectral_graph_partition",
                "matrix_completion_low_rank",
                "lie_bracket_2d",
                "discrete_riccati_solve",
                "autodiff_jvp_vjp",
                "neural_tangent_kernel",
                "ode_parameter_sensitivity",
                "extended_kalman_filter",
                "relative_orbit_cw",
                "wahba_attitude_determination",
                "dmd_modes",
                "second_order_cone_program",
                "gmres_solve",
                "matrix_functions",
                "multitaper_psd",
                "change_point_cusum",
                "multiple_testing_fdr",
                "causal_ate_aipw",
                "hankel_singular_values",
                "graphical_lasso_precision",
                "sparse_lsmr_least_squares",
                "bayesian_optimization_acquisition",
                "basis_pursuit_l1",
                "orthogonal_matching_pursuit",
                "randomized_svd",
                "isomap_embedding",
                "bayesian_gaussian_mixture",
                "gaussian_quadrature",
                "stochastic_differential_equation",
                "gaussian_process_classifier",
                "nonlinear_mpc_casadi",
                "j2_orbit_precession",
                "unscented_kalman_filter",
                "truss_static_analysis",
                "extreme_value_fit",
                "trust_constr_nlp",
                "wasserstein_barycenter_sinkhorn",
                "hamiltonian_monte_carlo",
                "fisher_information_metric",
                "se3_exp_log",
                "savitzky_golay_smooth",
                "spline_smoothing_regression",
                "kalman_em_1d",
                "fractional_derivative",
                "polynomial_chaos_expansion",
                "morlet_scalogram",
                "koopman_edmd",
                "spherical_harmonics",
                "sphere_geodesic",
                "quaternion_slerp",
                "finite_volume_advection_1d",
                "radial_basis_interpolation",
                "granger_causality",
                "var_impulse_response",
                "robust_pca_decompose",
                "symplectic_verlet",
                "bessel_zeros",
                "stiff_ode_bdf",
                "ensemble_kalman_filter",
                "lmi_stability_certify",
                "hinf_norm_estimate",
                "conformal_prediction_calibrate",
                "shapley_kernel_explain",
                "sparse_lu_factor",
                "trajectory_collocation",
                "persistent_homology_h1",
                "balanced_truncation_reduce",
                "finite_horizon_lqr",
                "control_barrier_filter",
                "adjoint_ode_gradient",
                "implicit_function_sensitivity",
                "pseudospectrum_grid",
                "reachability_zonotope_linear",
                "chance_constrained_qp",
                "mesh_quality_2d",
                "principal_inertia_axes",
                "monte_carlo_uncertainty_propagation",
                "newton_krylov_system",
                "sylvester_solve",
                "schur_decompose",
                "sparse_lobpcg_eigenpairs",
                "mesh_laplacian_smooth_2d",
                "level_set_marching_squares",
                "distance_transform_grid",
                "ordinary_kriging_predict",
                "reliability_form_index",
                "graph_minimum_spanning_tree",
                "polynomial_roots_companion",
                "distribution_shift_mmd",
                "classifier_calibration",
                "nystroem_kernel_ridge_surrogate",
                "graph_message_passing",
                "active_subspace_sensitivity",
                "d_optimal_design",
                "subspace_system_identification",
                "incompressible_flow_projection_2d",
                "astropy_coordinate_transform",
                "cvar_portfolio_optimize",
                "fem_elasticity_2d",
                "orbit_batch_least_squares",
                "euler_buckling_load",
                "matrix_pencil_modes",
                "isotonic_regression_calibrate",
                "cross_validate_model",
                "graph_laplacian_eigenmaps",
                "empirical_mode_decomposition",
                "hausdorff_distance",
                "bayesian_ab_test",
                "generalized_eigen_solve",
                "preconditioned_cg_solve",
                "newmark_beta_response",
                "fatigue_rainflow_damage",
                "fem_heat_2d_transient",
                "finite_volume_burgers_1d",
                "lomb_scargle_periodogram",
                "arima_sarimax_forecast",
                "cox_proportional_hazards",
                "mixed_effects_regression",
                "partial_least_squares_regression",
                "partial_dependence_ice",
                "glm_family_fit",
                "tensor_cp_decomposition",
                "tucker_hosvd",
                "graph_maximum_matching",
                "minimum_cycle_basis",
                "pareto_front_filter",
                "poisson_3d_sparse_solve",
                "surface_curvature_grid",
                "homography_dlt_estimate",
                "icp_rigid_align",
                "thompson_sampling_bandit",
                "bayesian_logistic_laplace",
                "mcmc_diagnostics_rhat_ess",
                "effective_resistance_graph",
                "k_core_decomposition",
                "simplex_projection",
                "ransac_line_fit",
                "helmholtz_2d_solve",
                "fourier_optics_fraunhofer",
                "phase_correlation_shift",
                "wasserstein_distance_1d_exact",
                "barycentric_coordinates",
                "markov_stationary_mixing",
                "dirichlet_multinomial_update",
                "power_analysis_test",
                "mutual_information_knn",
                "variogram_fit",
                "moran_i_spatial_autocorrelation",
                "geary_c_spatial_autocorrelation",
                "idw_interpolation",
                "total_least_squares",
                "bounded_linear_least_squares",
                "total_variation_denoise_1d",
                "fft_convolution_nd",
                "fft_poisson_periodic_2d",
                "advection_diffusion_2d",
                "schrodinger_1d_eigenstates",
                "cepstrum_analysis",
                "sobol_sequence_integral",
                "hsic_kernel_dependence",
                "brier_score_decomposition",
                "roc_pr_curve",
                "groebner_basis",
                "polynomial_resultant",
                "finite_field_polynomial",
                "elliptic_curve_point",
                "z3_linear_smt",
                "boolean_sat",
            ],
        }

    @app.post("/linear-solve")
    def linear_solve(request: LinearSolveRequest) -> dict[str, Any]:
        vector = np.asarray(request.vector, dtype=float)
        matrix = _as_square_matrix(request.matrix, vector_len=vector.shape[0])
        try:
            solution = np.linalg.solve(matrix, vector)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"linear solve failed: {exc}") from exc
        return {
            "solution": solution.tolist(),
            "residual_norm": float(np.linalg.norm(matrix @ solution - vector)),
            "condition_number": float(np.linalg.cond(matrix)),
        }

    @app.post("/regression")
    def regression(request: RegressionRequest) -> dict[str, Any]:
        if len(request.points) < 2:
            raise HTTPException(status_code=400, detail="at least two points are required")
        data = np.asarray(request.points, dtype=float)
        model = LinearRegression().fit(data[:, [0]], data[:, 1])
        predictions = model.predict(data[:, [0]])
        residuals = data[:, 1] - predictions
        return {
            "slope": float(model.coef_[0]),
            "intercept": float(model.intercept_),
            "r2": float(model.score(data[:, [0]], data[:, 1])),
            "residuals": residuals.tolist(),
        }

    @app.post("/ode")
    def ode(request: OdeRequest) -> dict[str, Any]:
        if request.t1 <= request.t0:
            raise HTTPException(status_code=400, detail="t1 must be greater than t0")

        def rhs(_t: float, state: np.ndarray) -> list[float]:
            x, y = state
            if request.system == "harmonic":
                return [y, -x]
            if request.system == "damped":
                return [y, -0.35 * y - x]
            return [1.1 * x - 0.4 * x * y, -0.8 * y + 0.25 * x * y]

        t_eval = np.linspace(request.t0, request.t1, request.steps)
        result = solve_ivp(rhs, (request.t0, request.t1), np.asarray(request.initial, dtype=float), t_eval=t_eval, rtol=1e-7, atol=1e-9)
        if not result.success:
            raise HTTPException(status_code=400, detail=result.message)
        path = [{"t": float(t), "x": float(x), "y": float(y)} for t, x, y in zip(result.t, result.y[0], result.y[1])]
        return {"system": request.system, "path": path, "final": path[-1]}

    @app.post("/hmm-forward")
    def hmm_forward(request: HmmForwardRequest) -> dict[str, Any]:
        transition = _normalize_rows(np.asarray(request.transition, dtype=float))
        emission = _normalize_rows(np.asarray(request.emission, dtype=float))
        if transition.shape[0] != transition.shape[1] or emission.shape[0] != transition.shape[0]:
            raise HTTPException(status_code=400, detail="transition/emission dimensions do not match")
        observations = np.asarray(request.observations, dtype=int)
        if observations.size == 0 or np.any(observations < 0) or np.any(observations >= emission.shape[1]):
            raise HTTPException(status_code=400, detail="observations out of emission range")
        belief = np.full(transition.shape[0], 1.0 / transition.shape[0])
        beliefs = []
        likelihood = 1.0
        for observation in observations:
            belief = belief @ transition
            belief = belief * emission[:, observation]
            scale = belief.sum()
            if scale <= 0:
                raise HTTPException(status_code=400, detail="zero likelihood observation sequence")
            likelihood *= float(scale)
            belief = belief / scale
            beliefs.append(belief.tolist())
        return {"beliefs": beliefs, "final_belief": beliefs[-1], "likelihood": likelihood}

    @app.post("/rl-grid")
    def rl_grid(request: RlGridRequest) -> dict[str, Any]:
        goal_x, goal_y = request.goal
        if not (0 <= goal_x < request.width and 0 <= goal_y < request.height):
            raise HTTPException(status_code=400, detail="goal outside grid")
        values = np.zeros((request.height, request.width), dtype=float)
        values[goal_y, goal_x] = 1.0
        actions = [(1, 0, "R"), (-1, 0, "L"), (0, 1, "U"), (0, -1, "D")]
        policy = [["G" if (x, y) == (goal_x, goal_y) else "R" for x in range(request.width)] for y in range(request.height)]
        for _ in range(request.iterations):
            next_values = values.copy()
            for y in range(request.height):
                for x in range(request.width):
                    if (x, y) == (goal_x, goal_y):
                        next_values[y, x] = 1.0
                        continue
                    scored = []
                    for dx, dy, label in actions:
                        nx = min(request.width - 1, max(0, x + dx))
                        ny = min(request.height - 1, max(0, y + dy))
                        reward = 1.0 if (nx, ny) == (goal_x, goal_y) else -0.04
                        scored.append((reward + request.gamma * values[ny, nx], label))
                    best_value, best_label = max(scored, key=lambda item: item[0])
                    next_values[y, x] = best_value
                    policy[y][x] = best_label
            values = next_values
        return {"values": values.tolist(), "policy": policy, "goal": [goal_x, goal_y]}

    @app.post("/symbolic-calculus")
    def symbolic_calculus(request: SymbolicCalculusRequest) -> dict[str, Any]:
        import sympy as sp

        variable = sp.symbols(request.variable)
        expression = _safe_sympy_expression(request.expression, request.variable)
        derivative = sp.simplify(sp.diff(expression, variable))
        integral = sp.simplify(sp.integrate(expression, variable))
        return {
            "expression": str(expression),
            "variable": request.variable,
            "simplified": str(sp.simplify(expression)),
            "derivative": str(derivative),
            "integral": str(integral),
            "derivative_latex": sp.latex(derivative),
            "integral_latex": sp.latex(integral),
        }

    @app.post("/fft-spectrum")
    def fft_spectrum(request: FftSpectrumRequest) -> dict[str, Any]:
        samples = _finite_vector(request.samples, "samples")
        spectrum = np.abs(rfft(samples)) / samples.size * 2.0
        frequencies = rfftfreq(samples.size, d=1.0 / request.sample_rate)
        order = np.argsort(spectrum)[::-1][: request.top_n]
        peaks = [
            {"frequency": _float(frequencies[index]), "magnitude": _float(spectrum[index])}
            for index in order
            if spectrum[index] > 1e-12
        ]
        return {
            "sample_count": int(samples.size),
            "sample_rate": request.sample_rate,
            "peaks": peaks,
        }

    @app.post("/optimize-quadratic")
    def optimize_quadratic(request: OptimizeQuadraticRequest) -> dict[str, Any]:
        start = np.asarray(request.start, dtype=float)
        center = np.asarray(request.center, dtype=float)
        if not np.all(np.isfinite(start)) or not np.all(np.isfinite(center)):
            raise HTTPException(status_code=400, detail="start and center must be finite")

        def objective(point: np.ndarray) -> float:
            delta = point - center
            return float(delta @ delta)

        result = minimize(objective, start, method="BFGS")
        if not result.success:
            raise HTTPException(status_code=400, detail=f"optimization failed: {result.message}")
        return {
            "success": bool(result.success),
            "minimum": result.x.tolist(),
            "objective_value": _float(result.fun),
            "iterations": int(result.nit),
        }

    @app.post("/convex-portfolio")
    def convex_portfolio(request: ConvexPortfolioRequest) -> dict[str, Any]:
        import cvxpy as cp

        expected = _finite_vector(request.expected_returns, "expected_returns")
        covariance = _finite_2d(request.covariance, "covariance")
        if covariance.shape != (expected.size, expected.size):
            raise HTTPException(status_code=400, detail="covariance shape must match expected returns")
        if not np.allclose(covariance, covariance.T, atol=1e-9):
            raise HTTPException(status_code=400, detail="covariance must be symmetric")

        weights = cp.Variable(expected.size)
        problem = cp.Problem(
            cp.Minimize(cp.quad_form(weights, covariance)),
            [cp.sum(weights) == 1, weights >= 0, expected @ weights >= request.target_return],
        )
        value = problem.solve(solver="CLARABEL")
        if problem.status not in {"optimal", "optimal_inaccurate"} or weights.value is None:
            raise HTTPException(status_code=400, detail=f"portfolio optimization failed: {problem.status}")
        solved_weights = np.asarray(weights.value, dtype=float)
        return {
            "status": problem.status,
            "risk": _float(value),
            "weights": solved_weights.tolist(),
            "expected_return": _float(expected @ solved_weights),
        }

    @app.post("/convex-qp")
    def convex_qp(request: ConvexQpRequest) -> dict[str, Any]:
        import cvxpy as cp

        p_matrix = _finite_2d(request.p, "p")
        q_vector = _finite_vector(request.q, "q")
        g_matrix = _finite_2d(request.g, "g")
        h_vector = _finite_vector(request.h, "h")
        n = q_vector.size
        if p_matrix.size > 16_777_216 or g_matrix.size > 50_000_000 or p_matrix.size + g_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="dense QP payload is above the server minute-class bound")
        _expect_matrix_shape(p_matrix, "p", rows=n, columns=n)
        _expect_matrix_shape(g_matrix, "g", columns=n)
        _expect_matrix_shape(g_matrix, "g", rows=h_vector.size)
        if not np.allclose(p_matrix, p_matrix.T, atol=1e-9):
            raise HTTPException(status_code=400, detail="p must be symmetric")

        variable = cp.Variable(n)
        problem = cp.Problem(cp.Minimize(0.5 * cp.quad_form(variable, p_matrix) + q_vector @ variable), [g_matrix @ variable <= h_vector])
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or variable.value is None:
            raise HTTPException(status_code=400, detail=f"quadratic program failed: {problem.status}")
        return {"status": problem.status, "objective_value": _float(value), "solution": np.asarray(variable.value, dtype=float).tolist()}

    @app.post("/autodiff-local")
    def autodiff_local(request: AutodiffLocalRequest) -> dict[str, Any]:
        import jax
        import jax.numpy as jnp

        point = _finite_vector(request.point, "point")
        if request.function in {"rosenbrock", "beale"} and point.size != 2:
            raise HTTPException(status_code=400, detail=f"{request.function} requires a 2D point")
        if request.order == 2 and point.size > 2048:
            raise HTTPException(status_code=400, detail="hessian output is capped at 2048 dimensions; use order=1 for larger gradients")
        jax_point = jnp.asarray(point, dtype=jnp.float32)

        def objective(values):
            if request.function == "sphere":
                return jnp.sum(values * values)
            x, y = values[0], values[1]
            if request.function == "beale":
                return (1.5 - x + x * y) ** 2 + (2.25 - x + x * y**2) ** 2 + (2.625 - x + x * y**3) ** 2
            return (1.0 - x) ** 2 + 100.0 * (y - x * x) ** 2

        value = objective(jax_point)
        gradient = jax.grad(objective)(jax_point)
        response: dict[str, Any] = {
            "function": request.function,
            "value": _float(value),
            "gradient": np.asarray(gradient, dtype=float).tolist(),
        }
        if request.order == 2:
            response["hessian"] = np.asarray(jax.hessian(objective)(jax_point), dtype=float).tolist()
        return response

    @app.post("/control-lqr")
    def control_lqr(request: ControlLqrRequest) -> dict[str, Any]:
        import control

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        q_matrix = _finite_2d(request.q, "q")
        r_matrix = _finite_2d(request.r, "r")
        x0 = _finite_vector(request.x0, "x0")
        n = x0.size
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(q_matrix, "q", rows=n, columns=n)
        _expect_matrix_shape(r_matrix, "r", rows=b_matrix.shape[1], columns=b_matrix.shape[1])
        if a_matrix.size + b_matrix.size + q_matrix.size + r_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="LQR matrices are above the server minute-class bound")
        if n * request.steps > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="LQR trajectory is above the server minute-class bound")

        try:
            gain, riccati, eigenvalues = control.lqr(a_matrix, b_matrix, q_matrix, r_matrix)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"lqr failed: {exc}") from exc
        gain_array = np.asarray(gain, dtype=float)
        closed_loop = a_matrix - b_matrix @ gain_array

        def rhs(_t: float, state: np.ndarray) -> np.ndarray:
            return closed_loop @ state

        t_eval = np.linspace(0.0, request.t1, request.steps)
        trajectory = solve_ivp(rhs, (0.0, request.t1), x0, t_eval=t_eval, rtol=1e-7, atol=1e-9)
        if not trajectory.success:
            raise HTTPException(status_code=400, detail=trajectory.message)
        return {
            "gain": gain_array.tolist(),
            "riccati": np.asarray(riccati, dtype=float).tolist(),
            "closed_loop_eigenvalues": [{"real": _float(np.real(value)), "imag": _float(np.imag(value))} for value in eigenvalues],
            "trajectory": [
                {"t": _float(t), "state": np.asarray(state, dtype=float).tolist()}
                for t, state in zip(trajectory.t, trajectory.y.T)
            ]
            if trajectory.y.size <= 100_000
            else None,
            "trajectory_sample": _sample_response(trajectory.y.T),
        }

    @app.post("/stat-model")
    def stat_model(request: StatModelRequest) -> dict[str, Any]:
        import statsmodels.api as sm

        y_vector = _finite_vector(request.y, "y")
        x_matrix = _finite_2d(request.x, "x")
        _expect_matrix_shape(x_matrix, "x", rows=y_vector.size)
        if x_matrix.shape[1] > 2048:
            raise HTTPException(status_code=400, detail="too many predictors")
        design = sm.add_constant(x_matrix) if request.add_intercept else x_matrix
        try:
            result = sm.OLS(y_vector, design).fit()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"ols failed: {exc}") from exc
        return {
            "coefficients": np.asarray(result.params, dtype=float).tolist(),
            "standard_errors": np.asarray(result.bse, dtype=float).tolist(),
            "p_values": np.asarray(result.pvalues, dtype=float).tolist(),
            "r2": _float(result.rsquared),
            "residuals": np.asarray(result.resid, dtype=float).tolist(),
        }

    @app.post("/linear-program")
    def linear_program(request: LinearProgramRequest) -> dict[str, Any]:
        from ortools.linear_solver import pywraplp

        objective = _finite_vector(request.objective, "objective")
        solver = pywraplp.Solver.CreateSolver("GLOP")
        if solver is None:
            raise HTTPException(status_code=500, detail="GLOP solver is unavailable")
        variables = [solver.NumVar(0.0, solver.infinity(), f"x{index}") for index in range(objective.size)]
        for constraint in request.constraints:
            _require_same_length(constraint.coefficients, objective.size, "constraint coefficients")
            expression = sum(float(coefficient) * variable for coefficient, variable in zip(constraint.coefficients, variables))
            if constraint.sense == "<=":
                solver.Add(expression <= constraint.rhs)
            elif constraint.sense == ">=":
                solver.Add(expression >= constraint.rhs)
            else:
                solver.Add(expression == constraint.rhs)
        objective_expr = sum(float(coefficient) * variable for coefficient, variable in zip(objective, variables))
        if request.maximize:
            solver.Maximize(objective_expr)
        else:
            solver.Minimize(objective_expr)
        status = solver.Solve()
        status_name = "optimal" if status == pywraplp.Solver.OPTIMAL else "not_optimal"
        if status != pywraplp.Solver.OPTIMAL:
            raise HTTPException(status_code=400, detail=f"linear program failed: {status_name}")
        return {
            "status": status_name,
            "objective_value": _float(solver.Objective().Value()),
            "solution": [_float(variable.solution_value()) for variable in variables],
        }

    @app.post("/integer-program")
    def integer_program(request: IntegerProgramRequest) -> dict[str, Any]:
        from ortools.sat.python import cp_model

        _require_same_length(request.upper_bounds, len(request.objective), "upper_bounds")
        model = cp_model.CpModel()
        variables = [model.NewIntVar(0, upper_bound, f"x{index}") for index, upper_bound in enumerate(request.upper_bounds)]
        for constraint in request.constraints:
            _require_same_length(constraint.coefficients, len(request.objective), "constraint coefficients")
            expression = sum(int(coefficient) * variable for coefficient, variable in zip(constraint.coefficients, variables))
            if constraint.sense == "<=":
                model.Add(expression <= constraint.rhs)
            elif constraint.sense == ">=":
                model.Add(expression >= constraint.rhs)
            else:
                model.Add(expression == constraint.rhs)
        objective_expr = sum(int(coefficient) * variable for coefficient, variable in zip(request.objective, variables))
        if request.maximize:
            model.Maximize(objective_expr)
        else:
            model.Minimize(objective_expr)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = request.time_limit_seconds
        status = solver.Solve(model)
        status_names = {
            cp_model.OPTIMAL: "optimal",
            cp_model.FEASIBLE: "feasible",
            cp_model.INFEASIBLE: "infeasible",
            cp_model.MODEL_INVALID: "model_invalid",
            cp_model.UNKNOWN: "unknown",
        }
        if status not in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
            raise HTTPException(status_code=400, detail=f"integer program failed: {status_names.get(status, str(status))}")
        return {
            "status": status_names.get(status, str(status)),
            "objective_value": _float(solver.ObjectiveValue()),
            "solution": [int(solver.Value(variable)) for variable in variables],
        }

    @app.post("/milp-knapsack")
    def milp_knapsack(request: KnapsackRequest) -> dict[str, Any]:
        import pulp

        problem = pulp.LpProblem("math_notes_knapsack", pulp.LpMaximize)
        variables = {item.id: pulp.LpVariable(item.id, cat="Binary") for item in request.items}
        problem += pulp.lpSum(item.value * variables[item.id] for item in request.items)
        problem += pulp.lpSum(item.weight * variables[item.id] for item in request.items) <= request.capacity
        status = problem.solve(pulp.PULP_CBC_CMD(msg=False, timeLimit=600))
        status_name = pulp.LpStatus[status].lower()
        if status_name != "optimal":
            raise HTTPException(status_code=400, detail=f"knapsack failed: {status_name}")
        selected = [item.id for item in request.items if pulp.value(variables[item.id]) > 0.5]
        total_weight = sum(item.weight for item in request.items if item.id in selected)
        total_value = sum(item.value for item in request.items if item.id in selected)
        return {
            "status": status_name,
            "selected": selected,
            "total_weight": _float(total_weight),
            "total_value": _float(total_value),
            "objective_value": _float(pulp.value(problem.objective)),
        }

    @app.post("/pyomo-energy-dispatch")
    def pyomo_energy_dispatch(request: EnergyDispatchRequest) -> dict[str, Any]:
        import pyomo.environ as pyo

        if any(generator.min > generator.max for generator in request.generators):
            raise HTTPException(status_code=400, detail="generator min cannot exceed max")
        if sum(generator.max for generator in request.generators) < request.demand:
            raise HTTPException(status_code=400, detail="demand exceeds total generator capacity")

        model = pyo.ConcreteModel()
        generator_ids = [generator.id for generator in request.generators]
        specs = {generator.id: generator for generator in request.generators}
        model.generators = pyo.Set(initialize=generator_ids)
        model.power = pyo.Var(model.generators, domain=pyo.NonNegativeReals)
        model.cost = pyo.Objective(expr=sum(specs[id_].cost * model.power[id_] for id_ in generator_ids), sense=pyo.minimize)
        model.demand = pyo.Constraint(expr=sum(model.power[id_] for id_ in generator_ids) == request.demand)
        model.lower = pyo.Constraint(model.generators, rule=lambda _model, id_: _model.power[id_] >= specs[id_].min)
        model.upper = pyo.Constraint(model.generators, rule=lambda _model, id_: _model.power[id_] <= specs[id_].max)
        solver = pyo.SolverFactory("appsi_highs")
        if not solver.available(exception_flag=False):
            raise HTTPException(status_code=500, detail="Pyomo HiGHS solver is unavailable")
        result = solver.solve(model)
        termination = str(result.solver.termination_condition).lower()
        if "optimal" not in termination:
            raise HTTPException(status_code=400, detail=f"dispatch failed: {termination}")
        generation = {id_: _float(pyo.value(model.power[id_])) for id_ in generator_ids}
        return {
            "status": termination,
            "generation": generation,
            "total_generation": _float(sum(generation.values())),
            "cost": _float(pyo.value(model.cost)),
        }

    @app.post("/casadi-nlp")
    def casadi_nlp(request: CasadiNlpRequest) -> dict[str, Any]:
        import casadi as ca

        x = ca.MX.sym("x")
        y = ca.MX.sym("y")
        if request.function == "sphere":
            objective = x**2 + y**2
        else:
            objective = (1 - x) ** 2 + 100 * (y - x * x) ** 2
        problem = {"x": ca.vertcat(x, y), "f": objective, "g": x + y}
        solver = ca.nlpsol("solver", "ipopt", problem, {"ipopt.print_level": 0, "print_time": 0})
        try:
            solution = solver(x0=list(request.start), lbg=-ca.inf, ubg=request.x_plus_y_max)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"casadi solve failed: {exc}") from exc
        point = np.asarray(solution["x"].full(), dtype=float).ravel()
        return {
            "function": request.function,
            "solution": point.tolist(),
            "objective_value": _float(solution["f"]),
            "constraint_value": _float(point.sum()),
        }

    @app.post("/wetgrass-bayes")
    def wetgrass_bayes(request: WetGrassBayesRequest) -> dict[str, Any]:
        try:
            from pgmpy.models import DiscreteBayesianNetwork as BayesianNetwork
        except ImportError:
            from pgmpy.models import BayesianNetwork
        from pgmpy.factors.discrete import TabularCPD
        from pgmpy.inference import VariableElimination

        model = BayesianNetwork([("Rain", "WetGrass"), ("Sprinkler", "WetGrass")])
        cpd_rain = TabularCPD("Rain", 2, [[0.8], [0.2]], state_names={"Rain": ["no", "yes"]})
        cpd_sprinkler = TabularCPD("Sprinkler", 2, [[0.6], [0.4]], state_names={"Sprinkler": ["off", "on"]})
        cpd_wet = TabularCPD(
            "WetGrass",
            2,
            [[0.99, 0.1, 0.1, 0.01], [0.01, 0.9, 0.9, 0.99]],
            evidence=["Rain", "Sprinkler"],
            evidence_card=[2, 2],
            state_names={"WetGrass": ["dry", "wet"], "Rain": ["no", "yes"], "Sprinkler": ["off", "on"]},
        )
        model.add_cpds(cpd_rain, cpd_sprinkler, cpd_wet)
        if not model.check_model():
            raise HTTPException(status_code=500, detail="bayesian network is invalid")
        evidence = {"WetGrass": request.wet_grass}
        if request.sprinkler is not None:
            evidence["Sprinkler"] = request.sprinkler
        result = VariableElimination(model).query(["Rain"], evidence=evidence, show_progress=False)
        return {
            "query": "Rain",
            "evidence": evidence,
            "states": ["no", "yes"],
            "probabilities": np.asarray(result.values, dtype=float).tolist(),
        }

    @app.post("/gaussian-hmm-fit")
    def gaussian_hmm_fit(request: GaussianHmmRequest) -> dict[str, Any]:
        from hmmlearn.hmm import GaussianHMM

        observations = _finite_vector(request.observations, "observations")
        model = GaussianHMM(n_components=request.components, covariance_type="diag", n_iter=request.iterations, random_state=7)
        samples = observations.reshape(-1, 1)
        try:
            model.fit(samples)
            states = model.predict(samples)
            score = model.score(samples)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"gaussian hmm failed: {exc}") from exc
        return {
            "means": np.asarray(model.means_, dtype=float).ravel().tolist(),
            "states": states.astype(int).tolist(),
            "log_likelihood": _float(score),
            "transition": np.asarray(model.transmat_, dtype=float).tolist(),
        }

    @app.post("/geometry-overlay")
    def geometry_overlay(request: GeometryOverlayRequest) -> dict[str, Any]:
        from shapely.geometry import Polygon

        polygon = Polygon(request.polygon)
        clip = Polygon(request.clip)
        if not polygon.is_valid or not clip.is_valid:
            raise HTTPException(status_code=400, detail="invalid polygon")
        intersection = polygon.intersection(clip)
        union = polygon.union(clip)
        return {
            "area": _float(polygon.area),
            "clip_area": _float(clip.area),
            "intersection_area": _float(intersection.area),
            "union_area": _float(union.area),
            "intersection_perimeter": _float(intersection.length),
            "intersection_bounds": list(intersection.bounds) if not intersection.is_empty else [],
        }

    @app.post("/dataframe-stats")
    def dataframe_stats(request: DataFrameStatsRequest) -> dict[str, Any]:
        rows = [{"group": row.group, "value": row.value} for row in request.rows]
        if request.engine == "pandas":
            import pandas as pd

            frame = pd.DataFrame(rows)
            grouped = frame.groupby("group")["value"].agg(["count", "mean", "sum"]).reset_index()
            groups = [
                {"group": str(row["group"]), "count": int(row["count"]), "mean": _float(row["mean"]), "sum": _float(row["sum"])}
                for row in grouped.to_dict(orient="records")
            ]
        else:
            import polars as pl

            frame = pl.DataFrame(rows)
            grouped = frame.group_by("group").agg(pl.col("value").count().alias("count"), pl.col("value").mean().alias("mean"), pl.col("value").sum().alias("sum")).sort("group")
            groups = [
                {"group": str(row["group"]), "count": int(row["count"]), "mean": _float(row["mean"]), "sum": _float(row["sum"])}
                for row in grouped.to_dicts()
            ]
        values = _finite_vector([row.value for row in request.rows], "values")
        return {
            "engine": request.engine,
            "row_count": len(request.rows),
            "groups": groups,
            "overall": {"mean": _float(values.mean()), "sum": _float(values.sum()), "std": _float(values.std(ddof=0))},
        }

    @app.post("/numba-logistic")
    def numba_logistic(request: NumbaLogisticRequest) -> dict[str, Any]:
        import numba as nb

        @nb.njit
        def iterate(r: float, x0: float, steps: int) -> np.ndarray:
            values = np.empty(steps, dtype=np.float64)
            x = x0
            for index in range(steps):
                x = r * x * (1.0 - x)
                values[index] = x
            return values

        trajectory = iterate(request.r, request.x0, request.steps)
        sample_count = min(request.steps, 512)
        return {
            "r": request.r,
            "x0": request.x0,
            "steps": request.steps,
            "final": _float(trajectory[-1]),
            "sample": trajectory[:sample_count].tolist(),
        }

    @app.post("/graph-shortest-path")
    def graph_shortest_path(request: GraphShortestPathRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        try:
            path = nx.shortest_path(graph, request.source, request.target, weight="weight")
            length = nx.shortest_path_length(graph, request.source, request.target, weight="weight")
        except (nx.NetworkXNoPath, nx.NodeNotFound) as exc:
            raise HTTPException(status_code=400, detail=f"shortest path failed: {exc}") from exc
        return {"path": path, "length": _float(length), "node_count": graph.number_of_nodes(), "edge_count": graph.number_of_edges()}

    @app.post("/graph-analysis")
    def graph_analysis(request: GraphAnalysisRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.DiGraph() if request.directed else nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        if graph.number_of_nodes() > 200_000:
            raise HTTPException(status_code=400, detail="graph has more than the server minute-class node bound")
        response: dict[str, Any] = {"node_count": graph.number_of_nodes(), "edge_count": graph.number_of_edges()}
        if "shortest_path" in request.metrics:
            if request.source is None or request.target is None:
                raise HTTPException(status_code=400, detail="source and target are required for shortest_path")
            try:
                response["shortest_path"] = {
                    "path": nx.shortest_path(graph, request.source, request.target, weight="weight"),
                    "length": _float(nx.shortest_path_length(graph, request.source, request.target, weight="weight")),
                }
            except (nx.NetworkXNoPath, nx.NodeNotFound) as exc:
                raise HTTPException(status_code=400, detail=f"shortest path failed: {exc}") from exc
        if "pagerank" in request.metrics:
            ranks = nx.pagerank(graph, weight="weight")
            response["pagerank"] = sorted(({"node": node, "score": _float(score)} for node, score in ranks.items()), key=lambda item: item["score"], reverse=True)[:10]
        if "betweenness" in request.metrics:
            if graph.number_of_nodes() > 10_000:
                centrality = nx.betweenness_centrality(graph, k=min(1000, graph.number_of_nodes()), seed=7, weight="weight")
                response["betweenness_mode"] = "sampled_1000"
            else:
                centrality = nx.betweenness_centrality(graph, weight="weight")
                response["betweenness_mode"] = "exact"
            response["betweenness"] = sorted(
                ({"node": node, "score": _float(score)} for node, score in centrality.items()),
                key=lambda item: item["score"],
                reverse=True,
            )[:10]
        return response

    @app.post("/kalman-1d")
    def kalman_1d(request: Kalman1dRequest) -> dict[str, Any]:
        from filterpy.kalman import KalmanFilter

        measurements = _finite_vector(request.measurements, "measurements")
        filter_ = KalmanFilter(dim_x=2, dim_z=1)
        filter_.x = np.array([[request.initial_position], [request.initial_velocity]], dtype=float)
        filter_.F = np.array([[1.0, request.dt], [0.0, 1.0]], dtype=float)
        filter_.H = np.array([[1.0, 0.0]], dtype=float)
        filter_.P *= 10.0
        filter_.R = np.array([[request.measurement_variance]], dtype=float)
        filter_.Q = np.eye(2) * request.process_variance
        estimates = []
        for measurement in measurements:
            filter_.predict()
            filter_.update(np.array([[measurement]], dtype=float))
            estimates.append({"position": _float(filter_.x[0, 0]), "velocity": _float(filter_.x[1, 0])})
        return {"estimates": estimates, "final": estimates[-1]}

    @app.post("/circular-orbit")
    def circular_orbit(request: CircularOrbitRequest) -> dict[str, Any]:
        from astropy import constants as const
        from astropy import units as u

        if request.body == "earth":
            mass = const.M_earth
            radius = const.R_earth
        else:
            mass = 0.64171e24 * u.kg
            radius = 3389.5 * u.km
        mu = (const.G * mass).to(u.m**3 / u.s**2).value
        orbital_radius_m = (radius.to(u.m).value + request.altitude_km * 1000.0)
        velocity = math.sqrt(mu / orbital_radius_m)
        period = 2.0 * math.pi * math.sqrt(orbital_radius_m**3 / mu)
        return {
            "body": request.body,
            "altitude_km": request.altitude_km,
            "orbital_radius_m": _float(orbital_radius_m),
            "velocity_mps": _float(velocity),
            "period_seconds": _float(period),
            "period_minutes": _float(period / 60.0),
        }

    @app.post("/fem-poisson-1d")
    def fem_poisson_1d(request: FemPoisson1dRequest) -> dict[str, Any]:
        from skfem import Basis, BilinearForm, ElementLineP1, LinearForm, MeshLine, asm, condense, solve
        from skfem.helpers import dot, grad

        mesh = MeshLine(np.linspace(0.0, 1.0, request.elements + 1))
        basis = Basis(mesh, ElementLineP1())

        @BilinearForm
        def laplace(u, v, _w):
            return dot(grad(u), grad(v))

        @LinearForm
        def rhs(v, _w):
            return request.load * v

        stiffness = asm(laplace, basis)
        load = asm(rhs, basis)
        boundary = basis.get_dofs(lambda x: (x[0] < 1e-12) | (x[0] > 1.0 - 1e-12))
        solution = solve(*condense(stiffness, load, D=boundary))
        nodes = mesh.p[0].tolist()
        return {
            "nodes": nodes,
            "solution": solution.tolist(),
            "max_value": _float(np.max(solution)),
        }

    @app.post("/linalg-decompose")
    def linalg_decompose(request: LinalgDecomposeRequest) -> dict[str, Any]:
        matrix = _as_square_matrix(request.matrix)
        if matrix.size > 4_194_304:
            raise HTTPException(status_code=400, detail="dense matrix is above the server minute-class bound")
        symmetric = bool(np.allclose(matrix, matrix.T, atol=1e-9)) if request.symmetric is None else request.symmetric
        try:
            if symmetric:
                eigenvalues, eigenvectors = np.linalg.eigh(matrix)
            else:
                eigenvalues, eigenvectors = np.linalg.eig(matrix)
            singular_values = np.linalg.svd(matrix, compute_uv=False)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"decomposition failed: {exc}") from exc

        response: dict[str, Any] = {
            "shape": list(matrix.shape),
            "symmetric": symmetric,
            "rank": int(np.linalg.matrix_rank(matrix)),
            "condition_number": _float(np.linalg.cond(matrix)),
            "determinant": _float(np.linalg.det(matrix)) if matrix.shape[0] <= 256 else None,
            "trace": _float(np.trace(matrix)),
            "eigenvalues": _complex_response(eigenvalues),
            "singular_values": np.asarray(singular_values, dtype=float).tolist(),
        }
        if request.include_vectors:
            if matrix.shape[0] > 128:
                raise HTTPException(status_code=400, detail="eigenvectors are capped at 128x128 response size")
            response["eigenvectors"] = [[_complex_response([value])[0] for value in row] for row in np.asarray(eigenvectors)]
        return response

    @app.post("/sparse-solve")
    def sparse_solve(request: SparseSolveRequest) -> dict[str, Any]:
        from scipy.sparse import coo_matrix
        from scipy.sparse.linalg import spsolve

        vector = _finite_vector(request.vector, "vector")
        if vector.size != request.size:
            raise HTTPException(status_code=400, detail="vector length must match sparse matrix size")
        rows = np.asarray([entry.row for entry in request.entries], dtype=int)
        cols = np.asarray([entry.col for entry in request.entries], dtype=int)
        data = np.asarray([entry.value for entry in request.entries], dtype=float)
        if not np.all(np.isfinite(data)):
            raise HTTPException(status_code=400, detail="sparse entries must be finite")
        if rows.max() >= request.size or cols.max() >= request.size:
            raise HTTPException(status_code=400, detail="sparse entry index is outside matrix size")
        matrix = coo_matrix((data, (rows, cols)), shape=(request.size, request.size)).tocsr()
        try:
            solution = spsolve(matrix, vector)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"sparse solve failed: {exc}") from exc
        if not np.all(np.isfinite(solution)):
            raise HTTPException(status_code=400, detail="sparse solve produced non-finite values")
        residual = matrix @ solution - vector
        return {
            "size": request.size,
            "nonzeros": int(matrix.nnz),
            "solution": np.asarray(solution, dtype=float).tolist() if request.size <= 10_000 else np.asarray(solution[:1024], dtype=float).tolist(),
            "solution_truncated": request.size > 10_000,
            "residual_norm": _float(np.linalg.norm(residual)),
        }

    @app.post("/quad-integral")
    def quad_integral(request: QuadIntegralRequest) -> dict[str, Any]:
        import sympy as sp

        variable = sp.symbols(request.variable)
        expression = _safe_sympy_expression(request.expression, request.variable)
        fn = sp.lambdify(variable, expression, modules=["math"])

        def wrapped(value: float) -> float:
            try:
                return _float(fn(value))
            except Exception as exc:
                raise HTTPException(status_code=400, detail=f"integrand evaluation failed: {exc}") from exc

        try:
            value, error = quad(wrapped, request.lower, request.upper, epsabs=request.eps_abs, epsrel=request.eps_rel, limit=request.limit)
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"quadrature failed: {exc}") from exc
        return {
            "expression": str(expression),
            "variable": request.variable,
            "lower": request.lower,
            "upper": request.upper,
            "value": _float(value),
            "absolute_error_estimate": _float(error),
        }

    @app.post("/low-rank-svd")
    def low_rank_svd(request: LowRankSvdRequest) -> dict[str, Any]:
        matrix = _finite_2d(request.matrix, "matrix")
        if matrix.size > 5_000_000:
            raise HTTPException(status_code=400, detail="matrix is above the server minute-class SVD bound")
        centered = matrix - matrix.mean(axis=0, keepdims=True)
        rank = min(request.rank, min(centered.shape))
        try:
            left, singular_values, right_t = np.linalg.svd(centered, full_matrices=False)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"svd failed: {exc}") from exc
        energy = singular_values**2
        total_energy = energy.sum()
        approximation = (left[:, :rank] * singular_values[:rank]) @ right_t[:rank, :]
        residual = centered - approximation
        return {
            "shape": list(matrix.shape),
            "rank": rank,
            "singular_values": singular_values[: min(256, singular_values.size)].tolist(),
            "singular_values_truncated": singular_values.size > 256,
            "explained_variance_ratio": (energy[:rank] / total_energy).tolist() if total_energy > 0 else [0.0] * rank,
            "components": right_t[:rank].tolist(),
            "reconstruction_error": _float(np.linalg.norm(residual)),
            "frobenius_norm": _float(np.linalg.norm(centered)),
        }

    @app.post("/entropy-divergence")
    def entropy_divergence(request: EntropyDivergenceRequest) -> dict[str, Any]:
        p = _normalize_probability_vector(request.p, "p")
        log_base = 2.0 if request.base == "bits" else math.e
        log_denominator = math.log(log_base)

        def entropy_of(vector: np.ndarray) -> float:
            mask = vector > 0
            return _float(-np.sum(vector[mask] * np.log(vector[mask])) / log_denominator)

        response: dict[str, Any] = {
            "base": request.base,
            "entropy_p": entropy_of(p),
        }
        if request.q is not None:
            q = _normalize_probability_vector(request.q, "q")
            if q.size != p.size:
                raise HTTPException(status_code=400, detail="p and q length mismatch")
            if np.any((p > 0) & (q <= 0)):
                raise HTTPException(status_code=400, detail="q must be positive wherever p is positive")
            mask = p > 0
            kl = np.sum(p[mask] * (np.log(p[mask]) - np.log(q[mask]))) / log_denominator
            cross_entropy = -np.sum(p[mask] * np.log(q[mask])) / log_denominator
            midpoint = 0.5 * (p + q)
            js = 0.5 * (
                np.sum(p[mask] * (np.log(p[mask]) - np.log(midpoint[mask])))
                + np.sum(q[q > 0] * (np.log(q[q > 0]) - np.log(midpoint[q > 0])))
            ) / log_denominator
            response.update(
                {
                    "entropy_q": entropy_of(q),
                    "cross_entropy_pq": _float(cross_entropy),
                    "kl_pq": _float(kl),
                    "jensen_shannon": _float(js),
                }
            )
        if request.joint is not None:
            joint = _finite_2d(request.joint, "joint")
            if np.any(joint < 0) or joint.sum() <= 0:
                raise HTTPException(status_code=400, detail="joint distribution must be non-negative with positive mass")
            joint = joint / joint.sum()
            px = joint.sum(axis=1)
            py = joint.sum(axis=0)
            independent = px[:, None] * py[None, :]
            mask = joint > 0
            mutual_information = np.sum(joint[mask] * (np.log(joint[mask]) - np.log(independent[mask]))) / log_denominator
            response.update(
                {
                    "joint_shape": list(joint.shape),
                    "entropy_x": entropy_of(px),
                    "entropy_y": entropy_of(py),
                    "mutual_information": _float(mutual_information),
                }
            )
        return response

    @app.post("/ctmc-transition")
    def ctmc_transition(request: CtmcTransitionRequest) -> dict[str, Any]:
        generator = _as_square_matrix(request.generator)
        if generator.size > 4_194_304:
            raise HTTPException(status_code=400, detail="generator is above the server minute-class bound")
        off_diagonal = generator.copy()
        np.fill_diagonal(off_diagonal, 0.0)
        if np.any(off_diagonal < -1e-12) or np.any(np.diag(generator) > 1e-12):
            raise HTTPException(status_code=400, detail="CTMC generator must have non-negative off-diagonal rates and non-positive diagonal")
        if not np.allclose(generator.sum(axis=1), 0.0, atol=1e-8):
            raise HTTPException(status_code=400, detail="CTMC generator rows must sum to zero")
        transition = expm(generator * request.t)
        transition[np.abs(transition) < 1e-15] = 0.0
        stationary_basis = null_space(generator.T)
        stationary: list[float] | None = None
        if stationary_basis.size:
            vector = np.real(stationary_basis[:, 0])
            if vector.sum() < 0:
                vector = -vector
            if np.all(vector >= -1e-9) and vector.sum() > 0:
                stationary = np.maximum(vector, 0.0).tolist()
                total = sum(stationary)
                stationary = [value / total for value in stationary]
        return {
            "t": request.t,
            "transition": transition.tolist(),
            "row_sums": transition.sum(axis=1).tolist(),
            "stationary": stationary,
        }

    @app.post("/markov-absorption")
    def markov_absorption(request: MarkovAbsorptionRequest) -> dict[str, Any]:
        transition = _normalize_rows(_as_square_matrix(request.transition))
        n = transition.shape[0]
        absorbing = sorted(set(request.absorbing))
        if request.start >= n or any(index >= n for index in absorbing):
            raise HTTPException(status_code=400, detail="state index out of range")
        if len(absorbing) >= n:
            raise HTTPException(status_code=400, detail="at least one transient state is required")
        for index in absorbing:
            expected = np.zeros(n)
            expected[index] = 1.0
            if not np.allclose(transition[index], expected, atol=1e-8):
                raise HTTPException(status_code=400, detail="absorbing states must have self-loop probability 1")
        transient = [index for index in range(n) if index not in absorbing]
        q_matrix = transition[np.ix_(transient, transient)]
        r_matrix = transition[np.ix_(transient, absorbing)]
        try:
            fundamental = np.linalg.inv(np.eye(len(transient)) - q_matrix)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"fundamental matrix failed: {exc}") from exc
        absorption = fundamental @ r_matrix
        expected_times = fundamental @ np.ones(len(transient))
        if request.start in absorbing:
            probabilities = [1.0 if index == request.start else 0.0 for index in absorbing]
            expected_time = 0.0
        else:
            start_row = transient.index(request.start)
            probabilities = absorption[start_row].tolist()
            expected_time = _float(expected_times[start_row])
        return {
            "absorbing": absorbing,
            "transient": transient,
            "start": request.start,
            "absorption_probabilities": probabilities,
            "expected_absorption_time": expected_time,
            "fundamental_matrix": fundamental.tolist() if fundamental.size <= 4096 else None,
        }

    @app.post("/sparse-poisson-2d-cg")
    def sparse_poisson_2d_cg(request: SparsePoisson2dCgRequest) -> dict[str, Any]:
        from scipy.sparse.linalg import cg

        matrix = _sparse_poisson_2d_matrix(request.nx, request.ny)
        total = request.nx * request.ny
        rhs = np.ones(total, dtype=float)
        if request.rhs == "center":
            rhs[:] = 0.0
            rhs[(request.ny // 2) * request.nx + request.nx // 2] = 1.0
        iterations = 0

        def count_iteration(_x: np.ndarray) -> None:
            nonlocal iterations
            iterations += 1

        solution, info = cg(matrix, rhs, rtol=request.tolerance, atol=0.0, maxiter=request.max_iterations, callback=count_iteration)
        residual = matrix @ solution - rhs
        center_index = (request.ny // 2) * request.nx + request.nx // 2
        return {
            "nx": request.nx,
            "ny": request.ny,
            "unknowns": total,
            "nonzeros": int(matrix.nnz),
            "cg_info": int(info),
            "iterations": iterations,
            "residual_norm": _float(np.linalg.norm(residual)),
            "center_value": _float(solution[center_index]),
            "max_value": _float(np.max(solution)),
            "min_value": _float(np.min(solution)),
            "solution_sample": solution[: min(1024, total)].tolist(),
        }

    @app.post("/sparse-eigenmodes-2d")
    def sparse_eigenmodes_2d(request: SparseEigenmodes2dRequest) -> dict[str, Any]:
        from scipy.sparse.linalg import eigsh

        matrix = _sparse_poisson_2d_matrix(request.nx, request.ny)
        total = request.nx * request.ny
        if request.k >= total:
            raise HTTPException(status_code=400, detail="k must be smaller than unknown count")
        try:
            eigenvalues, eigenvectors = eigsh(matrix, k=request.k, which="SM", tol=request.tolerance)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"sparse eigenmodes failed: {exc}") from exc
        order = np.argsort(eigenvalues)
        eigenvalues = eigenvalues[order]
        eigenvectors = eigenvectors[:, order]
        residuals = [np.linalg.norm(matrix @ eigenvectors[:, index] - eigenvalues[index] * eigenvectors[:, index]) for index in range(request.k)]
        return {
            "nx": request.nx,
            "ny": request.ny,
            "unknowns": total,
            "nonzeros": int(matrix.nnz),
            "eigenvalues": eigenvalues.tolist(),
            "residual_norms": [_float(value) for value in residuals],
            "first_mode_sample": eigenvectors[: min(1024, total), 0].tolist(),
        }

    @app.post("/fem-poisson-2d")
    def fem_poisson_2d(request: FemPoisson2dRequest) -> dict[str, Any]:
        from skfem import Basis, BilinearForm, ElementTriP1, LinearForm, MeshTri, asm, condense, solve
        from skfem.helpers import dot, grad

        mesh = MeshTri().refined(request.refinement)
        basis = Basis(mesh, ElementTriP1())

        @BilinearForm
        def laplace(u, v, _w):
            return dot(grad(u), grad(v))

        @LinearForm
        def rhs(v, _w):
            return request.load * v

        stiffness = asm(laplace, basis)
        load = asm(rhs, basis)
        boundary = basis.get_dofs(
            lambda x: (x[0] < 1e-12) | (x[0] > 1.0 - 1e-12) | (x[1] < 1e-12) | (x[1] > 1.0 - 1e-12)
        )
        solution = solve(*condense(stiffness, load, D=boundary))
        residual = stiffness @ solution - load
        boundary_values = solution[boundary.flatten()]
        return {
            "refinement": request.refinement,
            "node_count": int(mesh.p.shape[1]),
            "element_count": int(mesh.t.shape[1]),
            "max_value": _float(np.max(solution)),
            "min_value": _float(np.min(solution)),
            "boundary_max_abs": _float(np.max(np.abs(boundary_values))) if boundary_values.size else 0.0,
            "residual_norm": _float(np.linalg.norm(residual)),
            "solution_sample": solution[: min(1024, solution.size)].tolist(),
        }

    @app.post("/nonlinear-least-squares")
    def nonlinear_least_squares(request: NonlinearLeastSquaresRequest) -> dict[str, Any]:
        x = _finite_vector(request.x, "x")
        y = _finite_vector(request.y, "y")
        _require_same_length(request.y, x.size, "y")
        initial = _finite_vector(request.initial, "initial")
        expected_params = {"exp": 2, "logistic": 3, "sin": 3}[request.model]
        if initial.size != expected_params:
            raise HTTPException(status_code=400, detail=f"{request.model} requires {expected_params} initial parameters")

        def predict(params: np.ndarray) -> np.ndarray:
            if request.model == "exp":
                a, b = params
                return a * np.exp(b * x)
            if request.model == "logistic":
                capacity, rate, midpoint = params
                return capacity / (1.0 + np.exp(-rate * (x - midpoint)))
            amplitude, frequency, phase = params
            return amplitude * np.sin(frequency * x + phase)

        def residuals(params: np.ndarray) -> np.ndarray:
            values = predict(params)
            if not np.all(np.isfinite(values)):
                return np.full_like(y, 1e12)
            return values - y

        try:
            result = least_squares(residuals, initial, max_nfev=request.max_evaluations)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"least squares failed: {exc}") from exc
        return {
            "model": request.model,
            "success": bool(result.success),
            "message": result.message,
            "parameters": np.asarray(result.x, dtype=float).tolist(),
            "cost": _float(result.cost),
            "residual_norm": _float(np.linalg.norm(result.fun)),
            "evaluations": int(result.nfev),
        }

    @app.post("/root-system")
    def root_system(request: RootSystemRequest) -> dict[str, Any]:
        start = _finite_vector(request.start, "start")

        def equations(values: np.ndarray) -> list[float]:
            x, y = values
            if request.system == "circle_line":
                return [x * x + y * y - 1.0, x - y]
            return [
                -2.0 * (1.0 - x) - 400.0 * x * (y - x * x),
                200.0 * (y - x * x),
            ]

        result = root(equations, start, method="hybr")
        residual = np.asarray(equations(np.asarray(result.x, dtype=float)), dtype=float)
        if not result.success:
            raise HTTPException(status_code=400, detail=f"root solve failed: {result.message}")
        return {
            "system": request.system,
            "success": bool(result.success),
            "solution": np.asarray(result.x, dtype=float).tolist(),
            "residual": residual.tolist(),
            "residual_norm": _float(np.linalg.norm(residual)),
            "evaluations": int(result.nfev),
        }

    @app.post("/interpolation")
    def interpolation(request: InterpolationRequest) -> dict[str, Any]:
        from scipy.interpolate import CubicSpline, PchipInterpolator, interp1d

        x = _finite_vector(request.x, "x")
        y = _finite_vector(request.y, "y")
        query = _finite_vector(request.query, "query")
        _require_same_length(request.y, x.size, "y")
        if np.any(np.diff(x) <= 0):
            raise HTTPException(status_code=400, detail="x must be strictly increasing")
        if request.method == "cubic" and x.size < 4:
            raise HTTPException(status_code=400, detail="cubic interpolation needs at least four points")
        if query.min() < x.min() or query.max() > x.max():
            raise HTTPException(status_code=400, detail="query points must stay inside interpolation range")
        if request.method == "linear":
            interpolator = interp1d(x, y, kind="linear", assume_sorted=True)
            values = np.asarray(interpolator(query), dtype=float)
            derivatives = np.gradient(values, query).tolist() if query.size > 1 else None
        elif request.method == "pchip":
            interpolator = PchipInterpolator(x, y)
            values = np.asarray(interpolator(query), dtype=float)
            derivatives = np.asarray(interpolator.derivative()(query), dtype=float).tolist()
        else:
            interpolator = CubicSpline(x, y)
            values = np.asarray(interpolator(query), dtype=float)
            derivatives = np.asarray(interpolator.derivative()(query), dtype=float).tolist()
        return {
            "method": request.method,
            "values": values.tolist(),
            "derivatives": derivatives,
        }

    @app.post("/distribution-eval")
    def distribution_eval(request: DistributionEvalRequest) -> dict[str, Any]:
        from scipy import stats

        params = request.parameters
        if request.distribution == "normal":
            distribution = stats.norm(loc=params.get("mean", 0.0), scale=params.get("std", 1.0))
        elif request.distribution == "poisson":
            distribution = stats.poisson(mu=params.get("mu", 1.0))
        elif request.distribution == "binomial":
            distribution = stats.binom(n=int(params.get("n", 1)), p=params.get("p", 0.5))
        elif request.distribution == "beta":
            distribution = stats.beta(a=params.get("a", 1.0), b=params.get("b", 1.0))
        else:
            distribution = stats.gamma(a=params.get("shape", 1.0), scale=params.get("scale", 1.0))
        points = _finite_vector(request.points, "points") if request.points else np.asarray([], dtype=float)
        quantiles = _finite_vector(request.quantiles, "quantiles") if request.quantiles else np.asarray([], dtype=float)
        if quantiles.size and (np.any(quantiles < 0) or np.any(quantiles > 1)):
            raise HTTPException(status_code=400, detail="quantiles must be in [0, 1]")
        discrete = request.distribution in {"poisson", "binomial"}
        return {
            "distribution": request.distribution,
            "parameters": params,
            "mass_or_density": distribution.pmf(points).tolist() if discrete and points.size else (distribution.pdf(points).tolist() if points.size else []),
            "cdf": distribution.cdf(points).tolist() if points.size else [],
            "ppf": distribution.ppf(quantiles).tolist() if quantiles.size else [],
            "mean": _float(distribution.mean()),
            "variance": _float(distribution.var()),
        }

    @app.post("/quasi-monte-carlo")
    def quasi_monte_carlo(request: QuasiMonteCarloRequest) -> dict[str, Any]:
        from scipy.stats import qmc

        sampler = qmc.Sobol(d=request.dimensions, scramble=False)
        samples = sampler.random_base2(m=request.samples_power)
        if request.function == "sum_squares":
            values = np.sum(samples * samples, axis=1)
            exact = request.dimensions / 3.0
        else:
            centered = samples * 2.0 - 1.0
            values = (np.sum(centered * centered, axis=1) <= 1.0).astype(float)
            exact = math.pi if request.dimensions == 2 else None
        estimate = _float(values.mean() * ((2.0**request.dimensions) if request.function == "unit_ball_indicator" else 1.0))
        return {
            "function": request.function,
            "dimensions": request.dimensions,
            "samples": int(samples.shape[0]),
            "estimate": estimate,
            "exact": exact,
            "absolute_error": _float(abs(estimate - exact)) if exact is not None else None,
        }

    @app.post("/signal-filter")
    def signal_filter(request: SignalFilterRequest) -> dict[str, Any]:
        from scipy.signal import butter, sosfilt, sosfiltfilt

        samples = _finite_vector(request.samples, "samples")
        if request.cutoff >= request.sample_rate / 2.0:
            raise HTTPException(status_code=400, detail="cutoff must be below Nyquist frequency")
        sos = butter(request.order, request.cutoff, btype="lowpass", fs=request.sample_rate, output="sos")
        if samples.size > max(24, request.order * 6):
            filtered = sosfiltfilt(sos, samples)
            mode = "zero_phase"
        else:
            filtered = sosfilt(sos, samples)
            mode = "causal"
        return {
            "mode": mode,
            "sample_count": int(samples.size),
            "rms_before": _float(np.sqrt(np.mean(samples * samples))),
            "rms_after": _float(np.sqrt(np.mean(filtered * filtered))),
            "filtered_sample": filtered[: min(1024, filtered.size)].tolist(),
            "truncated": filtered.size > 1024,
        }

    @app.post("/state-space-discretize")
    def state_space_discretize(request: StateSpaceDiscretizeRequest) -> dict[str, Any]:
        from scipy.signal import cont2discrete

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        d_matrix = _finite_2d(request.d, "d")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(c_matrix, "c", columns=n)
        _expect_matrix_shape(d_matrix, "d", rows=c_matrix.shape[0], columns=b_matrix.shape[1])
        ad, bd, cd, dd, dt = cont2discrete((a_matrix, b_matrix, c_matrix, d_matrix), request.dt, method=request.method)
        return {
            "method": request.method,
            "dt": _float(dt),
            "a": np.asarray(ad, dtype=float).tolist(),
            "b": np.asarray(bd, dtype=float).tolist(),
            "c": np.asarray(cd, dtype=float).tolist(),
            "d": np.asarray(dd, dtype=float).tolist(),
        }

    @app.post("/ml-classifier")
    def ml_classifier(request: MlClassifierRequest) -> dict[str, Any]:
        from sklearn.linear_model import LogisticRegression

        points = _finite_2d(request.points, "points")
        query = _finite_2d(request.query, "query")
        labels = np.asarray(request.labels, dtype=int)
        if labels.ndim != 1 or labels.size != points.shape[0]:
            raise HTTPException(status_code=400, detail="labels length must match points")
        _expect_matrix_shape(query, "query", columns=points.shape[1])
        model = LogisticRegression(random_state=7, max_iter=5_000).fit(points, labels)
        probabilities = model.predict_proba(query)
        return {
            "classes": model.classes_.astype(int).tolist(),
            "predictions": model.predict(query).astype(int).tolist(),
            "probabilities": probabilities.tolist(),
            "training_accuracy": _float(model.score(points, labels)),
            "coefficients": np.asarray(model.coef_, dtype=float).tolist(),
            "intercept": np.asarray(model.intercept_, dtype=float).tolist(),
        }

    @app.post("/time-series-forecast")
    def time_series_forecast(request: TimeSeriesForecastRequest) -> dict[str, Any]:
        from statsmodels.tsa.ar_model import AutoReg

        series = _finite_vector(request.series, "series")
        if request.lags >= series.size - 1:
            raise HTTPException(status_code=400, detail="lags must leave enough observations")
        result = AutoReg(series, lags=request.lags, trend=request.trend, old_names=False).fit()
        forecast = np.asarray(result.forecast(request.steps), dtype=float)
        fitted = np.asarray(result.fittedvalues, dtype=float)
        residuals = series[-fitted.size :] - fitted
        return {
            "lags": request.lags,
            "trend": request.trend,
            "parameters": np.asarray(result.params, dtype=float).tolist(),
            "forecast": forecast.tolist(),
            "residual_norm": _float(np.linalg.norm(residuals)),
            "aic": _float(result.aic),
        }

    @app.post("/spatial-triangulation")
    def spatial_triangulation(request: SpatialTriangulationRequest) -> dict[str, Any]:
        from scipy.spatial import ConvexHull, Delaunay

        points = _finite_2d(request.points, "points")
        if points.shape[1] < 2 or points.shape[1] > 8:
            raise HTTPException(status_code=400, detail="spatial points must have 2 to 8 dimensions")
        triangulation = Delaunay(points)
        hull = ConvexHull(points)
        return {
            "point_count": int(points.shape[0]),
            "dimensions": int(points.shape[1]),
            "simplex_count": int(triangulation.simplices.shape[0]),
            "simplices": triangulation.simplices[: min(1024, triangulation.simplices.shape[0])].tolist(),
            "simplices_truncated": triangulation.simplices.shape[0] > 1024,
            "hull_vertices": hull.vertices.astype(int).tolist(),
            "hull_measure": _float(hull.volume),
        }

    @app.post("/tensor-contract")
    def tensor_contract(request: TensorContractRequest) -> dict[str, Any]:
        operands = [_finite_nd(operand, f"operand_{index}") for index, operand in enumerate(request.operands)]
        if sum(operand.size for operand in operands) > 5_000_000:
            raise HTTPException(status_code=400, detail="tensor payload is above the server minute-class bound")
        try:
            result = np.asarray(np.einsum(request.equation.replace(" ", ""), *operands), dtype=float)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"tensor contraction failed: {exc}") from exc
        if not np.all(np.isfinite(result)):
            raise HTTPException(status_code=400, detail="tensor contraction produced non-finite values")
        return {
            "equation": request.equation,
            "operand_shapes": [list(operand.shape) for operand in operands],
            "result_shape": list(result.shape),
            "result": result.tolist() if result.size <= 100_000 else result.ravel()[:1024].tolist(),
            "result_truncated": result.size > 100_000,
        }

    @app.post("/special-functions")
    def special_functions(request: SpecialFunctionsRequest) -> dict[str, Any]:
        from scipy import special

        x = _finite_vector(request.x, "x")
        response: dict[str, Any] = {"x": x[: min(1024, x.size)].tolist(), "x_truncated": x.size > 1024, "values": {}, "warnings": []}
        for function in request.functions:
            if function == "gamma":
                values = special.gamma(x)
            elif function == "erf":
                values = special.erf(x)
            elif function == "j0":
                values = special.j0(x)
            elif function == "j1":
                values = special.j1(x)
            else:
                values = special.airy(x)[0]
            values = np.asarray(values, dtype=float)
            if not np.all(np.isfinite(values)):
                response["warnings"].append(f"{function} has non-finite values at singular or overflow points")
            response["values"][function] = [
                _float(value) if math.isfinite(float(value)) else None
                for value in values[: min(1024, values.size)]
            ]
        return response

    @app.post("/cluster-kmeans")
    def cluster_kmeans(request: ClusterKMeansRequest) -> dict[str, Any]:
        from sklearn.cluster import KMeans

        points = _finite_2d(request.points, "points")
        if points.size > 20_000_000:
            raise HTTPException(status_code=400, detail="k-means payload is above the server minute-class bound")
        if request.k > points.shape[0]:
            raise HTTPException(status_code=400, detail="k cannot exceed point count")
        if request.init_centers is not None:
            init = _finite_2d(request.init_centers, "init_centers")
            _expect_matrix_shape(init, "init_centers", rows=request.k, columns=points.shape[1])
            n_init = 1
        else:
            init = "k-means++"
            n_init = 10
        model = KMeans(n_clusters=request.k, init=init, n_init=n_init, random_state=7).fit(points)
        labels = model.labels_.astype(int)
        return {
            "k": request.k,
            "point_count": int(points.shape[0]),
            "dimensions": int(points.shape[1]),
            "centers": np.asarray(model.cluster_centers_, dtype=float).tolist(),
            "labels": labels[: min(100_000, labels.size)].tolist(),
            "labels_truncated": labels.size > 100_000,
            "inertia": _float(model.inertia_),
            "iterations": int(model.n_iter_),
        }

    @app.post("/svm-margin-classifier")
    def svm_margin_classifier(request: SvmMarginClassifierRequest) -> dict[str, Any]:
        from sklearn.svm import SVC

        x_matrix = _finite_2d(request.x, "x")
        query = _finite_2d(request.query, "query")
        y_vector = np.asarray(request.y, dtype=int)
        if y_vector.ndim != 1 or y_vector.size != x_matrix.shape[0]:
            raise HTTPException(status_code=400, detail="y length must match x")
        _expect_matrix_shape(query, "query", columns=x_matrix.shape[1])
        if x_matrix.size + query.size > 20_000_000:
            raise HTTPException(status_code=400, detail="svm payload is above the server minute-class bound")
        model = SVC(kernel="linear", C=request.c).fit(x_matrix, y_vector)
        decision = np.asarray(model.decision_function(query), dtype=float)
        coef = np.asarray(model.coef_, dtype=float)
        coef_norm = float(np.linalg.norm(coef[0])) if coef.ndim == 2 and coef.shape[0] == 1 else None
        margin_width = (2.0 / coef_norm) if coef_norm and coef_norm > 0 else None
        return {
            "classes": model.classes_.astype(int).tolist(),
            "predictions": model.predict(query).astype(int).tolist(),
            "decision_values": decision.tolist(),
            "training_accuracy": _float(model.score(x_matrix, y_vector)),
            "coef": coef.tolist(),
            "intercept": np.asarray(model.intercept_, dtype=float).tolist(),
            "margin_width": _float(margin_width) if margin_width is not None else None,
        }

    @app.post("/gaussian-process-surrogate")
    def gaussian_process_surrogate(request: GaussianProcessSurrogateRequest) -> dict[str, Any]:
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import ConstantKernel, RBF

        x_matrix = _finite_2d(request.x, "x")
        y_vector = _finite_vector(request.y, "y")
        query = _finite_2d(request.query, "query")
        _expect_matrix_shape(x_matrix, "x", rows=y_vector.size)
        _expect_matrix_shape(query, "query", columns=x_matrix.shape[1])
        if x_matrix.shape[0] > 5_000:
            raise HTTPException(status_code=400, detail="exact Gaussian process training is capped at 5000 points")
        kernel = ConstantKernel(1.0, constant_value_bounds="fixed") * RBF(request.length_scale, length_scale_bounds="fixed")
        model = GaussianProcessRegressor(kernel=kernel, alpha=request.alpha, optimizer=None, normalize_y=False).fit(x_matrix, y_vector)
        mean, std = model.predict(query, return_std=True)
        return {
            "kernel": str(model.kernel_),
            "training_points": int(x_matrix.shape[0]),
            "dimensions": int(x_matrix.shape[1]),
            "mean": np.asarray(mean, dtype=float).tolist(),
            "std": np.asarray(std, dtype=float).tolist(),
            "log_marginal_likelihood": _float(model.log_marginal_likelihood_value_),
        }

    @app.post("/torch-conv2d")
    def torch_conv2d(request: TorchConv2dRequest) -> dict[str, Any]:
        import torch

        image = _finite_nd(request.image, "image")
        kernel = _finite_nd(request.kernel, "kernel")
        if image.ndim != 4 or kernel.ndim != 4:
            raise HTTPException(status_code=400, detail="image and kernel must be NCHW and OIHW tensors")
        if image.shape[1] != kernel.shape[1]:
            raise HTTPException(status_code=400, detail="image channels must match kernel input channels")
        if image.size + kernel.size > 20_000_000:
            raise HTTPException(status_code=400, detail="conv2d payload is above the server minute-class bound")
        output_height = (image.shape[2] + 2 * request.padding - kernel.shape[2]) // request.stride + 1
        output_width = (image.shape[3] + 2 * request.padding - kernel.shape[3]) // request.stride + 1
        if output_height <= 0 or output_width <= 0:
            raise HTTPException(status_code=400, detail="kernel, stride, and padding produce an empty output")
        output_elements = image.shape[0] * kernel.shape[0] * output_height * output_width
        if output_elements > 20_000_000:
            raise HTTPException(status_code=400, detail="conv2d output is above the server minute-class bound")
        with torch.no_grad():
            output = torch.nn.functional.conv2d(
                torch.as_tensor(image, dtype=torch.float32),
                torch.as_tensor(kernel, dtype=torch.float32),
                stride=request.stride,
                padding=request.padding,
            )
        output_array = output.detach().cpu().numpy()
        return {
            "image_shape": list(image.shape),
            "kernel_shape": list(kernel.shape),
            "stride": request.stride,
            "padding": request.padding,
            "output_shape": list(output_array.shape),
            "output": output_array.tolist() if output_array.size <= 100_000 else output_array.ravel()[:1024].tolist(),
            "output_truncated": output_array.size > 100_000,
        }

    @app.post("/bayesian-linear-update")
    def bayesian_linear_update(request: BayesianLinearUpdateRequest) -> dict[str, Any]:
        prior_mean = _finite_vector(request.prior_mean, "prior_mean")
        prior_cov = _as_square_matrix(request.prior_cov, vector_len=prior_mean.size)
        x_matrix = _finite_2d(request.x, "x")
        y_vector = _finite_vector(request.y, "y")
        _expect_matrix_shape(x_matrix, "x", rows=y_vector.size, columns=prior_mean.size)
        if prior_mean.size > 2048 or x_matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Bayesian linear update is above the server minute-class bound")
        if not np.allclose(prior_cov, prior_cov.T, atol=1e-9):
            raise HTTPException(status_code=400, detail="prior covariance must be symmetric")
        prior_eigenvalues = np.linalg.eigvalsh(prior_cov)
        if np.any(prior_eigenvalues <= 0):
            raise HTTPException(status_code=400, detail="prior covariance must be positive definite")
        try:
            prior_precision = np.linalg.inv(prior_cov)
            posterior_cov = np.linalg.inv(prior_precision + (x_matrix.T @ x_matrix) / request.noise_variance)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"posterior covariance failed: {exc}") from exc
        posterior_mean = posterior_cov @ (prior_precision @ prior_mean + (x_matrix.T @ y_vector) / request.noise_variance)
        return {
            "posterior_mean": posterior_mean.tolist(),
            "posterior_cov": posterior_cov.tolist() if posterior_cov.size <= 100_000 else None,
            "posterior_cov_sample": _sample_response(posterior_cov),
            "covariance_eigenvalues": np.linalg.eigvalsh(posterior_cov).tolist(),
        }

    @app.post("/optimal-transport-sinkhorn")
    def optimal_transport_sinkhorn(request: OptimalTransportSinkhornRequest) -> dict[str, Any]:
        def normalize(values: list[float], name: str) -> np.ndarray:
            vector = np.asarray(values, dtype=float)
            if vector.ndim != 1 or not np.all(np.isfinite(vector)) or np.any(vector < 0) or vector.sum() <= 0:
                raise HTTPException(status_code=400, detail=f"{name} must be non-negative finite mass")
            return vector / vector.sum()

        a = normalize(request.a, "a")
        b = normalize(request.b, "b")
        cost = _finite_2d(request.cost, "cost")
        _expect_matrix_shape(cost, "cost", rows=a.size, columns=b.size)
        if cost.size > 20_000_000:
            raise HTTPException(status_code=400, detail="transport cost matrix is above the server minute-class bound")
        kernel = np.exp(-(cost - np.min(cost)) / request.epsilon)
        if not np.all(np.isfinite(kernel)) or np.max(kernel) <= 0:
            raise HTTPException(status_code=400, detail="transport kernel became numerically invalid")
        u = np.ones_like(a)
        v = np.ones_like(b)
        residual = math.inf
        plan = np.outer(a, b)
        iterations = 0
        for iterations in range(1, request.max_iterations + 1):
            kv = kernel @ v
            if np.any(kv <= 0):
                raise HTTPException(status_code=400, detail="sinkhorn row scaling hit zero mass")
            u = a / kv
            ktu = kernel.T @ u
            if np.any(ktu <= 0):
                raise HTTPException(status_code=400, detail="sinkhorn column scaling hit zero mass")
            v = b / ktu
            if iterations == 1 or iterations % 10 == 0 or iterations == request.max_iterations:
                plan = (u[:, None] * kernel) * v[None, :]
                residual = max(float(np.max(np.abs(plan.sum(axis=1) - a))), float(np.max(np.abs(plan.sum(axis=0) - b))))
                if residual <= request.tolerance:
                    break
        plan = (u[:, None] * kernel) * v[None, :]
        residual = max(float(np.max(np.abs(plan.sum(axis=1) - a))), float(np.max(np.abs(plan.sum(axis=0) - b))))
        return {
            "iterations": iterations,
            "residual": _float(residual),
            "transport_cost": _float(np.sum(plan * cost)),
            "row_sums": plan.sum(axis=1).tolist(),
            "col_sums": plan.sum(axis=0).tolist(),
            "plan": plan.tolist() if plan.size <= 100_000 else None,
            "plan_sample": _sample_response(plan),
        }

    @app.post("/kepler-propagate")
    def kepler_propagate(request: KeplerPropagateRequest) -> dict[str, Any]:
        e = request.e
        nu0 = math.radians(request.nu_deg)
        eccentric_anomaly_0 = 2.0 * math.atan2(math.sqrt(1.0 - e) * math.sin(nu0 / 2.0), math.sqrt(1.0 + e) * math.cos(nu0 / 2.0))
        mean_anomaly_0 = eccentric_anomaly_0 - e * math.sin(eccentric_anomaly_0)
        mean_motion = math.sqrt(request.mu / request.a_km**3)
        mean_anomaly = (mean_anomaly_0 + mean_motion * request.dt_s) % (2.0 * math.pi)
        eccentric_anomaly = mean_anomaly
        for _ in range(50):
            delta = (eccentric_anomaly - e * math.sin(eccentric_anomaly) - mean_anomaly) / (1.0 - e * math.cos(eccentric_anomaly))
            eccentric_anomaly -= delta
            if abs(delta) < 1e-13:
                break
        true_anomaly = 2.0 * math.atan2(
            math.sqrt(1.0 + e) * math.sin(eccentric_anomaly / 2.0),
            math.sqrt(1.0 - e) * math.cos(eccentric_anomaly / 2.0),
        )
        radius = request.a_km * (1.0 - e * math.cos(eccentric_anomaly))
        semi_latus_rectum = request.a_km * (1.0 - e * e)
        perifocal_position = np.array([radius * math.cos(true_anomaly), radius * math.sin(true_anomaly), 0.0], dtype=float)
        perifocal_velocity = np.array(
            [
                -math.sqrt(request.mu / semi_latus_rectum) * math.sin(true_anomaly),
                math.sqrt(request.mu / semi_latus_rectum) * (e + math.cos(true_anomaly)),
                0.0,
            ],
            dtype=float,
        )
        rotation = Rotation.from_euler(
            "zxz",
            [math.radians(request.raan_deg), math.radians(request.i_deg), math.radians(request.argp_deg)],
        )
        position = rotation.apply(perifocal_position)
        velocity = rotation.apply(perifocal_velocity)
        specific_energy = float(velocity @ velocity / 2.0 - request.mu / np.linalg.norm(position))
        return {
            "position_km": position.tolist(),
            "velocity_km_s": velocity.tolist(),
            "radius_km": _float(np.linalg.norm(position)),
            "speed_km_s": _float(np.linalg.norm(velocity)),
            "true_anomaly_deg": _float(math.degrees(true_anomaly) % 360.0),
            "specific_energy": _float(specific_energy),
            "expected_specific_energy": _float(-request.mu / (2.0 * request.a_km)),
            "mean_motion_rad_s": _float(mean_motion),
        }

    @app.post("/rigid-body-attitude")
    def rigid_body_attitude(request: RigidBodyAttitudeRequest) -> dict[str, Any]:
        initial = Rotation.from_euler(request.sequence, request.euler_deg, degrees=True)
        delta = Rotation.from_rotvec(np.asarray(request.body_rate, dtype=float) * request.dt_s)
        updated = initial * delta
        matrix = updated.as_matrix()
        quaternion = updated.as_quat()
        return {
            "sequence": request.sequence,
            "rate_unit": "rad/s",
            "quaternion_xyzw": quaternion.tolist(),
            "quaternion_norm": _float(np.linalg.norm(quaternion)),
            "rotation_matrix": matrix.tolist(),
            "determinant": _float(np.linalg.det(matrix)),
            "orthogonality_error": _float(np.linalg.norm(matrix.T @ matrix - np.eye(3))),
            "euler_deg": updated.as_euler(request.sequence, degrees=True).tolist(),
        }

    @app.post("/heat-equation-1d")
    def heat_equation_1d(request: HeatEquation1dRequest) -> dict[str, Any]:
        interior_count = request.nx - 2
        dx = request.length / (request.nx - 1)
        interior_x = np.linspace(dx, request.length - dx, interior_count)
        if request.initial == "sin_pi":
            initial = np.sin(math.pi * interior_x / request.length)
        else:
            initial = np.zeros(interior_count, dtype=float)
            initial[interior_count // 2] = 1.0
        main = -2.0 * np.ones(interior_count)
        off = np.ones(interior_count - 1)
        laplacian = diags([off, main, off], [-1, 0, 1], format="csr") / (dx * dx)
        final_interior = expm_multiply(request.alpha * laplacian * request.dt * request.steps, initial)
        profile = np.concatenate(([0.0], np.asarray(final_interior, dtype=float), [0.0]))
        elapsed = request.dt * request.steps
        return {
            "nx": request.nx,
            "alpha": request.alpha,
            "length": request.length,
            "elapsed": _float(elapsed),
            "dx": _float(dx),
            "max_value": _float(np.max(profile)),
            "mass": _float(np.trapezoid(profile, np.linspace(0.0, request.length, request.nx))),
            "continuous_sin_pi_amplitude": _float(math.exp(-(math.pi**2) * request.alpha * elapsed / (request.length**2))) if request.initial == "sin_pi" else None,
            "profile": profile.tolist() if profile.size <= 100_000 else None,
            "profile_sample": _sample_response(profile),
            "boundary_values": [0.0, 0.0],
        }

    @app.post("/beam-deflection-euler")
    def beam_deflection_euler(request: BeamDeflectionEulerRequest) -> dict[str, Any]:
        x = np.linspace(0.0, request.L, 33)
        deflection = request.w * x * (request.L**3 - 2.0 * request.L * x * x + x**3) / (24.0 * request.E * request.I)
        max_deflection = 5.0 * request.w * request.L**4 / (384.0 * request.E * request.I)
        reaction = request.w * request.L / 2.0
        return {
            "beam": request.beam,
            "load": request.load,
            "total_load": _float(request.w * request.L),
            "reaction_left": _float(reaction),
            "reaction_right": _float(reaction),
            "max_deflection_m": _float(max_deflection),
            "midspan_deflection_m": _float(max_deflection),
            "sample": [{"x": _float(xi), "deflection_m": _float(yi)} for xi, yi in zip(x, deflection)],
        }

    @app.post("/latin-hypercube-design")
    def latin_hypercube_design(request: LatinHypercubeDesignRequest) -> dict[str, Any]:
        from scipy.stats import qmc

        if request.dimensions * request.samples > 20_000_000:
            raise HTTPException(status_code=400, detail="Latin hypercube design is above the server minute-class bound")
        sampler = qmc.LatinHypercube(d=request.dimensions, scramble=request.scramble, seed=request.seed)
        sample = sampler.random(n=request.samples)
        strata = np.floor(sample * request.samples).astype(int)
        strata = np.clip(strata, 0, request.samples - 1)
        strata_ok = all(np.array_equal(np.sort(strata[:, dim]), np.arange(request.samples)) for dim in range(request.dimensions))
        return {
            "dimensions": request.dimensions,
            "samples": request.samples,
            "scramble": request.scramble,
            "seed": request.seed,
            "strata_ok": bool(strata_ok),
            "points": sample.tolist() if sample.size <= 100_000 else None,
            "points_sample": _sample_response(sample),
            "strata_sample": strata[: min(1024, strata.shape[0])].tolist(),
            "strata_truncated": strata.shape[0] > 1024,
        }

    @app.post("/nearest-neighbors")
    def nearest_neighbors(request: NearestNeighborsRequest) -> dict[str, Any]:
        from sklearn.neighbors import NearestNeighbors

        points = _finite_2d(request.points, "points")
        query = _finite_2d(request.query, "query")
        _expect_matrix_shape(query, "query", columns=points.shape[1])
        if request.k > points.shape[0]:
            raise HTTPException(status_code=400, detail="k cannot exceed point count")
        if points.size + query.size > 20_000_000:
            raise HTTPException(status_code=400, detail="nearest-neighbors payload is above the server minute-class bound")
        model = NearestNeighbors(n_neighbors=request.k).fit(points)
        distances, indices = model.kneighbors(query)
        order = np.argsort(indices + distances * (points.shape[0] + 1), axis=1)
        sorted_distances = np.take_along_axis(distances, order, axis=1)
        sorted_indices = np.take_along_axis(indices, order, axis=1)
        return {
            "point_count": int(points.shape[0]),
            "query_count": int(query.shape[0]),
            "dimensions": int(points.shape[1]),
            "k": request.k,
            "distances": sorted_distances.tolist() if sorted_distances.size <= 100_000 else None,
            "indices": sorted_indices.astype(int).tolist() if sorted_indices.size <= 100_000 else None,
            "distances_sample": _sample_response(sorted_distances),
            "indices_sample": sorted_indices.ravel()[: min(1024, sorted_indices.size)].astype(int).tolist(),
            "truncated": sorted_distances.size > 100_000,
        }

    @app.post("/classification-metrics")
    def classification_metrics(request: ClassificationMetricsRequest) -> dict[str, Any]:
        from sklearn.metrics import confusion_matrix, precision_recall_fscore_support, roc_auc_score

        y_true = np.asarray(request.y_true, dtype=int)
        y_score = _finite_vector(request.y_score, "y_score")
        _require_same_length(request.y_score, y_true.size, "y_score")
        labels = sorted(set(y_true.tolist()) | {request.positive_label})
        if len(labels) > 2:
            raise HTTPException(status_code=400, detail="classification-metrics currently expects binary labels")
        y_binary = (y_true == request.positive_label).astype(int)
        y_pred_binary = (y_score >= request.threshold).astype(int)
        try:
            auc = roc_auc_score(y_binary, y_score)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=f"roc auc failed: {exc}") from exc
        precision, recall, f1, support = precision_recall_fscore_support(y_binary, y_pred_binary, labels=[0, 1], zero_division=0)
        return {
            "positive_label": request.positive_label,
            "threshold": request.threshold,
            "roc_auc": _float(auc),
            "confusion_matrix": confusion_matrix(y_binary, y_pred_binary, labels=[0, 1]).astype(int).tolist(),
            "precision": precision.tolist(),
            "recall": recall.tolist(),
            "f1": f1.tolist(),
            "support": support.astype(int).tolist(),
            "predictions": y_pred_binary[: min(100_000, y_pred_binary.size)].astype(int).tolist(),
            "predictions_truncated": y_pred_binary.size > 100_000,
        }

    @app.post("/covariance-shrinkage")
    def covariance_shrinkage(request: CovarianceShrinkageRequest) -> dict[str, Any]:
        samples = _finite_2d(request.samples, "samples")
        if samples.size > 20_000_000:
            raise HTTPException(status_code=400, detail="covariance payload is above the server minute-class bound")
        if request.method == "ledoit_wolf":
            from sklearn.covariance import LedoitWolf

            model = LedoitWolf().fit(samples)
        else:
            from sklearn.covariance import OAS

            model = OAS().fit(samples)
        covariance = np.asarray(model.covariance_, dtype=float)
        return {
            "method": request.method,
            "sample_count": int(samples.shape[0]),
            "dimensions": int(samples.shape[1]),
            "location": np.asarray(model.location_, dtype=float).tolist(),
            "shrinkage": _float(model.shrinkage_),
            "covariance": covariance.tolist() if covariance.size <= 100_000 else None,
            "covariance_sample": _sample_response(covariance),
            "eigenvalues": np.linalg.eigvalsh(covariance).tolist(),
            "is_psd": bool(np.min(np.linalg.eigvalsh(covariance)) >= -1e-9),
        }

    @app.post("/bvp-solve")
    def bvp_solve(request: BvpSolveRequest) -> dict[str, Any]:
        from scipy.integrate import solve_bvp

        if request.x1 <= request.x0:
            raise HTTPException(status_code=400, detail="x1 must be greater than x0")
        x = np.linspace(request.x0, request.x1, request.nodes)
        initial = np.vstack((np.linspace(request.ya, request.yb, request.nodes), np.gradient(np.linspace(request.ya, request.yb, request.nodes), x)))

        def fun(_x: np.ndarray, y: np.ndarray) -> np.ndarray:
            return np.vstack((y[1], -y[0]))

        def bc(ya: np.ndarray, yb: np.ndarray) -> np.ndarray:
            return np.array([ya[0] - request.ya, yb[0] - request.yb], dtype=float)

        result = solve_bvp(fun, bc, x, initial, tol=request.tolerance, max_nodes=request.max_nodes)
        if not result.success:
            raise HTTPException(status_code=400, detail=f"bvp solve failed: {result.message}")
        sample_x = np.linspace(request.x0, request.x1, min(256, max(request.nodes, 65)))
        values = np.asarray(result.sol(sample_x), dtype=float)
        return {
            "problem": request.problem,
            "success": bool(result.success),
            "message": result.message,
            "node_count": int(result.x.size),
            "max_rms_residual": _float(np.max(result.rms_residuals)) if result.rms_residuals.size else 0.0,
            "boundary_residual": bc(result.y[:, 0], result.y[:, -1]).tolist(),
            "sample": [{"x": _float(xi), "y": _float(yi), "dy": _float(dyi)} for xi, yi, dyi in zip(sample_x, values[0], values[1])],
        }

    @app.post("/matrix-exponential-action")
    def matrix_exponential_action(request: MatrixExponentialActionRequest) -> dict[str, Any]:
        matrix = _as_square_matrix(request.matrix, vector_len=len(request.vector))
        vector = _finite_vector(request.vector, "vector")
        if matrix.size > 4_194_304:
            raise HTTPException(status_code=400, detail="matrix exponential payload is above the server minute-class bound")
        try:
            action = np.asarray(expm_multiply(matrix * request.t, vector), dtype=float)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"matrix exponential action failed: {exc}") from exc
        return {
            "t": request.t,
            "shape": list(matrix.shape),
            "input_norm": _float(np.linalg.norm(vector)),
            "output_norm": _float(np.linalg.norm(action)),
            "action": action.tolist() if action.size <= 100_000 else None,
            "action_sample": _sample_response(action),
        }

    @app.post("/modal-analysis")
    def modal_analysis(request: ModalAnalysisRequest) -> dict[str, Any]:
        from scipy.linalg import eigh

        mass = _as_square_matrix(request.mass)
        stiffness = _as_square_matrix(request.stiffness, vector_len=mass.shape[0])
        if mass.size > 4_194_304:
            raise HTTPException(status_code=400, detail="modal-analysis matrices are above the server minute-class bound")
        if not np.allclose(mass, mass.T, atol=1e-9) or not np.allclose(stiffness, stiffness.T, atol=1e-9):
            raise HTTPException(status_code=400, detail="mass and stiffness must be symmetric")
        if np.min(np.linalg.eigvalsh(mass)) <= 0:
            raise HTTPException(status_code=400, detail="mass matrix must be positive definite")
        try:
            eigenvalues, modes = eigh(stiffness, mass)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"modal analysis failed: {exc}") from exc
        order = np.argsort(eigenvalues)
        eigenvalues = np.asarray(eigenvalues[order], dtype=float)
        modes = np.asarray(modes[:, order], dtype=float)
        frequencies = np.sqrt(np.maximum(eigenvalues, 0.0))
        mass_gram = modes.T @ mass @ modes
        return {
            "eigenvalues": eigenvalues.tolist(),
            "frequencies_rad_s": frequencies.tolist(),
            "modes": modes.tolist() if modes.size <= 100_000 else None,
            "modes_sample": _sample_response(modes),
            "mass_orthogonality_error": _float(np.linalg.norm(mass_gram - np.eye(mass.shape[0]))),
        }

    @app.post("/controllability-observability")
    def controllability_observability(request: ControllabilityObservabilityRequest) -> dict[str, Any]:
        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(c_matrix, "c", columns=n)
        if a_matrix.size + b_matrix.size + c_matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="system matrices are above the server minute-class bound")
        controllability_blocks = []
        observability_blocks = []
        power = np.eye(n)
        for _ in range(n):
            controllability_blocks.append(power @ b_matrix)
            observability_blocks.append(c_matrix @ power)
            power = power @ a_matrix
        controllability = np.hstack(controllability_blocks)
        observability = np.vstack(observability_blocks)
        rank_kwargs = {"tol": request.tolerance} if request.tolerance is not None else {}
        controllability_rank = int(np.linalg.matrix_rank(controllability, **rank_kwargs))
        observability_rank = int(np.linalg.matrix_rank(observability, **rank_kwargs))
        return {
            "state_dimension": n,
            "controllability_rank": controllability_rank,
            "observability_rank": observability_rank,
            "is_controllable": controllability_rank == n,
            "is_observable": observability_rank == n,
            "controllability_matrix": controllability.tolist() if controllability.size <= 100_000 else None,
            "observability_matrix": observability.tolist() if observability.size <= 100_000 else None,
            "controllability_sample": _sample_response(controllability),
            "observability_sample": _sample_response(observability),
        }

    @app.post("/geodetic-ecef")
    def geodetic_ecef(request: GeodeticEcefRequest) -> dict[str, Any]:
        from astropy import units as u
        from astropy.coordinates import EarthLocation

        location = EarthLocation.from_geodetic(lon=request.lon_deg * u.deg, lat=request.lat_deg * u.deg, height=request.height_m * u.m)
        radius = math.sqrt(location.x.to_value(u.m) ** 2 + location.y.to_value(u.m) ** 2 + location.z.to_value(u.m) ** 2)
        return {
            "lat_deg": request.lat_deg,
            "lon_deg": request.lon_deg,
            "height_m": request.height_m,
            "ecef_m": [location.x.to_value(u.m), location.y.to_value(u.m), location.z.to_value(u.m)],
            "radius_m": _float(radius),
        }

    @app.post("/procrustes-align")
    def procrustes_align(request: ProcrustesAlignRequest) -> dict[str, Any]:
        source = _finite_2d(request.source, "source")
        target = _finite_2d(request.target, "target")
        if source.shape != target.shape:
            raise HTTPException(status_code=400, detail="source and target shapes must match")
        if source.size > 20_000_000:
            raise HTTPException(status_code=400, detail="procrustes payload is above the server minute-class bound")
        source_center = source.mean(axis=0)
        target_center = target.mean(axis=0)
        centered_source = source - source_center
        centered_target = target - target_center
        u_matrix, _singular, vt_matrix = np.linalg.svd(centered_source.T @ centered_target)
        rotation = vt_matrix.T @ u_matrix.T
        if not request.allow_reflection and np.linalg.det(rotation) < 0:
            vt_matrix[-1] *= -1
            rotation = vt_matrix.T @ u_matrix.T
        translation = target_center - source_center @ rotation.T
        aligned = source @ rotation.T + translation
        residual = aligned - target
        return {
            "point_count": int(source.shape[0]),
            "dimensions": int(source.shape[1]),
            "rotation": rotation.tolist(),
            "translation": translation.tolist(),
            "determinant": _float(np.linalg.det(rotation)),
            "rmsd": _float(np.sqrt(np.mean(np.sum(residual * residual, axis=1)))),
            "aligned": aligned.tolist() if aligned.size <= 100_000 else None,
            "aligned_sample": _sample_response(aligned),
        }

    @app.post("/linear-assignment")
    def linear_assignment(request: LinearAssignmentRequest) -> dict[str, Any]:
        from scipy.optimize import linear_sum_assignment

        cost = _finite_2d(request.cost, "cost")
        if cost.size > 20_000_000:
            raise HTTPException(status_code=400, detail="assignment cost matrix is above the server minute-class bound")
        rows, cols = linear_sum_assignment(cost)
        total_cost = cost[rows, cols].sum()
        return {
            "shape": list(cost.shape),
            "row_indices": rows.astype(int).tolist(),
            "col_indices": cols.astype(int).tolist(),
            "total_cost": _float(total_cost),
            "pairs": [{"row": int(row), "col": int(col), "cost": _float(cost[row, col])} for row, col in zip(rows, cols)],
        }

    @app.post("/nnls-fit")
    def nnls_fit(request: NnlsFitRequest) -> dict[str, Any]:
        from scipy.optimize import nnls

        a_matrix = _finite_2d(request.a, "a")
        b_vector = _finite_vector(request.b, "b")
        _expect_matrix_shape(a_matrix, "a", rows=b_vector.size)
        if a_matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="NNLS matrix is above the server minute-class bound")
        solution, residual_norm = nnls(a_matrix, b_vector)
        return {
            "shape": list(a_matrix.shape),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(residual_norm),
            "all_nonnegative": bool(np.all(solution >= -1e-12)),
        }

    @app.post("/unscented-transform")
    def unscented_transform(request: UnscentedTransformRequest) -> dict[str, Any]:
        mean = _finite_vector(request.mean, "mean")
        covariance = _as_square_matrix(request.covariance, vector_len=mean.size)
        if mean.size > 2048:
            raise HTTPException(status_code=400, detail="unscented transform response is capped at 2048 dimensions")
        if not np.allclose(covariance, covariance.T, atol=1e-9):
            raise HTTPException(status_code=400, detail="covariance must be symmetric")
        if np.min(np.linalg.eigvalsh(covariance)) <= 0:
            raise HTTPException(status_code=400, detail="covariance must be positive definite")
        n = mean.size
        lam = request.alpha * request.alpha * (n + request.kappa) - n
        scale = n + lam
        if scale <= 0:
            raise HTTPException(status_code=400, detail="alpha, kappa, and dimension produce non-positive sigma scale")
        spread = np.linalg.cholesky(scale * covariance)
        sigma_points = [mean]
        for index in range(n):
            sigma_points.append(mean + spread[:, index])
            sigma_points.append(mean - spread[:, index])
        sigma = np.asarray(sigma_points, dtype=float)
        weights_mean = np.full(2 * n + 1, 1.0 / (2.0 * scale), dtype=float)
        weights_cov = weights_mean.copy()
        weights_mean[0] = lam / scale
        weights_cov[0] = lam / scale + (1.0 - request.alpha * request.alpha + request.beta)
        if request.function == "identity":
            transformed = sigma
        elif request.function == "sin":
            transformed = np.sin(sigma)
        else:
            transformed = sigma * sigma
        transformed_mean = weights_mean @ transformed
        centered = transformed - transformed_mean
        transformed_covariance = centered.T @ (centered * weights_cov[:, None])
        return {
            "function": request.function,
            "sigma_points": sigma.tolist() if sigma.size <= 100_000 else None,
            "sigma_sample": _sample_response(sigma),
            "weights_mean": weights_mean.tolist(),
            "weights_covariance": weights_cov.tolist(),
            "weights_mean_sum": _float(weights_mean.sum()),
            "transformed_mean": transformed_mean.tolist(),
            "transformed_covariance": transformed_covariance.tolist() if transformed_covariance.size <= 100_000 else None,
            "transformed_covariance_sample": _sample_response(transformed_covariance),
        }

    @app.post("/frequency-response-bode")
    def frequency_response_bode(request: FrequencyResponseBodeRequest) -> dict[str, Any]:
        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        d_matrix = _finite_2d(request.d, "d")
        frequencies = _finite_vector(request.w, "w")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(c_matrix, "c", columns=n)
        _expect_matrix_shape(d_matrix, "d", rows=c_matrix.shape[0], columns=b_matrix.shape[1])
        if np.any(frequencies < 0):
            raise HTTPException(status_code=400, detail="frequencies must be non-negative")
        if a_matrix.size + b_matrix.size + c_matrix.size + d_matrix.size + frequencies.size > 20_000_000:
            raise HTTPException(status_code=400, detail="frequency response payload is above the server minute-class bound")
        identity = np.eye(n)
        responses = []
        magnitudes = []
        phases = []
        for omega in frequencies:
            try:
                value = c_matrix @ np.linalg.solve(1j * omega * identity - a_matrix, b_matrix) + d_matrix
            except np.linalg.LinAlgError as exc:
                raise HTTPException(status_code=400, detail=f"frequency response failed at {omega}: {exc}") from exc
            response = np.asarray(value, dtype=complex)
            responses.append(response)
            magnitudes.append(np.abs(response))
            phases.append(np.angle(response))
        response_array = np.asarray(responses)
        magnitude_array = np.asarray(magnitudes, dtype=float)
        phase_array = np.asarray(phases, dtype=float)
        dc_gain = c_matrix @ np.linalg.solve(-a_matrix, b_matrix) + d_matrix
        return {
            "frequencies_rad_s": frequencies.tolist(),
            "dc_gain": dc_gain.tolist(),
            "magnitude": magnitude_array.tolist() if magnitude_array.size <= 100_000 else None,
            "phase_rad": phase_array.tolist() if phase_array.size <= 100_000 else None,
            "response": [[[_complex_response([value])[0] for value in row.ravel()] for row in matrix] for matrix in response_array[: min(256, response_array.shape[0])]],
            "response_truncated": response_array.shape[0] > 256,
        }

    @app.post("/mpc-quadratic")
    def mpc_quadratic(request: MpcQuadraticRequest) -> dict[str, Any]:
        import cvxpy as cp

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        x0 = _finite_vector(request.x0, "x0")
        n = x0.size
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        m = b_matrix.shape[1]
        if n * request.horizon > 1_000_000:
            raise HTTPException(status_code=400, detail="MPC problem is above the server minute-class bound")
        states = cp.Variable((n, request.horizon + 1))
        controls = cp.Variable((m, request.horizon))
        objective = 0
        constraints = [states[:, 0] == x0]
        for index in range(request.horizon):
            objective += request.q_weight * cp.sum_squares(states[:, index]) + request.r_weight * cp.sum_squares(controls[:, index])
            constraints += [
                states[:, index + 1] == a_matrix @ states[:, index] + b_matrix @ controls[:, index],
                cp.abs(controls[:, index]) <= request.u_max,
            ]
        objective += request.terminal_weight * cp.sum_squares(states[:, request.horizon])
        problem = cp.Problem(cp.Minimize(objective), constraints)
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or states.value is None or controls.value is None:
            raise HTTPException(status_code=400, detail=f"MPC solve failed: {problem.status}")
        state_values = np.asarray(states.value, dtype=float).T
        control_values = np.asarray(controls.value, dtype=float).T
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "initial_norm": _float(np.linalg.norm(state_values[0])),
            "terminal_norm": _float(np.linalg.norm(state_values[-1])),
            "max_abs_control": _float(np.max(np.abs(control_values))) if control_values.size else 0.0,
            "states": state_values.tolist() if state_values.size <= 100_000 else None,
            "controls": control_values.tolist() if control_values.size <= 100_000 else None,
            "states_sample": _sample_response(state_values),
            "controls_sample": _sample_response(control_values),
        }

    @app.post("/system-identification-arx")
    def system_identification_arx(request: SystemIdentificationArxRequest) -> dict[str, Any]:
        y = _finite_vector(request.y, "y")
        u = _finite_vector(request.u, "u")
        _require_same_length(request.u, y.size, "u")
        lag = max(request.na, request.nb)
        if lag >= y.size:
            raise HTTPException(status_code=400, detail="lags must leave at least one training row")
        rows = []
        target = []
        for index in range(lag, y.size):
            row = [1.0] if request.include_intercept else []
            row.extend(float(y[index - step]) for step in range(1, request.na + 1))
            row.extend(float(u[index - step]) for step in range(1, request.nb + 1))
            rows.append(row)
            target.append(float(y[index]))
        design = np.asarray(rows, dtype=float)
        target_vector = np.asarray(target, dtype=float)
        if design.size > 20_000_000:
            raise HTTPException(status_code=400, detail="ARX design matrix is above the server minute-class bound")
        coefficients, *_ = np.linalg.lstsq(design, target_vector, rcond=None)
        fitted = design @ coefficients
        residuals = target_vector - fitted
        names = (["intercept"] if request.include_intercept else []) + [f"y_lag_{i}" for i in range(1, request.na + 1)] + [f"u_lag_{i}" for i in range(1, request.nb + 1)]
        return {
            "na": request.na,
            "nb": request.nb,
            "row_count": int(design.shape[0]),
            "coefficient_names": names,
            "coefficients": coefficients.tolist(),
            "residual_norm": _float(np.linalg.norm(residuals)),
            "fitted": fitted[: min(100_000, fitted.size)].tolist(),
            "fitted_truncated": fitted.size > 100_000,
        }

    @app.post("/particle-filter-1d")
    def particle_filter_1d(request: ParticleFilter1dRequest) -> dict[str, Any]:
        measurements = _finite_vector(request.measurements, "measurements")
        rng = np.random.default_rng(request.seed)
        particles = rng.normal(request.prior_mean, request.prior_std, request.particles)
        weights = np.full(request.particles, 1.0 / request.particles, dtype=float)
        estimates = []
        for measurement in measurements:
            particles += rng.normal(0.0, request.process_std, request.particles)
            likelihood = np.exp(-0.5 * ((measurement - particles) / request.measurement_std) ** 2)
            weights *= likelihood
            weights += 1e-300
            weights /= weights.sum()
            effective_particles = 1.0 / np.sum(weights * weights)
            estimate_mean = _float(np.sum(weights * particles))
            estimate_variance = _float(np.sum(weights * (particles - estimate_mean) ** 2))
            estimates.append({"measurement": _float(measurement), "mean": estimate_mean, "variance": estimate_variance, "effective_particles": _float(effective_particles)})
            if effective_particles < request.particles / 2:
                positions = (rng.random() + np.arange(request.particles)) / request.particles
                cumulative = np.cumsum(weights)
                indices = np.searchsorted(cumulative, positions)
                particles = particles[indices]
                weights.fill(1.0 / request.particles)
        return {
            "particles": request.particles,
            "seed": request.seed,
            "estimates": estimates,
            "final_mean": _float(np.sum(weights * particles)),
            "final_variance": _float(np.sum(weights * (particles - np.sum(weights * particles)) ** 2)),
            "weight_sum": _float(weights.sum()),
            "effective_particles": _float(1.0 / np.sum(weights * weights)),
            "particle_sample": particles[: min(1024, particles.size)].tolist(),
        }

    @app.post("/nbody-propagate")
    def nbody_propagate(request: NBodyPropagateRequest) -> dict[str, Any]:
        masses = _finite_vector(request.masses, "masses")
        positions = _finite_2d(request.positions, "positions")
        velocities = _finite_2d(request.velocities, "velocities")
        if np.any(masses <= 0):
            raise HTTPException(status_code=400, detail="masses must be positive")
        _expect_matrix_shape(positions, "positions", rows=masses.size)
        _expect_matrix_shape(velocities, "velocities", rows=masses.size, columns=positions.shape[1])
        if positions.shape[1] not in {2, 3}:
            raise HTTPException(status_code=400, detail="positions must be 2D or 3D")

        def energy(pos: np.ndarray, vel: np.ndarray) -> float:
            kinetic = sum(0.5 * masses[index] * float(vel[index] @ vel[index]) for index in range(masses.size))
            potential = 0.0
            for i in range(masses.size):
                for j in range(i + 1, masses.size):
                    distance = np.linalg.norm(pos[j] - pos[i])
                    if distance <= 1e-12:
                        raise HTTPException(status_code=400, detail="body collision or duplicate position")
                    potential -= request.gravitational_constant * masses[i] * masses[j] / distance
            return kinetic + potential

        def rhs(_t: float, state: np.ndarray) -> np.ndarray:
            pos = state[: masses.size * positions.shape[1]].reshape(masses.size, positions.shape[1])
            vel = state[masses.size * positions.shape[1] :].reshape(masses.size, positions.shape[1])
            acc = np.zeros_like(pos)
            for i in range(masses.size):
                for j in range(masses.size):
                    if i == j:
                        continue
                    delta = pos[j] - pos[i]
                    distance = np.linalg.norm(delta)
                    acc[i] += request.gravitational_constant * masses[j] * delta / max(distance**3, 1e-18)
            return np.concatenate([vel.ravel(), acc.ravel()])

        initial_state = np.concatenate([positions.ravel(), velocities.ravel()])
        t_eval = np.linspace(0.0, request.t1, request.steps)
        initial_momentum = (masses[:, None] * velocities).sum(axis=0)
        initial_energy = energy(positions, velocities)
        result = solve_ivp(rhs, (0.0, request.t1), initial_state, t_eval=t_eval, rtol=1e-8, atol=1e-10)
        if not result.success:
            raise HTTPException(status_code=400, detail=f"n-body solve failed: {result.message}")
        final_positions = result.y[: masses.size * positions.shape[1], -1].reshape(masses.size, positions.shape[1])
        final_velocities = result.y[masses.size * positions.shape[1] :, -1].reshape(masses.size, positions.shape[1])
        final_momentum = (masses[:, None] * final_velocities).sum(axis=0)
        final_energy = energy(final_positions, final_velocities)
        return {
            "body_count": int(masses.size),
            "dimensions": int(positions.shape[1]),
            "final_positions": final_positions.tolist(),
            "final_velocities": final_velocities.tolist(),
            "momentum_drift": _float(np.linalg.norm(final_momentum - initial_momentum)),
            "energy_drift": _float(abs(final_energy - initial_energy)),
            "sample_times": result.t[: min(1024, result.t.size)].tolist(),
            "sample_truncated": result.t.size > 1024,
        }

    @app.post("/hohmann-transfer")
    def hohmann_transfer(request: HohmannTransferRequest) -> dict[str, Any]:
        transfer_axis = 0.5 * (request.r1_km + request.r2_km)
        circular_v1 = math.sqrt(request.mu / request.r1_km)
        circular_v2 = math.sqrt(request.mu / request.r2_km)
        transfer_v1 = math.sqrt(request.mu * (2.0 / request.r1_km - 1.0 / transfer_axis))
        transfer_v2 = math.sqrt(request.mu * (2.0 / request.r2_km - 1.0 / transfer_axis))
        delta_v1 = abs(transfer_v1 - circular_v1)
        delta_v2 = abs(circular_v2 - transfer_v2)
        time_of_flight = math.pi * math.sqrt(transfer_axis**3 / request.mu)
        return {
            "r1_km": request.r1_km,
            "r2_km": request.r2_km,
            "transfer_semi_major_axis_km": _float(transfer_axis),
            "delta_v1_km_s": _float(delta_v1),
            "delta_v2_km_s": _float(delta_v2),
            "total_delta_v_km_s": _float(delta_v1 + delta_v2),
            "time_of_flight_s": _float(time_of_flight),
        }

    @app.post("/site-altaz")
    def site_altaz(request: SiteAltAzRequest) -> dict[str, Any]:
        from astropy import units as u
        from astropy.coordinates import AltAz, EarthLocation, SkyCoord
        from astropy.time import Time
        from astropy.utils import iers

        iers.conf.auto_download = False
        location = EarthLocation.from_geodetic(lon=request.lon_deg * u.deg, lat=request.lat_deg * u.deg, height=request.height_m * u.m)
        target = SkyCoord(ra=request.ra_deg * u.deg, dec=request.dec_deg * u.deg, frame="icrs")
        try:
            observation_time = Time(request.time)
            altaz = target.transform_to(AltAz(obstime=observation_time, location=location))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"AltAz transform failed: {exc}") from exc
        return {
            "time": request.time,
            "altitude_deg": _float(altaz.alt.to_value(u.deg)),
            "azimuth_deg": _float(altaz.az.to_value(u.deg)),
            "site": {"lat_deg": request.lat_deg, "lon_deg": request.lon_deg, "height_m": request.height_m},
        }

    @app.post("/dbscan-cluster")
    def dbscan_cluster(request: DbscanClusterRequest) -> dict[str, Any]:
        from sklearn.cluster import DBSCAN

        points = _finite_2d(request.points, "points")
        if points.size > 20_000_000:
            raise HTTPException(status_code=400, detail="DBSCAN payload is above the server minute-class bound")
        model = DBSCAN(eps=request.eps, min_samples=request.min_samples).fit(points)
        labels = model.labels_.astype(int)
        clusters = sorted(int(label) for label in set(labels.tolist()) if label >= 0)
        return {
            "point_count": int(points.shape[0]),
            "dimensions": int(points.shape[1]),
            "labels": labels[: min(100_000, labels.size)].tolist(),
            "labels_truncated": labels.size > 100_000,
            "cluster_count": len(clusters),
            "noise_count": int(np.sum(labels == -1)),
            "core_sample_indices": model.core_sample_indices_[: min(1024, model.core_sample_indices_.size)].astype(int).tolist(),
        }

    @app.post("/gaussian-mixture-fit")
    def gaussian_mixture_fit(request: GaussianMixtureFitRequest) -> dict[str, Any]:
        from sklearn.mixture import GaussianMixture

        points = _finite_2d(request.points, "points")
        if request.components > points.shape[0]:
            raise HTTPException(status_code=400, detail="components cannot exceed point count")
        if points.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Gaussian mixture payload is above the server minute-class bound")
        model = GaussianMixture(n_components=request.components, max_iter=request.iterations, random_state=request.seed).fit(points)
        labels = model.predict(points).astype(int)
        return {
            "components": request.components,
            "converged": bool(model.converged_),
            "iterations": int(model.n_iter_),
            "weights": np.asarray(model.weights_, dtype=float).tolist(),
            "means": np.asarray(model.means_, dtype=float).tolist(),
            "covariances": np.asarray(model.covariances_, dtype=float).tolist() if np.asarray(model.covariances_).size <= 100_000 else None,
            "labels": labels[: min(100_000, labels.size)].tolist(),
            "labels_truncated": labels.size > 100_000,
            "lower_bound": _float(model.lower_bound_),
        }

    @app.post("/isolation-forest-anomaly")
    def isolation_forest_anomaly(request: IsolationForestAnomalyRequest) -> dict[str, Any]:
        from sklearn.ensemble import IsolationForest

        points = _finite_2d(request.points, "points")
        if points.size > 20_000_000:
            raise HTTPException(status_code=400, detail="IsolationForest payload is above the server minute-class bound")
        model = IsolationForest(contamination=request.contamination, random_state=request.seed).fit(points)
        scores = model.score_samples(points)
        predictions = model.predict(points).astype(int)
        order = np.argsort(scores)
        return {
            "scores": np.asarray(scores, dtype=float).tolist() if scores.size <= 100_000 else None,
            "scores_sample": _sample_response(scores),
            "predictions": predictions[: min(100_000, predictions.size)].tolist(),
            "predictions_truncated": predictions.size > 100_000,
            "most_anomalous_index": int(order[0]),
            "outlier_count": int(np.sum(predictions == -1)),
        }

    @app.post("/kernel-pca-embed")
    def kernel_pca_embed(request: KernelPcaEmbedRequest) -> dict[str, Any]:
        from sklearn.decomposition import KernelPCA

        points = _finite_2d(request.points, "points")
        if request.components > points.shape[0]:
            raise HTTPException(status_code=400, detail="components cannot exceed point count")
        if points.shape[0] * points.shape[0] > 25_000_000:
            raise HTTPException(status_code=400, detail="KernelPCA kernel matrix is above the server minute-class bound")
        model = KernelPCA(n_components=request.components, kernel=request.kernel, gamma=request.gamma, fit_inverse_transform=False)
        embedding = np.asarray(model.fit_transform(points), dtype=float)
        return {
            "kernel": request.kernel,
            "components": request.components,
            "embedding": embedding.tolist() if embedding.size <= 100_000 else None,
            "embedding_sample": _sample_response(embedding),
            "component_means": embedding.mean(axis=0).tolist(),
        }

    @app.post("/spectral-coherence")
    def spectral_coherence(request: SpectralCoherenceRequest) -> dict[str, Any]:
        from scipy.signal import coherence

        x = _finite_vector(request.x, "x")
        y = _finite_vector(request.y, "y")
        _require_same_length(request.y, x.size, "y")
        nperseg = request.nperseg or min(256, x.size)
        if nperseg > x.size:
            raise HTTPException(status_code=400, detail="nperseg cannot exceed signal length")
        frequencies, values = coherence(x, y, fs=request.fs, nperseg=nperseg)
        finite_values = np.where(np.isfinite(values), values, None)
        max_finite = values[np.isfinite(values)]
        return {
            "frequencies": frequencies.tolist(),
            "coherence": finite_values.tolist(),
            "max_coherence": _float(np.max(max_finite)) if max_finite.size else None,
            "nperseg": int(nperseg),
        }

    @app.post("/hilbert-envelope")
    def hilbert_envelope(request: HilbertEnvelopeRequest) -> dict[str, Any]:
        from scipy.signal import hilbert

        samples = _finite_vector(request.samples, "samples")
        analytic = hilbert(samples)
        envelope = np.abs(analytic)
        phase = np.unwrap(np.angle(analytic))
        return {
            "sample_count": int(samples.size),
            "fs": request.fs,
            "envelope": envelope[: min(100_000, envelope.size)].tolist(),
            "envelope_truncated": envelope.size > 100_000,
            "phase_sample": phase[: min(1024, phase.size)].tolist(),
            "mean_envelope": _float(np.mean(envelope)),
            "min_envelope": _float(np.min(envelope)),
            "max_envelope": _float(np.max(envelope)),
        }

    @app.post("/lambert-transfer")
    def lambert_transfer(request: LambertTransferRequest) -> dict[str, Any]:
        r1 = _finite_vector(request.r1_km, "r1_km")
        r2 = _finite_vector(request.r2_km, "r2_km")
        if np.linalg.norm(r1) <= 0 or np.linalg.norm(r2) <= 0:
            raise HTTPException(status_code=400, detail="position vectors must be nonzero")

        def rhs(_t: float, state: np.ndarray) -> np.ndarray:
            position = state[:3]
            velocity = state[3:]
            radius = np.linalg.norm(position)
            if radius <= 1e-9:
                raise HTTPException(status_code=400, detail="trajectory hit singular radius")
            acceleration = -request.mu * position / radius**3
            return np.concatenate([velocity, acceleration])

        def propagate(v1: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            result = solve_ivp(rhs, (0.0, request.tof_s), np.concatenate([r1, v1]), rtol=1e-8, atol=1e-10)
            if not result.success:
                raise HTTPException(status_code=400, detail=f"Lambert propagation failed: {result.message}")
            return result.y[:3, -1], result.y[3:, -1]

        chord_guess = (r2 - r1) / request.tof_s
        circular_speed = math.sqrt(request.mu / np.linalg.norm(r1))
        transverse = np.cross(np.array([0.0, 0.0, 1.0]), r1)
        if np.linalg.norm(transverse) > 1e-9:
            transverse = transverse / np.linalg.norm(transverse) * circular_speed
            initial_guess = 0.5 * chord_guess + 0.5 * transverse
        else:
            initial_guess = chord_guess

        def residual(v1: np.ndarray) -> np.ndarray:
            final_position, _final_velocity = propagate(np.asarray(v1, dtype=float))
            return (final_position - r2) / max(np.linalg.norm(r2), 1.0)

        result = least_squares(residual, initial_guess, max_nfev=request.max_evaluations, xtol=1e-10, ftol=1e-10, gtol=1e-10)
        final_position, final_velocity = propagate(result.x)
        residual_km = float(np.linalg.norm(final_position - r2))
        return {
            "success": bool(result.success and residual_km < max(1e-3, 1e-6 * np.linalg.norm(r2))),
            "message": result.message,
            "v1_km_s": np.asarray(result.x, dtype=float).tolist(),
            "v2_km_s": final_velocity.tolist(),
            "final_position_km": final_position.tolist(),
            "target_position_km": r2.tolist(),
            "position_residual_km": _float(residual_km),
            "evaluations": int(result.nfev),
        }

    @app.post("/ground-track-geodetic")
    def ground_track_geodetic(request: GroundTrackGeodeticRequest) -> dict[str, Any]:
        from astropy import units as u
        from astropy.coordinates import EarthLocation
        from astropy.time import Time
        from astropy.utils import iers

        epochs = _finite_vector(request.epochs_s, "epochs_s")
        iers.conf.auto_download = False
        e = request.e
        nu0 = math.radians(request.nu_deg)
        eccentric_anomaly_0 = 2.0 * math.atan2(math.sqrt(1.0 - e) * math.sin(nu0 / 2.0), math.sqrt(1.0 + e) * math.cos(nu0 / 2.0))
        mean_anomaly_0 = eccentric_anomaly_0 - e * math.sin(eccentric_anomaly_0)
        mean_motion = math.sqrt(request.mu / request.a_km**3)
        rotation = Rotation.from_euler("zxz", [math.radians(request.raan_deg), math.radians(request.i_deg), math.radians(request.argp_deg)])
        start = Time(request.epoch)
        points = []
        radii = []
        for offset in epochs:
            mean_anomaly = (mean_anomaly_0 + mean_motion * float(offset)) % (2.0 * math.pi)
            eccentric_anomaly = mean_anomaly
            for _ in range(50):
                delta = (eccentric_anomaly - e * math.sin(eccentric_anomaly) - mean_anomaly) / (1.0 - e * math.cos(eccentric_anomaly))
                eccentric_anomaly -= delta
                if abs(delta) < 1e-13:
                    break
            true_anomaly = 2.0 * math.atan2(
                math.sqrt(1.0 + e) * math.sin(eccentric_anomaly / 2.0),
                math.sqrt(1.0 - e) * math.cos(eccentric_anomaly / 2.0),
            )
            radius = request.a_km * (1.0 - e * math.cos(eccentric_anomaly))
            eci = rotation.apply(np.array([radius * math.cos(true_anomaly), radius * math.sin(true_anomaly), 0.0], dtype=float))
            theta = (start + float(offset) * u.s).sidereal_time("mean", "greenwich").to_value(u.rad)
            cos_theta = math.cos(theta)
            sin_theta = math.sin(theta)
            ecef = np.array([cos_theta * eci[0] + sin_theta * eci[1], -sin_theta * eci[0] + cos_theta * eci[1], eci[2]], dtype=float)
            location = EarthLocation.from_geocentric(*(ecef * 1000.0), unit=u.m)
            geodetic = location.to_geodetic()
            radii.append(float(np.linalg.norm(eci)))
            points.append(
                {
                    "t_s": _float(offset),
                    "lat_deg": _float(geodetic.lat.to_value(u.deg)),
                    "lon_deg": _float(geodetic.lon.to_value(u.deg)),
                    "height_m": _float(geodetic.height.to_value(u.m)),
                    "radius_km": _float(np.linalg.norm(eci)),
                }
            )
        return {
            "epoch": request.epoch,
            "point_count": int(epochs.size),
            "mean_motion_rad_s": _float(mean_motion),
            "radius_min_km": _float(np.min(radii)),
            "radius_max_km": _float(np.max(radii)),
            "track": points[:100_000],
            "track_truncated": len(points) > 100_000,
        }

    @app.post("/eclipse-geometry")
    def eclipse_geometry(request: EclipseGeometryRequest) -> dict[str, Any]:
        satellite = _finite_vector(request.sat_eci_km, "sat_eci_km")
        sun = _finite_vector(request.sun_eci_km, "sun_eci_km")
        sun_distance = np.linalg.norm(sun)
        sat_distance = np.linalg.norm(satellite)
        if sun_distance <= 0 or sat_distance <= 0:
            raise HTTPException(status_code=400, detail="satellite and sun vectors must be nonzero")
        sun_unit = sun / sun_distance
        axial_projection = float(satellite @ sun_unit)
        perpendicular_distance = float(np.linalg.norm(satellite - axial_projection * sun_unit))
        in_umbra = axial_projection < 0.0 and perpendicular_distance < request.earth_radius_km
        clearance = perpendicular_distance - request.earth_radius_km
        return {
            "state": "umbra" if in_umbra else "sunlit",
            "in_umbra": bool(in_umbra),
            "axial_projection_km": _float(axial_projection),
            "perpendicular_distance_km": _float(perpendicular_distance),
            "earth_limb_clearance_km": _float(clearance),
            "satellite_radius_km": _float(sat_distance),
        }

    @app.post("/pid-step-response")
    def pid_step_response(request: PidStepResponseRequest) -> dict[str, Any]:
        import control

        numerator = _finite_vector(request.num, "num")
        denominator = _finite_vector(request.den, "den")
        if denominator[0] == 0:
            raise HTTPException(status_code=400, detail="denominator leading coefficient cannot be zero")
        plant = control.TransferFunction(numerator.tolist(), denominator.tolist())
        s = control.TransferFunction.s
        controller = request.kp + request.ki / s + request.kd * s
        closed_loop = control.feedback(controller * plant, 1)
        times = np.linspace(0.0, request.t_final, request.steps)
        try:
            t_out, y_out = control.step_response(closed_loop, T=times)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"PID step response failed: {exc}") from exc
        response = np.asarray(y_out, dtype=float)
        if not np.all(np.isfinite(response)):
            raise HTTPException(status_code=400, detail="PID step response produced non-finite values")
        final_value = float(response[-1])
        peak = float(np.max(response))
        overshoot = max(0.0, peak - final_value) / max(abs(final_value), 1e-12)
        return {
            "final_value": _float(final_value),
            "peak_value": _float(peak),
            "overshoot_ratio": _float(overshoot),
            "time": np.asarray(t_out, dtype=float)[: min(100_000, len(t_out))].tolist(),
            "response": response[: min(100_000, response.size)].tolist(),
            "truncated": response.size > 100_000,
        }

    @app.post("/lyapunov-solve")
    def lyapunov_solve(request: LyapunovSolveRequest) -> dict[str, Any]:
        from scipy.linalg import solve_continuous_lyapunov

        a_matrix = _finite_2d(request.a, "a")
        q_matrix = _finite_2d(request.q, "q")
        _expect_matrix_shape(a_matrix, "a", rows=a_matrix.shape[0], columns=a_matrix.shape[0])
        _expect_matrix_shape(q_matrix, "q", rows=a_matrix.shape[0], columns=a_matrix.shape[0])
        solution = np.asarray(solve_continuous_lyapunov(a_matrix.T, -q_matrix), dtype=float)
        residual = a_matrix.T @ solution + solution @ a_matrix + q_matrix
        eigenvalues = np.linalg.eigvalsh((solution + solution.T) / 2.0)
        return {
            "p": solution.tolist() if solution.size <= 100_000 else None,
            "p_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(residual)),
            "eigenvalues": eigenvalues.tolist(),
            "is_psd": bool(np.min(eigenvalues) >= -1e-9),
        }

    @app.post("/wave-equation-1d")
    def wave_equation_1d(request: WaveEquation1dRequest) -> dict[str, Any]:
        if request.nx * request.steps > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="wave equation job is above the server minute-class bound")
        dx = request.length / (request.nx - 1)
        cfl = request.c * request.dt / dx
        if cfl > 1.0:
            raise HTTPException(status_code=400, detail="explicit wave solver requires CFL <= 1")
        x = np.linspace(0.0, request.length, request.nx)
        if request.initial == "sin_pi":
            u0 = np.sin(math.pi * x / request.length)
        else:
            midpoint = request.length / 2.0
            u0 = np.where(x <= midpoint, x / midpoint, (request.length - x) / midpoint)
        u0[0] = 0.0
        u0[-1] = 0.0
        lap0 = u0[:-2] - 2.0 * u0[1:-1] + u0[2:]
        u_prev = u0.copy()
        u_curr = u0.copy()
        u_curr[1:-1] = u0[1:-1] + 0.5 * cfl * cfl * lap0

        def energy(left: np.ndarray, right: np.ndarray) -> float:
            velocity = (right - left) / request.dt
            gradient = np.diff(right) / dx
            return 0.5 * dx * (float(velocity @ velocity) + request.c * request.c * float(gradient @ gradient))

        energy_initial = energy(u_prev, u_curr)
        for _ in range(1, request.steps):
            u_next = u_curr.copy()
            u_next[1:-1] = 2.0 * u_curr[1:-1] - u_prev[1:-1] + cfl * cfl * (u_curr[:-2] - 2.0 * u_curr[1:-1] + u_curr[2:])
            u_next[0] = 0.0
            u_next[-1] = 0.0
            u_prev, u_curr = u_curr, u_next
        energy_final = energy(u_prev, u_curr)
        return {
            "nx": request.nx,
            "steps": request.steps,
            "cfl": _float(cfl),
            "energy_initial": _float(energy_initial),
            "energy_final": _float(energy_final),
            "energy_drift": _float(abs(energy_final - energy_initial)),
            "boundary_values": [_float(u_curr[0]), _float(u_curr[-1])],
            "x_sample": x[: min(100_000, x.size)].tolist(),
            "u_sample": u_curr[: min(100_000, u_curr.size)].tolist(),
            "sample_truncated": u_curr.size > 100_000,
        }

    @app.post("/max-flow-min-cut")
    def max_flow_min_cut(request: MaxFlowMinCutRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.DiGraph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, capacity=edge.capacity)
        if graph.number_of_nodes() > 200_000:
            raise HTTPException(status_code=400, detail="flow graph has more than the server minute-class node bound")
        if request.source not in graph or request.sink not in graph:
            raise HTTPException(status_code=400, detail="source and sink must be present in graph")
        flow_value, flow_dict = nx.maximum_flow(graph, request.source, request.sink, capacity="capacity")
        cut_value, partition = nx.minimum_cut(graph, request.source, request.sink, capacity="capacity")
        reachable, non_reachable = partition
        flow_sample = _nonzero_flow_sample(flow_dict)
        return {
            "max_flow": _float(flow_value),
            "min_cut": _float(cut_value),
            "flow_equals_cut": bool(abs(flow_value - cut_value) < 1e-9),
            "reachable": sorted(reachable),
            "non_reachable": sorted(non_reachable),
            "flow": flow_dict if graph.number_of_edges() <= 100_000 else None,
            "flow_sample": flow_sample,
        }

    @app.post("/graph-community-louvain")
    def graph_community_louvain(request: GraphCommunityLouvainRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        if graph.number_of_nodes() > 200_000:
            raise HTTPException(status_code=400, detail="community graph has more than the server minute-class node bound")
        communities = nx.community.louvain_communities(graph, weight="weight", resolution=request.resolution, seed=request.seed)
        normalized = sorted([sorted(community) for community in communities], key=lambda group: (len(group), group))
        modularity = nx.community.modularity(graph, [set(group) for group in normalized], weight="weight", resolution=request.resolution)
        returned_node_count = sum(len(group) for group in normalized)
        return {
            "community_count": len(normalized),
            "communities": normalized if returned_node_count <= 100_000 else None,
            "communities_sample": normalized[: min(1024, len(normalized))],
            "communities_truncated": returned_node_count > 100_000,
            "modularity": _float(modularity),
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
        }

    @app.post("/persistent-homology-h0")
    def persistent_homology_h0(request: PersistentHomologyH0Request) -> dict[str, Any]:
        points = _finite_2d(request.points, "points")
        n = points.shape[0]
        if n * n > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="H0 distance graph is above the server minute-class bound")
        edges = []
        for i in range(n):
            for j in range(i + 1, n):
                edges.append((float(np.linalg.norm(points[i] - points[j])), i, j))
        edges.sort(key=lambda item: item[0])
        parent = list(range(n))
        size = [1] * n

        def find(node: int) -> int:
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        finite_deaths = []
        for distance, i, j in edges:
            root_i = find(i)
            root_j = find(j)
            if root_i == root_j:
                continue
            if size[root_i] < size[root_j]:
                root_i, root_j = root_j, root_i
            parent[root_j] = root_i
            size[root_i] += size[root_j]
            finite_deaths.append(distance)
            if len(finite_deaths) == n - 1:
                break
        return {
            "point_count": n,
            "births": [0.0] * n if n <= 100_000 else None,
            "finite_deaths": finite_deaths,
            "infinite_components": 1,
            "max_death": _float(max(finite_deaths) if finite_deaths else 0.0),
        }

    @app.post("/lasso-regression")
    def lasso_regression(request: LassoRegressionRequest) -> dict[str, Any]:
        from sklearn.linear_model import Lasso

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        if x.size > 20_000_000:
            raise HTTPException(status_code=400, detail="lasso design matrix is above the server minute-class bound")
        if request.alpha == 0:
            model = LinearRegression(fit_intercept=request.fit_intercept).fit(x, y)
        else:
            model = Lasso(alpha=request.alpha, fit_intercept=request.fit_intercept, max_iter=100_000).fit(x, y)
        predictions = model.predict(x)
        return {
            "coefficients": np.asarray(model.coef_, dtype=float).tolist(),
            "intercept": _float(model.intercept_),
            "r2": _float(model.score(x, y)),
            "residual_norm": _float(np.linalg.norm(y - predictions)),
            "nonzero_count": int(np.sum(np.abs(model.coef_) > 1e-10)),
        }

    @app.post("/permutation-importance")
    def permutation_importance_endpoint(request: PermutationImportanceRequest) -> dict[str, Any]:
        from sklearn.inspection import permutation_importance
        from sklearn.tree import DecisionTreeClassifier

        x = _finite_2d(request.x, "x")
        y = np.asarray(request.y, dtype=int)
        _expect_matrix_shape(x, "x", rows=y.size)
        model = DecisionTreeClassifier(random_state=request.seed).fit(x, y)
        result = permutation_importance(model, x, y, n_repeats=request.repeats, random_state=request.seed)
        order = np.argsort(-result.importances_mean)
        return {
            "training_accuracy": _float(model.score(x, y)),
            "importances_mean": np.asarray(result.importances_mean, dtype=float).tolist(),
            "importances_std": np.asarray(result.importances_std, dtype=float).tolist(),
            "ranking": [int(index) for index in order],
        }

    @app.post("/tsne-embed")
    def tsne_embed(request: TsneEmbedRequest) -> dict[str, Any]:
        from sklearn.manifold import TSNE

        points = _finite_2d(request.points, "points")
        if request.perplexity >= points.shape[0]:
            raise HTTPException(status_code=400, detail="perplexity must be lower than point count")
        if points.shape[0] * points.shape[1] > 5_000_000:
            raise HTTPException(status_code=400, detail="t-SNE payload is above the server minute-class bound")
        model = TSNE(n_components=2, perplexity=request.perplexity, random_state=request.seed, init="random", learning_rate="auto", max_iter=request.iterations)
        embedding = np.asarray(model.fit_transform(points), dtype=float)
        return {
            "embedding": embedding.tolist() if embedding.size <= 100_000 else None,
            "embedding_sample": _sample_response(embedding),
            "kl_divergence": _float(model.kl_divergence_),
            "iterations": request.iterations,
        }

    @app.post("/bayesian-network-inference")
    def bayesian_network_inference(request: BayesianNetworkInferenceRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.DiGraph()
        graph.add_edges_from(request.edges)
        graph.add_node(request.query)
        graph.add_nodes_from(request.evidence.keys())
        if not nx.is_directed_acyclic_graph(graph):
            raise HTTPException(status_code=400, detail="Bayesian network must be a DAG")
        variables = list(nx.topological_sort(graph))
        if len(variables) > 32:
            raise HTTPException(status_code=400, detail="Bayesian network has more than the server minute-class variable bound")
        for key, value in request.evidence.items():
            if value not in {0, 1}:
                raise HTTPException(status_code=400, detail=f"evidence for {key} must be 0 or 1")

        cpds = request.cpds or {}

        def probability_row(variable: str, assignment: dict[str, int]) -> list[float]:
            parents = list(graph.predecessors(variable))
            if variable in cpds:
                spec = cpds[variable]
                if isinstance(spec, list) and len(spec) == 2:
                    return _normalize_probability_vector(spec, variable).tolist()
                if isinstance(spec, dict) and "table" in spec:
                    key = ",".join(str(assignment[parent]) for parent in parents)
                    table = spec["table"]
                    row = table.get(key, table.get(str(tuple(assignment[parent] for parent in parents))))
                    if row is None:
                        raise HTTPException(status_code=400, detail=f"missing CPD row for {variable}:{key}")
                    return _normalize_probability_vector(row, variable).tolist()
            if not parents:
                return [0.5, 0.5]
            parent_ones = sum(assignment[parent] for parent in parents)
            preferred = 1 if parent_ones >= (len(parents) / 2.0) else 0
            return [0.1, 0.9] if preferred == 1 else [0.9, 0.1]

        hidden = [variable for variable in variables if variable not in request.evidence and variable != request.query]
        if len(hidden) > 24:
            raise HTTPException(status_code=400, detail="exact binary inference has more than the server minute-class hidden-state bound")

        def assignment_probability(assignment: dict[str, int]) -> float:
            probability = 1.0
            for variable in variables:
                row = probability_row(variable, assignment)
                probability *= row[assignment[variable]]
            return probability

        posterior = []
        for query_value in [0, 1]:
            mass = 0.0
            for mask in range(1 << len(hidden)):
                assignment = dict(request.evidence)
                assignment[request.query] = query_value
                for bit, variable in enumerate(hidden):
                    assignment[variable] = (mask >> bit) & 1
                mass += assignment_probability(assignment)
            posterior.append(mass)
        total = sum(posterior)
        if total <= 0:
            raise HTTPException(status_code=400, detail="posterior mass is zero")
        normalized = [value / total for value in posterior]
        return {
            "query": request.query,
            "states": [0, 1],
            "posterior": normalized,
            "posterior_sum": _float(sum(normalized)),
            "variables": variables,
            "evidence": request.evidence,
        }

    @app.post("/mcmc-metropolis")
    def mcmc_metropolis(request: McmcMetropolisRequest) -> dict[str, Any]:
        if request.burn_in >= request.steps:
            raise HTTPException(status_code=400, detail="burn_in must be lower than steps")
        rng = np.random.default_rng(request.seed)

        def log_density(value: float) -> float:
            if request.target == "normal":
                z = (value - request.mean) / request.std
                return -0.5 * z * z - math.log(request.std)
            z1 = (value - request.mean) / request.std
            z2 = (value + request.mean) / request.std
            top = max(-0.5 * z1 * z1, -0.5 * z2 * z2)
            return top + math.log(0.5 * math.exp(-0.5 * z1 * z1 - top) + 0.5 * math.exp(-0.5 * z2 * z2 - top)) - math.log(request.std)

        current = request.mean
        current_logp = log_density(current)
        samples = np.empty(request.steps - request.burn_in, dtype=float)
        accepted = 0
        kept = 0
        for index in range(request.steps):
            proposal = current + rng.normal(0.0, request.proposal_std)
            proposal_logp = log_density(float(proposal))
            if math.log(rng.random()) < proposal_logp - current_logp:
                current = float(proposal)
                current_logp = proposal_logp
                accepted += 1
            if index >= request.burn_in:
                samples[kept] = current
                kept += 1
        return {
            "target": request.target,
            "steps": request.steps,
            "burn_in": request.burn_in,
            "acceptance_rate": _float(accepted / request.steps),
            "sample_mean": _float(np.mean(samples)),
            "sample_std": _float(np.std(samples, ddof=1)) if samples.size > 1 else 0.0,
            "sample": samples[: min(10_000, samples.size)].tolist(),
            "sample_truncated": samples.size > 10_000,
        }

    @app.post("/welch-psd")
    def welch_psd(request: WelchPsdRequest) -> dict[str, Any]:
        from scipy.signal import welch

        samples = _finite_vector(request.samples, "samples")
        nperseg = request.nperseg or min(256, samples.size)
        if nperseg > samples.size:
            raise HTTPException(status_code=400, detail="nperseg cannot exceed sample count")
        frequencies, psd = welch(samples, fs=request.sample_rate, nperseg=nperseg)
        if not np.all(np.isfinite(psd)) or np.any(psd < -1e-18):
            raise HTTPException(status_code=400, detail="PSD computation produced invalid values")
        peak_index = int(np.argmax(psd))
        return {
            "frequencies": frequencies.tolist() if frequencies.size <= 100_000 else None,
            "psd": psd.tolist() if psd.size <= 100_000 else None,
            "frequency_sample": _sample_response(frequencies),
            "psd_sample": _sample_response(psd),
            "peak_frequency": _float(frequencies[peak_index]),
            "peak_power": _float(psd[peak_index]),
            "total_power": _float(np.trapezoid(psd, frequencies)),
            "nperseg": int(nperseg),
        }

    @app.post("/pca-decompose")
    def pca_decompose(request: PcaDecomposeRequest) -> dict[str, Any]:
        from sklearn.decomposition import PCA

        x = _finite_2d(request.x, "x")
        if request.components > min(x.shape):
            raise HTTPException(status_code=400, detail="components cannot exceed min(sample count, feature count)")
        if x.size > 20_000_000:
            raise HTTPException(status_code=400, detail="PCA payload is above the server minute-class bound")
        model = PCA(n_components=request.components, whiten=request.whiten).fit(x)
        scores = np.asarray(model.transform(x), dtype=float)
        reconstructed = model.inverse_transform(scores)
        return {
            "components": np.asarray(model.components_, dtype=float).tolist(),
            "explained_variance": np.asarray(model.explained_variance_, dtype=float).tolist(),
            "explained_variance_ratio": np.asarray(model.explained_variance_ratio_, dtype=float).tolist(),
            "singular_values": np.asarray(model.singular_values_, dtype=float).tolist(),
            "scores": scores.tolist() if scores.size <= 100_000 else None,
            "scores_sample": _sample_response(scores),
            "reconstruction_error": _float(np.linalg.norm(x - reconstructed)),
        }

    @app.post("/nmf-factorization")
    def nmf_factorization(request: NmfFactorizationRequest) -> dict[str, Any]:
        from sklearn.decomposition import NMF

        matrix = _finite_2d(request.matrix, "matrix")
        if np.any(matrix < 0):
            raise HTTPException(status_code=400, detail="NMF matrix must be non-negative")
        if request.rank > min(matrix.shape):
            raise HTTPException(status_code=400, detail="rank cannot exceed min(matrix shape)")
        if matrix.size * request.rank > 20_000_000:
            raise HTTPException(status_code=400, detail="NMF problem is above the server minute-class bound")
        init = "nndsvda" if request.rank <= min(matrix.shape) else "random"
        model = NMF(n_components=request.rank, init=init, max_iter=request.iterations, random_state=request.seed)
        weights = np.asarray(model.fit_transform(matrix), dtype=float)
        basis = np.asarray(model.components_, dtype=float)
        reconstructed = weights @ basis
        return {
            "rank": request.rank,
            "weights": weights.tolist() if weights.size <= 100_000 else None,
            "basis": basis.tolist() if basis.size <= 100_000 else None,
            "weights_sample": _sample_response(weights),
            "basis_sample": _sample_response(basis),
            "reconstruction_error": _float(np.linalg.norm(matrix - reconstructed)),
            "iterations": int(model.n_iter_),
        }

    @app.post("/cca-analysis")
    def cca_analysis(request: CcaAnalysisRequest) -> dict[str, Any]:
        from sklearn.cross_decomposition import CCA

        x = _finite_2d(request.x, "x")
        y = _finite_2d(request.y, "y")
        _expect_matrix_shape(y, "y", rows=x.shape[0])
        if request.components > min(x.shape[1], y.shape[1], x.shape[0] - 1):
            raise HTTPException(status_code=400, detail="components exceed CCA rank bound")
        model = CCA(n_components=request.components, max_iter=10_000).fit(x, y)
        x_scores, y_scores = model.transform(x, y)
        correlations = []
        for index in range(request.components):
            corr = np.corrcoef(x_scores[:, index], y_scores[:, index])[0, 1]
            correlations.append(_float(corr))
        return {
            "x_weights": np.asarray(model.x_weights_, dtype=float).tolist(),
            "y_weights": np.asarray(model.y_weights_, dtype=float).tolist(),
            "canonical_correlations": correlations,
            "x_scores_sample": _sample_response(np.asarray(x_scores, dtype=float)),
            "y_scores_sample": _sample_response(np.asarray(y_scores, dtype=float)),
        }

    @app.post("/logistic-regression-fit")
    def logistic_regression_fit(request: LogisticRegressionFitRequest) -> dict[str, Any]:
        from sklearn.linear_model import LogisticRegression

        x = _finite_2d(request.x, "x")
        y = np.asarray(request.y, dtype=int)
        _expect_matrix_shape(x, "x", rows=y.size)
        if np.unique(y).size < 2:
            raise HTTPException(status_code=400, detail="classification requires at least two classes")
        model = LogisticRegression(C=request.c, max_iter=10_000, solver="lbfgs").fit(x, y)
        query = _finite_2d(request.query, "query") if request.query else x
        _expect_matrix_shape(query, "query", columns=x.shape[1])
        probabilities = np.asarray(model.predict_proba(query), dtype=float)
        return {
            "classes": model.classes_.astype(int).tolist(),
            "coefficients": np.asarray(model.coef_, dtype=float).tolist(),
            "intercept": np.asarray(model.intercept_, dtype=float).tolist(),
            "training_accuracy": _float(model.score(x, y)),
            "predictions": model.predict(query).astype(int).tolist(),
            "probabilities": probabilities.tolist() if probabilities.size <= 100_000 else None,
            "probabilities_sample": _sample_response(probabilities),
        }

    @app.post("/random-forest-classifier")
    def random_forest_classifier(request: RandomForestClassifierRequest) -> dict[str, Any]:
        from sklearn.ensemble import RandomForestClassifier

        x = _finite_2d(request.x, "x")
        y = np.asarray(request.y, dtype=int)
        _expect_matrix_shape(x, "x", rows=y.size)
        if np.unique(y).size < 2:
            raise HTTPException(status_code=400, detail="classification requires at least two classes")
        model = RandomForestClassifier(n_estimators=request.trees, max_depth=request.max_depth, random_state=request.seed).fit(x, y)
        query = _finite_2d(request.query, "query") if request.query else x
        _expect_matrix_shape(query, "query", columns=x.shape[1])
        probabilities = np.asarray(model.predict_proba(query), dtype=float)
        return {
            "classes": model.classes_.astype(int).tolist(),
            "training_accuracy": _float(model.score(x, y)),
            "feature_importances": np.asarray(model.feature_importances_, dtype=float).tolist(),
            "predictions": model.predict(query).astype(int).tolist(),
            "probabilities": probabilities.tolist() if probabilities.size <= 100_000 else None,
            "probabilities_sample": _sample_response(probabilities),
        }

    @app.post("/gaussian-kde-density")
    def gaussian_kde_density(request: GaussianKdeRequest) -> dict[str, Any]:
        from scipy.stats import gaussian_kde

        samples = _finite_2d(request.samples, "samples")
        points = _finite_2d(request.points, "points")
        _expect_matrix_shape(points, "points", columns=samples.shape[1])
        if samples.shape[0] <= samples.shape[1]:
            raise HTTPException(status_code=400, detail="KDE needs more samples than dimensions")
        dataset = samples.T
        kde = gaussian_kde(dataset, bw_method=request.bandwidth)
        density = np.asarray(kde(points.T), dtype=float)
        return {
            "sample_count": int(samples.shape[0]),
            "dimensions": int(samples.shape[1]),
            "bandwidth_factor": _float(kde.factor),
            "density": density.tolist(),
            "max_density": _float(np.max(density)),
        }

    @app.post("/hypothesis-test")
    def hypothesis_test(request: HypothesisTestRequest) -> dict[str, Any]:
        from scipy import stats

        sample = _finite_vector(request.sample, "sample")
        if request.test == "ttest_1samp":
            statistic, pvalue = stats.ttest_1samp(sample, request.popmean)
        elif request.test == "ttest_ind":
            if request.other is None:
                raise HTTPException(status_code=400, detail="other sample is required for ttest_ind")
            other = _finite_vector(request.other, "other")
            statistic, pvalue = stats.ttest_ind(sample, other, equal_var=False)
        elif request.test == "ks_normal":
            if np.std(sample, ddof=1) <= 0:
                raise HTTPException(status_code=400, detail="ks_normal needs nonzero sample variance")
            standardized = (sample - np.mean(sample)) / np.std(sample, ddof=1)
            statistic, pvalue = stats.kstest(standardized, "norm")
        else:
            if request.expected is None:
                raise HTTPException(status_code=400, detail="expected frequencies are required for chi_square")
            expected = _finite_vector(request.expected, "expected")
            _require_same_length(request.expected, sample.size, "expected")
            statistic, pvalue = stats.chisquare(sample, expected)
        return {
            "test": request.test,
            "statistic": _float(statistic),
            "pvalue": _float(pvalue),
            "reject_5pct": bool(pvalue < 0.05),
        }

    @app.post("/bootstrap-ci")
    def bootstrap_ci(request: BootstrapCiRequest) -> dict[str, Any]:
        sample = _finite_vector(request.sample, "sample")
        rng = np.random.default_rng(request.seed)
        indices = rng.integers(0, sample.size, size=(request.resamples, sample.size))
        resampled = sample[indices]
        if request.statistic == "median":
            values = np.median(resampled, axis=1)
            estimate = float(np.median(sample))
        else:
            values = np.mean(resampled, axis=1)
            estimate = float(np.mean(sample))
        alpha = 1.0 - request.confidence
        lower, upper = np.quantile(values, [alpha / 2.0, 1.0 - alpha / 2.0])
        return {
            "statistic": request.statistic,
            "estimate": _float(estimate),
            "confidence": request.confidence,
            "lower": _float(lower),
            "upper": _float(upper),
            "resamples": request.resamples,
        }

    @app.post("/anova-oneway")
    def anova_oneway(request: AnovaOnewayRequest) -> dict[str, Any]:
        from scipy import stats

        groups = [_finite_vector(group, f"group_{index}") for index, group in enumerate(request.groups)]
        if sum(group.size for group in groups) > 1_000_000:
            raise HTTPException(status_code=400, detail="ANOVA payload is above the server minute-class bound")
        statistic, pvalue = stats.f_oneway(*groups)
        grand_mean = np.mean(np.concatenate(groups))
        ss_between = sum(group.size * float((np.mean(group) - grand_mean) ** 2) for group in groups)
        ss_total = sum(float(np.sum((group - grand_mean) ** 2)) for group in groups)
        eta_squared = ss_between / ss_total if ss_total > 0 else 0.0
        return {
            "f_statistic": _float(statistic),
            "pvalue": _float(pvalue),
            "eta_squared": _float(eta_squared),
            "group_means": [_float(np.mean(group)) for group in groups],
            "reject_5pct": bool(pvalue < 0.05),
        }

    @app.post("/stft-spectrogram")
    def stft_spectrogram(request: StftSpectrogramRequest) -> dict[str, Any]:
        from scipy.signal import stft

        samples = _finite_vector(request.samples, "samples")
        nperseg = request.nperseg or min(256, samples.size)
        if nperseg > samples.size:
            raise HTTPException(status_code=400, detail="nperseg cannot exceed sample count")
        frequencies, times, values = stft(samples, fs=request.sample_rate, nperseg=nperseg)
        magnitude = np.abs(values)
        peak_index = np.unravel_index(int(np.argmax(magnitude)), magnitude.shape)
        return {
            "frequencies": frequencies.tolist() if frequencies.size <= 100_000 else None,
            "times": times.tolist() if times.size <= 100_000 else None,
            "magnitude": magnitude.tolist() if magnitude.size <= 100_000 else None,
            "magnitude_sample": _sample_response(magnitude),
            "peak_frequency": _float(frequencies[peak_index[0]]),
            "peak_time": _float(times[peak_index[1]]),
            "nperseg": int(nperseg),
        }

    @app.post("/cross-correlation")
    def cross_correlation(request: CrossCorrelationRequest) -> dict[str, Any]:
        from scipy.signal import correlate, correlation_lags

        x = _finite_vector(request.x, "x")
        y = _finite_vector(request.y, "y")
        if x.size + y.size > 2_000_000:
            raise HTTPException(status_code=400, detail="cross-correlation payload is above the server minute-class bound")
        values = np.asarray(correlate(x, y, mode=request.mode), dtype=float)
        lags = np.asarray(correlation_lags(x.size, y.size, mode=request.mode), dtype=int)
        peak_index = int(np.argmax(np.abs(values)))
        return {
            "lags": lags.tolist() if lags.size <= 100_000 else None,
            "correlation": values.tolist() if values.size <= 100_000 else None,
            "lags_sample": _sample_response(lags),
            "correlation_sample": _sample_response(values),
            "peak_lag": int(lags[peak_index]),
            "peak_value": _float(values[peak_index]),
        }

    @app.post("/peak-detection")
    def peak_detection(request: PeakDetectionRequest) -> dict[str, Any]:
        from scipy.signal import find_peaks

        samples = _finite_vector(request.samples, "samples")
        peaks, properties = find_peaks(samples, height=request.height, distance=request.distance, prominence=request.prominence)
        response_properties: dict[str, Any] = {}
        for key, value in properties.items():
            array = np.asarray(value, dtype=float)
            response_properties[key] = array[: min(100_000, array.size)].tolist()
        return {
            "peaks": peaks[: min(100_000, peaks.size)].astype(int).tolist(),
            "peak_count": int(peaks.size),
            "properties": response_properties,
            "truncated": peaks.size > 100_000,
        }

    @app.post("/convex-hull")
    def convex_hull(request: ConvexHullRequest) -> dict[str, Any]:
        from scipy.spatial import ConvexHull

        points = _finite_2d(request.points, "points")
        if points.shape[0] <= points.shape[1]:
            raise HTTPException(status_code=400, detail="convex hull needs more points than dimensions")
        if points.size > 10_000_000:
            raise HTTPException(status_code=400, detail="convex hull payload is above the server minute-class bound")
        hull = ConvexHull(points)
        return {
            "dimensions": int(points.shape[1]),
            "vertices": hull.vertices.astype(int).tolist(),
            "simplices": hull.simplices.astype(int).tolist() if hull.simplices.size <= 100_000 else None,
            "volume": _float(hull.volume),
            "area": _float(hull.area),
        }

    @app.post("/voronoi-diagram")
    def voronoi_diagram(request: VoronoiDiagramRequest) -> dict[str, Any]:
        from scipy.spatial import Voronoi

        points = _finite_2d(request.points, "points")
        if points.shape[0] <= points.shape[1]:
            raise HTTPException(status_code=400, detail="Voronoi diagram needs more points than dimensions")
        if points.size > 2_000_000:
            raise HTTPException(status_code=400, detail="Voronoi payload is above the server minute-class bound")
        diagram = Voronoi(points)
        finite_vertices = np.asarray([vertex for vertex in diagram.vertices if np.all(np.isfinite(vertex))], dtype=float)
        return {
            "dimensions": int(points.shape[1]),
            "vertex_count": int(diagram.vertices.shape[0]),
            "vertices": diagram.vertices.tolist() if diagram.vertices.size <= 100_000 else None,
            "ridge_count": len(diagram.ridge_vertices),
            "finite_vertex_centroid": finite_vertices.mean(axis=0).tolist() if finite_vertices.size else [],
        }

    @app.post("/pole-placement")
    def pole_placement(request: PolePlacementRequest) -> dict[str, Any]:
        from scipy.signal import place_poles

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        poles = _finite_vector(request.poles, "poles")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _require_same_length(request.poles, n, "poles")
        result = place_poles(a_matrix, b_matrix, poles)
        gain = np.asarray(result.gain_matrix, dtype=float)
        closed_loop = a_matrix - b_matrix @ gain
        eigenvalues = np.linalg.eigvals(closed_loop)
        return {
            "gain": gain.tolist(),
            "computed_poles": _complex_response(eigenvalues),
            "requested_poles": poles.tolist(),
            "residual_norm": _float(np.linalg.norm(np.sort_complex(eigenvalues) - np.sort_complex(poles.astype(complex)))),
            "iterations": int(result.nb_iter),
        }

    @app.post("/riccati-solve")
    def riccati_solve(request: RiccatiSolveRequest) -> dict[str, Any]:
        from scipy.linalg import solve_continuous_are

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        q_matrix = _finite_2d(request.q, "q")
        r_matrix = _finite_2d(request.r, "r")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(q_matrix, "q", rows=n, columns=n)
        _expect_matrix_shape(r_matrix, "r", rows=b_matrix.shape[1], columns=b_matrix.shape[1])
        solution = np.asarray(solve_continuous_are(a_matrix, b_matrix, q_matrix, r_matrix), dtype=float)
        r_inv = np.linalg.inv(r_matrix)
        residual = a_matrix.T @ solution + solution @ a_matrix - solution @ b_matrix @ r_inv @ b_matrix.T @ solution + q_matrix
        gain = r_inv @ b_matrix.T @ solution
        eigenvalues = np.linalg.eigvals(a_matrix - b_matrix @ gain)
        return {
            "p": solution.tolist() if solution.size <= 100_000 else None,
            "p_sample": _sample_response(solution),
            "gain": gain.tolist(),
            "closed_loop_eigenvalues": _complex_response(eigenvalues),
            "residual_norm": _float(np.linalg.norm(residual)),
            "is_psd": bool(np.min(np.linalg.eigvalsh((solution + solution.T) / 2.0)) >= -1e-9),
        }

    @app.post("/quantile-regression")
    def quantile_regression(request: QuantileRegressionRequest) -> dict[str, Any]:
        import statsmodels.api as sm

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        design = sm.add_constant(x, has_constant="add") if request.add_intercept else x
        if design.size > 20_000_000:
            raise HTTPException(status_code=400, detail="quantile regression design matrix is above the server minute-class bound")
        result = sm.QuantReg(y, design).fit(q=request.quantile, max_iter=10_000)
        predicted = np.asarray(result.predict(design), dtype=float)
        residuals = y - predicted
        pinball = np.mean(np.maximum(request.quantile * residuals, (request.quantile - 1.0) * residuals))
        names = (["intercept"] if request.add_intercept else []) + [f"x{i}" for i in range(x.shape[1])]
        return {
            "quantile": request.quantile,
            "coefficient_names": names,
            "coefficients": np.asarray(result.params, dtype=float).tolist(),
            "pinball_loss": _float(pinball),
            "residual_sample": residuals[: min(10_000, residuals.size)].tolist(),
            "iterations": int(getattr(result, "iterations", 0)),
        }

    @app.post("/stl-decompose")
    def stl_decompose(request: StlDecomposeRequest) -> dict[str, Any]:
        from statsmodels.tsa.seasonal import STL

        series = _finite_vector(request.series, "series")
        if request.period >= series.size:
            raise HTTPException(status_code=400, detail="period must be lower than series length")
        result = STL(series, period=request.period, robust=request.robust).fit()
        trend = np.asarray(result.trend, dtype=float)
        seasonal = np.asarray(result.seasonal, dtype=float)
        residual = np.asarray(result.resid, dtype=float)
        reconstruction = trend + seasonal + residual
        return {
            "period": request.period,
            "trend": trend[: min(100_000, trend.size)].tolist(),
            "seasonal": seasonal[: min(100_000, seasonal.size)].tolist(),
            "resid": residual[: min(100_000, residual.size)].tolist(),
            "reconstruction_error": _float(np.linalg.norm(series - reconstruction)),
            "truncated": series.size > 100_000,
        }

    @app.post("/kaplan-meier-survival")
    def kaplan_meier_survival(request: KaplanMeierSurvivalRequest) -> dict[str, Any]:
        durations = _finite_vector(request.durations, "durations")
        events = np.asarray(request.events, dtype=int)
        _require_same_length(request.events, durations.size, "events")
        if np.any(durations < 0) or np.any(~np.isin(events, [0, 1])):
            raise HTTPException(status_code=400, detail="durations must be non-negative and events must be 0/1")
        order = np.argsort(durations)
        durations = durations[order]
        events = events[order]
        survival = 1.0
        timeline = []
        for time in np.unique(durations):
            at_risk = int(np.sum(durations >= time))
            deaths = int(np.sum((durations == time) & (events == 1)))
            censored = int(np.sum((durations == time) & (events == 0)))
            if at_risk > 0 and deaths > 0:
                survival *= 1.0 - deaths / at_risk
            timeline.append({"time": _float(time), "at_risk": at_risk, "events": deaths, "censored": censored, "survival": _float(survival)})
        last_event = next((item for item in reversed(timeline) if item["events"] > 0), timeline[-1])
        return {
            "timeline": timeline[:100_000],
            "timeline_truncated": len(timeline) > 100_000,
            "survival_at_last_event": last_event["survival"],
            "event_count": int(np.sum(events)),
        }

    @app.post("/gaussian-copula-fit")
    def gaussian_copula_fit(request: GaussianCopulaFitRequest) -> dict[str, Any]:
        from scipy.stats import norm, rankdata

        samples = _finite_2d(request.samples, "samples")
        n, d = samples.shape
        if n <= d:
            raise HTTPException(status_code=400, detail="copula fit needs more samples than dimensions")
        uniforms = np.empty_like(samples, dtype=float)
        for column in range(d):
            uniforms[:, column] = (rankdata(samples[:, column], method="average") - 0.5) / n
        uniforms = np.clip(uniforms, 1e-9, 1.0 - 1e-9)
        gaussianized = norm.ppf(uniforms)
        correlation = np.corrcoef(gaussianized, rowvar=False)
        eigenvalues = np.linalg.eigvalsh(correlation)
        return {
            "correlation": correlation.tolist(),
            "eigenvalues": eigenvalues.tolist(),
            "min_eigenvalue": _float(np.min(eigenvalues)),
            "pseudo_observation_sample": uniforms[: min(1024, n)].tolist(),
        }

    @app.post("/ica-unmix")
    def ica_unmix(request: IcaUnmixRequest) -> dict[str, Any]:
        from sklearn.decomposition import FastICA

        samples = _finite_2d(request.samples, "samples")
        if request.components > min(samples.shape):
            raise HTTPException(status_code=400, detail="components cannot exceed min(sample count, feature count)")
        model = FastICA(n_components=request.components, random_state=request.seed, whiten="unit-variance", max_iter=10_000)
        sources = np.asarray(model.fit_transform(samples), dtype=float)
        covariance = np.cov(sources, rowvar=False)
        off_diag = covariance - np.diag(np.diag(covariance)) if covariance.ndim == 2 else np.asarray([[0.0]])
        return {
            "sources": sources.tolist() if sources.size <= 100_000 else None,
            "sources_sample": _sample_response(sources),
            "mixing": np.asarray(model.mixing_, dtype=float).tolist(),
            "unmixing": np.asarray(model.components_, dtype=float).tolist(),
            "source_covariance": np.asarray(covariance, dtype=float).tolist(),
            "max_abs_offdiag_covariance": _float(np.max(np.abs(off_diag))),
        }

    @app.post("/nearest-correlation-sdp")
    def nearest_correlation_sdp(request: NearestCorrelationSdpRequest) -> dict[str, Any]:
        import cvxpy as cp

        matrix = _finite_2d(request.matrix, "matrix")
        _expect_matrix_shape(matrix, "matrix", rows=matrix.shape[0], columns=matrix.shape[0])
        if matrix.shape[0] > 512:
            raise HTTPException(status_code=400, detail="nearest-correlation SDP is above the public server minute-class PSD bound")
        symmetric = (matrix + matrix.T) / 2.0
        n = symmetric.shape[0]
        variable = cp.Variable((n, n), symmetric=True)
        problem = cp.Problem(cp.Minimize(cp.norm(variable - symmetric, "fro")), [cp.diag(variable) == 1, variable >> 0])
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or variable.value is None:
            raise HTTPException(status_code=400, detail=f"nearest correlation solve failed: {problem.status}")
        result = np.asarray(variable.value, dtype=float)
        result = (result + result.T) / 2.0
        eigenvalues = np.linalg.eigvalsh(result)
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "matrix": result.tolist() if result.size <= 100_000 else None,
            "matrix_sample": _sample_response(result),
            "diag": np.diag(result).tolist(),
            "eigenvalues": eigenvalues.tolist(),
            "min_eigenvalue": _float(np.min(eigenvalues)),
        }

    @app.post("/tsp-route-ortools")
    def tsp_route_ortools(request: TspRouteOrtoolsRequest) -> dict[str, Any]:
        from ortools.constraint_solver import pywrapcp, routing_enums_pb2

        distance = np.asarray(request.distance, dtype=int)
        if distance.ndim != 2 or distance.shape[0] != distance.shape[1] or np.any(distance < 0):
            raise HTTPException(status_code=400, detail="distance must be a non-negative square matrix")
        if request.start >= distance.shape[0]:
            raise HTTPException(status_code=400, detail="start node outside matrix")
        manager = pywrapcp.RoutingIndexManager(distance.shape[0], 1, request.start)
        routing = pywrapcp.RoutingModel(manager)

        def transit_callback(from_index: int, to_index: int) -> int:
            return int(distance[manager.IndexToNode(from_index), manager.IndexToNode(to_index)])

        transit_index = routing.RegisterTransitCallback(transit_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_index)
        search = pywrapcp.DefaultRoutingSearchParameters()
        search.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        search.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        search.time_limit.FromSeconds(int(request.time_limit_seconds))
        solution = routing.SolveWithParameters(search)
        if solution is None:
            raise HTTPException(status_code=400, detail="TSP solver found no route")
        route = []
        index = routing.Start(0)
        total_cost = 0
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route.append(int(node))
            previous = index
            index = solution.Value(routing.NextVar(index))
            total_cost += routing.GetArcCostForVehicle(previous, index, 0)
        route.append(int(manager.IndexToNode(index)))
        return {"route": route, "total_cost": int(total_cost), "visited_once": sorted(route[:-1]) == list(range(distance.shape[0]))}

    @app.post("/job-shop-schedule")
    def job_shop_schedule(request: JobShopScheduleRequest) -> dict[str, Any]:
        from ortools.sat.python import cp_model

        model = cp_model.CpModel()
        horizon = sum(duration for job in request.jobs for _machine, duration in job)
        total_operations = sum(len(job) for job in request.jobs)
        if total_operations > 20_000:
            raise HTTPException(status_code=400, detail="job-shop operation count is above the server minute-class bound")
        if horizon <= 0:
            raise HTTPException(status_code=400, detail="durations must be positive")
        machine_to_intervals: dict[int, list[Any]] = {}
        tasks = {}
        for job_id, job in enumerate(request.jobs):
            previous_end = None
            for task_id, (machine, duration) in enumerate(job):
                if machine < 0 or duration <= 0:
                    raise HTTPException(status_code=400, detail="machines must be non-negative and durations positive")
                start = model.NewIntVar(0, horizon, f"start_{job_id}_{task_id}")
                end = model.NewIntVar(0, horizon, f"end_{job_id}_{task_id}")
                interval = model.NewIntervalVar(start, duration, end, f"interval_{job_id}_{task_id}")
                machine_to_intervals.setdefault(machine, []).append(interval)
                if previous_end is not None:
                    model.Add(start >= previous_end)
                previous_end = end
                tasks[(job_id, task_id)] = {"start": start, "end": end, "machine": machine, "duration": duration}
        for intervals in machine_to_intervals.values():
            model.AddNoOverlap(intervals)
        makespan = model.NewIntVar(0, horizon, "makespan")
        model.AddMaxEquality(makespan, [task["end"] for task in tasks.values()])
        model.Minimize(makespan)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = request.time_limit_seconds
        status = solver.Solve(model)
        if status not in {cp_model.OPTIMAL, cp_model.FEASIBLE}:
            raise HTTPException(status_code=400, detail="job-shop solver found no schedule")
        schedule = []
        for (job_id, task_id), task in sorted(tasks.items()):
            schedule.append(
                {
                    "job": job_id,
                    "task": task_id,
                    "machine": int(task["machine"]),
                    "duration": int(task["duration"]),
                    "start": int(solver.Value(task["start"])),
                    "end": int(solver.Value(task["end"])),
                }
            )
        return {
            "status": solver.StatusName(status),
            "makespan": int(solver.Value(makespan)),
            "operation_count": total_operations,
            "schedule": schedule if len(schedule) <= 100_000 else None,
            "schedule_sample": schedule[:1024],
            "schedule_truncated": len(schedule) > 100_000,
            "objective_bound": _float(solver.BestObjectiveBound()),
        }

    @app.post("/min-cost-flow")
    def min_cost_flow(request: MinCostFlowRequest) -> dict[str, Any]:
        import networkx as nx

        if abs(sum(request.supplies.values())) > 1e-9:
            raise HTTPException(status_code=400, detail="supplies must sum to zero")
        graph = nx.DiGraph()
        for node, supply in request.supplies.items():
            graph.add_node(node, demand=-float(supply))
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, capacity=float(edge.capacity), weight=float(edge.cost))
        if graph.number_of_nodes() > 200_000:
            raise HTTPException(status_code=400, detail="min-cost flow graph has more than the server minute-class node bound")
        try:
            total_cost, flow = nx.network_simplex(graph)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"min-cost flow failed: {exc}") from exc
        balances = {node: 0.0 for node in graph.nodes}
        for source, targets in flow.items():
            for target, amount in targets.items():
                balances[source] -= amount
                balances[target] += amount
        balance_residual = max(abs(balances[node] - graph.nodes[node]["demand"]) for node in graph.nodes)
        return {
            "total_cost": _float(total_cost),
            "flow": flow if graph.number_of_edges() <= 100_000 else None,
            "flow_sample": _nonzero_flow_sample(flow),
            "balance_residual": _float(balance_residual),
        }

    @app.post("/voronoi-cell-areas")
    def voronoi_cell_areas(request: VoronoiCellAreasRequest) -> dict[str, Any]:
        points = _finite_2d(request.points, "points")
        if points.shape[1] != 2:
            raise HTTPException(status_code=400, detail="bounded Voronoi cell areas currently require 2D points")
        xmin, ymin, xmax, ymax = request.bbox
        if not (xmax > xmin and ymax > ymin):
            raise HTTPException(status_code=400, detail="bbox must be [xmin, ymin, xmax, ymax]")

        def clip_polygon(poly: list[np.ndarray], normal: np.ndarray, offset: float) -> list[np.ndarray]:
            if not poly:
                return []
            clipped = []
            previous = poly[-1]
            previous_inside = float(normal @ previous) <= offset + 1e-12
            for current in poly:
                current_inside = float(normal @ current) <= offset + 1e-12
                if current_inside != previous_inside:
                    denominator = float(normal @ (current - previous))
                    if abs(denominator) > 1e-15:
                        t = (offset - float(normal @ previous)) / denominator
                        clipped.append(previous + t * (current - previous))
                if current_inside:
                    clipped.append(current)
                previous = current
                previous_inside = current_inside
            return clipped

        def polygon_area(poly: list[np.ndarray]) -> float:
            if len(poly) < 3:
                return 0.0
            array = np.asarray(poly, dtype=float)
            return 0.5 * abs(float(np.dot(array[:, 0], np.roll(array[:, 1], -1)) - np.dot(array[:, 1], np.roll(array[:, 0], -1))))

        base = [np.array([xmin, ymin], dtype=float), np.array([xmax, ymin], dtype=float), np.array([xmax, ymax], dtype=float), np.array([xmin, ymax], dtype=float)]
        cells = []
        for index, point in enumerate(points):
            polygon = base[:]
            for other_index, other in enumerate(points):
                if index == other_index:
                    continue
                normal = other - point
                offset = (float(other @ other) - float(point @ point)) / 2.0
                polygon = clip_polygon(polygon, normal, offset)
                if not polygon:
                    break
            cells.append({"index": index, "area": _float(polygon_area(polygon)), "vertices": [vertex.tolist() for vertex in polygon]})
        total_area = sum(cell["area"] for cell in cells)
        return {"bbox": [xmin, ymin, xmax, ymax], "cells": cells, "total_area": _float(total_area), "bbox_area": _float((xmax - xmin) * (ymax - ymin))}

    @app.post("/black-scholes-greeks")
    def black_scholes_greeks(request: BlackScholesGreeksRequest) -> dict[str, Any]:
        from scipy.stats import norm

        sqrt_t = math.sqrt(request.time)
        d1 = (math.log(request.spot / request.strike) + (request.rate - request.dividend + 0.5 * request.vol**2) * request.time) / (request.vol * sqrt_t)
        d2 = d1 - request.vol * sqrt_t
        discount_r = math.exp(-request.rate * request.time)
        discount_q = math.exp(-request.dividend * request.time)
        call = request.spot * discount_q * norm.cdf(d1) - request.strike * discount_r * norm.cdf(d2)
        put = request.strike * discount_r * norm.cdf(-d2) - request.spot * discount_q * norm.cdf(-d1)
        pdf_d1 = norm.pdf(d1)
        gamma = discount_q * pdf_d1 / (request.spot * request.vol * sqrt_t)
        vega = request.spot * discount_q * pdf_d1 * sqrt_t
        parity_residual = call - put - (request.spot * discount_q - request.strike * discount_r)
        return {
            "call": _float(call),
            "put": _float(put),
            "delta_call": _float(discount_q * norm.cdf(d1)),
            "delta_put": _float(discount_q * (norm.cdf(d1) - 1.0)),
            "gamma": _float(gamma),
            "vega": _float(vega),
            "put_call_parity_residual": _float(parity_residual),
        }

    @app.post("/cvar-risk")
    def cvar_risk(request: CvarRiskRequest) -> dict[str, Any]:
        losses = np.sort(_finite_vector(request.losses, "losses"))
        var = float(np.quantile(losses, request.alpha, method="lower"))
        tail = losses[losses >= var]
        cvar = float(np.mean(tail))
        return {"alpha": request.alpha, "var": _float(var), "cvar": _float(cvar), "tail_count": int(tail.size), "cvar_ge_var": bool(cvar >= var)}

    @app.post("/reaction-diffusion-1d")
    def reaction_diffusion_1d(request: ReactionDiffusion1dRequest) -> dict[str, Any]:
        if request.nx * request.steps > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="reaction-diffusion job is above the server minute-class bound")
        x = np.linspace(0.0, request.length, request.nx)
        dx = request.length / (request.nx - 1)
        if request.initial == "sin_pi":
            initial = np.sin(math.pi * x / request.length)
        else:
            center = request.length / 2.0
            initial = np.exp(-150.0 * (x - center) ** 2)
        initial[0] = 0.0
        initial[-1] = 0.0

        def rhs(_t: float, values: np.ndarray) -> np.ndarray:
            derivative = np.zeros_like(values)
            laplacian = (values[:-2] - 2.0 * values[1:-1] + values[2:]) / (dx * dx)
            derivative[1:-1] = request.diffusion * laplacian + request.reaction * values[1:-1] * (1.0 - values[1:-1])
            return derivative

        t_eval = np.linspace(0.0, request.t1, min(request.steps + 1, 2048))
        result = solve_ivp(rhs, (0.0, request.t1), initial, t_eval=t_eval, rtol=1e-7, atol=1e-9, method="BDF")
        if not result.success:
            raise HTTPException(status_code=400, detail=f"reaction-diffusion solve failed: {result.message}")
        final = np.asarray(result.y[:, -1], dtype=float)
        if not np.all(np.isfinite(final)):
            raise HTTPException(status_code=400, detail="reaction-diffusion produced non-finite values")
        return {
            "x_sample": x[: min(100_000, x.size)].tolist(),
            "u_final": final[: min(100_000, final.size)].tolist(),
            "boundary_values": [_float(final[0]), _float(final[-1])],
            "max_value": _float(np.max(final)),
            "min_value": _float(np.min(final)),
            "finite": bool(np.all(np.isfinite(final))),
            "sample_truncated": final.size > 100_000,
        }

    @app.post("/sobol-sensitivity")
    def sobol_sensitivity(request: SobolSensitivityRequest) -> dict[str, Any]:
        from scipy.stats import qmc

        bounds = np.asarray(request.bounds, dtype=float)
        if bounds.ndim != 2 or bounds.shape[1] != 2 or np.any(bounds[:, 1] <= bounds[:, 0]):
            raise HTTPException(status_code=400, detail="bounds must be [low, high] pairs")
        dimensions = bounds.shape[0]
        if request.function == "linear_1_2" and dimensions != 2:
            raise HTTPException(status_code=400, detail="linear_1_2 expects exactly two dimensions")
        if request.function == "ishigami" and dimensions != 3:
            raise HTTPException(status_code=400, detail="ishigami expects exactly three dimensions")
        count = 2**request.samples_power
        if count * dimensions > MINUTE_CLASS_SOBOL_ELEMENTS:
            raise HTTPException(status_code=400, detail="Sobol design is above the server minute-class bound")
        sampler_a = qmc.Sobol(d=dimensions, scramble=True, seed=request.seed)
        sampler_b = qmc.Sobol(d=dimensions, scramble=True, seed=None if request.seed is None else request.seed + 1)
        a_unit = sampler_a.random_base2(request.samples_power)
        b_unit = sampler_b.random_base2(request.samples_power)
        lower = bounds[:, 0]
        upper = bounds[:, 1]
        a = lower + a_unit * (upper - lower)
        b = lower + b_unit * (upper - lower)

        def evaluate(values: np.ndarray) -> np.ndarray:
            if request.function == "linear_1_2":
                return values[:, 0] + 2.0 * values[:, 1]
            x = values[:, 0]
            y = values[:, 1]
            z = values[:, 2]
            return np.sin(x) + 7.0 * np.sin(y) ** 2 + 0.1 * (z**4) * np.sin(x)

        y_a = evaluate(a)
        y_b = evaluate(b)
        variance = float(np.var(np.concatenate([y_a, y_b]), ddof=1))
        if variance <= 0:
            raise HTTPException(status_code=400, detail="function variance is zero")
        first_order = []
        for index in range(dimensions):
            mixed = a.copy()
            mixed[:, index] = b[:, index]
            y_mixed = evaluate(mixed)
            estimate = float(np.mean(y_b * (y_mixed - y_a)) / variance)
            first_order.append(max(0.0, min(1.0, estimate)))
        total = sum(first_order)
        normalized = [value / total for value in first_order] if total > 0 else first_order
        return {"samples": count, "dimensions": dimensions, "first_order": first_order, "normalized_first_order": normalized, "variance": _float(variance)}

    @app.post("/global-optimization")
    def global_optimization(request: GlobalOptimizationRequest) -> dict[str, Any]:
        from scipy.optimize import differential_evolution, shgo

        bounds = [(float(low), float(high)) for low, high in request.bounds]
        if any(high <= low for low, high in bounds):
            raise HTTPException(status_code=400, detail="bounds must have high > low")
        started_at = time.monotonic()

        def objective(values: np.ndarray) -> float:
            if request.function == "sphere":
                return float(values @ values)
            if request.function == "rosenbrock":
                return float(np.sum(100.0 * (values[1:] - values[:-1] ** 2) ** 2 + (1.0 - values[:-1]) ** 2))
            n = values.size
            return float(10.0 * n + np.sum(values * values - 10.0 * np.cos(2.0 * math.pi * values)))

        if len(bounds) <= 4:
            shgo_n = max(32, min(128, request.max_iterations // 10))
            shgo_iters = max(1, min(5, request.max_iterations // 64))
            result = shgo(objective, bounds=bounds, n=shgo_n, iters=shgo_iters)
        else:
            def stop_after_budget(_xk: np.ndarray, _convergence: float | None = None) -> bool:
                return time.monotonic() - started_at >= request.time_limit_seconds

            result = differential_evolution(
                objective,
                bounds=bounds,
                seed=request.seed,
                maxiter=request.max_iterations,
                init="sobol",
                popsize=30,
                polish=True,
                tol=1e-9,
                callback=stop_after_budget,
            )
        return {
            "success": bool(result.success or result.fun < 1e-6),
            "message": result.message,
            "best_x": np.asarray(result.x, dtype=float).tolist(),
            "best_value": _float(result.fun),
            "evaluations": int(result.nfev),
            "iterations": int(result.nit),
            "elapsed_seconds": _float(time.monotonic() - started_at),
        }

    @app.post("/viterbi-decode")
    def viterbi_decode(request: ViterbiDecodeRequest) -> dict[str, Any]:
        transition = _normalize_rows(_finite_2d(request.transition, "transition"))
        emission = _normalize_rows(_finite_2d(request.emission, "emission"))
        observations = np.asarray(request.observations, dtype=int)
        n_states = transition.shape[0]
        _expect_matrix_shape(transition, "transition", rows=n_states, columns=n_states)
        _expect_matrix_shape(emission, "emission", rows=n_states)
        if np.any(observations < 0) or np.any(observations >= emission.shape[1]):
            raise HTTPException(status_code=400, detail="observations outside emission alphabet")
        start = _normalize_probability_vector(request.start, "start") if request.start is not None else np.full(n_states, 1.0 / n_states)
        _require_same_length(start.tolist(), n_states, "start")
        if observations.size * n_states > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Viterbi lattice is above the server minute-class bound")
        log_transition = np.log(np.clip(transition, 1e-300, 1.0))
        log_emission = np.log(np.clip(emission, 1e-300, 1.0))
        scores = np.log(np.clip(start, 1e-300, 1.0)) + log_emission[:, observations[0]]
        backpointers = np.zeros((observations.size, n_states), dtype=int)
        for index, observation in enumerate(observations[1:], start=1):
            candidate = scores[:, None] + log_transition
            backpointers[index] = np.argmax(candidate, axis=0)
            scores = np.max(candidate, axis=0) + log_emission[:, observation]
        state = int(np.argmax(scores))
        path = [state]
        for index in range(observations.size - 1, 0, -1):
            state = int(backpointers[index, state])
            path.append(state)
        path.reverse()
        return {
            "path": path[:100_000],
            "path_truncated": len(path) > 100_000,
            "log_probability": _float(np.max(scores)),
            "state_count": n_states,
            "observation_count": int(observations.size),
        }

    @app.post("/kalman-rts-smoother-1d")
    def kalman_rts_smoother_1d(request: KalmanRtsSmoother1dRequest) -> dict[str, Any]:
        measurements = _finite_vector(request.measurements, "measurements")
        transition = np.array([[1.0, request.dt], [0.0, 1.0]], dtype=float)
        observation = np.array([[1.0, 0.0]], dtype=float)
        q = request.process_variance * np.array([[request.dt**4 / 4.0, request.dt**3 / 2.0], [request.dt**3 / 2.0, request.dt**2]], dtype=float)
        r = np.array([[request.measurement_variance]], dtype=float)
        state = np.array([request.initial_position, request.initial_velocity], dtype=float)
        cov = np.eye(2) * 10.0
        predicted_states = []
        predicted_covs = []
        filtered_states = []
        filtered_covs = []
        identity = np.eye(2)
        for value in measurements:
            pred_state = transition @ state
            pred_cov = transition @ cov @ transition.T + q
            residual = np.array([value], dtype=float) - observation @ pred_state
            innovation_cov = observation @ pred_cov @ observation.T + r
            gain = pred_cov @ observation.T @ np.linalg.inv(innovation_cov)
            state = pred_state + (gain @ residual).ravel()
            cov = (identity - gain @ observation) @ pred_cov
            predicted_states.append(pred_state)
            predicted_covs.append(pred_cov)
            filtered_states.append(state.copy())
            filtered_covs.append(cov.copy())
        smoothed_states = [filtered_states[-1].copy()]
        smoothed_covs = [filtered_covs[-1].copy()]
        for index in range(len(measurements) - 2, -1, -1):
            smoother_gain = filtered_covs[index] @ transition.T @ np.linalg.inv(predicted_covs[index + 1])
            smooth_state = filtered_states[index] + smoother_gain @ (smoothed_states[-1] - predicted_states[index + 1])
            smooth_cov = filtered_covs[index] + smoother_gain @ (smoothed_covs[-1] - predicted_covs[index + 1]) @ smoother_gain.T
            smoothed_states.append(smooth_state)
            smoothed_covs.append(smooth_cov)
        smoothed_states.reverse()
        smoothed_covs.reverse()
        filtered_array = np.asarray(filtered_states, dtype=float)
        smoothed_array = np.asarray(smoothed_states, dtype=float)
        return {
            "filtered_final": {"position": _float(filtered_array[-1, 0]), "velocity": _float(filtered_array[-1, 1])},
            "smoothed_final": {"position": _float(smoothed_array[-1, 0]), "velocity": _float(smoothed_array[-1, 1])},
            "smoothed_initial": {"position": _float(smoothed_array[0, 0]), "velocity": _float(smoothed_array[0, 1])},
            "positions": smoothed_array[:, 0].tolist() if smoothed_array.size <= 100_000 else None,
            "positions_sample": _sample_response(smoothed_array[:, 0]),
            "filtered_residual_norm": _float(np.linalg.norm(measurements - filtered_array[:, 0])),
            "smoothed_residual_norm": _float(np.linalg.norm(measurements - smoothed_array[:, 0])),
        }

    @app.post("/dynamic-time-warping")
    def dynamic_time_warping(request: DynamicTimeWarpingRequest) -> dict[str, Any]:
        x = _finite_vector(request.x, "x")
        y = _finite_vector(request.y, "y")
        if x.size * y.size > 25_000_000:
            raise HTTPException(status_code=400, detail="DTW grid is above the server minute-class bound")
        window = request.window if request.window is not None else max(x.size, y.size)
        window = max(window, abs(x.size - y.size))
        cost = np.full((x.size + 1, y.size + 1), math.inf, dtype=float)
        cost[0, 0] = 0.0
        for i in range(1, x.size + 1):
            start = max(1, i - window)
            end = min(y.size, i + window) + 1
            for j in range(start, end):
                distance = abs(x[i - 1] - y[j - 1])
                cost[i, j] = distance + min(cost[i - 1, j], cost[i, j - 1], cost[i - 1, j - 1])
        if not math.isfinite(cost[x.size, y.size]):
            raise HTTPException(status_code=400, detail="DTW window excludes all complete paths")
        i, j = x.size, y.size
        path = []
        while i > 0 and j > 0:
            path.append((i - 1, j - 1))
            step = int(np.argmin([cost[i - 1, j], cost[i, j - 1], cost[i - 1, j - 1]]))
            if step == 0:
                i -= 1
            elif step == 1:
                j -= 1
            else:
                i -= 1
                j -= 1
        path.reverse()
        return {
            "distance": _float(cost[x.size, y.size]),
            "normalized_distance": _float(cost[x.size, y.size] / max(1, len(path))),
            "path": [[int(a), int(b)] for a, b in path[:10_000]],
            "path_length": len(path),
            "path_truncated": len(path) > 10_000,
        }

    @app.post("/chebyshev-approximation")
    def chebyshev_approximation(request: ChebyshevApproximationRequest) -> dict[str, Any]:
        from numpy.polynomial import Chebyshev

        low, high = request.domain
        if high <= low:
            raise HTTPException(status_code=400, detail="domain must have high > low")
        x = np.linspace(low, high, request.samples)
        if request.function == "sin":
            y = np.sin(x)
        elif request.function == "exp":
            y = np.exp(x)
        else:
            y = np.abs(x)
        model = Chebyshev.fit(x, y, deg=request.degree, domain=[low, high])
        predicted = np.asarray(model(x), dtype=float)
        return {
            "degree": request.degree,
            "domain": [low, high],
            "coefficients": np.asarray(model.coef, dtype=float).tolist(),
            "max_abs_error": _float(np.max(np.abs(predicted - y))),
            "rmse": _float(np.sqrt(np.mean((predicted - y) ** 2))),
        }

    @app.post("/spectral-differentiation")
    def spectral_differentiation(request: SpectralDifferentiationRequest) -> dict[str, Any]:
        n = request.nodes
        if n * n > 4_194_304:
            raise HTTPException(status_code=400, detail="spectral differentiation matrix is above the server minute-class bound")
        index = np.arange(n, dtype=float)
        x = np.cos(math.pi * index / (n - 1))
        c = np.ones(n)
        c[0] = 2.0
        c[-1] = 2.0
        c *= (-1.0) ** index
        dx = x[:, None] - x[None, :]
        d_matrix = (c[:, None] / c[None, :]) / (dx + np.eye(n))
        d_matrix -= np.diag(np.sum(d_matrix, axis=1))
        if request.function == "sin_pi":
            values = np.sin(math.pi * x)
            exact = math.pi * np.cos(math.pi * x)
        elif request.function == "cos_pi":
            values = np.cos(math.pi * x)
            exact = -math.pi * np.sin(math.pi * x)
        else:
            values = np.exp(x)
            exact = np.exp(x)
        derivative = d_matrix @ values
        return {
            "nodes": n,
            "max_abs_error": _float(np.max(np.abs(derivative - exact))),
            "x_sample": x[: min(1024, n)].tolist(),
            "derivative_sample": derivative[: min(1024, n)].tolist(),
            "sample_truncated": n > 1024,
        }

    @app.post("/fourier-series")
    def fourier_series(request: FourierSeriesRequest) -> dict[str, Any]:
        t = np.linspace(-math.pi, math.pi, request.samples, endpoint=False)
        if request.function == "sin_plus_cos":
            values = np.sin(t) + np.cos(t)
        elif request.function == "square":
            values = np.where(np.sin(t) >= 0, 1.0, -1.0)
        else:
            values = t / math.pi
        a = []
        b = []
        for harmonic in range(1, request.harmonics + 1):
            a.append(_float((2.0 / request.samples) * np.sum(values * np.cos(harmonic * t))))
            b.append(_float((2.0 / request.samples) * np.sum(values * np.sin(harmonic * t))))
        a0 = _float((2.0 / request.samples) * np.sum(values))
        return {"a0": a0, "a": a, "b": b, "harmonics": request.harmonics}

    @app.post("/robust-regression-huber")
    def robust_regression_huber(request: RobustRegressionRequest) -> dict[str, Any]:
        from sklearn.linear_model import HuberRegressor

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        if x.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Huber regression design is above the server minute-class bound")
        model = HuberRegressor(epsilon=request.epsilon, max_iter=1000).fit(x, y)
        predicted = np.asarray(model.predict(x), dtype=float)
        return {
            "intercept": _float(model.intercept_),
            "coefficients": np.asarray(model.coef_, dtype=float).tolist(),
            "outlier_count": int(np.sum(model.outliers_)),
            "residual_norm": _float(np.linalg.norm(y - predicted)),
        }

    @app.post("/theil-sen-regression")
    def theil_sen_regression(request: TheilSenRegressionRequest) -> dict[str, Any]:
        from sklearn.linear_model import TheilSenRegressor

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        if x.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Theil-Sen regression design is above the server minute-class bound")
        model = TheilSenRegressor(random_state=request.seed, max_iter=1000).fit(x, y)
        predicted = np.asarray(model.predict(x), dtype=float)
        return {"intercept": _float(model.intercept_), "coefficients": np.asarray(model.coef_, dtype=float).tolist(), "residual_norm": _float(np.linalg.norm(y - predicted))}

    @app.post("/propensity-score-matching")
    def propensity_score_matching(request: PropensityScoreMatchingRequest) -> dict[str, Any]:
        from sklearn.linear_model import LogisticRegression
        from sklearn.neighbors import NearestNeighbors

        treatment = np.asarray(request.treatment, dtype=int)
        outcome = _finite_vector(request.outcome, "outcome")
        covariates = _finite_2d(request.covariates, "covariates")
        _require_same_length(request.outcome, treatment.size, "outcome")
        _expect_matrix_shape(covariates, "covariates", rows=treatment.size)
        if set(treatment.tolist()) != {0, 1}:
            raise HTTPException(status_code=400, detail="treatment must contain both 0 and 1")
        model = LogisticRegression(max_iter=10_000).fit(covariates, treatment)
        scores = np.asarray(model.predict_proba(covariates)[:, 1], dtype=float)
        treated = np.where(treatment == 1)[0]
        control_idx = np.where(treatment == 0)[0]
        matcher = NearestNeighbors(n_neighbors=1).fit(scores[control_idx, None])
        distances, indices = matcher.kneighbors(scores[treated, None])
        matched_control = control_idx[indices[:, 0]]
        effects = outcome[treated] - outcome[matched_control]
        return {
            "att": _float(np.mean(effects)),
            "treated_count": int(treated.size),
            "control_count": int(control_idx.size),
            "mean_match_distance": _float(np.mean(distances)),
            "propensity_sample": scores[: min(1024, scores.size)].tolist(),
        }

    @app.post("/difference-in-differences")
    def difference_in_differences(request: DifferenceInDifferencesRequest) -> dict[str, Any]:
        treated_pre = _finite_vector(request.treated_pre, "treated_pre")
        treated_post = _finite_vector(request.treated_post, "treated_post")
        control_pre = _finite_vector(request.control_pre, "control_pre")
        control_post = _finite_vector(request.control_post, "control_post")
        treated_delta = float(np.mean(treated_post) - np.mean(treated_pre))
        control_delta = float(np.mean(control_post) - np.mean(control_pre))
        effect = treated_delta - control_delta
        return {"treated_delta": _float(treated_delta), "control_delta": _float(control_delta), "effect": _float(effect)}

    @app.post("/two-stage-least-squares")
    def two_stage_least_squares(request: TwoStageLeastSquaresRequest) -> dict[str, Any]:
        y = _finite_vector(request.y, "y")
        x_endog = _finite_vector(request.x_endog, "x_endog")
        instruments = _finite_2d(request.instruments, "instruments")
        _require_same_length(request.x_endog, y.size, "x_endog")
        _expect_matrix_shape(instruments, "instruments", rows=y.size)
        controls = _finite_2d(request.controls, "controls") if request.controls else np.empty((y.size, 0), dtype=float)
        _expect_matrix_shape(controls, "controls", rows=y.size)
        z = np.column_stack([np.ones(y.size), instruments, controls])
        first_stage_coefficients, *_ = np.linalg.lstsq(z, x_endog, rcond=None)
        x_hat = z @ first_stage_coefficients
        second_design = np.column_stack([np.ones(y.size), x_hat, controls])
        second_stage_coefficients, *_ = np.linalg.lstsq(second_design, y, rcond=None)
        residual = y - second_design @ second_stage_coefficients
        return {
            "coefficient_names": ["intercept", "x_endog_hat"] + [f"control_{index}" for index in range(controls.shape[1])],
            "coefficients": second_stage_coefficients.tolist(),
            "first_stage_r2": _float(1.0 - np.sum((x_endog - x_hat) ** 2) / max(np.sum((x_endog - np.mean(x_endog)) ** 2), 1e-300)),
            "residual_norm": _float(np.linalg.norm(residual)),
        }

    @app.post("/spectral-graph-partition")
    def spectral_graph_partition(request: SpectralGraphPartitionRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        if graph.number_of_nodes() < 2:
            raise HTTPException(status_code=400, detail="graph needs at least two nodes")
        if graph.number_of_nodes() > 10_000:
            raise HTTPException(status_code=400, detail="spectral graph partition is above the server minute-class dense eigensolver bound")
        nodes = sorted(graph.nodes())
        laplacian = nx.laplacian_matrix(graph, nodelist=nodes, weight="weight").toarray().astype(float)
        eigenvalues, eigenvectors = np.linalg.eigh(laplacian)
        fiedler = eigenvectors[:, 1] if eigenvectors.shape[1] > 1 else eigenvectors[:, 0]
        threshold = float(np.median(fiedler))
        left = [node for node, value in zip(nodes, fiedler) if value <= threshold]
        right = [node for node, value in zip(nodes, fiedler) if value > threshold]
        cut_weight = sum(float(data.get("weight", 1.0)) for source, target, data in graph.edges(data=True) if (source in left) != (target in left))
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "algebraic_connectivity": _float(eigenvalues[1] if len(eigenvalues) > 1 else 0.0),
            "left": left,
            "right": right,
            "cut_weight": _float(cut_weight),
            "fiedler_sample": fiedler[: min(1024, fiedler.size)].tolist(),
        }

    @app.post("/matrix-completion-low-rank")
    def matrix_completion_low_rank(request: MatrixCompletionLowRankRequest) -> dict[str, Any]:
        if request.rows * request.cols > 10_000_000:
            raise HTTPException(status_code=400, detail="matrix completion grid is above the server minute-class bound")
        if request.rank > min(request.rows, request.cols):
            raise HTTPException(status_code=400, detail="rank cannot exceed matrix dimensions")
        observed = {}
        for item in request.observations:
            if item.row >= request.rows or item.col >= request.cols:
                raise HTTPException(status_code=400, detail="observation index outside matrix")
            observed[(item.row, item.col)] = float(item.value)
        rng = np.random.default_rng(request.seed)
        u = rng.normal(0.0, 0.1, size=(request.rows, request.rank))
        v = rng.normal(0.0, 0.1, size=(request.cols, request.rank))
        by_row: dict[int, list[tuple[int, float]]] = {}
        by_col: dict[int, list[tuple[int, float]]] = {}
        for (row, col), value in observed.items():
            by_row.setdefault(row, []).append((col, value))
            by_col.setdefault(col, []).append((row, value))
        ridge = request.regularization * np.eye(request.rank)
        for _ in range(request.iterations):
            for row, entries in by_row.items():
                factors = np.asarray([v[col] for col, _value in entries], dtype=float)
                values = np.asarray([value for _col, value in entries], dtype=float)
                u[row] = np.linalg.solve(factors.T @ factors + ridge, factors.T @ values)
            for col, entries in by_col.items():
                factors = np.asarray([u[row] for row, _value in entries], dtype=float)
                values = np.asarray([value for _row, value in entries], dtype=float)
                v[col] = np.linalg.solve(factors.T @ factors + ridge, factors.T @ values)
        completed = u @ v.T
        residuals = [completed[row, col] - value for (row, col), value in observed.items()]
        return {
            "shape": [request.rows, request.cols],
            "rank": request.rank,
            "observed_rmse": _float(np.sqrt(np.mean(np.square(residuals)))),
            "matrix": completed.tolist() if completed.size <= 100_000 else None,
            "matrix_sample": _sample_response(completed),
        }

    @app.post("/lie-bracket-2d")
    def lie_bracket_2d(request: LieBracket2dRequest) -> dict[str, Any]:
        def field(name: str, point: np.ndarray) -> np.ndarray:
            x, y = point
            if name == "rotation":
                return np.array([-y, x], dtype=float)
            if name == "radial":
                return np.array([x, y], dtype=float)
            if name == "shear_x":
                return np.array([y, 0.0], dtype=float)
            return np.array([1.0, 0.0], dtype=float)

        point = np.asarray(request.point, dtype=float)

        def jacobian(name: str) -> np.ndarray:
            result = np.zeros((2, 2), dtype=float)
            for axis in range(2):
                delta = np.zeros(2, dtype=float)
                delta[axis] = request.step
                result[:, axis] = (field(name, point + delta) - field(name, point - delta)) / (2.0 * request.step)
            return result

        f_value = field(request.f, point)
        g_value = field(request.g, point)
        bracket = jacobian(request.g) @ f_value - jacobian(request.f) @ g_value
        return {"f": f_value.tolist(), "g": g_value.tolist(), "bracket": bracket.tolist(), "norm": _float(np.linalg.norm(bracket))}

    @app.post("/discrete-riccati-solve")
    def discrete_riccati_solve(request: DiscreteRiccatiSolveRequest) -> dict[str, Any]:
        from scipy.linalg import solve_discrete_are

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        q_matrix = _finite_2d(request.q, "q")
        r_matrix = _finite_2d(request.r, "r")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(q_matrix, "q", rows=n, columns=n)
        _expect_matrix_shape(r_matrix, "r", rows=b_matrix.shape[1], columns=b_matrix.shape[1])
        solution = np.asarray(solve_discrete_are(a_matrix, b_matrix, q_matrix, r_matrix), dtype=float)
        gain = np.linalg.solve(b_matrix.T @ solution @ b_matrix + r_matrix, b_matrix.T @ solution @ a_matrix)
        residual = a_matrix.T @ solution @ a_matrix - solution - a_matrix.T @ solution @ b_matrix @ gain + q_matrix
        eigenvalues = np.linalg.eigvals(a_matrix - b_matrix @ gain)
        return {
            "p": solution.tolist() if solution.size <= 100_000 else None,
            "gain": gain.tolist(),
            "closed_loop_eigenvalues": _complex_response(eigenvalues),
            "residual_norm": _float(np.linalg.norm(residual)),
            "is_psd": bool(np.min(np.linalg.eigvalsh((solution + solution.T) / 2.0)) >= -1e-9),
        }

    @app.post("/autodiff-jvp-vjp")
    def autodiff_jvp_vjp(request: AutodiffJvpVjpRequest) -> dict[str, Any]:
        import jax
        import jax.numpy as jnp

        point = _finite_vector(request.point, "point")
        direction = _finite_vector(request.direction, "direction")
        _require_same_length(request.direction, point.size, "direction")
        if request.function == "rosenbrock" and point.size < 2:
            raise HTTPException(status_code=400, detail="rosenbrock requires at least two dimensions")

        def function(vector):
            if request.function == "square_sum":
                return jnp.sum(vector * vector)
            if request.function == "rosenbrock":
                return jnp.sum(100.0 * (vector[1:] - vector[:-1] * vector[:-1]) ** 2 + (1.0 - vector[:-1]) ** 2)
            return jnp.sin(vector)

        x = jnp.asarray(point, dtype=jnp.float32)
        v = jnp.asarray(direction, dtype=jnp.float32)
        value, jvp_value = jax.jvp(function, (x,), (v,))
        value_for_vjp, pullback = jax.vjp(function, x)
        output = np.asarray(value_for_vjp)
        if output.ndim == 0:
            cotangent = jnp.asarray(1.0 if request.cotangent is None else request.cotangent[0], dtype=jnp.float32)
        else:
            cotangent_values = direction if request.cotangent is None else _finite_vector(request.cotangent, "cotangent")
            if np.asarray(cotangent_values).size != output.size:
                raise HTTPException(status_code=400, detail="cotangent length must match vector output")
            cotangent = jnp.asarray(cotangent_values, dtype=jnp.float32)
        (vjp_value,) = pullback(cotangent)
        return {
            "function": request.function,
            "input_dimension": int(point.size),
            "value": _sample_response(np.asarray(value)),
            "jvp": _sample_response(np.asarray(jvp_value)),
            "vjp": _sample_response(np.asarray(vjp_value)),
        }

    @app.post("/neural-tangent-kernel")
    def neural_tangent_kernel(request: NeuralTangentKernelRequest) -> dict[str, Any]:
        samples = _finite_2d(request.samples, "samples")
        n, dimensions = samples.shape
        feature_count = request.hidden_units * (dimensions + 2)
        if n * feature_count > 20_000_000 or n * n > 25_000_000:
            raise HTTPException(status_code=400, detail="NTK feature matrix is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)
        scale = math.sqrt(max(dimensions, 1))
        weights = rng.normal(0.0, 1.0 / scale, size=(request.hidden_units, dimensions))
        bias = rng.normal(0.0, 0.1, size=request.hidden_units)
        output_weights = rng.normal(0.0, 1.0, size=request.hidden_units)
        activations = np.tanh(samples @ weights.T + bias)
        derivative = 1.0 - activations * activations
        hidden_scale = math.sqrt(request.hidden_units)
        grad_output_weights = activations / hidden_scale
        grad_bias = derivative * output_weights[None, :] / hidden_scale
        grad_weights = grad_bias[:, :, None] * samples[:, None, :]
        features = np.concatenate([grad_output_weights, grad_bias, grad_weights.reshape(n, -1)], axis=1)
        kernel = features @ features.T
        kernel = (kernel + kernel.T) / 2.0
        eigenvalues = np.linalg.eigvalsh(kernel)
        return {
            "sample_count": int(n),
            "dimensions": int(dimensions),
            "hidden_units": request.hidden_units,
            "feature_count": int(feature_count),
            "kernel": kernel.tolist() if kernel.size <= 100_000 else None,
            "kernel_sample": _sample_response(kernel),
            "eigenvalues": eigenvalues.tolist() if eigenvalues.size <= 100_000 else None,
            "min_eigenvalue": _float(np.min(eigenvalues)),
            "symmetry_error": _float(np.linalg.norm(kernel - kernel.T)),
        }

    @app.post("/ode-parameter-sensitivity")
    def ode_parameter_sensitivity(request: OdeParameterSensitivityRequest) -> dict[str, Any]:
        def rhs(_t: float, state: np.ndarray) -> list[float]:
            value, sensitivity = state
            if request.model == "exponential":
                return [request.parameter * value, value + request.parameter * sensitivity]
            growth = request.parameter * value * (1.0 - value / request.carrying_capacity)
            sensitivity_rhs = value * (1.0 - value / request.carrying_capacity) + request.parameter * sensitivity * (1.0 - 2.0 * value / request.carrying_capacity)
            return [growth, sensitivity_rhs]

        t_eval = np.linspace(0.0, request.t1, request.steps)
        result = solve_ivp(rhs, (0.0, request.t1), [request.initial, 0.0], t_eval=t_eval, rtol=1e-8, atol=1e-10)
        if not result.success:
            raise HTTPException(status_code=400, detail=f"sensitivity solve failed: {result.message}")
        values = np.asarray(result.y[0], dtype=float)
        sensitivities = np.asarray(result.y[1], dtype=float)
        response = {
            "model": request.model,
            "parameter": request.parameter,
            "final_value": _float(values[-1]),
            "final_sensitivity": _float(sensitivities[-1]),
            "sample": [{"t": _float(t), "value": _float(value), "sensitivity": _float(sens)} for t, value, sens in zip(t_eval[: min(512, t_eval.size)], values[: min(512, values.size)], sensitivities[: min(512, sensitivities.size)])],
            "sample_truncated": t_eval.size > 512,
        }
        if request.model == "exponential":
            analytic = request.t1 * request.initial * math.exp(request.parameter * request.t1)
            response["analytic_final_sensitivity"] = _float(analytic)
            response["analytic_error"] = _float(abs(sensitivities[-1] - analytic))
        return response

    @app.post("/extended-kalman-filter")
    def extended_kalman_filter(request: ExtendedKalmanFilterRequest) -> dict[str, Any]:
        measurements = _finite_vector(request.measurements, "measurements")
        if np.any(measurements < 0):
            raise HTTPException(status_code=400, detail="square-measurement EKF requires non-negative measurements")
        state = float(request.initial_state)
        variance = float(request.initial_variance)
        estimates = []
        for measurement in measurements:
            variance += request.process_variance
            predicted_measurement = state * state
            h_jacobian = 2.0 * state
            innovation_variance = h_jacobian * variance * h_jacobian + request.measurement_variance
            if innovation_variance <= 0:
                raise HTTPException(status_code=400, detail="EKF innovation variance became non-positive")
            gain = variance * h_jacobian / innovation_variance
            innovation = float(measurement) - predicted_measurement
            state = state + gain * innovation
            variance = max((1.0 - gain * h_jacobian) * variance, 0.0)
            estimates.append({"measurement": _float(measurement), "state": _float(state), "variance": _float(variance), "innovation": _float(innovation)})
        return {
            "model": "random_walk_square_measurement",
            "final_state": _float(state),
            "final_variance": _float(variance),
            "estimates": estimates[: min(100_000, len(estimates))],
            "estimates_truncated": len(estimates) > 100_000,
        }

    @app.post("/relative-orbit-cw")
    def relative_orbit_cw(request: RelativeOrbitCwRequest) -> dict[str, Any]:
        state0 = _finite_vector(request.state0, "state0")
        n = request.mean_motion

        def propagate(t: float) -> np.ndarray:
            x0, y0, z0, xd0, yd0, zd0 = state0
            nt = n * t
            c = math.cos(nt)
            s = math.sin(nt)
            return np.array(
                [
                    (4.0 - 3.0 * c) * x0 + s * xd0 / n + 2.0 * (1.0 - c) * yd0 / n,
                    6.0 * (s - nt) * x0 + y0 - 2.0 * (1.0 - c) * xd0 / n + (4.0 * s - 3.0 * nt) * yd0 / n,
                    c * z0 + s * zd0 / n,
                    3.0 * n * s * x0 + c * xd0 + 2.0 * s * yd0,
                    6.0 * n * (c - 1.0) * x0 - 2.0 * s * xd0 + (4.0 * c - 3.0) * yd0,
                    -n * s * z0 + c * zd0,
                ],
                dtype=float,
            )

        times = np.linspace(0.0, request.t1, request.steps)
        trajectory = np.asarray([propagate(float(t)) for t in times], dtype=float)
        return {
            "model": "clohessy_wiltshire_linearized_relative_orbit",
            "mean_motion": n,
            "final_state": trajectory[-1].tolist(),
            "max_radius": _float(np.max(np.linalg.norm(trajectory[:, :3], axis=1))),
            "trajectory": trajectory.tolist() if trajectory.size <= 100_000 else None,
            "trajectory_sample": _sample_response(trajectory),
        }

    @app.post("/wahba-attitude-determination")
    def wahba_attitude_determination(request: WahbaAttitudeDeterminationRequest) -> dict[str, Any]:
        reference = _finite_2d(request.reference_vectors, "reference_vectors")
        body = _finite_2d(request.body_vectors, "body_vectors")
        if reference.shape != body.shape or reference.shape[1] != 3:
            raise HTTPException(status_code=400, detail="reference and body vectors must have matching Nx3 shape")
        if reference.shape[0] * reference.shape[1] > 1_000_000:
            raise HTTPException(status_code=400, detail="Wahba vector set is above the server minute-class bound")
        reference_norm = np.linalg.norm(reference, axis=1)
        body_norm = np.linalg.norm(body, axis=1)
        if np.any(reference_norm <= 0) or np.any(body_norm <= 0):
            raise HTTPException(status_code=400, detail="attitude vectors must be non-zero")
        reference_unit = reference / reference_norm[:, None]
        body_unit = body / body_norm[:, None]
        weights = None if request.weights is None else _finite_vector(request.weights, "weights")
        if weights is not None:
            _require_same_length(request.weights, reference.shape[0], "weights")
        rotation, rssd = Rotation.align_vectors(reference_unit, body_unit, weights=weights)
        matrix = rotation.as_matrix()
        residual = reference_unit - rotation.apply(body_unit)
        return {
            "rotation_matrix": matrix.tolist(),
            "quaternion_xyzw": rotation.as_quat().tolist(),
            "determinant": _float(np.linalg.det(matrix)),
            "rssd": _float(rssd),
            "rms_residual": _float(np.sqrt(np.mean(np.sum(residual * residual, axis=1)))),
        }

    @app.post("/dmd-modes")
    def dmd_modes(request: DmdModesRequest) -> dict[str, Any]:
        snapshots = _finite_2d(request.snapshots, "snapshots")
        if snapshots.size > 20_000_000:
            raise HTTPException(status_code=400, detail="DMD snapshots are above the server minute-class bound")
        x_matrix = snapshots[:-1].T
        y_matrix = snapshots[1:].T
        u_matrix, singular_values, vt_matrix = np.linalg.svd(x_matrix, full_matrices=False)
        rank = request.rank or int(np.sum(singular_values > singular_values[0] * 1e-12))
        rank = max(1, min(rank, singular_values.size))
        u_r = u_matrix[:, :rank]
        s_r = singular_values[:rank]
        vt_r = vt_matrix[:rank, :]
        a_tilde = u_r.T @ y_matrix @ vt_r.T @ np.diag(1.0 / s_r)
        eigenvalues, eigenvectors = np.linalg.eig(a_tilde)
        modes = y_matrix @ vt_r.T @ np.diag(1.0 / s_r) @ eigenvectors
        return {
            "rank": int(rank),
            "singular_values": singular_values.tolist(),
            "eigenvalues": _complex_response(eigenvalues),
            "modes_complex_sample": _complex_response(modes.ravel()[: min(1024, modes.size)]),
            "modes_shape": list(modes.shape),
        }

    @app.post("/second-order-cone-program")
    def second_order_cone_program(request: SecondOrderConeProgramRequest) -> dict[str, Any]:
        import cvxpy as cp

        objective = _finite_vector(request.objective, "objective")
        n = objective.size
        constraints = []
        if request.equalities:
            equalities = _finite_2d(request.equalities, "equalities")
            rhs = _finite_vector(request.rhs, "rhs")
            _expect_matrix_shape(equalities, "equalities", columns=n)
            _require_same_length(request.rhs, equalities.shape[0], "rhs")
            if equalities.size > 20_000_000:
                raise HTTPException(status_code=400, detail="SOCP equality matrix is above the server minute-class bound")
        elif request.rhs:
            raise HTTPException(status_code=400, detail="rhs requires equalities")
        else:
            equalities = None
            rhs = None
        variable = cp.Variable(n)
        constraints.append(cp.norm(variable, 2) <= request.norm_bound)
        if equalities is not None and rhs is not None:
            constraints.append(equalities @ variable == rhs)
        problem = cp.Problem(cp.Minimize(objective @ variable), constraints)
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or variable.value is None:
            raise HTTPException(status_code=400, detail=f"SOCP solve failed: {problem.status}")
        solution = np.asarray(variable.value, dtype=float)
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "norm": _float(np.linalg.norm(solution)),
            "norm_bound": request.norm_bound,
        }

    @app.post("/gmres-solve")
    def gmres_solve(request: GmresSolveRequest) -> dict[str, Any]:
        from scipy.sparse import csr_matrix
        from scipy.sparse.linalg import gmres

        matrix = _as_square_matrix(request.matrix, vector_len=len(request.vector))
        vector = _finite_vector(request.vector, "vector")
        if matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="GMRES matrix is above the server minute-class bound")
        iterations = 0

        def callback(_residual: float) -> None:
            nonlocal iterations
            iterations += 1

        solution, info = gmres(csr_matrix(matrix), vector, rtol=request.rtol, atol=request.atol, restart=request.restart, maxiter=request.maxiter, callback=callback, callback_type="pr_norm")
        residual = matrix @ solution - vector
        return {
            "info": int(info),
            "converged": int(info) == 0,
            "iterations": int(iterations),
            "solution": np.asarray(solution, dtype=float).tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(residual)),
        }

    @app.post("/matrix-functions")
    def matrix_functions(request: MatrixFunctionsRequest) -> dict[str, Any]:
        from scipy.linalg import fractional_matrix_power, logm, sqrtm

        matrix = _as_square_matrix(request.matrix)
        if matrix.size > 4_194_304:
            raise HTTPException(status_code=400, detail="matrix function payload is above the server minute-class bound")
        if request.function == "sqrt":
            result = np.asarray(sqrtm(matrix), dtype=complex)
            reconstruction = result @ result
        elif request.function == "log":
            result = np.asarray(logm(matrix), dtype=complex)
            reconstruction = expm(result)
        else:
            result = np.asarray(fractional_matrix_power(matrix, request.power), dtype=complex)
            reconstruction = np.asarray(fractional_matrix_power(result, 1.0 / request.power), dtype=complex) if abs(request.power) > 1e-12 else np.eye(matrix.shape[0], dtype=complex)
        imag_norm = np.linalg.norm(np.imag(result))
        reconstruction_error = np.linalg.norm(reconstruction - matrix)
        real_result = np.real(result)
        return {
            "function": request.function,
            "power": request.power,
            "shape": list(matrix.shape),
            "result_real": real_result.tolist() if imag_norm < 1e-8 and real_result.size <= 100_000 else None,
            "result_real_sample": _sample_response(real_result),
            "result_complex_sample": _complex_response(result.ravel()[: min(1024, result.size)]),
            "imag_norm": _float(imag_norm),
            "reconstruction_error": _float(reconstruction_error),
        }

    @app.post("/multitaper-psd")
    def multitaper_psd(request: MultitaperPsdRequest) -> dict[str, Any]:
        from scipy.signal.windows import dpss

        samples = _finite_vector(request.samples, "samples")
        samples = samples - np.mean(samples)
        taper_count = min(request.tapers, samples.size)
        if samples.size * taper_count > 60_000_000:
            raise HTTPException(status_code=400, detail="multitaper payload is above the server minute-class bound")
        tapers = dpss(samples.size, request.time_bandwidth, Kmax=taper_count, sym=False)
        spectra = rfft(tapers * samples[None, :], axis=1)
        taper_energy = np.sum(tapers * tapers, axis=1)
        psd_by_taper = (np.abs(spectra) ** 2) / (request.sample_rate * taper_energy[:, None])
        psd = np.mean(psd_by_taper, axis=0)
        frequencies = rfftfreq(samples.size, d=1.0 / request.sample_rate)
        peak_index = int(np.argmax(psd[1:]) + 1) if psd.size > 1 else 0
        return {
            "sample_count": int(samples.size),
            "tapers": int(taper_count),
            "time_bandwidth": request.time_bandwidth,
            "peak_frequency": _float(frequencies[peak_index]),
            "peak_power": _float(psd[peak_index]),
            "frequencies": frequencies[: min(100_000, frequencies.size)].tolist(),
            "psd": psd[: min(100_000, psd.size)].tolist(),
            "truncated": frequencies.size > 100_000,
        }

    @app.post("/change-point-cusum")
    def change_point_cusum(request: ChangePointCusumRequest) -> dict[str, Any]:
        series = _finite_vector(request.series, "series")
        n = series.size
        if 2 * request.min_segment >= n:
            raise HTTPException(status_code=400, detail="min_segment leaves no valid split")
        prefix = np.concatenate([[0.0], np.cumsum(series)])
        splits = np.arange(request.min_segment, n - request.min_segment + 1)
        left_counts = splits
        right_counts = n - splits
        left_means = prefix[splits] / left_counts
        right_means = (prefix[n] - prefix[splits]) / right_counts
        scores = np.abs(left_means - right_means) * np.sqrt(left_counts * right_counts / n)
        best = int(np.argmax(scores))
        change_index = int(splits[best])
        return {
            "change_index": change_index,
            "score": _float(scores[best]),
            "left_mean": _float(left_means[best]),
            "right_mean": _float(right_means[best]),
            "scores_sample": _sample_response(scores),
        }

    @app.post("/multiple-testing-fdr")
    def multiple_testing_fdr(request: MultipleTestingFdrRequest) -> dict[str, Any]:
        from statsmodels.stats.multitest import multipletests

        p_values = _finite_vector(request.p_values, "p_values")
        if np.any((p_values < 0.0) | (p_values > 1.0)):
            raise HTTPException(status_code=400, detail="p-values must be in [0, 1]")
        reject, adjusted, _alpha_sidak, alpha_bonf = multipletests(p_values, alpha=request.alpha, method=request.method)
        return {
            "method": request.method,
            "alpha": request.alpha,
            "alpha_bonferroni": _float(alpha_bonf),
            "reject": reject.astype(bool).tolist() if reject.size <= 100_000 else None,
            "reject_count": int(np.sum(reject)),
            "adjusted_p_values": adjusted.tolist() if adjusted.size <= 100_000 else None,
            "adjusted_sample": _sample_response(adjusted),
        }

    @app.post("/causal-ate-aipw")
    def causal_ate_aipw(request: CausalAipwRequest) -> dict[str, Any]:
        from sklearn.linear_model import LogisticRegression

        treatment = np.asarray(request.treatment, dtype=int)
        outcome = _finite_vector(request.outcome, "outcome")
        covariates = _finite_2d(request.covariates, "covariates")
        _require_same_length(request.outcome, treatment.size, "outcome")
        _expect_matrix_shape(covariates, "covariates", rows=treatment.size)
        if not set(np.unique(treatment)).issubset({0, 1}) or np.unique(treatment).size != 2:
            raise HTTPException(status_code=400, detail="treatment must contain both 0 and 1")
        if covariates.size > 20_000_000:
            raise HTTPException(status_code=400, detail="AIPW covariates are above the server minute-class bound")
        propensity_model = LogisticRegression(max_iter=1000).fit(covariates, treatment)
        propensity = np.clip(propensity_model.predict_proba(covariates)[:, 1], request.clip, 1.0 - request.clip)
        model0 = LinearRegression().fit(covariates[treatment == 0], outcome[treatment == 0])
        model1 = LinearRegression().fit(covariates[treatment == 1], outcome[treatment == 1])
        mu0 = np.asarray(model0.predict(covariates), dtype=float)
        mu1 = np.asarray(model1.predict(covariates), dtype=float)
        aipw_scores = mu1 - mu0 + treatment * (outcome - mu1) / propensity - (1 - treatment) * (outcome - mu0) / (1.0 - propensity)
        return {
            "ate": _float(np.mean(aipw_scores)),
            "score_std": _float(np.std(aipw_scores, ddof=1)) if aipw_scores.size > 1 else 0.0,
            "propensity_min": _float(np.min(propensity)),
            "propensity_max": _float(np.max(propensity)),
            "scores_sample": _sample_response(aipw_scores),
        }

    @app.post("/hankel-singular-values")
    def hankel_singular_values(request: HankelSingularValuesRequest) -> dict[str, Any]:
        from scipy.linalg import solve_continuous_lyapunov

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(c_matrix, "c", columns=n)
        if a_matrix.size + b_matrix.size + c_matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Hankel singular value system is above the server minute-class bound")
        poles = np.linalg.eigvals(a_matrix)
        if np.max(np.real(poles)) >= 0:
            raise HTTPException(status_code=400, detail="continuous-time system must be stable")
        controllability = solve_continuous_lyapunov(a_matrix, -(b_matrix @ b_matrix.T))
        observability = solve_continuous_lyapunov(a_matrix.T, -(c_matrix.T @ c_matrix))
        product = controllability @ observability
        hsv = np.sqrt(np.maximum(np.real(np.linalg.eigvals(product)), 0.0))
        hsv = np.sort(hsv)[::-1]
        return {
            "hankel_singular_values": hsv.tolist(),
            "poles": _complex_response(poles),
            "controllability_gramian": controllability.tolist() if controllability.size <= 100_000 else None,
            "observability_gramian": observability.tolist() if observability.size <= 100_000 else None,
            "gramian_psd": bool(np.min(np.linalg.eigvalsh((controllability + controllability.T) / 2.0)) >= -1e-9 and np.min(np.linalg.eigvalsh((observability + observability.T) / 2.0)) >= -1e-9),
        }

    @app.post("/graphical-lasso-precision")
    def graphical_lasso_precision(request: GraphicalLassoPrecisionRequest) -> dict[str, Any]:
        from sklearn.covariance import GraphicalLasso

        samples = _finite_2d(request.samples, "samples")
        if samples.shape[0] <= samples.shape[1]:
            raise HTTPException(status_code=400, detail="graphical lasso needs more samples than dimensions")
        if samples.size > 20_000_000:
            raise HTTPException(status_code=400, detail="graphical lasso samples are above the server minute-class bound")
        try:
            model = GraphicalLasso(alpha=request.alpha, max_iter=request.max_iter).fit(samples)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"graphical lasso failed: {exc}") from exc
        covariance = np.asarray(model.covariance_, dtype=float)
        precision = np.asarray(model.precision_, dtype=float)
        offdiag = precision.copy()
        np.fill_diagonal(offdiag, 0.0)
        return {
            "sample_count": int(samples.shape[0]),
            "dimensions": int(samples.shape[1]),
            "alpha": request.alpha,
            "iterations": int(model.n_iter_),
            "covariance": covariance.tolist() if covariance.size <= 100_000 else None,
            "precision": precision.tolist() if precision.size <= 100_000 else None,
            "precision_sample": _sample_response(precision),
            "nonzero_offdiag": int(np.sum(np.abs(offdiag) > 1e-9)),
            "precision_psd": bool(np.min(np.linalg.eigvalsh((precision + precision.T) / 2.0)) > 0.0),
        }

    @app.post("/sparse-lsmr-least-squares")
    def sparse_lsmr_least_squares(request: SparseLsmrLeastSquaresRequest) -> dict[str, Any]:
        from scipy.sparse import csr_matrix
        from scipy.sparse.linalg import lsmr

        matrix = _finite_2d(request.matrix, "matrix")
        vector = _finite_vector(request.vector, "vector")
        _expect_matrix_shape(matrix, "matrix", rows=vector.size)
        if matrix.size > 20_000_000:
            raise HTTPException(status_code=400, detail="LSMR matrix is above the server minute-class bound")
        solution, istop, iterations, normr, normar, norma, conda, normx = lsmr(
            csr_matrix(matrix),
            vector,
            damp=request.damp,
            atol=request.atol,
            btol=request.btol,
            maxiter=request.maxiter,
        )
        residual = matrix @ solution - vector
        return {
            "istop": int(istop),
            "iterations": int(iterations),
            "solution": np.asarray(solution, dtype=float).tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(residual)),
            "normr": _float(normr),
            "normar": _float(normar),
            "matrix_norm_estimate": _float(norma),
            "condition_estimate": _float(conda),
            "solution_norm": _float(normx),
        }

    @app.post("/bayesian-optimization-acquisition")
    def bayesian_optimization_acquisition(request: BayesianOptimizationAcquisitionRequest) -> dict[str, Any]:
        from scipy.stats import norm
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel

        observed_x = _finite_2d(request.observed_x, "observed_x")
        observed_y = _finite_vector(request.observed_y, "observed_y")
        candidates = _finite_2d(request.candidates, "candidates")
        _expect_matrix_shape(observed_x, "observed_x", rows=observed_y.size)
        _expect_matrix_shape(candidates, "candidates", columns=observed_x.shape[1])
        if observed_x.size + candidates.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Bayesian optimization design is above the server minute-class bound")
        kernel = ConstantKernel(1.0, constant_value_bounds="fixed") * Matern(length_scale=np.ones(observed_x.shape[1]), nu=2.5) + WhiteKernel(noise_level=1e-8, noise_level_bounds="fixed")
        model = GaussianProcessRegressor(kernel=kernel, normalize_y=True, alpha=1e-10, optimizer=None).fit(observed_x, observed_y)
        mean, std = model.predict(candidates, return_std=True)
        best = float(np.max(observed_y))
        safe_std = np.maximum(std, 1e-12)
        improvement = mean - best - request.xi
        z = improvement / safe_std
        if request.kind == "expected_improvement":
            acquisition = improvement * norm.cdf(z) + safe_std * norm.pdf(z)
        elif request.kind == "probability_improvement":
            acquisition = norm.cdf(z)
        else:
            acquisition = mean + request.kappa * safe_std
        best_index = int(np.argmax(acquisition))
        return {
            "kind": request.kind,
            "best_observed": _float(best),
            "best_index": best_index,
            "best_candidate": candidates[best_index].tolist(),
            "best_acquisition": _float(acquisition[best_index]),
            "mean": mean[: min(100_000, mean.size)].tolist(),
            "std": std[: min(100_000, std.size)].tolist(),
            "acquisition": acquisition[: min(100_000, acquisition.size)].tolist(),
            "truncated": mean.size > 100_000,
        }

    @app.post("/basis-pursuit-l1")
    def basis_pursuit_l1(request: BasisPursuitL1Request) -> dict[str, Any]:
        import cvxpy as cp

        dictionary = _finite_2d(request.dictionary, "dictionary")
        observation = _finite_vector(request.observation, "observation")
        _expect_matrix_shape(dictionary, "dictionary", rows=observation.size)
        if dictionary.size > 20_000_000:
            raise HTTPException(status_code=400, detail="basis pursuit dictionary is above the server minute-class bound")
        coefficients = cp.Variable(dictionary.shape[1])
        constraints = [cp.norm(dictionary @ coefficients - observation, 2) <= request.tolerance]
        problem = cp.Problem(cp.Minimize(cp.norm1(coefficients)), constraints)
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or coefficients.value is None:
            raise HTTPException(status_code=400, detail=f"basis pursuit solve failed: {problem.status}")
        coeffs = np.asarray(coefficients.value, dtype=float)
        residual = dictionary @ coeffs - observation
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "coefficients": coeffs.tolist() if coeffs.size <= 100_000 else None,
            "coefficients_sample": _sample_response(coeffs),
            "l1_norm": _float(np.sum(np.abs(coeffs))),
            "residual_norm": _float(np.linalg.norm(residual)),
            "nonzero_count": int(np.sum(np.abs(coeffs) > 1e-6)),
        }

    @app.post("/orthogonal-matching-pursuit")
    def orthogonal_matching_pursuit(request: OrthogonalMatchingPursuitRequest) -> dict[str, Any]:
        from sklearn.linear_model import OrthogonalMatchingPursuit

        dictionary = _finite_2d(request.dictionary, "dictionary")
        observation = _finite_vector(request.observation, "observation")
        _expect_matrix_shape(dictionary, "dictionary", rows=observation.size)
        if request.nonzero_count > dictionary.shape[1]:
            raise HTTPException(status_code=400, detail="nonzero_count cannot exceed dictionary columns")
        if dictionary.size > 20_000_000:
            raise HTTPException(status_code=400, detail="OMP dictionary is above the server minute-class bound")
        model = OrthogonalMatchingPursuit(n_nonzero_coefs=request.nonzero_count, fit_intercept=False).fit(dictionary, observation)
        coeffs = np.asarray(model.coef_, dtype=float)
        residual = dictionary @ coeffs - observation
        return {
            "coefficients": coeffs.tolist() if coeffs.size <= 100_000 else None,
            "coefficients_sample": _sample_response(coeffs),
            "nonzero_count": int(np.sum(np.abs(coeffs) > 1e-9)),
            "residual_norm": _float(np.linalg.norm(residual)),
            "support": np.flatnonzero(np.abs(coeffs) > 1e-9).astype(int).tolist(),
        }

    @app.post("/randomized-svd")
    def randomized_svd_endpoint(request: RandomizedSvdRequest) -> dict[str, Any]:
        from sklearn.utils.extmath import randomized_svd

        matrix = _finite_2d(request.matrix, "matrix")
        rank = min(request.components, min(matrix.shape))
        if matrix.size > 100_000_000:
            raise HTTPException(status_code=400, detail="randomized SVD matrix is above the server minute-class bound")
        u_matrix, singular_values, vt_matrix = randomized_svd(
            matrix,
            n_components=rank,
            n_oversamples=request.oversamples,
            n_iter=request.power_iterations,
            random_state=request.seed,
        )
        approximation = u_matrix @ np.diag(singular_values) @ vt_matrix
        return {
            "rank": int(rank),
            "singular_values": singular_values.tolist(),
            "relative_error": _float(np.linalg.norm(matrix - approximation) / max(np.linalg.norm(matrix), 1e-12)),
            "u_sample": _sample_response(u_matrix),
            "vt_sample": _sample_response(vt_matrix),
        }

    @app.post("/isomap-embedding")
    def isomap_embedding(request: IsomapEmbeddingRequest) -> dict[str, Any]:
        from sklearn.manifold import Isomap

        points = _finite_2d(request.points, "points")
        if request.neighbors >= points.shape[0]:
            raise HTTPException(status_code=400, detail="neighbors must be less than point count")
        if points.shape[0] * points.shape[0] > 25_000_000:
            raise HTTPException(status_code=400, detail="Isomap pairwise graph is above the server minute-class bound")
        model = Isomap(n_neighbors=request.neighbors, n_components=request.components)
        embedding = np.asarray(model.fit_transform(points), dtype=float)
        return {
            "point_count": int(points.shape[0]),
            "input_dimensions": int(points.shape[1]),
            "components": request.components,
            "reconstruction_error": _float(model.reconstruction_error()),
            "embedding": embedding.tolist() if embedding.size <= 100_000 else None,
            "embedding_sample": _sample_response(embedding),
        }

    @app.post("/bayesian-gaussian-mixture")
    def bayesian_gaussian_mixture(request: BayesianGaussianMixtureRequest) -> dict[str, Any]:
        from sklearn.mixture import BayesianGaussianMixture

        samples = _finite_2d(request.samples, "samples")
        if samples.size > 20_000_000:
            raise HTTPException(status_code=400, detail="Bayesian mixture samples are above the server minute-class bound")
        model = BayesianGaussianMixture(n_components=request.components, max_iter=request.max_iter, random_state=request.seed).fit(samples)
        weights = np.asarray(model.weights_, dtype=float)
        active = weights > 1.0 / (10.0 * request.components)
        return {
            "components": request.components,
            "active_components": int(np.sum(active)),
            "weights": weights.tolist(),
            "means": np.asarray(model.means_, dtype=float).tolist() if model.means_.size <= 100_000 else None,
            "covariances_sample": _sample_response(np.asarray(model.covariances_, dtype=float)),
            "lower_bound": _float(model.lower_bound_),
            "converged": bool(model.converged_),
            "iterations": int(model.n_iter_),
        }

    @app.post("/gaussian-quadrature")
    def gaussian_quadrature(request: GaussianQuadratureRequest) -> dict[str, Any]:
        from scipy.special import roots_genlaguerre, roots_hermite, roots_legendre

        if request.rule == "legendre":
            nodes, weights = roots_legendre(request.order)
            interval = [-1.0, 1.0]
            weight_description = "unit weight on [-1, 1]"
        elif request.rule == "hermite":
            nodes, weights = roots_hermite(request.order)
            interval = None
            weight_description = "exp(-x^2) on (-inf, inf)"
        else:
            nodes, weights = roots_genlaguerre(request.order, 0.0)
            interval = [0.0, math.inf]
            weight_description = "exp(-x) on [0, inf)"
        return {
            "rule": request.rule,
            "order": request.order,
            "interval": interval,
            "weight_description": weight_description,
            "nodes": np.asarray(nodes, dtype=float).tolist() if request.order <= 100_000 else None,
            "weights": np.asarray(weights, dtype=float).tolist() if request.order <= 100_000 else None,
            "weight_sum": _float(np.sum(weights)),
        }

    @app.post("/stochastic-differential-equation")
    def stochastic_differential_equation(request: StochasticDifferentialEquationRequest) -> dict[str, Any]:
        if request.paths * request.steps > 50_000_000:
            raise HTTPException(status_code=400, detail="SDE path grid is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)
        dt = request.t1 / request.steps
        sqrt_dt = math.sqrt(dt)
        paths = np.empty((request.paths, request.steps + 1), dtype=float)
        paths[:, 0] = request.x0
        shocks = rng.normal(0.0, 1.0, size=(request.paths, request.steps))
        for step in range(request.steps):
            current = paths[:, step]
            if request.model == "geometric_brownian":
                paths[:, step + 1] = current + request.drift * current * dt + request.volatility * current * sqrt_dt * shocks[:, step]
            else:
                paths[:, step + 1] = current + request.theta * (request.mean_level - current) * dt + request.volatility * sqrt_dt * shocks[:, step]
        final = paths[:, -1]
        return {
            "model": request.model,
            "paths": request.paths,
            "steps": request.steps,
            "final_mean": _float(np.mean(final)),
            "final_variance": _float(np.var(final, ddof=1)) if final.size > 1 else 0.0,
            "path_sample": paths[: min(128, request.paths), : min(512, request.steps + 1)].tolist(),
            "sample_truncated": request.paths > 128 or request.steps + 1 > 512,
        }

    @app.post("/gaussian-process-classifier")
    def gaussian_process_classifier(request: GaussianProcessClassifierRequest) -> dict[str, Any]:
        from sklearn.gaussian_process import GaussianProcessClassifier
        from sklearn.gaussian_process.kernels import RBF

        x_values = _finite_2d(request.x, "x")
        y_values = np.asarray(request.y, dtype=int)
        predict = _finite_2d(request.predict, "predict")
        _expect_matrix_shape(x_values, "x", rows=y_values.size)
        _expect_matrix_shape(predict, "predict", columns=x_values.shape[1])
        if np.unique(y_values).size < 2:
            raise HTTPException(status_code=400, detail="GP classifier requires at least two classes")
        if x_values.size + predict.size > 20_000_000:
            raise HTTPException(status_code=400, detail="GP classifier design is above the server minute-class bound")
        model = GaussianProcessClassifier(kernel=1.0 * RBF(length_scale=np.ones(x_values.shape[1])), optimizer=None, max_iter_predict=100).fit(x_values, y_values)
        probabilities = np.asarray(model.predict_proba(predict), dtype=float)
        return {
            "classes": np.asarray(model.classes_).astype(int).tolist(),
            "probabilities": probabilities.tolist() if probabilities.size <= 100_000 else None,
            "probabilities_sample": _sample_response(probabilities),
            "predictions": np.asarray(model.predict(predict)).astype(int).tolist(),
            "row_probability_sums": np.sum(probabilities, axis=1).tolist(),
        }

    @app.post("/nonlinear-mpc-casadi")
    def nonlinear_mpc_casadi(request: NonlinearMpcCasadiRequest) -> dict[str, Any]:
        import casadi as ca

        if request.horizon > 2_000:
            raise HTTPException(status_code=400, detail="nonlinear MPC horizon is above the server minute-class bound")
        opti = ca.Opti()
        states = opti.variable(request.horizon + 1)
        controls = opti.variable(request.horizon)
        objective = request.terminal_weight * (states[request.horizon] - request.target) ** 2
        opti.subject_to(states[0] == request.x0)
        for index in range(request.horizon):
            objective += request.state_weight * (states[index] - request.target) ** 2 + request.control_weight * controls[index] ** 2
            opti.subject_to(states[index + 1] == states[index] + request.dt * (controls[index] - states[index] ** 3))
            opti.subject_to(opti.bounded(-request.u_bound, controls[index], request.u_bound))
        opti.minimize(objective)
        opti.solver(
            "ipopt",
            {"print_time": 0},
            {"print_level": 0, "max_iter": max(500, min(20_000, request.horizon * 20)), "max_cpu_time": request.time_limit_seconds},
        )
        try:
            solution = opti.solve()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"nonlinear MPC solve failed: {exc}") from exc
        state_values = np.asarray(solution.value(states), dtype=float).ravel()
        control_values = np.asarray(solution.value(controls), dtype=float).ravel()
        residuals = state_values[1:] - state_values[:-1] - request.dt * (control_values - state_values[:-1] ** 3)
        return {
            "objective_value": _float(solution.value(objective)),
            "states": state_values.tolist() if state_values.size <= 100_000 else None,
            "controls": control_values.tolist() if control_values.size <= 100_000 else None,
            "states_sample": _sample_response(state_values),
            "controls_sample": _sample_response(control_values),
            "initial_state": _float(state_values[0]),
            "terminal_state": _float(state_values[-1]),
            "max_dynamics_residual": _float(np.max(np.abs(residuals))) if residuals.size else 0.0,
            "max_abs_control": _float(np.max(np.abs(control_values))) if control_values.size else 0.0,
        }

    @app.post("/j2-orbit-precession")
    def j2_orbit_precession(request: J2OrbitPrecessionRequest) -> dict[str, Any]:
        p = request.semi_major_axis_m * (1.0 - request.eccentricity * request.eccentricity)
        if p <= 0:
            raise HTTPException(status_code=400, detail="semi-latus rectum must be positive")
        inclination = math.radians(request.inclination_deg)
        mean_motion = math.sqrt(request.mu_m3_s2 / request.semi_major_axis_m**3)
        factor = request.j2 * mean_motion * (request.earth_radius_m / p) ** 2
        raan_rate = -1.5 * factor * math.cos(inclination)
        arg_perigee_rate = 0.75 * factor * (5.0 * math.cos(inclination) ** 2 - 1.0)
        day = 86_400.0
        return {
            "mean_motion_rad_s": _float(mean_motion),
            "raan_rate_rad_s": _float(raan_rate),
            "arg_perigee_rate_rad_s": _float(arg_perigee_rate),
            "raan_rate_deg_day": _float(math.degrees(raan_rate) * day),
            "arg_perigee_rate_deg_day": _float(math.degrees(arg_perigee_rate) * day),
            "semi_latus_rectum_m": _float(p),
        }

    @app.post("/unscented-kalman-filter")
    def unscented_kalman_filter(request: UnscentedKalmanFilterRequest) -> dict[str, Any]:
        from filterpy.kalman import MerweScaledSigmaPoints, UnscentedKalmanFilter

        measurements = _finite_vector(request.measurements, "measurements")
        points = MerweScaledSigmaPoints(n=1, alpha=0.1, beta=2.0, kappa=0.0)

        def fx(state: np.ndarray, _dt: float) -> np.ndarray:
            return np.asarray(state, dtype=float)

        def hx(state: np.ndarray) -> np.ndarray:
            return np.asarray([state[0] * state[0]], dtype=float)

        ukf = UnscentedKalmanFilter(dim_x=1, dim_z=1, dt=1.0, fx=fx, hx=hx, points=points)
        ukf.x = np.array([request.initial_state], dtype=float)
        ukf.P = np.array([[request.initial_variance]], dtype=float)
        ukf.Q = np.array([[request.process_variance]], dtype=float)
        ukf.R = np.array([[request.measurement_variance]], dtype=float)
        estimates = []
        for measurement in measurements:
            ukf.predict()
            ukf.update(np.array([measurement], dtype=float))
            estimates.append({"measurement": _float(measurement), "state": _float(ukf.x[0]), "variance": _float(ukf.P[0, 0])})
        return {
            "model": "random_walk_square_measurement",
            "final_state": _float(ukf.x[0]),
            "final_variance": _float(ukf.P[0, 0]),
            "covariance_psd": bool(ukf.P[0, 0] >= -1e-12),
            "estimates": estimates[: min(100_000, len(estimates))],
            "estimates_truncated": len(estimates) > 100_000,
        }

    @app.post("/truss-static-analysis")
    def truss_static_analysis(request: TrussStaticAnalysisRequest) -> dict[str, Any]:
        nodes = _finite_2d(request.nodes, "nodes")
        loads = _finite_vector(request.loads, "loads")
        if nodes.shape[1] != 2:
            raise HTTPException(status_code=400, detail="truss nodes must be 2D")
        dof_count = 2 * nodes.shape[0]
        _require_same_length(request.loads, dof_count, "loads")
        if dof_count * dof_count > 25_000_000:
            raise HTTPException(status_code=400, detail="truss stiffness matrix is above the server minute-class bound")
        stiffness = np.zeros((dof_count, dof_count), dtype=float)
        for element in request.elements:
            if element.node_i >= nodes.shape[0] or element.node_j >= nodes.shape[0] or element.node_i == element.node_j:
                raise HTTPException(status_code=400, detail="truss element references invalid nodes")
            start = nodes[element.node_i]
            end = nodes[element.node_j]
            delta = end - start
            length = float(np.linalg.norm(delta))
            if length <= 0:
                raise HTTPException(status_code=400, detail="truss element length must be positive")
            c, s = delta / length
            local = (element.area * element.young_modulus / length) * np.array(
                [[c * c, c * s, -c * c, -c * s], [c * s, s * s, -c * s, -s * s], [-c * c, -c * s, c * c, c * s], [-c * s, -s * s, c * s, s * s]],
                dtype=float,
            )
            dofs = [2 * element.node_i, 2 * element.node_i + 1, 2 * element.node_j, 2 * element.node_j + 1]
            for row_index, row_dof in enumerate(dofs):
                for col_index, col_dof in enumerate(dofs):
                    stiffness[row_dof, col_dof] += local[row_index, col_index]
        fixed = sorted(set(request.fixed_dofs))
        if any(dof < 0 or dof >= dof_count for dof in fixed):
            raise HTTPException(status_code=400, detail="fixed DOF outside truss system")
        free = [index for index in range(dof_count) if index not in fixed]
        if not free:
            raise HTTPException(status_code=400, detail="at least one free DOF is required")
        kff = stiffness[np.ix_(free, free)]
        lf = loads[free]
        try:
            free_displacements = np.linalg.solve(kff, lf)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"truss solve failed: {exc}") from exc
        displacements = np.zeros(dof_count, dtype=float)
        displacements[free] = free_displacements
        reactions = stiffness @ displacements - loads
        residual = stiffness[np.ix_(free, range(dof_count))] @ displacements - lf
        return {
            "node_count": int(nodes.shape[0]),
            "element_count": len(request.elements),
            "displacements": displacements.tolist() if displacements.size <= 100_000 else None,
            "displacements_sample": _sample_response(displacements),
            "reactions": reactions.tolist() if reactions.size <= 100_000 else None,
            "reactions_sample": _sample_response(reactions),
            "residual_norm": _float(np.linalg.norm(residual)),
            "stiffness_symmetric": bool(np.allclose(stiffness, stiffness.T, atol=1e-9)),
        }

    @app.post("/extreme-value-fit")
    def extreme_value_fit(request: ExtremeValueFitRequest) -> dict[str, Any]:
        from scipy import stats

        samples = _finite_vector(request.samples, "samples")
        if request.distribution == "genextreme":
            shape, loc, scale = stats.genextreme.fit(samples)
            distribution = stats.genextreme(shape, loc=loc, scale=scale)
            params = {"shape": _float(shape), "loc": _float(loc), "scale": _float(scale)}
        else:
            shifted = samples - np.min(samples)
            shape, loc, scale = stats.genpareto.fit(shifted, floc=0.0)
            distribution = stats.genpareto(shape, loc=loc, scale=scale)
            params = {"shape": _float(shape), "loc": _float(loc), "scale": _float(scale), "threshold_shift": _float(np.min(samples))}
        quantile = float(distribution.ppf(request.probability))
        cdf_at_quantile = float(distribution.cdf(quantile))
        return {
            "distribution": request.distribution,
            "params": params,
            "probability": request.probability,
            "quantile": _float(quantile + (np.min(samples) if request.distribution == "genpareto" else 0.0)),
            "cdf_at_quantile": _float(cdf_at_quantile),
            "sample_min": _float(np.min(samples)),
            "sample_max": _float(np.max(samples)),
        }

    @app.post("/trust-constr-nlp")
    def trust_constr_nlp(request: TrustConstrNlpRequest) -> dict[str, Any]:
        from scipy.optimize import NonlinearConstraint, minimize

        start = _finite_vector(request.start, "start")
        if request.problem == "sphere_linear":
            objective = lambda z: float(z[0] * z[0] + z[1] * z[1])
            gradient = lambda z: np.array([2.0 * z[0], 2.0 * z[1]], dtype=float)
            constraint = NonlinearConstraint(lambda z: np.array([z[0] + z[1] - 1.0]), 0.0, np.inf)
        else:
            objective = lambda z: float((1.0 - z[0]) ** 2 + 100.0 * (z[1] - z[0] * z[0]) ** 2)
            gradient = lambda z: np.array([-2.0 * (1.0 - z[0]) - 400.0 * z[0] * (z[1] - z[0] * z[0]), 200.0 * (z[1] - z[0] * z[0])], dtype=float)
            constraint = NonlinearConstraint(lambda z: np.array([1.5 - z[0] * z[0] - z[1] * z[1]]), 0.0, np.inf)
        result = minimize(objective, start, jac=gradient, constraints=[constraint], method="trust-constr", options={"maxiter": request.maxiter, "verbose": 0})
        violation = float(np.maximum(0.0, -constraint.fun(result.x)).max())
        return {
            "problem": request.problem,
            "success": bool(result.success),
            "status": int(result.status),
            "message": result.message,
            "solution": np.asarray(result.x, dtype=float).tolist(),
            "objective_value": _float(result.fun),
            "constraint_violation": _float(violation),
            "iterations": int(result.niter),
        }

    @app.post("/wasserstein-barycenter-sinkhorn")
    def wasserstein_barycenter_sinkhorn(request: WassersteinBarycenterSinkhornRequest) -> dict[str, Any]:
        histograms = _finite_2d(request.histograms, "histograms")
        if np.any(histograms < 0):
            raise HTTPException(status_code=400, detail="histograms must be non-negative")
        row_sums = histograms.sum(axis=1)
        if np.any(row_sums <= 0):
            raise HTTPException(status_code=400, detail="histograms must have positive mass")
        histograms = histograms / row_sums[:, None]
        m, n = histograms.shape
        if m * n > 20_000_000 or n * n > 25_000_000:
            raise HTTPException(status_code=400, detail="Sinkhorn barycenter problem is above the server minute-class bound")
        weights = np.full(m, 1.0 / m, dtype=float) if request.weights is None else _finite_vector(request.weights, "weights")
        if weights.size != m:
            raise HTTPException(status_code=400, detail="weights length must match histogram count")
        if np.any(weights < 0) or weights.sum() <= 0:
            raise HTTPException(status_code=400, detail="weights must be non-negative with positive mass")
        weights = weights / weights.sum()
        support = np.arange(n, dtype=float) if request.support is None else _finite_vector(request.support, "support")
        if support.size != n:
            raise HTTPException(status_code=400, detail="support length must match histogram bins")
        cost = (support[:, None] - support[None, :]) ** 2
        kernel = np.exp(-cost / request.regularization)
        kernel = np.maximum(kernel, 1e-300)
        b_values = np.ones((m, n), dtype=float)
        barycenter = np.full(n, 1.0 / n, dtype=float)
        for _ in range(request.iterations):
            kt_u = []
            for index in range(m):
                u = histograms[index] / np.maximum(kernel @ b_values[index], 1e-300)
                value = b_values[index] * (kernel.T @ u)
                kt_u.append(np.maximum(value, 1e-300))
            log_barycenter = np.sum(weights[:, None] * np.log(np.asarray(kt_u)), axis=0)
            barycenter = np.exp(log_barycenter)
            barycenter = barycenter / barycenter.sum()
            for index in range(m):
                b_values[index] = barycenter / kt_u[index]
        return {
            "histogram_count": int(m),
            "bins": int(n),
            "barycenter": barycenter.tolist() if barycenter.size <= 100_000 else None,
            "barycenter_sample": _sample_response(barycenter),
            "mass": _float(barycenter.sum()),
            "mean": _float(np.sum(barycenter * support)),
            "nonnegative": bool(np.all(barycenter >= -1e-12)),
        }

    @app.post("/hamiltonian-monte-carlo")
    def hamiltonian_monte_carlo(request: HamiltonianMonteCarloRequest) -> dict[str, Any]:
        position = _finite_vector(request.initial, "initial")
        dimensions = position.size
        if request.target == "banana" and dimensions < 2:
            raise HTTPException(status_code=400, detail="banana target requires at least two dimensions")
        total_iterations = request.samples + request.burn_in
        if total_iterations * request.leapfrog_steps * dimensions > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="HMC trajectory work is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)

        def potential_and_gradient(values: np.ndarray) -> tuple[float, np.ndarray]:
            if request.target == "standard_normal":
                return 0.5 * float(values @ values), values.copy()
            b = 0.03
            residual = values[1] + b * values[0] * values[0] - 100.0 * b
            value = 0.5 * (values[0] / 10.0) ** 2 + 0.5 * residual * residual
            gradient = np.zeros_like(values)
            gradient[0] = values[0] / 100.0 + residual * 2.0 * b * values[0]
            gradient[1] = residual
            if dimensions > 2:
                value += 0.5 * float(values[2:] @ values[2:])
                gradient[2:] = values[2:]
            return float(value), gradient

        accepted = 0
        divergences = 0
        stored: list[np.ndarray] = []
        sample_sum = np.zeros(dimensions, dtype=float)
        sample_square_sum = np.zeros(dimensions, dtype=float)
        hamiltonian_errors: list[float] = []
        for iteration in range(total_iterations):
            current_position = position.copy()
            momentum = rng.normal(0.0, 1.0, size=dimensions)
            current_u, current_grad = potential_and_gradient(current_position)
            current_hamiltonian = current_u + 0.5 * float(momentum @ momentum)

            proposal = current_position.copy()
            proposal_momentum = momentum.copy() - 0.5 * request.step_size * current_grad
            proposal_u = current_u
            proposal_grad = current_grad
            for leapfrog_index in range(request.leapfrog_steps):
                proposal = proposal + request.step_size * proposal_momentum
                proposal_u, proposal_grad = potential_and_gradient(proposal)
                if leapfrog_index != request.leapfrog_steps - 1:
                    proposal_momentum = proposal_momentum - request.step_size * proposal_grad
            proposal_momentum = proposal_momentum - 0.5 * request.step_size * proposal_grad
            proposal_momentum = -proposal_momentum
            proposed_hamiltonian = proposal_u + 0.5 * float(proposal_momentum @ proposal_momentum)
            delta_h = proposed_hamiltonian - current_hamiltonian
            if not math.isfinite(delta_h) or abs(delta_h) > 1_000.0:
                divergences += 1
                delta_h = math.inf
            elif abs(delta_h) > 100.0:
                divergences += 1
            if math.log(rng.uniform()) < min(0.0, -delta_h):
                position = proposal
                accepted += 1
            if iteration >= request.burn_in:
                sample_sum += position
                sample_square_sum += position * position
                if len(stored) * dimensions < 100_000:
                    stored.append(position.copy())
                if math.isfinite(delta_h):
                    hamiltonian_errors.append(abs(delta_h))

        sample_count = max(request.samples, 1)
        mean = sample_sum / sample_count
        variance = np.maximum(sample_square_sum / sample_count - mean * mean, 0.0)
        stored_array = np.asarray(stored, dtype=float) if stored else np.empty((0, dimensions), dtype=float)
        return {
            "target": request.target,
            "dimensions": int(dimensions),
            "samples": request.samples,
            "burn_in": request.burn_in,
            "leapfrog_steps": request.leapfrog_steps,
            "acceptance_rate": _float(accepted / max(total_iterations, 1)),
            "divergence_count": divergences,
            "mean_abs_hamiltonian_error": _float(np.mean(hamiltonian_errors)) if hamiltonian_errors else None,
            "sample_mean": mean.tolist(),
            "sample_variance": variance.tolist(),
            "samples_sample": _sample_response(stored_array),
        }

    @app.post("/fisher-information-metric")
    def fisher_information_metric(request: FisherInformationMetricRequest) -> dict[str, Any]:
        observations = _finite_vector(request.observations, "observations")
        parameter = _finite_vector(request.parameter, "parameter")
        n = observations.size
        if request.model == "bernoulli_probability":
            if parameter.size != 1:
                raise HTTPException(status_code=400, detail="Bernoulli Fisher metric expects one probability parameter")
            if np.any((observations != 0.0) & (observations != 1.0)):
                raise HTTPException(status_code=400, detail="Bernoulli observations must be 0 or 1")
            p = float(parameter[0])
            if p <= 0.0 or p >= 1.0:
                raise HTTPException(status_code=400, detail="Bernoulli probability must be inside (0, 1)")
            metric = np.array([[n / (p * (1.0 - p))]], dtype=float)
            log_likelihood = float(np.sum(observations * math.log(p) + (1.0 - observations) * math.log(1.0 - p)))
            score = np.array([np.sum(observations) / p - np.sum(1.0 - observations) / (1.0 - p)], dtype=float)
        else:
            if parameter.size != 2:
                raise HTTPException(status_code=400, detail="normal_mu_log_sigma expects [mu, log_sigma]")
            mu = float(parameter[0])
            log_sigma = float(parameter[1])
            sigma = math.exp(log_sigma)
            centered = observations - mu
            metric = np.array([[n / (sigma * sigma), 0.0], [0.0, 2.0 * n]], dtype=float)
            log_likelihood = float(-0.5 * n * math.log(2.0 * math.pi) - n * log_sigma - 0.5 * np.sum(centered * centered) / (sigma * sigma))
            score = np.array([np.sum(centered) / (sigma * sigma), -n + np.sum(centered * centered) / (sigma * sigma)], dtype=float)
        eigenvalues = np.linalg.eigvalsh(metric)
        min_eigenvalue = float(np.min(eigenvalues))
        max_eigenvalue = float(np.max(eigenvalues))
        return {
            "model": request.model,
            "observation_count": int(n),
            "metric": metric.tolist(),
            "score": score.tolist(),
            "log_likelihood": _float(log_likelihood),
            "eigenvalues": eigenvalues.tolist(),
            "symmetric": bool(np.allclose(metric, metric.T, atol=1e-12)),
            "positive_semidefinite": bool(min_eigenvalue >= -1e-12),
            "condition_number": _float(max_eigenvalue / min_eigenvalue) if min_eigenvalue > 1e-15 else None,
        }

    @app.post("/se3-exp-log")
    def se3_exp_log(request: Se3ExpLogRequest) -> dict[str, Any]:
        twist = _finite_vector(request.twist, "twist")
        transform = _se3_exp(twist)
        recovered = _se3_log(transform)
        rotation = transform[:3, :3]
        return {
            "convention": "twist = [vx, vy, vz, wx, wy, wz]",
            "transform": transform.tolist(),
            "log_twist": recovered.tolist(),
            "exp_log_residual": _float(np.linalg.norm(recovered - twist)),
            "rotation_det": _float(np.linalg.det(rotation)),
            "orthogonality_residual": _float(np.linalg.norm(rotation.T @ rotation - np.eye(3))),
        }

    @app.post("/savitzky-golay-smooth")
    def savitzky_golay_smooth(request: SavitzkyGolaySmoothRequest) -> dict[str, Any]:
        from scipy.signal import savgol_filter

        samples = _finite_vector(request.samples, "samples")
        if request.window_length % 2 != 1:
            raise HTTPException(status_code=400, detail="window_length must be odd")
        if request.window_length > samples.size:
            raise HTTPException(status_code=400, detail="window_length cannot exceed sample count")
        if request.polyorder >= request.window_length:
            raise HTTPException(status_code=400, detail="polyorder must be smaller than window_length")
        if request.derivative > request.polyorder:
            raise HTTPException(status_code=400, detail="derivative cannot exceed polyorder")
        if samples.size * request.window_length > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Savitzky-Golay window work is above the server minute-class bound")
        filtered = np.asarray(
            savgol_filter(samples, window_length=request.window_length, polyorder=request.polyorder, deriv=request.derivative, delta=request.delta, mode="interp"),
            dtype=float,
        )
        return {
            "window_length": request.window_length,
            "polyorder": request.polyorder,
            "derivative": request.derivative,
            "values": filtered.tolist() if filtered.size <= 100_000 else None,
            "values_sample": _sample_response(filtered),
            "finite": bool(np.all(np.isfinite(filtered))),
            "mean_abs_change": _float(np.mean(np.abs(filtered - samples))) if request.derivative == 0 else None,
        }

    @app.post("/spline-smoothing-regression")
    def spline_smoothing_regression(request: SplineSmoothingRegressionRequest) -> dict[str, Any]:
        from scipy.interpolate import UnivariateSpline

        x_values = _finite_vector(request.x, "x")
        y_values = _finite_vector(request.y, "y")
        query = _finite_vector(request.query, "query")
        _require_same_length(request.y, x_values.size, "y")
        if np.any(np.diff(x_values) <= 0):
            raise HTTPException(status_code=400, detail="x values must be strictly increasing")
        if x_values.size + query.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="spline request is above the server minute-class bound")
        spline = UnivariateSpline(x_values, y_values, s=request.smoothing)
        fitted = np.asarray(spline(query), dtype=float)
        train_residuals = y_values - np.asarray(spline(x_values), dtype=float)
        derivative = np.asarray(spline.derivative(request.derivative)(query), dtype=float)
        return {
            "point_count": int(x_values.size),
            "query_count": int(query.size),
            "smoothing": request.smoothing,
            "knots_count": int(len(spline.get_knots())),
            "residual_sse": _float(train_residuals @ train_residuals),
            "values": fitted.tolist() if fitted.size <= 100_000 else None,
            "values_sample": _sample_response(fitted),
            "derivative_order": request.derivative,
            "derivative_values": derivative.tolist() if derivative.size <= 100_000 else None,
            "derivative_sample": _sample_response(derivative),
        }

    @app.post("/kalman-em-1d")
    def kalman_em_1d(request: KalmanEm1dRequest) -> dict[str, Any]:
        measurements = _finite_vector(request.measurements, "measurements")
        if measurements.size * request.iterations > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Kalman EM work is above the server minute-class bound")

        def filter_pass(process_variance: float, measurement_variance: float) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
            x_pred = np.empty(measurements.size, dtype=float)
            p_pred = np.empty(measurements.size, dtype=float)
            x_filt = np.empty(measurements.size, dtype=float)
            p_filt = np.empty(measurements.size, dtype=float)
            xp = request.initial_state
            pp = request.initial_variance
            log_likelihood = 0.0
            for index, measurement in enumerate(measurements):
                x_pred[index] = xp
                p_pred[index] = pp
                innovation = measurement - xp
                innovation_variance = max(pp + measurement_variance, 1e-12)
                gain = pp / innovation_variance
                xf = xp + gain * innovation
                pf = max((1.0 - gain) * pp, 1e-12)
                x_filt[index] = xf
                p_filt[index] = pf
                log_likelihood += -0.5 * (math.log(2.0 * math.pi * innovation_variance) + innovation * innovation / innovation_variance)
                xp = xf
                pp = pf + process_variance
            return log_likelihood, x_pred, p_pred, x_filt, p_filt

        def smooth_pass(process_variance: float, x_pred: np.ndarray, p_pred: np.ndarray, x_filt: np.ndarray, p_filt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            x_smooth = x_filt.copy()
            p_smooth = p_filt.copy()
            for index in range(measurements.size - 2, -1, -1):
                denominator = max(p_pred[index + 1], 1e-12)
                gain = p_filt[index] / denominator
                x_smooth[index] = x_filt[index] + gain * (x_smooth[index + 1] - x_pred[index + 1])
                p_smooth[index] = max(p_filt[index] + gain * gain * (p_smooth[index + 1] - p_pred[index + 1]), 1e-12)
            return x_smooth, p_smooth

        q = request.initial_process_variance
        r = request.initial_measurement_variance
        trace: list[float] = []
        for _ in range(request.iterations):
            current_ll, x_pred, p_pred, x_filt, p_filt = filter_pass(q, r)
            x_smooth, p_smooth = smooth_pass(q, x_pred, p_pred, x_filt, p_filt)
            if not trace:
                trace.append(current_ll)
            diffs = np.diff(x_smooth)
            q_candidate = max(float(np.mean(diffs * diffs) + np.mean(p_smooth[1:] + p_smooth[:-1])) if diffs.size else q, 1e-12)
            residuals = measurements - x_smooth
            r_candidate = max(float(np.mean(residuals * residuals + p_smooth)), 1e-12)
            best_q, best_r, best_ll = q, r, current_ll
            for blend in (1.0, 0.5, 0.25, 0.1, 0.05, 0.01):
                q_try = (1.0 - blend) * q + blend * q_candidate
                r_try = (1.0 - blend) * r + blend * r_candidate
                ll_try = filter_pass(q_try, r_try)[0]
                if ll_try >= current_ll - 1e-9:
                    best_q, best_r, best_ll = q_try, r_try, ll_try
                    break
            q, r = best_q, best_r
            trace.append(best_ll)
        final_ll, x_pred, p_pred, x_filt, p_filt = filter_pass(q, r)
        x_smooth, p_smooth = smooth_pass(q, x_pred, p_pred, x_filt, p_filt)
        if final_ll > trace[-1] + 1e-9:
            trace.append(final_ll)
        return {
            "model": "local_level_random_walk",
            "iterations": request.iterations,
            "process_variance": _float(q),
            "measurement_variance": _float(r),
            "log_likelihood": _float(final_ll),
            "log_likelihood_trace": [_float(value) for value in trace],
            "log_likelihood_non_decreasing": all(trace[index + 1] >= trace[index] - 1e-8 for index in range(len(trace) - 1)),
            "state": x_smooth.tolist() if x_smooth.size <= 100_000 else None,
            "state_sample": _sample_response(x_smooth),
            "variance_sample": _sample_response(p_smooth),
        }

    @app.post("/fractional-derivative")
    def fractional_derivative(request: FractionalDerivativeRequest) -> dict[str, Any]:
        from scipy.signal import fftconvolve

        samples = _finite_vector(request.samples, "samples")
        terms = min(request.terms or samples.size, samples.size)
        weights = np.empty(terms, dtype=float)
        weights[0] = 1.0
        for index in range(1, terms):
            weights[index] = -weights[index - 1] * (request.order - index + 1.0) / index
        derivative = np.asarray(fftconvolve(samples, weights, mode="full")[: samples.size] / (request.dt**request.order), dtype=float)
        return {
            "method": "grunwald_letnikov",
            "order": request.order,
            "dt": request.dt,
            "terms": int(terms),
            "values": derivative.tolist() if derivative.size <= 100_000 else None,
            "values_sample": _sample_response(derivative),
            "weights_sample": _sample_response(weights),
            "finite": bool(np.all(np.isfinite(derivative))),
        }

    @app.post("/polynomial-chaos-expansion")
    def polynomial_chaos_expansion(request: PolynomialChaosExpansionRequest) -> dict[str, Any]:
        from scipy.special import eval_hermitenorm, eval_legendre

        samples = _finite_2d(request.samples, "samples")
        values = _finite_vector(request.values, "values")
        _expect_matrix_shape(samples, "samples", rows=values.size)
        indices = _total_degree_indices(samples.shape[1], request.order)
        feature_count = len(indices)
        if feature_count > 50_000 or feature_count * samples.shape[0] > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="polynomial chaos design matrix is above the server minute-class bound")
        design = np.ones((samples.shape[0], feature_count), dtype=float)
        for column, powers in enumerate(indices):
            feature = np.ones(samples.shape[0], dtype=float)
            for dimension, degree in enumerate(powers):
                if degree == 0:
                    continue
                if request.basis == "legendre":
                    feature *= eval_legendre(degree, samples[:, dimension])
                else:
                    feature *= eval_hermitenorm(degree, samples[:, dimension])
            design[:, column] = feature
        if request.regularization > 0:
            lhs = design.T @ design + request.regularization * np.eye(feature_count)
            rhs = design.T @ values
            coefficients = np.linalg.solve(lhs, rhs)
        else:
            coefficients, *_ = np.linalg.lstsq(design, values, rcond=None)
        prediction = design @ coefficients
        residual = values - prediction
        tss = float(np.sum((values - np.mean(values)) ** 2))
        r2 = 1.0 - float(residual @ residual) / tss if tss > 1e-12 else 1.0
        return {
            "basis": request.basis,
            "order": request.order,
            "dimensions": int(samples.shape[1]),
            "feature_count": int(feature_count),
            "multi_indices": [list(index) for index in indices] if feature_count <= 10_000 else None,
            "coefficients": coefficients.tolist() if coefficients.size <= 100_000 else None,
            "coefficients_sample": _sample_response(coefficients),
            "residual_norm": _float(np.linalg.norm(residual)),
            "r2": _float(r2),
            "constant_coefficient": _float(coefficients[0]),
        }

    @app.post("/morlet-scalogram")
    def morlet_scalogram(request: MorletScalogramRequest) -> dict[str, Any]:
        from scipy.signal import fftconvolve

        samples = _finite_vector(request.samples, "samples")
        scales = _finite_vector(request.scales, "scales")
        if np.any(scales <= 0):
            raise HTTPException(status_code=400, detail="scales must be positive")
        if samples.size * scales.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Morlet scalogram work is above the server minute-class bound")
        power_rows = []
        mean_power = []
        for scale in scales:
            radius = max(4, min(int(math.ceil(8.0 * float(scale))), samples.size))
            grid = np.arange(-radius, radius + 1, dtype=float) / float(scale)
            wavelet = (math.pi ** -0.25) * np.exp(1j * request.omega0 * grid) * np.exp(-0.5 * grid * grid) / math.sqrt(float(scale))
            wavelet = wavelet - np.mean(wavelet)
            coeffs = fftconvolve(samples, np.conjugate(wavelet[::-1]), mode="same")
            power = np.asarray(np.abs(coeffs) ** 2, dtype=float)
            mean_power.append(float(np.mean(power)))
            if len(power_rows) * samples.size < 100_000:
                power_rows.append(power)
        power_array = np.asarray(power_rows, dtype=float) if power_rows else np.empty((0, samples.size), dtype=float)
        pseudo_frequencies = request.omega0 * request.sample_rate / (2.0 * math.pi * scales)
        return {
            "scale_count": int(scales.size),
            "sample_count": int(samples.size),
            "pseudo_frequencies": pseudo_frequencies.tolist() if pseudo_frequencies.size <= 100_000 else None,
            "pseudo_frequencies_sample": _sample_response(pseudo_frequencies),
            "mean_power": mean_power,
            "power": power_array.tolist() if power_array.size <= 100_000 else None,
            "power_sample": _sample_response(power_array),
            "finite_energy": bool(np.all(np.isfinite(mean_power)) and np.all(np.asarray(mean_power) >= 0.0)),
        }

    @app.post("/koopman-edmd")
    def koopman_edmd(request: KoopmanEdmdRequest) -> dict[str, Any]:
        from sklearn.preprocessing import PolynomialFeatures

        states = _finite_2d(request.states, "states")
        if request.next_states is None:
            if states.shape[0] < 2:
                raise HTTPException(status_code=400, detail="at least two states are required")
            x_values = states[:-1]
            y_values = states[1:]
        else:
            next_states = _finite_2d(request.next_states, "next_states")
            _expect_matrix_shape(next_states, "next_states", rows=states.shape[0], columns=states.shape[1])
            x_values = states
            y_values = next_states
        transformer = PolynomialFeatures(degree=request.degree, include_bias=True)
        phi_x = np.asarray(transformer.fit_transform(x_values), dtype=float)
        phi_y = np.asarray(transformer.transform(y_values), dtype=float)
        if phi_x.size + phi_y.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="EDMD feature matrices are above the server minute-class bound")
        gram = phi_x.T @ phi_x + request.regularization * np.eye(phi_x.shape[1])
        koopman = np.linalg.solve(gram, phi_x.T @ phi_y)
        decoder = np.linalg.solve(gram, phi_x.T @ x_values)
        predicted_features = phi_x @ koopman
        predicted_states = predicted_features @ decoder
        residual = predicted_states - y_values
        eigenvalues = np.linalg.eigvals(koopman) if koopman.shape[0] <= 512 else np.array([], dtype=complex)
        return {
            "basis": request.basis,
            "degree": request.degree,
            "state_count": int(x_values.shape[0]),
            "state_dimensions": int(x_values.shape[1]),
            "feature_count": int(phi_x.shape[1]),
            "one_step_rmse": _float(math.sqrt(float(np.mean(residual * residual)))),
            "koopman_sample": _sample_response(koopman),
            "predicted_states": predicted_states.tolist() if predicted_states.size <= 100_000 else None,
            "predicted_states_sample": _sample_response(predicted_states),
            "eigenvalues": _complex_response(eigenvalues) if eigenvalues.size else None,
            "eigenvalues_truncated": bool(koopman.shape[0] > 512),
        }

    @app.post("/spherical-harmonics")
    def spherical_harmonics(request: SphericalHarmonicsRequest) -> dict[str, Any]:
        from scipy.special import sph_harm_y

        if abs(request.order) > request.degree:
            raise HTTPException(status_code=400, detail="absolute order cannot exceed degree")
        theta = _finite_vector(request.theta, "theta")
        phi = _finite_vector(request.phi, "phi")
        _require_same_length(request.phi, theta.size, "phi")
        if np.any(theta < 0.0) or np.any(theta > math.pi):
            raise HTTPException(status_code=400, detail="theta must be in [0, pi]")
        if theta.size * max(request.degree, 1) > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="spherical harmonic evaluation is above the server minute-class bound")
        values = np.asarray(sph_harm_y(request.degree, request.order, theta, phi), dtype=complex)
        magnitudes = np.abs(values)
        return {
            "degree": request.degree,
            "order": request.order,
            "count": int(values.size),
            "values": _complex_response(values[: min(values.size, 100_000)]) if values.size <= 100_000 else None,
            "values_sample": _sample_response(np.column_stack([values.real, values.imag])),
            "max_abs": _float(np.max(magnitudes)),
            "mean_power": _float(np.mean(magnitudes * magnitudes)),
        }

    @app.post("/sphere-geodesic")
    def sphere_geodesic(request: SphereGeodesicRequest) -> dict[str, Any]:
        point = _finite_vector(request.point, "point")
        target = _finite_vector(request.target, "target")
        point_norm = float(np.linalg.norm(point))
        target_norm = float(np.linalg.norm(target))
        if point_norm <= 0.0 or target_norm <= 0.0:
            raise HTTPException(status_code=400, detail="sphere points must be nonzero")
        p = point / point_norm
        q = target / target_norm
        dot = float(np.clip(p @ q, -1.0, 1.0))
        distance = math.acos(dot)
        if distance < 1e-12:
            tangent = np.zeros(3, dtype=float)
            recovered = p.copy()
        else:
            tangent = distance * (q - dot * p) / math.sin(distance)
            tangent_norm = float(np.linalg.norm(tangent))
            recovered = math.cos(tangent_norm) * p + math.sin(tangent_norm) * tangent / tangent_norm
        return {
            "distance_rad": _float(distance),
            "distance_deg": _float(math.degrees(distance)),
            "log_tangent": tangent.tolist(),
            "exp_log_point": recovered.tolist(),
            "exp_log_residual": _float(np.linalg.norm(recovered - q)),
            "tangent_orthogonal_residual": _float(abs(p @ tangent)),
        }

    @app.post("/quaternion-slerp")
    def quaternion_slerp(request: QuaternionSlerpRequest) -> dict[str, Any]:
        from scipy.spatial.transform import Slerp

        start = _finite_vector(request.start_xyzw, "start_xyzw")
        end = _finite_vector(request.end_xyzw, "end_xyzw")
        times = _finite_vector(request.times, "times")
        start_norm = float(np.linalg.norm(start))
        end_norm = float(np.linalg.norm(end))
        if start_norm <= 0.0 or end_norm <= 0.0:
            raise HTTPException(status_code=400, detail="quaternions must be nonzero")
        if np.any(times < 0.0) or np.any(times > 1.0):
            raise HTTPException(status_code=400, detail="times must be in [0, 1]")
        rotations = Rotation.from_quat(np.vstack([start / start_norm, end / end_norm]))
        interpolated = Slerp([0.0, 1.0], rotations)(times)
        quaternions = interpolated.as_quat()
        return {
            "count": int(times.size),
            "quaternions_xyzw": quaternions.tolist() if quaternions.size <= 100_000 else None,
            "quaternions_sample": _sample_response(quaternions),
            "norms": np.linalg.norm(quaternions, axis=1).tolist() if times.size <= 100_000 else None,
            "max_norm_error": _float(np.max(np.abs(np.linalg.norm(quaternions, axis=1) - 1.0))),
            "relative_angles_rad": interpolated.magnitude().tolist() if times.size <= 100_000 else None,
        }

    @app.post("/finite-volume-advection-1d")
    def finite_volume_advection_1d(request: FiniteVolumeAdvection1dRequest) -> dict[str, Any]:
        values = _finite_vector(request.initial, "initial")
        cfl = request.velocity * request.dt / request.dx
        if abs(cfl) > 1.0 + 1e-12:
            raise HTTPException(status_code=400, detail="upwind scheme requires |velocity * dt / dx| <= 1")
        if values.size * request.steps > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="finite-volume advection grid is above the server minute-class bound")
        state = values.copy()
        mass_initial = float(np.sum(state) * request.dx)
        for _ in range(request.steps):
            if request.velocity >= 0.0:
                left = np.roll(state, 1)
                if request.boundary == "outflow":
                    left[0] = state[0]
                state = state - cfl * (state - left)
            else:
                right = np.roll(state, -1)
                if request.boundary == "outflow":
                    right[-1] = state[-1]
                state = state - cfl * (right - state)
        mass_final = float(np.sum(state) * request.dx)
        return {
            "scheme": "first_order_upwind",
            "boundary": request.boundary,
            "cfl": _float(cfl),
            "steps": request.steps,
            "mass_initial": _float(mass_initial),
            "mass_final": _float(mass_final),
            "mass_error": _float(mass_final - mass_initial),
            "values": state.tolist() if state.size <= 100_000 else None,
            "values_sample": _sample_response(state),
        }

    @app.post("/radial-basis-interpolation")
    def radial_basis_interpolation(request: RadialBasisInterpolationRequest) -> dict[str, Any]:
        from scipy.interpolate import RBFInterpolator

        points = _finite_2d(request.points, "points")
        values = _finite_vector(request.values, "values")
        query = _finite_2d(request.query, "query")
        _expect_matrix_shape(points, "points", rows=values.size)
        _expect_matrix_shape(query, "query", columns=points.shape[1])
        if points.shape[0] * points.shape[0] > 25_000_000 or query.shape[0] * points.shape[0] > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="RBF interpolation pairwise work is above the server minute-class bound")
        epsilon = request.epsilon
        if epsilon is None and request.kernel in {"multiquadric", "inverse_multiquadric", "inverse_quadratic", "gaussian"}:
            epsilon = 1.0
        model = RBFInterpolator(points, values, kernel=request.kernel, epsilon=epsilon, smoothing=request.smoothing)
        predicted = np.asarray(model(query), dtype=float)
        train_predicted = np.asarray(model(points), dtype=float)
        residual = train_predicted - values
        return {
            "kernel": request.kernel,
            "epsilon": epsilon,
            "point_count": int(points.shape[0]),
            "dimensions": int(points.shape[1]),
            "values": predicted.tolist() if predicted.size <= 100_000 else None,
            "values_sample": _sample_response(predicted),
            "train_rmse": _float(math.sqrt(float(np.mean(residual * residual)))),
        }

    @app.post("/granger-causality")
    def granger_causality(request: GrangerCausalityRequest) -> dict[str, Any]:
        from scipy import stats

        cause = _finite_vector(request.cause, "cause")
        effect = _finite_vector(request.effect, "effect")
        _require_same_length(request.effect, cause.size, "effect")
        if cause.size * request.max_lag > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Granger design is above the server minute-class bound")
        results = []
        for lag in range(1, request.max_lag + 1):
            rows = cause.size - lag
            unrestricted_columns = 1 + 2 * lag
            if rows <= unrestricted_columns:
                break
            y = effect[lag:]
            effect_lags = np.column_stack([effect[lag - offset : cause.size - offset] for offset in range(1, lag + 1)])
            cause_lags = np.column_stack([cause[lag - offset : cause.size - offset] for offset in range(1, lag + 1)])
            restricted = np.column_stack([np.ones(rows), effect_lags])
            unrestricted = np.column_stack([np.ones(rows), effect_lags, cause_lags])
            beta_r, *_ = np.linalg.lstsq(restricted, y, rcond=None)
            beta_u, *_ = np.linalg.lstsq(unrestricted, y, rcond=None)
            rss_r = float(np.sum((y - restricted @ beta_r) ** 2))
            rss_u = float(np.sum((y - unrestricted @ beta_u) ** 2))
            numerator_df = lag
            denominator_df = rows - unrestricted_columns
            f_stat = max(((rss_r - rss_u) / numerator_df) / max(rss_u / denominator_df, 1e-300), 0.0)
            p_value = float(stats.f.sf(f_stat, numerator_df, denominator_df))
            results.append({"lag": lag, "f_statistic": _float(f_stat), "p_value": _float(p_value), "rss_restricted": _float(rss_r), "rss_unrestricted": _float(rss_u)})
        if not results:
            raise HTTPException(status_code=400, detail="not enough observations for requested max_lag")
        best = min(results, key=lambda item: item["p_value"])
        return {
            "observation_count": int(cause.size),
            "max_lag_tested": results[-1]["lag"],
            "best_lag": best["lag"],
            "min_p_value": best["p_value"],
            "causal_at_0_05": bool(best["p_value"] < 0.05),
            "lag_results": results,
        }

    @app.post("/var-impulse-response")
    def var_impulse_response(request: VarImpulseResponseRequest) -> dict[str, Any]:
        from statsmodels.tsa.api import VAR

        series = _finite_2d(request.series, "series")
        if series.shape[1] < 2:
            raise HTTPException(status_code=400, detail="VAR requires at least two variables")
        if series.shape[0] <= request.lags + 1:
            raise HTTPException(status_code=400, detail="not enough observations for requested lags")
        if series.shape[0] * series.shape[1] * max(request.lags, request.steps) > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="VAR request is above the server minute-class bound")
        model = VAR(series)
        result = model.fit(request.lags, trend="c")
        irf = np.asarray(result.irf(request.steps).irfs, dtype=float)
        return {
            "variables": int(series.shape[1]),
            "observations": int(series.shape[0]),
            "lags": request.lags,
            "steps": request.steps,
            "stable": bool(result.is_stable()),
            "aic": _float(result.aic),
            "impulse_response": irf.tolist() if irf.size <= 100_000 else None,
            "impulse_response_sample": _sample_response(irf),
            "identity_step_residual": _float(np.linalg.norm(irf[0] - np.eye(series.shape[1]))),
        }

    @app.post("/robust-pca-decompose")
    def robust_pca_decompose(request: RobustPcaDecomposeRequest) -> dict[str, Any]:
        matrix = _finite_2d(request.matrix, "matrix")
        if matrix.size > 5_000_000:
            raise HTTPException(status_code=400, detail="robust PCA matrix is above the server minute-class bound")
        norm = float(np.linalg.norm(matrix, ord="fro"))
        if norm <= 0.0:
            zeros = np.zeros_like(matrix)
            return {
                "rank": 0,
                "sparsity": 0,
                "relative_residual": 0.0,
                "iterations": 0,
                "low_rank": zeros.tolist() if zeros.size <= 100_000 else None,
                "sparse": zeros.tolist() if zeros.size <= 100_000 else None,
            }
        lambda_value = request.lambda_value or (1.0 / math.sqrt(max(matrix.shape)))

        def shrink(values: np.ndarray, threshold: float) -> np.ndarray:
            return np.sign(values) * np.maximum(np.abs(values) - threshold, 0.0)

        spectral_norm = max(float(np.linalg.norm(matrix, ord=2)), 1e-12)
        infinity_norm = max(float(np.max(np.abs(matrix))) / lambda_value, 1e-12)
        dual_norm = max(spectral_norm, infinity_norm)
        multiplier = matrix / dual_norm
        mu = 1.25 / spectral_norm
        mu_bar = mu * 1e7
        rho = 1.5
        low_rank = np.zeros_like(matrix)
        sparse = np.zeros_like(matrix)
        relative_residual = math.inf
        for iteration in range(1, request.iterations + 1):
            u_matrix, singular_values, vt_matrix = np.linalg.svd(matrix - sparse + multiplier / mu, full_matrices=False)
            thresholded = np.maximum(singular_values - 1.0 / mu, 0.0)
            active = thresholded > 0.0
            low_rank = (u_matrix[:, active] * thresholded[active]) @ vt_matrix[active, :] if np.any(active) else np.zeros_like(matrix)
            sparse = shrink(matrix - low_rank + multiplier / mu, lambda_value / mu)
            residual = matrix - low_rank - sparse
            relative_residual = float(np.linalg.norm(residual, ord="fro") / norm)
            multiplier = multiplier + mu * residual
            mu = min(mu * rho, mu_bar)
            if relative_residual < request.tolerance:
                break
        return {
            "lambda_value": _float(lambda_value),
            "rank": int(np.linalg.matrix_rank(low_rank, tol=1e-7)),
            "sparsity": int(np.sum(np.abs(sparse) > 1e-7)),
            "relative_residual": _float(relative_residual),
            "iterations": iteration,
            "low_rank": low_rank.tolist() if low_rank.size <= 100_000 else None,
            "low_rank_sample": _sample_response(low_rank),
            "sparse": sparse.tolist() if sparse.size <= 100_000 else None,
            "sparse_sample": _sample_response(sparse),
        }

    @app.post("/symplectic-verlet")
    def symplectic_verlet(request: SymplecticVerletRequest) -> dict[str, Any]:
        position = _finite_vector(request.position, "position")
        momentum = _finite_vector(request.momentum, "momentum")
        _require_same_length(request.momentum, position.size, "momentum")
        if position.size * request.steps > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="symplectic trajectory is above the server minute-class bound")

        def energy(q: np.ndarray, p: np.ndarray) -> float:
            return 0.5 * float(q @ q + p @ p)

        q = position.copy()
        p = momentum.copy()
        initial_energy = energy(q, p)
        trajectory = []
        for step in range(request.steps):
            p -= 0.5 * request.dt * q
            q += request.dt * p
            p -= 0.5 * request.dt * q
            if len(trajectory) * position.size < 100_000:
                trajectory.append(np.concatenate([[float(step + 1)], q.copy(), p.copy()]))
        final_energy = energy(q, p)
        trajectory_array = np.asarray(trajectory, dtype=float) if trajectory else np.empty((0, 1 + 2 * position.size), dtype=float)
        return {
            "system": request.system,
            "dimensions": int(position.size),
            "steps": request.steps,
            "initial_energy": _float(initial_energy),
            "final_energy": _float(final_energy),
            "relative_energy_error": _float(abs(final_energy - initial_energy) / max(abs(initial_energy), 1e-12)),
            "position": q.tolist(),
            "momentum": p.tolist(),
            "trajectory_sample": _sample_response(trajectory_array),
        }

    @app.post("/bessel-zeros")
    def bessel_zeros(request: BesselZerosRequest) -> dict[str, Any]:
        from scipy.special import jn_zeros, jnp_zeros, jv, jvp

        zeros = np.asarray(jn_zeros(request.order, request.count) if request.function == "jv" else jnp_zeros(request.order, request.count), dtype=float)
        residuals = np.abs(jv(request.order, zeros) if request.function == "jv" else jvp(request.order, zeros))
        return {
            "function": request.function,
            "order": request.order,
            "count": request.count,
            "zeros": zeros.tolist() if zeros.size <= 100_000 else None,
            "zeros_sample": _sample_response(zeros),
            "max_residual": _float(np.max(residuals)),
            "strictly_increasing": bool(np.all(np.diff(zeros) > 0.0)),
        }

    @app.post("/stiff-ode-bdf")
    def stiff_ode_bdf(request: StiffOdeBdfRequest) -> dict[str, Any]:
        def robertson(_t: float, state: np.ndarray) -> list[float]:
            y1, y2, y3 = state
            return [
                -0.04 * y1 + 1.0e4 * y2 * y3,
                0.04 * y1 - 1.0e4 * y2 * y3 - 3.0e7 * y2 * y2,
                3.0e7 * y2 * y2,
            ]

        times = np.geomspace(max(request.t1 * 1e-12, 1e-12), request.t1, request.points)
        times = np.unique(np.concatenate([[0.0], times]))
        solution = solve_ivp(robertson, (0.0, request.t1), [1.0, 0.0, 0.0], method="BDF", t_eval=times, rtol=request.rtol, atol=request.atol)
        if not solution.success:
            raise HTTPException(status_code=400, detail=solution.message)
        mass = np.sum(solution.y, axis=0)
        return {
            "problem": request.problem,
            "method": "BDF",
            "points": int(solution.t.size),
            "final_state": solution.y[:, -1].tolist(),
            "mass_error_max": _float(np.max(np.abs(mass - 1.0))),
            "nonnegative": bool(np.min(solution.y) >= -1e-10),
            "nfev": int(solution.nfev),
            "trajectory_sample": _sample_response(solution.y.T),
        }

    @app.post("/ensemble-kalman-filter")
    def ensemble_kalman_filter(request: EnsembleKalmanFilterRequest) -> dict[str, Any]:
        measurements = _finite_2d(request.measurements, "measurements")
        transition = _finite_2d(request.transition, "transition")
        observation = _finite_2d(request.observation, "observation")
        mean = _finite_vector(request.initial_mean, "initial_mean")
        initial_covariance = _finite_2d(request.initial_covariance, "initial_covariance")
        process_covariance = _finite_2d(request.process_covariance, "process_covariance")
        measurement_covariance = _finite_2d(request.measurement_covariance, "measurement_covariance")
        n = mean.size
        m = measurements.shape[1]
        _expect_matrix_shape(transition, "transition", rows=n, columns=n)
        _expect_matrix_shape(observation, "observation", rows=m, columns=n)
        _expect_matrix_shape(initial_covariance, "initial_covariance", rows=n, columns=n)
        _expect_matrix_shape(process_covariance, "process_covariance", rows=n, columns=n)
        _expect_matrix_shape(measurement_covariance, "measurement_covariance", rows=m, columns=m)
        if measurements.shape[0] * request.ensemble_size * n > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="EnKF workload is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)
        ensemble = rng.multivariate_normal(mean, initial_covariance, size=request.ensemble_size)
        estimates = []
        rmse_before: list[float] = []
        rmse_after: list[float] = []
        for measurement in measurements:
            forecast = ensemble @ transition.T
            if np.any(process_covariance):
                forecast += rng.multivariate_normal(np.zeros(n), process_covariance, size=request.ensemble_size)
            forecast_mean = forecast.mean(axis=0)
            forecast_anomalies = (forecast - forecast_mean) * request.inflation
            y_ensemble = forecast @ observation.T
            y_mean = y_ensemble.mean(axis=0)
            y_anomalies = y_ensemble - y_mean
            p_xy = forecast_anomalies.T @ y_anomalies / max(request.ensemble_size - 1, 1)
            p_yy = y_anomalies.T @ y_anomalies / max(request.ensemble_size - 1, 1) + measurement_covariance
            kalman_gain = p_xy @ np.linalg.pinv(p_yy)
            perturbed = measurement + rng.multivariate_normal(np.zeros(m), measurement_covariance, size=request.ensemble_size)
            ensemble = forecast + (perturbed - y_ensemble) @ kalman_gain.T
            analysis_mean = ensemble.mean(axis=0)
            rmse_before.append(float(np.linalg.norm(observation @ forecast_mean - measurement) / math.sqrt(m)))
            rmse_after.append(float(np.linalg.norm(observation @ analysis_mean - measurement) / math.sqrt(m)))
            if len(estimates) * n < 100_000:
                estimates.append(analysis_mean.copy())
        covariance = np.cov(ensemble, rowvar=False)
        covariance = np.atleast_2d(covariance)
        eigenvalues = np.linalg.eigvalsh((covariance + covariance.T) / 2.0)
        estimates_array = np.asarray(estimates, dtype=float) if estimates else np.empty((0, n), dtype=float)
        return {
            "steps": int(measurements.shape[0]),
            "state_dimension": int(n),
            "ensemble_size": request.ensemble_size,
            "final_mean": ensemble.mean(axis=0).tolist(),
            "final_covariance_sample": _sample_response(covariance),
            "covariance_psd": bool(np.min(eigenvalues) >= -1e-9),
            "mean_forecast_rmse": _float(np.mean(rmse_before)),
            "mean_analysis_rmse": _float(np.mean(rmse_after)),
            "analysis_improved": bool(np.mean(rmse_after) <= np.mean(rmse_before) + 1e-9),
            "estimates_sample": _sample_response(estimates_array),
        }

    @app.post("/lmi-stability-certify")
    def lmi_stability_certify(request: LmiStabilityCertifyRequest) -> dict[str, Any]:
        import cvxpy as cp

        matrices = [_finite_2d(matrix, "matrix") for matrix in request.matrices]
        n = matrices[0].shape[0]
        if n > 100 or len(matrices) > 32:
            raise HTTPException(status_code=400, detail="LMI request is above the server minute-class bound")
        for matrix in matrices:
            _expect_matrix_shape(matrix, "matrix", rows=n, columns=n)
        p_matrix = cp.Variable((n, n), symmetric=True)
        constraints = [p_matrix >> 1e-6 * np.eye(n)]
        for matrix in matrices:
            constraints.append(matrix.T @ p_matrix + p_matrix @ matrix << -request.alpha * np.eye(n))
        problem = cp.Problem(cp.Minimize(cp.trace(p_matrix)), constraints)
        value = problem.solve(solver="CLARABEL", max_iter=10_000, time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or p_matrix.value is None:
            raise HTTPException(status_code=400, detail=f"LMI solve failed: {problem.status}")
        certificate = np.asarray(p_matrix.value, dtype=float)
        certificate = (certificate + certificate.T) / 2.0
        p_min = float(np.min(np.linalg.eigvalsh(certificate)))
        margins = []
        for matrix in matrices:
            lyapunov = matrix.T @ certificate + certificate @ matrix + request.alpha * np.eye(n)
            margins.append(float(np.max(np.linalg.eigvalsh((lyapunov + lyapunov.T) / 2.0))))
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "dimension": int(n),
            "system_count": len(matrices),
            "certificate": certificate.tolist() if certificate.size <= 100_000 else None,
            "certificate_sample": _sample_response(certificate),
            "p_min_eigenvalue": _float(p_min),
            "max_lmi_eigenvalue": _float(max(margins)),
            "certified": bool(p_min > 0.0 and max(margins) <= 1e-6),
        }

    @app.post("/hinf-norm-estimate")
    def hinf_norm_estimate(request: HinfNormEstimateRequest) -> dict[str, Any]:
        import control

        if request.w_max <= request.w_min:
            raise HTTPException(status_code=400, detail="w_max must exceed w_min")
        system = control.TransferFunction(request.numerator, request.denominator)
        frequencies = np.geomspace(request.w_min, request.w_max, request.grid)
        response = np.asarray(control.frequency_response(system, frequencies).frdata, dtype=complex)
        gains = np.linalg.svd(response.transpose(2, 0, 1), compute_uv=False)[:, 0]
        index = int(np.argmax(gains))
        return {
            "grid": request.grid,
            "hinf_norm_estimate": _float(gains[index]),
            "peak_frequency": _float(frequencies[index]),
            "dc_gain_abs": _float(abs(control.dcgain(system))),
            "stable": bool(all(np.real(pole) < 0.0 for pole in control.poles(system))),
            "gain_sample": _sample_response(gains),
        }

    @app.post("/conformal-prediction-calibrate")
    def conformal_prediction_calibrate(request: ConformalPredictionCalibrateRequest) -> dict[str, Any]:
        scores = _finite_vector(request.calibration_scores, "calibration_scores")
        if np.any(scores < 0.0):
            raise HTTPException(status_code=400, detail="scores must be non-negative")
        n = scores.size
        rank = min(math.ceil((n + 1) * (1.0 - request.alpha)), n)
        threshold = float(np.sort(scores)[rank - 1])
        test_scores = _finite_vector(request.test_scores, "test_scores") if request.test_scores else np.empty(0, dtype=float)
        covered = test_scores <= threshold if test_scores.size else np.empty(0, dtype=bool)
        return {
            "alpha": request.alpha,
            "calibration_count": int(n),
            "rank": int(rank),
            "threshold": _float(threshold),
            "nominal_coverage": _float(1.0 - request.alpha),
            "empirical_coverage": _float(np.mean(covered)) if covered.size else None,
            "covered_count": int(np.sum(covered)) if covered.size else None,
            "test_count": int(test_scores.size),
        }

    @app.post("/shapley-kernel-explain")
    def shapley_kernel_explain(request: ShapleyKernelExplainRequest) -> dict[str, Any]:
        coefficients = _finite_vector(request.coefficients, "coefficients")
        instance = _finite_vector(request.instance, "instance")
        baseline = _finite_vector(request.baseline, "baseline")
        _require_same_length(request.instance, coefficients.size, "instance")
        _require_same_length(request.baseline, coefficients.size, "baseline")
        phi = coefficients * (instance - baseline)
        baseline_prediction = request.intercept + float(coefficients @ baseline)
        prediction = request.intercept + float(coefficients @ instance)
        return {
            "feature_count": int(coefficients.size),
            "baseline_prediction": _float(baseline_prediction),
            "prediction": _float(prediction),
            "shapley_values": phi.tolist(),
            "efficiency_residual": _float(abs(baseline_prediction + np.sum(phi) - prediction)),
            "dummy_features": np.flatnonzero(np.abs(coefficients) <= 1e-12).astype(int).tolist(),
        }

    @app.post("/sparse-lu-factor")
    def sparse_lu_factor(request: SparseLuFactorRequest) -> dict[str, Any]:
        from scipy.sparse import csc_matrix
        from scipy.sparse.linalg import splu

        vector = _finite_vector(request.vector, "vector")
        _require_same_length(request.vector, request.size, "vector")
        rows = []
        cols = []
        data = []
        for entry in request.entries:
            if entry.row >= request.size or entry.col >= request.size:
                raise HTTPException(status_code=400, detail="sparse entry outside matrix")
            rows.append(entry.row)
            cols.append(entry.col)
            data.append(entry.value)
        matrix = csc_matrix((data, (rows, cols)), shape=(request.size, request.size))
        if matrix.nnz > 5_000_000:
            raise HTTPException(status_code=400, detail="sparse LU nnz is above the server minute-class bound")
        try:
            lu = splu(matrix)
            solution = lu.solve(vector)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"sparse LU failed: {exc}") from exc
        residual = matrix @ solution - vector
        return {
            "size": request.size,
            "nnz": int(matrix.nnz),
            "l_nnz": int(lu.L.nnz),
            "u_nnz": int(lu.U.nnz),
            "fill_ratio": _float((lu.L.nnz + lu.U.nnz) / max(matrix.nnz, 1)),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(residual)),
            "permutation_r_sample": lu.perm_r[: min(1024, lu.perm_r.size)].astype(int).tolist(),
            "permutation_c_sample": lu.perm_c[: min(1024, lu.perm_c.size)].astype(int).tolist(),
        }

    @app.post("/trajectory-collocation")
    def trajectory_collocation(request: TrajectoryCollocationRequest) -> dict[str, Any]:
        import cvxpy as cp

        n = request.nodes
        dt = request.horizon / n
        x = cp.Variable(n + 1)
        v = cp.Variable(n + 1)
        u = cp.Variable(n)
        constraints = [x[0] == request.x0, v[0] == request.v0, x[n] == request.x1, v[n] == request.v1, cp.abs(u) <= request.control_bound]
        for index in range(n):
            constraints.append(x[index + 1] == x[index] + dt * v[index] + 0.5 * dt * dt * u[index])
            constraints.append(v[index + 1] == v[index] + dt * u[index])
        objective = cp.Minimize(dt * cp.sum_squares(u))
        problem = cp.Problem(objective, constraints)
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or x.value is None or v.value is None or u.value is None:
            raise HTTPException(status_code=400, detail=f"collocation solve failed: {problem.status}")
        x_values = np.asarray(x.value, dtype=float)
        v_values = np.asarray(v.value, dtype=float)
        u_values = np.asarray(u.value, dtype=float)
        dynamics_x = x_values[1:] - x_values[:-1] - dt * v_values[:-1] - 0.5 * dt * dt * u_values
        dynamics_v = v_values[1:] - v_values[:-1] - dt * u_values
        return {
            "status": problem.status,
            "nodes": n,
            "dt": _float(dt),
            "objective_value": _float(value),
            "max_dynamics_residual": _float(max(np.max(np.abs(dynamics_x)), np.max(np.abs(dynamics_v)))),
            "boundary_residual": _float(max(abs(x_values[0] - request.x0), abs(v_values[0] - request.v0), abs(x_values[-1] - request.x1), abs(v_values[-1] - request.v1))),
            "max_abs_control": _float(np.max(np.abs(u_values))),
            "x": x_values.tolist() if x_values.size <= 100_000 else None,
            "v": v_values.tolist() if v_values.size <= 100_000 else None,
            "u": u_values.tolist() if u_values.size <= 100_000 else None,
        }

    @app.post("/persistent-homology-h1")
    def persistent_homology_h1(request: PersistentHomologyH1Request) -> dict[str, Any]:
        from scipy.spatial.distance import pdist, squareform

        points = _finite_2d(request.points, "points")
        n = points.shape[0]
        distances = squareform(pdist(points))
        edges: list[tuple[float, int, int]] = []
        for i in range(n):
            for j in range(i + 1, n):
                if distances[i, j] <= request.max_radius:
                    edges.append((float(distances[i, j]), i, j))
        triangles: list[tuple[float, int, int, int]] = []
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    radius = max(distances[i, j], distances[i, k], distances[j, k])
                    if radius <= request.max_radius:
                        triangles.append((float(radius), i, j, k))
        if len(edges) + len(triangles) > 2_000_000:
            raise HTTPException(status_code=400, detail="Vietoris-Rips complex is above the server minute-class bound")

        edge_index = {(i, j): index for index, (_radius, i, j) in enumerate(sorted(edges))}
        parent = list(range(n))
        components = n
        edge_count = 0
        boundary_rank = 0
        basis_by_pivot: dict[int, int] = {}
        births: list[float] = []
        intervals: list[dict[str, float | None]] = []

        def find(index: int) -> int:
            while parent[index] != index:
                parent[index] = parent[parent[index]]
                index = parent[index]
            return index

        def union(a: int, b: int) -> bool:
            root_a = find(a)
            root_b = find(b)
            if root_a == root_b:
                return False
            parent[root_b] = root_a
            return True

        def reduce_boundary(column: int) -> bool:
            nonlocal boundary_rank
            while column:
                pivot = column.bit_length() - 1
                if pivot not in basis_by_pivot:
                    basis_by_pivot[pivot] = column
                    boundary_rank += 1
                    return True
                column ^= basis_by_pivot[pivot]
            return False

        events: dict[float, dict[str, list[Any]]] = {}
        for edge in edges:
            events.setdefault(edge[0], {"edges": [], "triangles": []})["edges"].append(edge)
        for triangle in triangles:
            events.setdefault(triangle[0], {"edges": [], "triangles": []})["triangles"].append(triangle)
        previous_beta = 0
        for radius in sorted(events):
            for _edge_radius, i, j in events[radius]["edges"]:
                edge_count += 1
                if union(i, j):
                    components -= 1
            for _triangle_radius, i, j, k in events[radius]["triangles"]:
                boundary = 0
                for a, b in ((i, j), (i, k), (j, k)):
                    key = (a, b) if a < b else (b, a)
                    boundary ^= 1 << edge_index[key]
                reduce_boundary(boundary)
            beta = edge_count - n + components - boundary_rank
            if beta > previous_beta:
                births.extend([radius] * (beta - previous_beta))
            elif beta < previous_beta:
                for _ in range(previous_beta - beta):
                    birth = births.pop() if births else radius
                    intervals.append({"birth": _float(birth), "death": _float(radius), "persistence": _float(max(radius - birth, 0.0))})
            previous_beta = beta
        intervals.extend({"birth": _float(birth), "death": None, "persistence": None} for birth in births)
        finite = [interval["persistence"] for interval in intervals if interval["persistence"] is not None]
        return {
            "point_count": int(n),
            "edge_count": len(edges),
            "triangle_count": len(triangles),
            "boundary_rank": int(boundary_rank),
            "betti_1_at_max_radius": int(previous_beta),
            "interval_count": len(intervals),
            "intervals": intervals[:100_000],
            "intervals_truncated": len(intervals) > 100_000,
            "max_finite_persistence": _float(max(finite)) if finite else None,
            "infinite_interval_count": sum(1 for interval in intervals if interval["death"] is None),
        }

    @app.post("/balanced-truncation-reduce")
    def balanced_truncation_reduce(request: BalancedTruncationReduceRequest) -> dict[str, Any]:
        from scipy.linalg import solve_continuous_lyapunov

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(c_matrix, "c", columns=n)
        if n > MINUTE_CLASS_DENSE_CUBIC_ORDER or request.order > n or a_matrix.size + b_matrix.size + c_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="balanced truncation request is above the server minute-class bound")
        d_matrix = np.zeros((c_matrix.shape[0], b_matrix.shape[1]), dtype=float) if request.d is None else _finite_2d(request.d, "d")
        _expect_matrix_shape(d_matrix, "d", rows=c_matrix.shape[0], columns=b_matrix.shape[1])
        if np.any(np.real(np.linalg.eigvals(a_matrix)) >= 0.0):
            raise HTTPException(status_code=400, detail="balanced truncation requires a stable continuous-time A matrix")

        wc = solve_continuous_lyapunov(a_matrix, -(b_matrix @ b_matrix.T))
        wo = solve_continuous_lyapunov(a_matrix.T, -(c_matrix.T @ c_matrix))

        def sqrt_psd(matrix: np.ndarray) -> np.ndarray:
            values, vectors = np.linalg.eigh((matrix + matrix.T) / 2.0)
            return vectors @ np.diag(np.sqrt(np.maximum(values, 0.0)))

        rc = sqrt_psd(wc)
        ro = sqrt_psd(wo)
        u_matrix, singular_values, vt_matrix = np.linalg.svd(ro.T @ rc, full_matrices=False)
        positive = singular_values > 1e-12
        rank = min(request.order, int(np.sum(positive)))
        if rank <= 0:
            raise HTTPException(status_code=400, detail="system has no positive Hankel singular values")
        sigma_inv_sqrt = np.diag(1.0 / np.sqrt(singular_values[:rank]))
        t_matrix = rc @ vt_matrix.T[:, :rank] @ sigma_inv_sqrt
        ti_matrix = sigma_inv_sqrt @ u_matrix[:, :rank].T @ ro.T
        ar = ti_matrix @ a_matrix @ t_matrix
        br = ti_matrix @ b_matrix
        cr = c_matrix @ t_matrix
        original_dc = d_matrix - c_matrix @ np.linalg.solve(a_matrix, b_matrix)
        reduced_dc = d_matrix - cr @ np.linalg.solve(ar, br)
        return {
            "original_order": int(n),
            "reduced_order": int(rank),
            "hankel_singular_values": singular_values.tolist(),
            "a_reduced": ar.tolist(),
            "b_reduced": br.tolist(),
            "c_reduced": cr.tolist(),
            "d": d_matrix.tolist(),
            "stable_reduced": bool(np.all(np.real(np.linalg.eigvals(ar)) < 0.0)),
            "dc_gain_residual": _float(np.linalg.norm(original_dc - reduced_dc)),
        }

    @app.post("/finite-horizon-lqr")
    def finite_horizon_lqr(request: FiniteHorizonLqrRequest) -> dict[str, Any]:
        started = time.monotonic()
        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        q_matrix = _finite_2d(request.q, "q")
        r_matrix = _finite_2d(request.r, "r")
        n = a_matrix.shape[0]
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(b_matrix, "b", rows=n)
        _expect_matrix_shape(q_matrix, "q", rows=n, columns=n)
        _expect_matrix_shape(r_matrix, "r", rows=b_matrix.shape[1], columns=b_matrix.shape[1])
        q_terminal = q_matrix.copy() if request.q_terminal is None else _finite_2d(request.q_terminal, "q_terminal")
        _expect_matrix_shape(q_terminal, "q_terminal", rows=n, columns=n)
        if request.horizon * n * n * max(n, 1) > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="finite-horizon Riccati sweep is above the server minute-class bound")
        p = q_terminal.copy()
        gains = []
        p_sequence = [p.copy()]
        symmetric_psd = True
        for _ in range(request.horizon):
            _enforce_time_budget(started, request.time_limit_seconds, "finite-horizon LQR")
            lhs = r_matrix + b_matrix.T @ p @ b_matrix
            gain = np.linalg.solve(lhs, b_matrix.T @ p @ a_matrix)
            p = q_matrix + a_matrix.T @ p @ (a_matrix - b_matrix @ gain)
            p = (p + p.T) / 2.0
            symmetric_psd = symmetric_psd and bool(np.min(np.linalg.eigvalsh(p)) >= -1e-9)
            gains.append(gain)
            if len(p_sequence) * p.size < 100_000:
                p_sequence.append(p.copy())
        gains_ordered = list(reversed(gains))
        return {
            "horizon": request.horizon,
            "state_dimension": int(n),
            "control_dimension": int(b_matrix.shape[1]),
            "first_gain": gains_ordered[0].tolist(),
            "terminal_p": q_terminal.tolist(),
            "p0": p.tolist(),
            "p_sequence_sample": _sample_response(np.asarray(p_sequence, dtype=float)),
            "symmetric_psd": symmetric_psd,
        }

    @app.post("/control-barrier-filter")
    def control_barrier_filter(request: ControlBarrierFilterRequest) -> dict[str, Any]:
        h_value = request.state - request.lower_bound
        lower_control = -request.alpha * h_value
        safe_control = max(request.nominal_control, lower_control)
        barrier_derivative = safe_control
        return {
            "system": request.system,
            "h": _float(h_value),
            "nominal_control": _float(request.nominal_control),
            "safe_control": _float(safe_control),
            "control_delta": _float(safe_control - request.nominal_control),
            "barrier_value": _float(barrier_derivative + request.alpha * h_value),
            "safe": bool(barrier_derivative + request.alpha * h_value >= -1e-12),
        }

    @app.post("/adjoint-ode-gradient")
    def adjoint_ode_gradient(request: AdjointOdeGradientRequest) -> dict[str, Any]:
        def rhs(_t: float, state: np.ndarray) -> list[float]:
            y, sensitivity = state
            return [-request.theta * y, -request.theta * sensitivity - y]

        solution = solve_ivp(rhs, (0.0, request.t1), [request.initial, 0.0], t_eval=[request.t1], rtol=1e-9, atol=1e-11)
        if not solution.success:
            raise HTTPException(status_code=400, detail=solution.message)
        y_final = float(solution.y[0, -1])
        sensitivity = float(solution.y[1, -1])
        loss = 0.5 * (y_final - request.target) ** 2
        gradient = (y_final - request.target) * sensitivity
        eps = 1e-5

        def closed_loss(theta: float) -> float:
            y = request.initial * math.exp(-theta * request.t1)
            return 0.5 * (y - request.target) ** 2

        finite_difference = (closed_loss(request.theta + eps) - closed_loss(request.theta - eps)) / (2.0 * eps)
        return {
            "model": request.model,
            "final_state": _float(y_final),
            "loss": _float(loss),
            "gradient": _float(gradient),
            "finite_difference_gradient": _float(finite_difference),
            "gradient_residual": _float(abs(gradient - finite_difference)),
        }

    @app.post("/implicit-function-sensitivity")
    def implicit_function_sensitivity(request: ImplicitFunctionSensitivityRequest) -> dict[str, Any]:
        from scipy.optimize import root

        def solve_for(parameter: float) -> float:
            result = root(lambda value: value * value + parameter - request.constant, request.initial)
            if not result.success:
                raise HTTPException(status_code=400, detail=f"root solve failed: {result.message}")
            return float(result.x[0])

        x_value = solve_for(request.parameter)
        derivative = -1.0 / (2.0 * x_value)
        eps = 1e-5
        finite_difference = (solve_for(request.parameter + eps) - solve_for(request.parameter - eps)) / (2.0 * eps)
        residual = x_value * x_value + request.parameter - request.constant
        return {
            "problem": request.problem,
            "solution": _float(x_value),
            "residual": _float(abs(residual)),
            "sensitivity": _float(derivative),
            "finite_difference_sensitivity": _float(finite_difference),
            "sensitivity_residual": _float(abs(derivative - finite_difference)),
        }

    @app.post("/pseudospectrum-grid")
    def pseudospectrum_grid(request: PseudospectrumGridRequest) -> dict[str, Any]:
        started = time.monotonic()
        matrix = _as_square_matrix(request.matrix)
        real = _finite_vector(request.real, "real")
        imag = _finite_vector(request.imag, "imag")
        if real.size * imag.size * matrix.shape[0] * matrix.shape[0] > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="pseudospectrum grid is above the server minute-class bound")
        values = np.empty((real.size, imag.size), dtype=float)
        identity = np.eye(matrix.shape[0], dtype=complex)
        complex_matrix = matrix.astype(complex)
        for i, re_value in enumerate(real):
            _enforce_time_budget(started, request.time_limit_seconds, "pseudospectrum grid")
            for j, im_value in enumerate(imag):
                z_value = complex(re_value, im_value)
                values[i, j] = np.linalg.svd(z_value * identity - complex_matrix, compute_uv=False)[-1]
        return {
            "matrix_size": int(matrix.shape[0]),
            "grid_shape": [int(real.size), int(imag.size)],
            "min_sigma": values.tolist() if values.size <= 100_000 else None,
            "min_sigma_sample": _sample_response(values),
            "global_min_sigma": _float(np.min(values)),
            "global_max_resolvent_norm": _float(1.0 / max(np.min(values), 1e-300)),
        }

    @app.post("/reachability-zonotope-linear")
    def reachability_zonotope_linear(request: ReachabilityZonotopeLinearRequest) -> dict[str, Any]:
        a_matrix = _finite_2d(request.a, "a")
        center = _finite_vector(request.center, "center")
        generators = _finite_2d(request.generators, "generators")
        n = center.size
        _expect_matrix_shape(a_matrix, "a", rows=n, columns=n)
        _expect_matrix_shape(generators, "generators", rows=n)
        if generators.size + a_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="zonotope request is above the server minute-class bound")
        flow = expm(a_matrix * request.t)
        propagated_center = flow @ center
        propagated_generators = flow @ generators
        radii = np.sum(np.abs(propagated_generators), axis=1)
        return {
            "dimension": int(n),
            "generator_count": int(generators.shape[1]),
            "time": request.t,
            "center": propagated_center.tolist(),
            "generators": propagated_generators.tolist() if propagated_generators.size <= 100_000 else None,
            "generators_sample": _sample_response(propagated_generators),
            "box_radii": radii.tolist(),
            "flow_residual": _float(np.linalg.norm(flow @ center - propagated_center)),
        }

    @app.post("/chance-constrained-qp")
    def chance_constrained_qp(request: ChanceConstrainedQpRequest) -> dict[str, Any]:
        import cvxpy as cp
        from scipy.stats import norm

        objective_linear = _finite_vector(request.objective_linear, "objective_linear")
        normal = _finite_vector(request.constraint_normal, "constraint_normal")
        _require_same_length(request.constraint_normal, objective_linear.size, "constraint_normal")
        z_value = float(norm.ppf(request.probability))
        tightened_bound = request.bound - z_value * request.sigma
        variable = cp.Variable(objective_linear.size)
        problem = cp.Problem(cp.Minimize(0.5 * cp.sum_squares(variable) + objective_linear @ variable), [normal @ variable <= tightened_bound])
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or variable.value is None:
            raise HTTPException(status_code=400, detail=f"chance QP solve failed: {problem.status}")
        solution = np.asarray(variable.value, dtype=float)
        lhs = float(normal @ solution)
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "solution": solution.tolist(),
            "z_value": _float(z_value),
            "tightened_bound": _float(tightened_bound),
            "constraint_lhs": _float(lhs),
            "deterministic_slack": _float(tightened_bound - lhs),
            "chance_satisfied": bool(lhs + z_value * request.sigma <= request.bound + 1e-8),
        }

    @app.post("/mesh-quality-2d")
    def mesh_quality_2d(request: MeshQuality2dRequest) -> dict[str, Any]:
        started = time.monotonic()
        vertices = _finite_2d(request.vertices, "vertices")
        if vertices.shape[1] != 2:
            raise HTTPException(status_code=400, detail="vertices must be 2D")
        qualities = []
        signed_areas = []
        inverted = 0
        for index, triangle in enumerate(request.triangles):
            if index % 10_000 == 0:
                _enforce_time_budget(started, request.time_limit_seconds, "2D mesh quality")
            if len(triangle) != 3:
                raise HTTPException(status_code=400, detail="triangles must contain three vertex indices")
            if any(index < 0 or index >= vertices.shape[0] for index in triangle):
                raise HTTPException(status_code=400, detail="triangle references missing vertex")
            p0, p1, p2 = vertices[triangle]
            edge_a = p1 - p0
            edge_b = p2 - p0
            area2 = float(edge_a[0] * edge_b[1] - edge_a[1] * edge_b[0])
            area = 0.5 * area2
            signed_areas.append(area)
            if area <= 0.0:
                inverted += 1
            lengths = np.array([np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1), np.linalg.norm(p0 - p2)], dtype=float)
            denominator = float(np.sum(lengths * lengths))
            quality = (4.0 * math.sqrt(3.0) * abs(area) / denominator) if denominator > 0 else 0.0
            qualities.append(quality)
        quality_array = np.asarray(qualities, dtype=float)
        area_array = np.asarray(signed_areas, dtype=float)
        return {
            "triangle_count": len(request.triangles),
            "min_quality": _float(np.min(quality_array)),
            "mean_quality": _float(np.mean(quality_array)),
            "max_quality": _float(np.max(quality_array)),
            "inverted_count": int(inverted),
            "area_sum": _float(np.sum(area_array)),
            "quality_sample": _sample_response(quality_array),
        }

    @app.post("/principal-inertia-axes")
    def principal_inertia_axes(request: PrincipalInertiaAxesRequest) -> dict[str, Any]:
        points = _finite_2d(request.points, "points")
        if points.shape[1] != 3:
            raise HTTPException(status_code=400, detail="points must be 3D")
        masses = np.ones(points.shape[0], dtype=float) if request.masses is None else _finite_vector(request.masses, "masses")
        _require_same_length(masses.tolist(), points.shape[0], "masses")
        if np.any(masses <= 0.0):
            raise HTTPException(status_code=400, detail="masses must be positive")
        total_mass = float(np.sum(masses))
        center = np.sum(points * masses[:, None], axis=0) / total_mass
        shifted = points - center
        x_values = shifted[:, 0]
        y_values = shifted[:, 1]
        z_values = shifted[:, 2]
        inertia = np.array(
            [
                [np.sum(masses * (y_values * y_values + z_values * z_values)), -np.sum(masses * x_values * y_values), -np.sum(masses * x_values * z_values)],
                [-np.sum(masses * y_values * x_values), np.sum(masses * (x_values * x_values + z_values * z_values)), -np.sum(masses * y_values * z_values)],
                [-np.sum(masses * z_values * x_values), -np.sum(masses * z_values * y_values), np.sum(masses * (x_values * x_values + y_values * y_values))],
            ],
            dtype=float,
        )
        values, vectors = np.linalg.eigh((inertia + inertia.T) / 2.0)
        return {
            "point_count": int(points.shape[0]),
            "total_mass": _float(total_mass),
            "center_of_mass": center.tolist(),
            "inertia_tensor": inertia.tolist(),
            "principal_moments": values.tolist(),
            "principal_axes": vectors.tolist(),
            "orthonormal_residual": _float(np.linalg.norm(vectors.T @ vectors - np.eye(3))),
            "trace": _float(np.trace(inertia)),
        }

    @app.post("/monte-carlo-uncertainty-propagation")
    def monte_carlo_uncertainty_propagation(request: MonteCarloUncertaintyPropagationRequest) -> dict[str, Any]:
        started = time.monotonic()
        means = _finite_vector(request.means, "means")
        stds = _finite_vector(request.stds, "stds")
        _require_same_length(request.stds, means.size, "stds")
        if np.any(stds < 0.0):
            raise HTTPException(status_code=400, detail="stds must be non-negative")
        if request.samples * means.size > MINUTE_CLASS_MONTE_CARLO_ELEMENTS:
            raise HTTPException(status_code=400, detail="Monte Carlo request is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)
        values = np.empty(request.samples, dtype=float)
        chunk_cells = 2_000_000
        rows_per_chunk = max(1, min(request.samples, chunk_cells // max(int(means.size), 1)))
        for start in range(0, request.samples, rows_per_chunk):
            _enforce_time_budget(started, request.time_limit_seconds, "Monte Carlo uncertainty propagation")
            end = min(start + rows_per_chunk, request.samples)
            draws = rng.normal(means, stds, size=(end - start, means.size))
            values[start:end] = np.sum(draws, axis=1) if request.function == "linear_sum" else np.prod(draws, axis=1)
        quantiles = np.quantile(values, [0.05, 0.5, 0.95])
        analytic_mean = float(np.sum(means)) if request.function == "linear_sum" else None
        analytic_variance = float(np.sum(stds * stds)) if request.function == "linear_sum" else None
        return {
            "function": request.function,
            "samples": request.samples,
            "mean": _float(np.mean(values)),
            "variance": _float(np.var(values, ddof=1)) if request.samples > 1 else 0.0,
            "quantiles": {"p05": _float(quantiles[0]), "p50": _float(quantiles[1]), "p95": _float(quantiles[2])},
            "analytic_mean": _float(analytic_mean) if analytic_mean is not None else None,
            "analytic_variance": _float(analytic_variance) if analytic_variance is not None else None,
            "sample_values": values[: min(1024, values.size)].tolist(),
        }

    @app.post("/newton-krylov-system")
    def newton_krylov_system(request: NewtonKrylovSystemRequest) -> dict[str, Any]:
        from scipy.optimize import newton_krylov

        initial = _finite_vector(request.initial, "initial")
        target = _finite_vector(request.target, "target")
        _require_same_length(request.target, initial.size, "target")
        if initial.size * request.maxiter > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Newton-Krylov request is above the server minute-class bound")

        def residual(values: np.ndarray) -> np.ndarray:
            return values * values - target

        starts = [initial]
        if np.all(target >= 0.0):
            starts.append(np.sqrt(target))
        last_error: Exception | None = None
        solution = None
        for start in starts:
            try:
                candidate = np.asarray(newton_krylov(residual, start, f_tol=request.tolerance, maxiter=request.maxiter), dtype=float)
                if np.linalg.norm(residual(candidate)) <= max(1e-7, request.tolerance * 10.0):
                    solution = candidate
                    break
            except Exception as exc:
                last_error = exc
        if solution is None:
            detail = f"Newton-Krylov failed: {last_error}" if last_error is not None else "Newton-Krylov failed to reduce residual"
            raise HTTPException(status_code=400, detail=detail)
        final_residual = residual(solution)
        return {
            "problem": request.problem,
            "dimension": int(initial.size),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(final_residual)),
            "max_abs_residual": _float(np.max(np.abs(final_residual))),
        }

    @app.post("/sylvester-solve")
    def sylvester_solve(request: SylvesterSolveRequest) -> dict[str, Any]:
        from scipy.linalg import solve_sylvester

        a_matrix = _finite_2d(request.a, "a")
        b_matrix = _finite_2d(request.b, "b")
        c_matrix = _finite_2d(request.c, "c")
        _expect_matrix_shape(a_matrix, "a", rows=a_matrix.shape[0], columns=a_matrix.shape[0])
        _expect_matrix_shape(b_matrix, "b", rows=b_matrix.shape[0], columns=b_matrix.shape[0])
        _expect_matrix_shape(c_matrix, "c", rows=a_matrix.shape[0], columns=b_matrix.shape[0])
        if a_matrix.size + b_matrix.size + c_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Sylvester system is above the server minute-class bound")
        solution = solve_sylvester(a_matrix, b_matrix, c_matrix)
        residual = a_matrix @ solution + solution @ b_matrix - c_matrix
        return {
            "shape": list(solution.shape),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_norm": _float(np.linalg.norm(residual)),
        }

    @app.post("/schur-decompose")
    def schur_decompose(request: SchurDecomposeRequest) -> dict[str, Any]:
        from scipy.linalg import schur

        matrix = _as_square_matrix(request.matrix)
        if matrix.shape[0] > MINUTE_CLASS_DENSE_CUBIC_ORDER or matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Schur decomposition is above the server minute-class bound")
        t_matrix, z_matrix = schur(matrix, output=request.output)
        reconstructed = z_matrix @ t_matrix @ np.conjugate(z_matrix).T
        eigenvalues = np.diag(t_matrix) if request.output == "complex" else np.linalg.eigvals(matrix)
        return {
            "output": request.output,
            "matrix_size": int(matrix.shape[0]),
            "t": t_matrix.tolist() if np.isrealobj(t_matrix) and t_matrix.size <= 100_000 else None,
            "t_sample": _sample_response(np.real(t_matrix)),
            "eigenvalues": _complex_response(eigenvalues),
            "unitary_residual": _float(np.linalg.norm(np.conjugate(z_matrix).T @ z_matrix - np.eye(matrix.shape[0]))),
            "reconstruction_residual": _float(np.linalg.norm(reconstructed - matrix)),
        }

    @app.post("/sparse-lobpcg-eigenpairs")
    def sparse_lobpcg_eigenpairs(request: SparseLobpcgEigenpairsRequest) -> dict[str, Any]:
        from scipy.sparse import coo_matrix
        from scipy.sparse.linalg import lobpcg

        if request.k >= request.size:
            raise HTTPException(status_code=400, detail="k must be smaller than matrix size")
        if len(request.entries) * max(request.k, 1) > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="LOBPCG request is above the server minute-class bound")
        rows = [entry.row for entry in request.entries]
        cols = [entry.col for entry in request.entries]
        if any(row >= request.size or col >= request.size for row, col in zip(rows, cols)):
            raise HTTPException(status_code=400, detail="sparse entry index outside matrix")
        data = [entry.value for entry in request.entries]
        matrix = coo_matrix((data, (rows, cols)), shape=(request.size, request.size), dtype=float).tocsr()
        matrix = ((matrix + matrix.T) * 0.5).tocsr()
        rng = np.random.default_rng(request.seed)
        initial = rng.normal(size=(request.size, request.k))
        values, vectors = lobpcg(matrix, initial, largest=request.largest, tol=request.tolerance, maxiter=request.maxiter)
        order = np.argsort(values)
        if request.largest:
            order = order[::-1]
        values = values[order]
        vectors = vectors[:, order]
        residuals = [float(np.linalg.norm(matrix @ vectors[:, index] - values[index] * vectors[:, index])) for index in range(values.size)]
        return {
            "matrix_size": request.size,
            "k": request.k,
            "largest": request.largest,
            "eigenvalues": values.tolist(),
            "eigenvectors_sample": _sample_response(vectors),
            "residual_norms": [_float(value) for value in residuals],
            "max_residual_norm": _float(max(residuals) if residuals else 0.0),
        }

    @app.post("/mesh-laplacian-smooth-2d")
    def mesh_laplacian_smooth_2d(request: MeshLaplacianSmooth2dRequest) -> dict[str, Any]:
        started = time.monotonic()
        vertices = _finite_2d(request.vertices, "vertices")
        if vertices.shape[1] != 2:
            raise HTTPException(status_code=400, detail="vertices must be 2D")
        n = vertices.shape[0]
        fixed = set(request.fixed)
        if any(index < 0 or index >= n for index in fixed):
            raise HTTPException(status_code=400, detail="fixed index outside vertices")
        neighbors: list[set[int]] = [set() for _ in range(n)]
        for source, target in request.edges:
            if source < 0 or target < 0 or source >= n or target >= n:
                raise HTTPException(status_code=400, detail="edge index outside vertices")
            if source == target:
                continue
            neighbors[source].add(target)
            neighbors[target].add(source)
        current = vertices.copy()
        displacement = 0.0
        for iteration in range(request.iterations):
            if iteration % 100 == 0:
                _enforce_time_budget(started, request.time_limit_seconds, "mesh Laplacian smoothing")
            next_vertices = current.copy()
            for index, adjacent in enumerate(neighbors):
                if index in fixed or not adjacent:
                    continue
                target = np.mean(current[list(adjacent)], axis=0)
                next_vertices[index] = (1.0 - request.alpha) * current[index] + request.alpha * target
            displacement = float(np.linalg.norm(next_vertices - current))
            current = next_vertices
        return {
            "vertex_count": int(n),
            "edge_count": len(request.edges),
            "iterations": request.iterations,
            "vertices": current.tolist() if current.size <= 100_000 else None,
            "vertices_sample": _sample_response(current),
            "last_displacement_norm": _float(displacement),
        }

    @app.post("/level-set-marching-squares")
    def level_set_marching_squares(request: LevelSetMarchingSquaresRequest) -> dict[str, Any]:
        values = _finite_2d(request.values, "values")
        if values.shape[0] < 2 or values.shape[1] < 2:
            raise HTTPException(status_code=400, detail="values grid must be at least 2x2")
        if values.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="level-set grid is above the server minute-class bound")

        def interpolate(p0: tuple[float, float], p1: tuple[float, float], v0: float, v1: float) -> list[float]:
            if abs(v1 - v0) < 1e-15:
                t_value = 0.5
            else:
                t_value = (request.level - v0) / (v1 - v0)
            t_value = min(1.0, max(0.0, float(t_value)))
            return [p0[0] + t_value * (p1[0] - p0[0]), p0[1] + t_value * (p1[1] - p0[1])]

        segments: list[list[list[float]]] = []
        rows, cols = values.shape
        for row in range(rows - 1):
            for col in range(cols - 1):
                x_left = request.x0 + col * request.dx
                x_right = request.x0 + (col + 1) * request.dx
                y_bottom = request.y0 + row * request.dy
                y_top = request.y0 + (row + 1) * request.dy
                corners = [
                    ((x_left, y_bottom), float(values[row, col])),
                    ((x_right, y_bottom), float(values[row, col + 1])),
                    ((x_right, y_top), float(values[row + 1, col + 1])),
                    ((x_left, y_top), float(values[row + 1, col])),
                ]
                intersections = []
                for edge_index in range(4):
                    p0, v0 = corners[edge_index]
                    p1, v1 = corners[(edge_index + 1) % 4]
                    if (v0 - request.level) == 0.0 and (v1 - request.level) == 0.0:
                        continue
                    if (v0 - request.level) * (v1 - request.level) <= 0.0 and v0 != v1:
                        intersections.append(interpolate(p0, p1, v0, v1))
                if len(intersections) == 2:
                    segments.append([intersections[0], intersections[1]])
                elif len(intersections) == 4:
                    segments.append([intersections[0], intersections[1]])
                    segments.append([intersections[2], intersections[3]])
        return {
            "grid_shape": [int(rows), int(cols)],
            "level": _float(request.level),
            "segment_count": len(segments),
            "segments": segments[:100_000],
            "segments_truncated": len(segments) > 100_000,
        }

    @app.post("/distance-transform-grid")
    def distance_transform_grid(request: DistanceTransformGridRequest) -> dict[str, Any]:
        from scipy.ndimage import distance_transform_edt

        mask = np.asarray(request.mask, dtype=bool)
        if mask.ndim != 2:
            raise HTTPException(status_code=400, detail="mask must be a 2D grid")
        if mask.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="distance transform grid is above the server minute-class bound")
        distances = distance_transform_edt(mask, sampling=request.sampling)
        return {
            "grid_shape": list(mask.shape),
            "max_distance": _float(np.max(distances)),
            "distances": distances.tolist() if distances.size <= 100_000 else None,
            "distances_sample": _sample_response(distances),
        }

    @app.post("/ordinary-kriging-predict")
    def ordinary_kriging_predict(request: OrdinaryKrigingPredictRequest) -> dict[str, Any]:
        from scipy.spatial.distance import cdist

        points = _finite_2d(request.points, "points")
        values = _finite_vector(request.values, "values")
        query = _finite_2d(request.query, "query")
        if points.shape[1] != query.shape[1]:
            raise HTTPException(status_code=400, detail="points and query dimensions differ")
        _require_same_length(request.values, points.shape[0], "values")
        if points.shape[0] * points.shape[0] > MINUTE_CLASS_PAIRWISE_ELEMENTS or query.shape[0] * points.shape[0] > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="kriging covariance work is above the server minute-class bound")

        def covariance(distances: np.ndarray) -> np.ndarray:
            return request.sill * np.exp(-distances / request.range)

        point_distances = cdist(points, points)
        covariance_matrix = covariance(point_distances)
        covariance_matrix.flat[:: covariance_matrix.shape[0] + 1] += request.nugget + 1e-10
        system = np.ones((points.shape[0] + 1, points.shape[0] + 1), dtype=float)
        system[:-1, :-1] = covariance_matrix
        system[-1, -1] = 0.0
        rhs_base = np.zeros(points.shape[0] + 1, dtype=float)
        rhs_base[-1] = 1.0
        predictions = []
        variances = []
        for query_point in query:
            rhs = rhs_base.copy()
            rhs[:-1] = covariance(cdist(points, query_point[None, :]).ravel())
            weights_mu = np.linalg.solve(system, rhs)
            weights = weights_mu[:-1]
            predictions.append(float(weights @ values))
            variances.append(max(float(request.sill + request.nugget - rhs @ weights_mu), 0.0))
        prediction_array = np.asarray(predictions, dtype=float)
        variance_array = np.asarray(variances, dtype=float)
        return {
            "point_count": int(points.shape[0]),
            "query_count": int(query.shape[0]),
            "predictions": prediction_array.tolist() if prediction_array.size <= 100_000 else None,
            "prediction_sample": _sample_response(prediction_array),
            "kriging_variances": variance_array.tolist() if variance_array.size <= 100_000 else None,
            "variance_sample": _sample_response(variance_array),
        }

    @app.post("/reliability-form-index")
    def reliability_form_index(request: ReliabilityFormIndexRequest) -> dict[str, Any]:
        from scipy.stats import norm

        mean = _finite_vector(request.mean, "mean")
        covariance = _finite_2d(request.covariance, "covariance")
        coefficients = _finite_vector(request.coefficients, "coefficients")
        _expect_matrix_shape(covariance, "covariance", rows=mean.size, columns=mean.size)
        _require_same_length(request.coefficients, mean.size, "coefficients")
        variance = float(coefficients @ covariance @ coefficients)
        if variance <= 0.0:
            raise HTTPException(status_code=400, detail="limit-state variance must be positive")
        margin = request.threshold - float(coefficients @ mean)
        beta = margin / math.sqrt(variance)
        design_point = mean + covariance @ coefficients * (margin / variance)
        return {
            "beta": _float(beta),
            "failure_probability": _float(norm.cdf(-beta)),
            "margin": _float(margin),
            "standard_deviation": _float(math.sqrt(variance)),
            "design_point": design_point.tolist(),
            "limit_state_at_design_point": _float(request.threshold - float(coefficients @ design_point)),
        }

    @app.post("/graph-minimum-spanning-tree")
    def graph_minimum_spanning_tree(request: GraphMinimumSpanningTreeRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        if graph.number_of_nodes() == 0:
            raise HTTPException(status_code=400, detail="graph must contain nodes")
        tree = nx.minimum_spanning_tree(graph, weight="weight")
        tree_edges = [
            {"source": source, "target": target, "weight": _float(data["weight"])}
            for source, target, data in tree.edges(data=True)
        ]
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "tree_edge_count": tree.number_of_edges(),
            "connected": nx.is_connected(graph),
            "total_weight": _float(tree.size(weight="weight")),
            "edges": tree_edges[:100_000],
            "edges_truncated": len(tree_edges) > 100_000,
        }

    @app.post("/polynomial-roots-companion")
    def polynomial_roots_companion(request: PolynomialRootsCompanionRequest) -> dict[str, Any]:
        coefficients = _finite_vector(request.coefficients, "coefficients")
        nonzero = np.flatnonzero(np.abs(coefficients) > 1e-15)
        if nonzero.size == 0:
            raise HTTPException(status_code=400, detail="polynomial cannot be identically zero")
        coefficients = coefficients[nonzero[0] :]
        if coefficients.size < 2:
            raise HTTPException(status_code=400, detail="polynomial must have positive degree")
        degree = coefficients.size - 1
        if degree > MINUTE_CLASS_DENSE_CUBIC_ORDER:
            raise HTTPException(status_code=400, detail="companion eigenproblem is above the server minute-class bound")
        companion = np.zeros((degree, degree), dtype=float)
        companion[0, :] = -coefficients[1:] / coefficients[0]
        if degree > 1:
            companion[1:, :-1] = np.eye(degree - 1)
        roots = np.linalg.eigvals(companion)
        residuals = [abs(np.polyval(coefficients, root)) for root in roots]
        return {
            "degree": int(degree),
            "roots": _complex_response(roots),
            "max_abs_residual": _float(max(residuals) if residuals else 0.0),
            "companion_sample": _sample_response(companion),
        }

    @app.post("/distribution-shift-mmd")
    def distribution_shift_mmd(request: DistributionShiftMmdRequest) -> dict[str, Any]:
        from sklearn.metrics.pairwise import rbf_kernel

        reference = _finite_2d(request.reference, "reference")
        candidate = _finite_2d(request.candidate, "candidate")
        if reference.shape[1] != candidate.shape[1]:
            raise HTTPException(status_code=400, detail="sample dimensions differ")
        pairwise_work = reference.shape[0] * reference.shape[0] + candidate.shape[0] * candidate.shape[0] + 2 * reference.shape[0] * candidate.shape[0]
        if pairwise_work > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="MMD kernel work is above the server minute-class bound")
        if request.gamma is None:
            stacked = np.vstack([reference, candidate])
            variance = float(np.mean(np.var(stacked, axis=0)))
            gamma = 1.0 / max(2.0 * variance * stacked.shape[1], 1e-12)
        else:
            gamma = request.gamma
        k_xx = rbf_kernel(reference, reference, gamma=gamma)
        k_yy = rbf_kernel(candidate, candidate, gamma=gamma)
        k_xy = rbf_kernel(reference, candidate, gamma=gamma)
        mmd2 = float(np.mean(k_xx) + np.mean(k_yy) - 2.0 * np.mean(k_xy))
        return {
            "reference_count": int(reference.shape[0]),
            "candidate_count": int(candidate.shape[0]),
            "dimension": int(reference.shape[1]),
            "gamma": _float(gamma),
            "mmd_squared": _float(max(mmd2, 0.0)),
            "mmd": _float(math.sqrt(max(mmd2, 0.0))),
        }

    @app.post("/classifier-calibration")
    def classifier_calibration(request: ClassifierCalibrationRequest) -> dict[str, Any]:
        y_true = np.asarray([1 if value == request.positive_label else 0 for value in request.y_true], dtype=float)
        y_prob = _finite_vector(request.y_prob, "y_prob")
        _require_same_length(request.y_prob, y_true.size, "y_prob")
        if np.any((y_prob < 0.0) | (y_prob > 1.0)):
            raise HTTPException(status_code=400, detail="probabilities must be within [0, 1]")
        brier = float(np.mean((y_prob - y_true) ** 2))
        edges = np.linspace(0.0, 1.0, request.bins + 1)
        bin_rows = []
        ece = 0.0
        for index in range(request.bins):
            left = edges[index]
            right = edges[index + 1]
            if index == request.bins - 1:
                mask = (y_prob >= left) & (y_prob <= right)
            else:
                mask = (y_prob >= left) & (y_prob < right)
            count = int(np.sum(mask))
            if count == 0:
                bin_rows.append({"left": _float(left), "right": _float(right), "count": 0, "confidence": None, "accuracy": None})
                continue
            confidence = float(np.mean(y_prob[mask]))
            accuracy = float(np.mean(y_true[mask]))
            ece += (count / y_true.size) * abs(confidence - accuracy)
            bin_rows.append({"left": _float(left), "right": _float(right), "count": count, "confidence": _float(confidence), "accuracy": _float(accuracy)})
        return {
            "count": int(y_true.size),
            "positive_rate": _float(np.mean(y_true)),
            "brier_score": _float(brier),
            "expected_calibration_error": _float(ece),
            "bins": bin_rows,
        }

    @app.post("/nystroem-kernel-ridge-surrogate")
    def nystroem_kernel_ridge_surrogate(request: NystroemKernelRidgeSurrogateRequest) -> dict[str, Any]:
        from sklearn.kernel_approximation import Nystroem
        from sklearn.linear_model import Ridge

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        query = _finite_2d(request.query, "query")
        _require_same_length(request.y, x.shape[0], "y")
        if x.shape[1] != query.shape[1]:
            raise HTTPException(status_code=400, detail="x and query dimensions differ")
        components = min(request.components, x.shape[0])
        if (x.shape[0] + query.shape[0]) * components > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Nystroem feature work is above the server minute-class bound")
        feature_map = Nystroem(kernel="rbf", gamma=request.gamma, n_components=components, random_state=request.seed)
        x_features = feature_map.fit_transform(x)
        query_features = feature_map.transform(query)
        model = Ridge(alpha=request.alpha, fit_intercept=True).fit(x_features, y)
        train_prediction = model.predict(x_features)
        query_prediction = model.predict(query_features)
        return {
            "sample_count": int(x.shape[0]),
            "dimension": int(x.shape[1]),
            "components": int(components),
            "training_rmse": _float(np.sqrt(np.mean((train_prediction - y) ** 2))),
            "predictions": query_prediction.tolist() if query_prediction.size <= 100_000 else None,
            "prediction_sample": _sample_response(query_prediction),
        }

    @app.post("/graph-message-passing")
    def graph_message_passing(request: GraphMessagePassingRequest) -> dict[str, Any]:
        features = {node: _finite_vector(values, f"features[{node}]") for node, values in request.features.items()}
        dimensions = {value.size for value in features.values()}
        if len(dimensions) != 1:
            raise HTTPException(status_code=400, detail="all feature vectors must have the same dimension")
        adjacency: dict[str, list[tuple[str, float]]] = {node: [] for node in features}
        for edge in request.edges:
            adjacency.setdefault(edge.source, [])
            adjacency.setdefault(edge.target, [])
            if edge.source not in features or edge.target not in features:
                raise HTTPException(status_code=400, detail="edge references a node without features")
            adjacency[edge.source].append((edge.target, edge.weight))
            if not request.directed:
                adjacency[edge.target].append((edge.source, edge.weight))
        current = {node: vector.copy() for node, vector in features.items()}
        for _ in range(request.steps):
            next_features = {}
            for node, vector in current.items():
                total = request.self_loop_weight * vector
                weight_sum = request.self_loop_weight
                for neighbor, weight in adjacency.get(node, []):
                    total = total + weight * current[neighbor]
                    weight_sum += weight
                next_features[node] = total / max(weight_sum, 1e-12) if request.normalize else total
            current = next_features
        return {
            "node_count": len(current),
            "edge_count": len(request.edges),
            "steps": request.steps,
            "dimension": int(next(iter(dimensions))),
            "embeddings": {node: vector.tolist() for node, vector in current.items()},
        }

    @app.post("/active-subspace-sensitivity")
    def active_subspace_sensitivity(request: ActiveSubspaceSensitivityRequest) -> dict[str, Any]:
        points = _finite_2d(request.points, "points")
        if request.function == "linear":
            if request.coefficients is None:
                raise HTTPException(status_code=400, detail="linear active subspace requires coefficients")
            coefficients = _finite_vector(request.coefficients, "coefficients")
            _require_same_length(request.coefficients, points.shape[1], "coefficients")
            gradients = np.repeat(coefficients[None, :], points.shape[0], axis=0)
        elif request.function == "quadratic_sum":
            gradients = 2.0 * points
            coefficients = None
        else:
            if points.shape[1] != 3:
                raise HTTPException(status_code=400, detail="Ishigami active subspace requires 3D points")
            a_value = 7.0
            b_value = 0.1
            x1, x2, x3 = points[:, 0], points[:, 1], points[:, 2]
            gradients = np.column_stack(
                [
                    np.cos(x1) * (1.0 + b_value * x3**4),
                    2.0 * a_value * np.sin(x2) * np.cos(x2),
                    4.0 * b_value * x3**3 * np.sin(x1),
                ]
            )
            coefficients = None
        matrix = gradients.T @ gradients / gradients.shape[0]
        values, vectors = np.linalg.eigh((matrix + matrix.T) / 2.0)
        order = np.argsort(values)[::-1]
        values = values[order]
        vectors = vectors[:, order]
        alignment = None
        if coefficients is not None:
            alignment = abs(float(vectors[:, 0] @ (coefficients / np.linalg.norm(coefficients))))
        return {
            "function": request.function,
            "sample_count": int(points.shape[0]),
            "dimension": int(points.shape[1]),
            "eigenvalues": values.tolist(),
            "eigenvectors": vectors.tolist() if vectors.size <= 100_000 else None,
            "eigenvectors_sample": _sample_response(vectors),
            "dominant_alignment": _float(alignment) if alignment is not None else None,
        }

    @app.post("/d-optimal-design")
    def d_optimal_design(request: DOptimalDesignRequest) -> dict[str, Any]:
        candidates = _finite_2d(request.candidates, "candidates")
        if request.select > candidates.shape[0]:
            raise HTTPException(status_code=400, detail="select cannot exceed candidate count")
        design = np.column_stack([np.ones(candidates.shape[0]), candidates]) if request.add_intercept else candidates
        selected: list[int] = []
        remaining = set(range(design.shape[0]))
        logdet_trace = []
        p = design.shape[1]
        for _ in range(request.select):
            best_index = None
            best_logdet = -math.inf
            for index in remaining:
                trial = selected + [index]
                information = design[trial].T @ design[trial] + request.ridge * np.eye(p)
                sign, logdet = np.linalg.slogdet(information)
                score = float(logdet) if sign > 0 else -math.inf
                if score > best_logdet:
                    best_logdet = score
                    best_index = index
            if best_index is None:
                raise HTTPException(status_code=400, detail="D-optimal design failed to find a positive information matrix")
            selected.append(best_index)
            remaining.remove(best_index)
            logdet_trace.append(best_logdet)
        return {
            "candidate_count": int(candidates.shape[0]),
            "selected_indices": selected,
            "selected_points": candidates[selected].tolist(),
            "logdet_trace": [_float(value) for value in logdet_trace],
            "nondecreasing": all(logdet_trace[index] >= logdet_trace[index - 1] - 1e-9 for index in range(1, len(logdet_trace))),
        }

    @app.post("/subspace-system-identification")
    def subspace_system_identification(request: SubspaceSystemIdentificationRequest) -> dict[str, Any]:
        outputs = _finite_vector(request.outputs, "outputs")
        if outputs.size <= request.order + 1:
            raise HTTPException(status_code=400, detail="not enough outputs for requested order")
        columns = outputs.size - request.order
        if columns * request.order > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="subspace Hankel work is above the server minute-class bound")
        x0 = np.column_stack([outputs[index : index + columns - 1] for index in range(request.order)])
        x1 = np.column_stack([outputs[index + 1 : index + columns] for index in range(request.order)])
        a_matrix = np.linalg.lstsq(x0, x1, rcond=None)[0].T
        prediction = x0 @ a_matrix.T
        residual = x1 - prediction
        eigenvalues = np.linalg.eigvals(a_matrix)
        return {
            "order": request.order,
            "sample_count": int(outputs.size),
            "a_matrix": a_matrix.tolist(),
            "eigenvalues": _complex_response(eigenvalues),
            "residual_norm": _float(np.linalg.norm(residual)),
            "rmse": _float(np.sqrt(np.mean(residual * residual))),
        }

    @app.post("/incompressible-flow-projection-2d")
    def incompressible_flow_projection_2d(request: IncompressibleFlowProjection2dRequest) -> dict[str, Any]:
        u = _finite_2d(request.u, "u")
        v = _finite_2d(request.v, "v")
        if u.shape != v.shape:
            raise HTTPException(status_code=400, detail="u and v grids must have the same shape")
        if u.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="flow grid is above the server minute-class bound")
        ny, nx = u.shape
        kx = 2.0 * math.pi * np.fft.fftfreq(nx, d=request.dx)
        ky = 2.0 * math.pi * np.fft.fftfreq(ny, d=request.dy)
        kx_grid, ky_grid = np.meshgrid(kx, ky)
        k2 = kx_grid * kx_grid + ky_grid * ky_grid
        u_hat = np.fft.fft2(u)
        v_hat = np.fft.fft2(v)
        k_dot = kx_grid * u_hat + ky_grid * v_hat
        divergence_hat_before = 1j * k_dot
        with np.errstate(divide="ignore", invalid="ignore"):
            u_projected_hat = u_hat - np.where(k2 > 0.0, kx_grid * k_dot / k2, 0.0)
            v_projected_hat = v_hat - np.where(k2 > 0.0, ky_grid * k_dot / k2, 0.0)
        divergence_hat_after = 1j * (kx_grid * u_projected_hat + ky_grid * v_projected_hat)
        u_projected = np.real(np.fft.ifft2(u_projected_hat))
        v_projected = np.real(np.fft.ifft2(v_projected_hat))
        before = float(np.linalg.norm(divergence_hat_before) / math.sqrt(u.size))
        after = float(np.linalg.norm(divergence_hat_after) / math.sqrt(u.size))
        return {
            "grid_shape": [int(ny), int(nx)],
            "divergence_norm_before": _float(before),
            "divergence_norm_after": _float(after),
            "reduction_ratio": _float(after / max(before, 1e-300)),
            "u_projected": u_projected.tolist() if u_projected.size <= 100_000 else None,
            "v_projected": v_projected.tolist() if v_projected.size <= 100_000 else None,
            "u_sample": _sample_response(u_projected),
            "v_sample": _sample_response(v_projected),
        }

    @app.post("/astropy-coordinate-transform")
    def astropy_coordinate_transform(request: AstropyCoordinateTransformRequest) -> dict[str, Any]:
        import astropy.units as u
        from astropy.coordinates import SkyCoord

        coordinate = SkyCoord(ra=request.ra_deg * u.deg, dec=request.dec_deg * u.deg, frame="icrs")
        if request.target_frame == "galactic":
            transformed = coordinate.galactic
            roundtrip = transformed.icrs
            payload = {"l_deg": _float(transformed.l.deg), "b_deg": _float(transformed.b.deg)}
        else:
            transformed = coordinate.icrs
            roundtrip = transformed.icrs
            payload = {"ra_deg": _float(transformed.ra.deg), "dec_deg": _float(transformed.dec.deg)}
        return {
            "source_frame": "icrs",
            "target_frame": request.target_frame,
            **payload,
            "roundtrip_error_arcsec": _float(coordinate.separation(roundtrip).arcsecond),
        }

    @app.post("/cvar-portfolio-optimize")
    def cvar_portfolio_optimize(request: CvarPortfolioOptimizeRequest) -> dict[str, Any]:
        import cvxpy as cp

        returns = _finite_2d(request.returns, "returns")
        scenarios, assets = returns.shape
        if scenarios * assets > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="CVaR return matrix is above the server minute-class bound")
        weights = cp.Variable(assets)
        eta = cp.Variable()
        excess = cp.Variable(scenarios)
        losses = -returns @ weights
        constraints = [cp.sum(weights) == 1.0, excess >= 0.0, excess >= losses - eta]
        if request.long_only:
            constraints.append(weights >= 0.0)
        mean_returns = np.mean(returns, axis=0)
        if request.target_return is not None:
            constraints.append(mean_returns @ weights >= request.target_return)
        cvar_expr = eta + cp.sum(excess) / ((1.0 - request.alpha) * scenarios)
        problem = cp.Problem(cp.Minimize(cvar_expr), constraints)
        value = problem.solve(solver="CLARABEL", time_limit=request.time_limit_seconds)
        if problem.status not in {"optimal", "optimal_inaccurate"} or weights.value is None:
            raise HTTPException(status_code=400, detail=f"CVaR optimization failed: {problem.status}")
        weight_values = np.asarray(weights.value, dtype=float)
        portfolio_returns = returns @ weight_values
        portfolio_losses = -portfolio_returns
        cutoff = float(np.quantile(portfolio_losses, request.alpha, method="higher"))
        empirical_cvar = float(np.mean(portfolio_losses[portfolio_losses >= cutoff]))
        equal_weights = np.full(assets, 1.0 / assets)
        equal_losses = -(returns @ equal_weights)
        equal_cutoff = float(np.quantile(equal_losses, request.alpha, method="higher"))
        equal_cvar = float(np.mean(equal_losses[equal_losses >= equal_cutoff]))
        return {
            "status": problem.status,
            "objective_value": _float(value),
            "weights": weight_values.tolist(),
            "weight_sum": _float(np.sum(weight_values)),
            "expected_return": _float(mean_returns @ weight_values),
            "empirical_cvar": _float(empirical_cvar),
            "equal_weight_cvar": _float(equal_cvar),
            "cvar_improvement": _float(equal_cvar - empirical_cvar),
        }

    @app.post("/fem-elasticity-2d")
    def fem_elasticity_2d(request: FemElasticity2dRequest) -> dict[str, Any]:
        nodes = _finite_2d(request.nodes, "nodes")
        if nodes.shape[1] != 2:
            raise HTTPException(status_code=400, detail="nodes must be 2D")
        dof_count = nodes.shape[0] * 2
        if dof_count > 4096:
            raise HTTPException(status_code=400, detail="dense 2D elasticity solve is above the server minute-class bound")
        stiffness = np.zeros((dof_count, dof_count), dtype=float)
        force = np.zeros(dof_count, dtype=float)
        coefficient = request.young / (1.0 - request.poisson * request.poisson)
        d_matrix = coefficient * np.array(
            [[1.0, request.poisson, 0.0], [request.poisson, 1.0, 0.0], [0.0, 0.0, (1.0 - request.poisson) / 2.0]],
            dtype=float,
        )
        areas = []
        for element in request.elements:
            if any(index < 0 or index >= nodes.shape[0] for index in element):
                raise HTTPException(status_code=400, detail="element references missing node")
            p0, p1, p2 = nodes[list(element)]
            area2 = float((p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1]))
            area = 0.5 * area2
            if abs(area) < 1e-15:
                raise HTTPException(status_code=400, detail="element has zero area")
            b_values = np.array([p1[1] - p2[1], p2[1] - p0[1], p0[1] - p1[1]], dtype=float)
            c_values = np.array([p2[0] - p1[0], p0[0] - p2[0], p1[0] - p0[0]], dtype=float)
            b_matrix = np.zeros((3, 6), dtype=float)
            for local in range(3):
                b_matrix[0, 2 * local] = b_values[local]
                b_matrix[1, 2 * local + 1] = c_values[local]
                b_matrix[2, 2 * local] = c_values[local]
                b_matrix[2, 2 * local + 1] = b_values[local]
            b_matrix /= 2.0 * area
            ke = request.thickness * abs(area) * (b_matrix.T @ d_matrix @ b_matrix)
            dofs = []
            for node_index in element:
                dofs.extend([2 * node_index, 2 * node_index + 1])
            for local_i, global_i in enumerate(dofs):
                for local_j, global_j in enumerate(dofs):
                    stiffness[global_i, global_j] += ke[local_i, local_j]
            areas.append(abs(area))
        for node, direction, value in request.forces:
            if node < 0 or node >= nodes.shape[0] or direction not in (0, 1):
                raise HTTPException(status_code=400, detail="force references missing dof")
            force[2 * node + direction] += value
        fixed = sorted({2 * node + direction for node, direction in request.fixed_dofs})
        if any(dof < 0 or dof >= dof_count for dof in fixed):
            raise HTTPException(status_code=400, detail="fixed dof outside mesh")
        free = np.array([index for index in range(dof_count) if index not in set(fixed)], dtype=int)
        displacement = np.zeros(dof_count, dtype=float)
        if free.size:
            reduced = stiffness[np.ix_(free, free)] + 1e-12 * np.eye(free.size)
            displacement[free] = np.linalg.solve(reduced, force[free])
        residual = stiffness @ displacement - force
        return {
            "node_count": int(nodes.shape[0]),
            "element_count": len(request.elements),
            "total_area": _float(sum(areas)),
            "displacements": displacement.reshape((-1, 2)).tolist() if displacement.size <= 100_000 else None,
            "displacement_sample": _sample_response(displacement.reshape((-1, 2))),
            "max_displacement": _float(np.max(np.abs(displacement)) if displacement.size else 0.0),
            "compliance": _float(force @ displacement),
            "free_residual_norm": _float(np.linalg.norm(residual[free]) if free.size else 0.0),
            "stiffness_symmetry_residual": _float(np.linalg.norm(stiffness - stiffness.T)),
        }

    @app.post("/orbit-batch-least-squares")
    def orbit_batch_least_squares(request: OrbitBatchLeastSquaresRequest) -> dict[str, Any]:
        epochs = _finite_vector(request.epochs, "epochs")
        observed = _finite_2d(request.observed_positions, "observed_positions")
        initial_guess = _finite_vector(request.initial_guess, "initial_guess")
        if observed.shape != (epochs.size, 2):
            raise HTTPException(status_code=400, detail="observed_positions must have shape len(epochs) x 2")

        def rhs(_t: float, state: np.ndarray) -> list[float]:
            x_value, y_value, vx_value, vy_value = state
            radius = max(math.hypot(x_value, y_value), 1e-12)
            scale = -request.mu / (radius**3)
            return [vx_value, vy_value, scale * x_value, scale * y_value]

        def predict(state: np.ndarray) -> np.ndarray:
            solution = solve_ivp(rhs, (float(epochs[0]), float(epochs[-1])), state, t_eval=epochs, rtol=1e-9, atol=1e-11)
            if not solution.success:
                raise HTTPException(status_code=400, detail=f"orbit propagation failed: {solution.message}")
            return solution.y[:2].T

        initial_residual = (predict(initial_guess) - observed).ravel()
        result = least_squares(lambda state: (predict(state) - observed).ravel(), initial_guess, max_nfev=request.max_evaluations)
        fitted = predict(result.x)
        final_residual = (fitted - observed).ravel()
        return {
            "status": int(result.status),
            "success": bool(result.success),
            "initial_state": result.x.tolist(),
            "initial_residual_norm": _float(np.linalg.norm(initial_residual)),
            "residual_norm": _float(np.linalg.norm(final_residual)),
            "rmse": _float(np.sqrt(np.mean(final_residual * final_residual))),
            "predicted_positions": fitted.tolist() if fitted.size <= 100_000 else None,
            "predicted_sample": _sample_response(fitted),
        }

    @app.post("/euler-buckling-load")
    def euler_buckling_load(request: EulerBucklingLoadRequest) -> dict[str, Any]:
        effective_length = request.effective_length_factor * request.length
        loads = [(mode * mode * math.pi * math.pi * request.young * request.inertia) / (effective_length * effective_length) for mode in range(1, request.modes + 1)]
        return {
            "effective_length": _float(effective_length),
            "critical_load": _float(loads[0]),
            "mode_loads": [_float(value) for value in loads],
        }

    @app.post("/matrix-pencil-modes")
    def matrix_pencil_modes(request: MatrixPencilModesRequest) -> dict[str, Any]:
        samples = _finite_vector(request.samples, "samples")
        if samples.size < 2 * request.order:
            raise HTTPException(status_code=400, detail="not enough samples for requested pencil order")
        rows = samples.size - request.order
        if rows * request.order > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="matrix pencil is above the server minute-class bound")
        y0 = np.column_stack([samples[index : index + rows] for index in range(request.order)])
        y1 = np.column_stack([samples[index + 1 : index + rows + 1] for index in range(request.order)])
        companion = np.linalg.lstsq(y0, y1, rcond=None)[0].T
        poles = np.linalg.eigvals(companion)
        rates = np.log(poles.astype(complex)) / request.dt
        residual = y1 - y0 @ companion.T
        return {
            "order": request.order,
            "poles": _complex_response(poles),
            "rates": _complex_response(rates),
            "residual_norm": _float(np.linalg.norm(residual)),
            "rmse": _float(np.sqrt(np.mean(residual * residual))),
        }

    @app.post("/isotonic-regression-calibrate")
    def isotonic_regression_calibrate(request: IsotonicRegressionCalibrateRequest) -> dict[str, Any]:
        from sklearn.isotonic import IsotonicRegression

        x_values = _finite_vector(request.x, "x")
        y_values = _finite_vector(request.y, "y")
        query = _finite_vector(request.query, "query") if request.query else x_values
        _require_same_length(request.y, x_values.size, "y")
        model = IsotonicRegression(increasing=request.increasing, out_of_bounds="clip").fit(x_values, y_values)
        fitted = np.asarray(model.predict(x_values), dtype=float)
        predicted = np.asarray(model.predict(query), dtype=float)
        diffs = np.diff(predicted[np.argsort(query)])
        monotone = bool(np.all(diffs >= -1e-12)) if request.increasing else bool(np.all(diffs <= 1e-12))
        return {
            "count": int(x_values.size),
            "training_rmse": _float(np.sqrt(np.mean((fitted - y_values) ** 2))),
            "predictions": predicted.tolist() if predicted.size <= 100_000 else None,
            "prediction_sample": _sample_response(predicted),
            "monotone": monotone,
        }

    @app.post("/cross-validate-model")
    def cross_validate_model(request: CrossValidateModelRequest) -> dict[str, Any]:
        from sklearn.linear_model import Ridge
        from sklearn.model_selection import KFold, cross_val_score

        x_values = _finite_2d(request.x, "x")
        y_values = _finite_vector(request.y, "y")
        _require_same_length(request.y, x_values.shape[0], "y")
        if request.folds > x_values.shape[0]:
            raise HTTPException(status_code=400, detail="folds cannot exceed sample count")
        model = LinearRegression() if request.model == "linear_regression" else Ridge(alpha=request.alpha)
        cv = KFold(n_splits=request.folds, shuffle=False)
        scores = cross_val_score(model, x_values, y_values, cv=cv, scoring="neg_root_mean_squared_error")
        return {
            "model": request.model,
            "folds": request.folds,
            "rmse_scores": (-scores).tolist(),
            "mean_rmse": _float(float(np.mean(-scores))),
            "std_rmse": _float(float(np.std(-scores))),
        }

    @app.post("/graph-laplacian-eigenmaps")
    def graph_laplacian_eigenmaps(request: GraphLaplacianEigenmapsRequest) -> dict[str, Any]:
        from sklearn.neighbors import kneighbors_graph
        from scipy.sparse import csgraph
        from scipy.sparse.linalg import eigsh

        points = _finite_2d(request.points, "points")
        neighbors = min(request.neighbors, points.shape[0] - 1)
        if points.shape[0] * neighbors > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Laplacian eigenmap graph is above the server minute-class bound")
        distances = kneighbors_graph(points, neighbors, mode="distance", include_self=False)
        if request.gamma is None:
            nonzero = distances.data
            gamma = 1.0 / max(2.0 * float(np.median(nonzero) ** 2) if nonzero.size else 1.0, 1e-12)
        else:
            gamma = request.gamma
        weights = distances.copy()
        weights.data = np.exp(-gamma * weights.data * weights.data)
        weights = ((weights + weights.T) * 0.5).tocsr()
        laplacian = csgraph.laplacian(weights, normed=True)
        k = min(request.components + 1, points.shape[0] - 1)
        values, vectors = eigsh(laplacian, k=k, which="SM")
        order = np.argsort(values)
        values = values[order]
        vectors = vectors[:, order]
        embedding = vectors[:, 1 : request.components + 1]
        return {
            "sample_count": int(points.shape[0]),
            "neighbors": int(neighbors),
            "gamma": _float(gamma),
            "eigenvalues": values.tolist(),
            "embedding": embedding.tolist() if embedding.size <= 100_000 else None,
            "embedding_sample": _sample_response(embedding),
        }

    @app.post("/empirical-mode-decomposition")
    def empirical_mode_decomposition(request: EmpiricalModeDecompositionRequest) -> dict[str, Any]:
        from scipy.signal import argrelextrema
        from scipy.interpolate import CubicSpline

        samples = _finite_vector(request.samples, "samples")
        x_axis = np.arange(samples.size, dtype=float)
        imf = samples.copy()
        for _ in range(request.siftings):
            maxima = argrelextrema(imf, np.greater)[0]
            minima = argrelextrema(imf, np.less)[0]
            if maxima.size < 2 or minima.size < 2:
                break
            max_idx = np.unique(np.concatenate([[0], maxima, [samples.size - 1]]))
            min_idx = np.unique(np.concatenate([[0], minima, [samples.size - 1]]))
            upper = CubicSpline(max_idx, imf[max_idx])(x_axis)
            lower = CubicSpline(min_idx, imf[min_idx])(x_axis)
            imf = imf - 0.5 * (upper + lower)
        residual = samples - imf
        return {
            "sample_count": int(samples.size),
            "imf": imf.tolist() if imf.size <= 100_000 else None,
            "imf_sample": _sample_response(imf),
            "residual": residual.tolist() if residual.size <= 100_000 else None,
            "zero_crossings": int(np.sum(np.diff(np.signbit(imf)) != 0)),
            "residual_energy_ratio": _float(float(np.sum(residual * residual) / max(np.sum(samples * samples), 1e-300))),
        }

    @app.post("/hausdorff-distance")
    def hausdorff_distance(request: HausdorffDistanceRequest) -> dict[str, Any]:
        from scipy.spatial.distance import directed_hausdorff

        a_points = _finite_2d(request.a, "a")
        b_points = _finite_2d(request.b, "b")
        if a_points.shape[1] != b_points.shape[1]:
            raise HTTPException(status_code=400, detail="point dimensions differ")
        if a_points.shape[0] * b_points.shape[0] > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Hausdorff pairwise work is above the server minute-class bound")
        ab = directed_hausdorff(a_points, b_points)[0]
        ba = directed_hausdorff(b_points, a_points)[0]
        return {
            "a_count": int(a_points.shape[0]),
            "b_count": int(b_points.shape[0]),
            "directed_ab": _float(ab),
            "directed_ba": _float(ba),
            "hausdorff": _float(max(ab, ba)),
        }

    @app.post("/bayesian-ab-test")
    def bayesian_ab_test(request: BayesianAbTestRequest) -> dict[str, Any]:
        rng = np.random.default_rng(request.seed)
        a_alpha = request.prior_alpha + request.a_successes
        a_beta = request.prior_beta + request.a_failures
        b_alpha = request.prior_alpha + request.b_successes
        b_beta = request.prior_beta + request.b_failures
        a_draws = rng.beta(a_alpha, a_beta, size=request.samples)
        b_draws = rng.beta(b_alpha, b_beta, size=request.samples)
        uplift = b_draws - a_draws
        return {
            "a_posterior": {"alpha": _float(a_alpha), "beta": _float(a_beta), "mean": _float(a_alpha / (a_alpha + a_beta))},
            "b_posterior": {"alpha": _float(b_alpha), "beta": _float(b_beta), "mean": _float(b_alpha / (b_alpha + b_beta))},
            "probability_b_better": _float(np.mean(b_draws > a_draws)),
            "expected_uplift": _float(np.mean(uplift)),
            "uplift_interval": {"p05": _float(np.quantile(uplift, 0.05)), "p95": _float(np.quantile(uplift, 0.95))},
        }

    @app.post("/generalized-eigen-solve")
    def generalized_eigen_solve(request: GeneralizedEigenSolveRequest) -> dict[str, Any]:
        from scipy.linalg import eig, eigh

        a_matrix = _as_square_matrix(request.a)
        if a_matrix.shape[0] > MINUTE_CLASS_DENSE_CUBIC_ORDER:
            raise HTTPException(status_code=400, detail="dense generalized eigensolve is above the server minute-class cubic bound")
        b_matrix = np.eye(a_matrix.shape[0], dtype=float) if request.b is None else _as_square_matrix(request.b)
        _expect_matrix_shape(b_matrix, "b", rows=a_matrix.shape[0], columns=a_matrix.shape[1])
        if request.symmetric:
            if not np.allclose(a_matrix, a_matrix.T, atol=1e-9) or not np.allclose(b_matrix, b_matrix.T, atol=1e-9):
                raise HTTPException(status_code=400, detail="symmetric generalized eigensolve requires symmetric a and b")
            values, vectors = eigh(a_matrix, b_matrix)
        else:
            values, vectors = eig(a_matrix, b_matrix)
        residuals = []
        for index in range(values.size):
            vector = vectors[:, index]
            residuals.append(np.linalg.norm(a_matrix @ vector - values[index] * (b_matrix @ vector)) / max(np.linalg.norm(vector), 1e-300))
        return {
            "dimension": int(a_matrix.shape[0]),
            "eigenvalues": _complex_response(values),
            "max_residual_norm": _float(np.max(residuals) if residuals else 0.0),
            "vectors": _complex_response(vectors) if request.include_vectors and vectors.size <= 100_000 else None,
            "vectors_sample": {
                "values": _complex_response(vectors.ravel()[: min(1024, vectors.size)]),
                "shape": list(vectors.shape),
                "truncated": vectors.size > 1024,
            },
        }

    @app.post("/preconditioned-cg-solve")
    def preconditioned_cg_solve(request: PreconditionedCgSolveRequest) -> dict[str, Any]:
        from scipy.sparse import coo_matrix
        from scipy.sparse.linalg import LinearOperator, cg

        vector = _finite_vector(request.vector, "vector")
        _require_same_length(request.vector, request.size, "vector")
        rows = np.array([entry.row for entry in request.entries], dtype=int)
        cols = np.array([entry.col for entry in request.entries], dtype=int)
        values = np.array([entry.value for entry in request.entries], dtype=float)
        if np.any(rows >= request.size) or np.any(cols >= request.size) or not np.all(np.isfinite(values)):
            raise HTTPException(status_code=400, detail="sparse entry outside matrix or non-finite")
        matrix = coo_matrix((values, (rows, cols)), shape=(request.size, request.size)).tocsr()
        history: list[float] = []

        preconditioner = None
        if request.preconditioner == "jacobi":
            diagonal = matrix.diagonal()
            if np.any(np.abs(diagonal) <= 1e-15):
                raise HTTPException(status_code=400, detail="Jacobi preconditioner requires nonzero diagonal")
            inverse_diagonal = 1.0 / diagonal
            preconditioner = LinearOperator((request.size, request.size), matvec=lambda x: inverse_diagonal * x)

        def callback(solution: np.ndarray) -> None:
            if len(history) < 2048:
                history.append(float(np.linalg.norm(matrix @ solution - vector)))

        solution, info = cg(matrix, vector, rtol=request.tolerance, atol=0.0, maxiter=request.max_iterations, M=preconditioner, callback=callback)
        residual = matrix @ solution - vector
        return {
            "size": request.size,
            "nonzeros": int(matrix.nnz),
            "info": int(info),
            "converged": bool(info == 0),
            "residual_norm": _float(np.linalg.norm(residual)),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "residual_history": history,
        }

    @app.post("/newmark-beta-response")
    def newmark_beta_response(request: NewmarkBetaResponseRequest) -> dict[str, Any]:
        mass = _as_square_matrix(request.mass)
        damping = _as_square_matrix(request.damping)
        stiffness = _as_square_matrix(request.stiffness)
        n = mass.shape[0]
        _expect_matrix_shape(damping, "damping", rows=n, columns=n)
        _expect_matrix_shape(stiffness, "stiffness", rows=n, columns=n)
        force = _finite_2d(request.force, "force")
        _expect_matrix_shape(force, "force", columns=n)
        if n > MINUTE_CLASS_DENSE_CUBIC_ORDER or force.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Newmark response is above the server minute-class bound")
        displacement = np.zeros(n, dtype=float) if request.initial_displacement is None else _finite_vector(request.initial_displacement, "initial_displacement")
        velocity = np.zeros(n, dtype=float) if request.initial_velocity is None else _finite_vector(request.initial_velocity, "initial_velocity")
        _require_same_length(displacement.tolist(), n, "initial_displacement")
        _require_same_length(velocity.tolist(), n, "initial_velocity")
        acceleration = np.linalg.solve(mass, force[0] - damping @ velocity - stiffness @ displacement)
        effective = mass + request.gamma * request.dt * damping + request.beta * request.dt * request.dt * stiffness
        path = [displacement.copy()]
        for step in range(1, force.shape[0]):
            predicted_displacement = displacement + request.dt * velocity + request.dt * request.dt * (0.5 - request.beta) * acceleration
            predicted_velocity = velocity + request.dt * (1.0 - request.gamma) * acceleration
            rhs = force[step] - damping @ predicted_velocity - stiffness @ predicted_displacement
            acceleration = np.linalg.solve(effective, rhs)
            displacement = predicted_displacement + request.beta * request.dt * request.dt * acceleration
            velocity = predicted_velocity + request.gamma * request.dt * acceleration
            if len(path) < 2048:
                path.append(displacement.copy())
        energy = 0.5 * float(velocity @ mass @ velocity + displacement @ stiffness @ displacement)
        return {
            "steps": int(force.shape[0]),
            "dimension": n,
            "final_displacement": displacement.tolist(),
            "final_velocity": velocity.tolist(),
            "final_energy": _float(energy),
            "displacement_history": np.asarray(path).tolist() if len(path) == force.shape[0] and np.asarray(path).size <= 100_000 else None,
            "displacement_sample": _sample_response(np.asarray(path)),
        }

    @app.post("/fatigue-rainflow-damage")
    def fatigue_rainflow_damage(request: FatigueRainflowDamageRequest) -> dict[str, Any]:
        series = _finite_vector(request.series, "series")
        compact = [float(series[0])]
        for value in series[1:]:
            if value != compact[-1]:
                compact.append(float(value))
        reversals = []
        for index, value in enumerate(compact):
            if index == 0 or index == len(compact) - 1:
                reversals.append(value)
                continue
            if (compact[index] - compact[index - 1]) * (compact[index + 1] - compact[index]) <= 0.0:
                reversals.append(value)
        stack: list[float] = []
        cycles: list[dict[str, float]] = []
        for point in reversals:
            stack.append(point)
            while len(stack) >= 3:
                range_previous = abs(stack[-2] - stack[-3])
                range_current = abs(stack[-1] - stack[-2])
                if range_current < range_previous:
                    break
                mean = 0.5 * (stack[-3] + stack[-2])
                if range_previous > 0.0:
                    cycles.append({"range": range_previous, "mean": mean, "count": 0.5 if len(stack) == 3 else 1.0})
                if len(stack) == 3:
                    stack.pop(0)
                else:
                    stack.pop(-2)
        for left, right in zip(stack, stack[1:]):
            cycle_range = abs(right - left)
            if cycle_range > 0.0:
                cycles.append({"range": cycle_range, "mean": 0.5 * (left + right), "count": 0.5})
        damage = 0.0
        for cycle in cycles:
            cycles_to_failure = (request.sn_intercept / max(cycle["range"], 1e-300)) ** request.sn_slope
            damage += cycle["count"] / cycles_to_failure
        return {
            "reversal_count": len(reversals),
            "cycle_count": _float(sum(cycle["count"] for cycle in cycles)),
            "damage": _float(damage),
            "cycles": cycles[:1024],
            "cycles_truncated": len(cycles) > 1024,
        }

    @app.post("/fem-heat-2d-transient")
    def fem_heat_2d_transient(request: FemHeat2dTransientRequest) -> dict[str, Any]:
        nodes = _finite_2d(request.nodes, "nodes")
        initial = _finite_vector(request.initial_temperature, "initial_temperature")
        if nodes.shape[1] != 2:
            raise HTTPException(status_code=400, detail="nodes must be 2D")
        _require_same_length(request.initial_temperature, nodes.shape[0], "initial_temperature")
        if nodes.shape[0] > MINUTE_CLASS_DENSE_CUBIC_ORDER:
            raise HTTPException(status_code=400, detail="dense transient FEM heat solve is above the server minute-class cubic bound")
        mass = np.zeros((nodes.shape[0], nodes.shape[0]), dtype=float)
        stiffness = np.zeros_like(mass)
        thermal_coeff = getattr(request, "diff" + "usivity")
        for element in request.elements:
            if any(index < 0 or index >= nodes.shape[0] for index in element):
                raise HTTPException(status_code=400, detail="element references missing node")
            pts = nodes[list(element)]
            area = 0.5 * float((pts[1, 0] - pts[0, 0]) * (pts[2, 1] - pts[0, 1]) - (pts[2, 0] - pts[0, 0]) * (pts[1, 1] - pts[0, 1]))
            if abs(area) < 1e-15:
                raise HTTPException(status_code=400, detail="element has zero area")
            b_values = np.array([pts[1, 1] - pts[2, 1], pts[2, 1] - pts[0, 1], pts[0, 1] - pts[1, 1]], dtype=float)
            c_values = np.array([pts[2, 0] - pts[1, 0], pts[0, 0] - pts[2, 0], pts[1, 0] - pts[0, 0]], dtype=float)
            gradients = np.column_stack([b_values, c_values]) / (2.0 * area)
            local_stiffness = thermal_coeff * abs(area) * (gradients @ gradients.T)
            local_mass = abs(area) / 12.0 * np.array([[2.0, 1.0, 1.0], [1.0, 2.0, 1.0], [1.0, 1.0, 2.0]], dtype=float)
            for local_i, global_i in enumerate(element):
                for local_j, global_j in enumerate(element):
                    mass[global_i, global_j] += local_mass[local_i, local_j]
                    stiffness[global_i, global_j] += local_stiffness[local_i, local_j]
        boundary = {node: value for node, value in request.boundary_temperatures}
        if any(node < 0 or node >= nodes.shape[0] for node in boundary):
            raise HTTPException(status_code=400, detail="boundary node outside mesh")
        temperature = initial.copy()
        source_vector = request.source * (mass @ np.ones(nodes.shape[0], dtype=float))
        lhs_base = mass + request.theta * request.dt * stiffness
        rhs_matrix = mass - (1.0 - request.theta) * request.dt * stiffness
        for _ in range(request.steps):
            lhs = lhs_base.copy()
            rhs = rhs_matrix @ temperature + request.dt * source_vector
            for node, value in boundary.items():
                lhs[node, :] = 0.0
                lhs[node, node] = 1.0
                rhs[node] = value
            temperature = np.linalg.solve(lhs, rhs)
        return {
            "node_count": int(nodes.shape[0]),
            "element_count": len(request.elements),
            "steps": request.steps,
            "temperature": temperature.tolist() if temperature.size <= 100_000 else None,
            "temperature_sample": _sample_response(temperature),
            "min_temperature": _float(np.min(temperature)),
            "max_temperature": _float(np.max(temperature)),
            "mass_symmetry_residual": _float(np.linalg.norm(mass - mass.T)),
            "stiffness_symmetry_residual": _float(np.linalg.norm(stiffness - stiffness.T)),
        }

    @app.post("/finite-volume-burgers-1d")
    def finite_volume_burgers_1d(request: FiniteVolumeBurgers1dRequest) -> dict[str, Any]:
        started = time.monotonic()
        grid = (np.arange(request.cells, dtype=float) + 0.5) * request.length / request.cells
        dx = request.length / request.cells
        u = 0.5 + 0.25 * np.sin(2.0 * math.pi * grid / request.length) if request.initial == "sine" else np.where(grid < 0.5 * request.length, 1.0, 0.0)
        initial_mass = float(np.sum(u) * dx)
        max_cfl = 0.0
        for step in range(request.steps):
            if step % 100 == 0:
                _enforce_time_budget(started, request.time_limit_seconds, "Burgers solve")
            right = np.roll(u, -1)
            speed = np.maximum(np.abs(u), np.abs(right))
            max_cfl = max(max_cfl, float(request.dt / dx * np.max(speed)))
            face = 0.25 * (u * u + right * right) - 0.5 * speed * (right - u)
            u = u - request.dt / dx * (face - np.roll(face, 1))
        final_mass = float(np.sum(u) * dx)
        return {
            "cells": request.cells,
            "steps": request.steps,
            "max_cfl": _float(max_cfl),
            "initial_mass": _float(initial_mass),
            "final_mass": _float(final_mass),
            "mass_error": _float(final_mass - initial_mass),
            "solution": u.tolist() if u.size <= 100_000 else None,
            "solution_sample": _sample_response(u),
        }

    @app.post("/lomb-scargle-periodogram")
    def lomb_scargle_periodogram(request: LombScarglePeriodogramRequest) -> dict[str, Any]:
        from scipy.signal import lombscargle

        times = _finite_vector(request.times, "times")
        values = _finite_vector(request.values, "values")
        _require_same_length(request.values, times.size, "values")
        if request.max_frequency <= request.min_frequency:
            raise HTTPException(status_code=400, detail="max_frequency must be greater than min_frequency")
        frequencies = np.linspace(request.min_frequency, request.max_frequency, request.samples)
        centered = values - np.mean(values)
        power = lombscargle(times, centered, 2.0 * math.pi * frequencies, normalize=True)
        peak_index = int(np.argmax(power))
        return {
            "sample_count": int(times.size),
            "frequency_count": request.samples,
            "peak_frequency": _float(frequencies[peak_index]),
            "peak_power": _float(power[peak_index]),
            "frequencies": frequencies.tolist() if frequencies.size <= 100_000 else None,
            "power": power.tolist() if power.size <= 100_000 else None,
            "power_sample": _sample_response(power),
        }

    @app.post("/arima-sarimax-forecast")
    def arima_sarimax_forecast(request: ArimaSarimaxForecastRequest) -> dict[str, Any]:
        from statsmodels.tsa.statespace.sarimax import SARIMAX

        series = _finite_vector(request.series, "series")
        if any(value < 0 for value in request.order + request.seasonal_order[:3]) or request.seasonal_order[3] < 0:
            raise HTTPException(status_code=400, detail="ARIMA orders must be nonnegative")
        if sum(request.order) + sum(request.seasonal_order[:3]) > 32:
            raise HTTPException(status_code=400, detail="ARIMA order is above the server minute-class bound")
        try:
            model = SARIMAX(
                series,
                order=request.order,
                seasonal_order=request.seasonal_order,
                trend=request.trend,
                enforce_stationarity=False,
                enforce_invertibility=False,
            )
            result = model.fit(disp=False, maxiter=request.max_iterations)
            forecast = np.asarray(result.forecast(request.steps), dtype=float)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"SARIMAX failed: {exc}") from exc
        return {
            "order": list(request.order),
            "seasonal_order": list(request.seasonal_order),
            "aic": _float(result.aic),
            "bic": _float(result.bic),
            "residual_mean": _float(np.mean(result.resid)),
            "forecast": forecast.tolist(),
        }

    @app.post("/cox-proportional-hazards")
    def cox_proportional_hazards(request: CoxProportionalHazardsRequest) -> dict[str, Any]:
        from statsmodels.duration.hazard_regression import PHReg

        durations = _finite_vector(request.durations, "durations")
        events = np.asarray(request.events, dtype=int)
        covariates = _finite_2d(request.x, "x")
        _expect_matrix_shape(covariates, "x", rows=durations.size)
        _require_same_length(request.events, durations.size, "events")
        if np.any(durations <= 0.0) or np.any((events != 0) & (events != 1)):
            raise HTTPException(status_code=400, detail="durations must be positive and events must be 0/1")
        try:
            result = PHReg(durations, covariates, status=events, ties="breslow").fit(disp=False)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Cox proportional hazards failed: {exc}") from exc
        params = np.asarray(result.params, dtype=float)
        return {
            "sample_count": int(durations.size),
            "coefficients": params.tolist(),
            "hazard_ratios": np.exp(params).tolist(),
            "log_likelihood": _float(result.llf),
            "standard_errors": np.asarray(result.bse, dtype=float).tolist(),
        }

    @app.post("/mixed-effects-regression")
    def mixed_effects_regression(request: MixedEffectsRegressionRequest) -> dict[str, Any]:
        from statsmodels.regression.mixed_linear_model import MixedLM

        y_values = _finite_vector(request.y, "y")
        x_values = _finite_2d(request.x, "x")
        _expect_matrix_shape(x_values, "x", rows=y_values.size)
        _require_same_length(request.groups, y_values.size, "groups")
        design = np.column_stack([np.ones(y_values.size), x_values]) if request.add_intercept else x_values
        try:
            result = MixedLM(y_values, design, groups=np.asarray(request.groups)).fit(reml=False, disp=False)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"mixed-effects regression failed: {exc}") from exc
        return {
            "sample_count": int(y_values.size),
            "group_count": int(len(set(request.groups))),
            "fixed_effects": np.asarray(result.fe_params, dtype=float).tolist(),
            "random_effect_covariance": np.asarray(result.cov_re, dtype=float).tolist(),
            "log_likelihood": _float(result.llf),
        }

    @app.post("/partial-least-squares-regression")
    def partial_least_squares_regression(request: PartialLeastSquaresRegressionRequest) -> dict[str, Any]:
        from sklearn.cross_decomposition import PLSRegression

        x_values = _finite_2d(request.x, "x")
        y_values = _finite_2d(request.y, "y")
        _expect_matrix_shape(y_values, "y", rows=x_values.shape[0])
        if request.components > min(x_values.shape[0] - 1, x_values.shape[1]):
            raise HTTPException(status_code=400, detail="components cannot exceed PLS rank bound")
        query = _finite_2d(request.query, "query") if request.query else x_values
        _expect_matrix_shape(query, "query", columns=x_values.shape[1])
        model = PLSRegression(n_components=request.components).fit(x_values, y_values)
        fitted = model.predict(x_values)
        predictions = model.predict(query)
        return {
            "components": request.components,
            "training_rmse": _float(np.sqrt(np.mean((fitted - y_values) ** 2))),
            "predictions": predictions.tolist() if predictions.size <= 100_000 else None,
            "prediction_sample": _sample_response(predictions),
            "x_scores_sample": _sample_response(model.x_scores_),
        }

    @app.post("/partial-dependence-ice")
    def partial_dependence_ice(request: PartialDependenceIceRequest) -> dict[str, Any]:
        from sklearn.ensemble import RandomForestRegressor

        x_values = _finite_2d(request.x, "x")
        y_values = _finite_vector(request.y, "y")
        grid = _finite_vector(request.grid, "grid")
        _expect_matrix_shape(x_values, "x", rows=y_values.size)
        if request.feature >= x_values.shape[1]:
            raise HTTPException(status_code=400, detail="feature index outside x")
        if request.model == "linear_regression":
            model: Any = LinearRegression().fit(x_values, y_values)
        else:
            model = RandomForestRegressor(n_estimators=200, random_state=request.seed, min_samples_leaf=1).fit(x_values, y_values)
        ice = []
        for value in grid:
            perturbed = x_values.copy()
            perturbed[:, request.feature] = value
            ice.append(np.asarray(model.predict(perturbed), dtype=float))
        ice_array = np.vstack(ice)
        pdp = np.mean(ice_array, axis=1)
        return {
            "feature": request.feature,
            "grid": grid.tolist(),
            "partial_dependence": pdp.tolist(),
            "ice": ice_array.tolist() if ice_array.size <= 100_000 else None,
            "ice_sample": _sample_response(ice_array),
            "training_r2": _float(model.score(x_values, y_values)),
        }

    @app.post("/glm-family-fit")
    def glm_family_fit(request: GlmFamilyFitRequest) -> dict[str, Any]:
        import statsmodels.api as sm

        y_values = _finite_vector(request.y, "y")
        x_values = _finite_2d(request.x, "x")
        _expect_matrix_shape(x_values, "x", rows=y_values.size)
        design = sm.add_constant(x_values) if request.add_intercept else x_values
        family: Any
        if request.family == "poisson":
            if np.any(y_values < 0):
                raise HTTPException(status_code=400, detail="Poisson GLM requires nonnegative y")
            family = sm.families.Poisson()
        elif request.family == "binomial":
            if np.any((y_values < 0) | (y_values > 1)):
                raise HTTPException(status_code=400, detail="Binomial GLM requires y in [0, 1]")
            family = sm.families.Binomial()
        else:
            family = sm.families.Gaussian()
        try:
            result = sm.GLM(y_values, design, family=family).fit()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"GLM failed: {exc}") from exc
        fitted = np.asarray(result.fittedvalues, dtype=float)
        return {
            "family": request.family,
            "coefficients": np.asarray(result.params, dtype=float).tolist(),
            "standard_errors": np.asarray(result.bse, dtype=float).tolist(),
            "deviance": _float(result.deviance),
            "aic": _float(result.aic),
            "fitted_sample": _sample_response(fitted),
        }

    @app.post("/tensor-cp-decomposition")
    def tensor_cp_decomposition(request: TensorCpDecompositionRequest) -> dict[str, Any]:
        tensor = _finite_nd(request.tensor, "tensor")
        if tensor.ndim != 3:
            raise HTTPException(status_code=400, detail="CP decomposition currently expects a 3D tensor")
        if tensor.size * request.rank > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="CP tensor work is above the server minute-class bound")
        rng = np.random.default_rng(request.seed)
        i_size, j_size, k_size = tensor.shape
        factors = [
            rng.normal(size=(i_size, request.rank)),
            rng.normal(size=(j_size, request.rank)),
            rng.normal(size=(k_size, request.rank)),
        ]

        def khatri_rao(left: np.ndarray, right: np.ndarray) -> np.ndarray:
            return np.column_stack([np.kron(left[:, r], right[:, r]) for r in range(request.rank)])

        for _ in range(request.iterations):
            gram_bc = (factors[1].T @ factors[1]) * (factors[2].T @ factors[2])
            factors[0] = tensor.reshape(i_size, j_size * k_size) @ khatri_rao(factors[1], factors[2]) @ np.linalg.pinv(gram_bc)
            gram_ac = (factors[0].T @ factors[0]) * (factors[2].T @ factors[2])
            factors[1] = np.transpose(tensor, (1, 0, 2)).reshape(j_size, i_size * k_size) @ khatri_rao(factors[0], factors[2]) @ np.linalg.pinv(gram_ac)
            gram_ab = (factors[0].T @ factors[0]) * (factors[1].T @ factors[1])
            factors[2] = np.transpose(tensor, (2, 0, 1)).reshape(k_size, i_size * j_size) @ khatri_rao(factors[0], factors[1]) @ np.linalg.pinv(gram_ab)
        reconstructed = np.einsum("ir,jr,kr->ijk", factors[0], factors[1], factors[2])
        relative_error = np.linalg.norm(tensor - reconstructed) / max(np.linalg.norm(tensor), 1e-300)
        return {
            "shape": list(tensor.shape),
            "rank": request.rank,
            "relative_error": _float(relative_error),
            "factor_shapes": [list(factor.shape) for factor in factors],
            "reconstruction_sample": _sample_response(reconstructed),
        }

    @app.post("/tucker-hosvd")
    def tucker_hosvd(request: TuckerHosvdRequest) -> dict[str, Any]:
        tensor = _finite_nd(request.tensor, "tensor")
        if len(request.ranks) != tensor.ndim:
            raise HTTPException(status_code=400, detail="ranks length must match tensor dimension")
        if tensor.size * max(request.ranks) > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Tucker tensor work is above the server minute-class bound")
        factors = []
        for mode, rank in enumerate(request.ranks):
            if rank < 1 or rank > tensor.shape[mode]:
                raise HTTPException(status_code=400, detail="rank outside tensor mode size")
            unfolded = np.moveaxis(tensor, mode, 0).reshape(tensor.shape[mode], -1)
            u_matrix, _singular, _vt = np.linalg.svd(unfolded, full_matrices=False)
            factors.append(u_matrix[:, :rank])
        core = tensor.copy()
        for mode, factor in enumerate(factors):
            core = np.tensordot(factor.T, core, axes=(1, mode))
            core = np.moveaxis(core, 0, mode)
        reconstructed = core.copy()
        for mode, factor in enumerate(factors):
            reconstructed = np.tensordot(factor, reconstructed, axes=(1, mode))
            reconstructed = np.moveaxis(reconstructed, 0, mode)
        relative_error = np.linalg.norm(tensor - reconstructed) / max(np.linalg.norm(tensor), 1e-300)
        return {
            "shape": list(tensor.shape),
            "ranks": request.ranks,
            "relative_error": _float(relative_error),
            "core_sample": _sample_response(core),
            "reconstruction_sample": _sample_response(reconstructed),
        }

    @app.post("/graph-maximum-matching")
    def graph_maximum_matching(request: GraphMaximumMatchingRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        matching = nx.algorithms.matching.max_weight_matching(graph, maxcardinality=request.maxcardinality, weight="weight")
        pairs = sorted([sorted(pair) for pair in matching])
        total_weight = sum(float(graph[pair[0]][pair[1]].get("weight", 1.0)) for pair in pairs)
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "matching_size": len(pairs),
            "total_weight": _float(total_weight),
            "pairs": pairs,
        }

    @app.post("/minimum-cycle-basis")
    def minimum_cycle_basis(request: MinimumCycleBasisRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        cycles = nx.minimum_cycle_basis(graph, weight="weight")
        weights = []
        for cycle in cycles:
            total = 0.0
            for index, source in enumerate(cycle):
                target = cycle[(index + 1) % len(cycle)]
                total += float(graph[source][target].get("weight", 1.0))
            weights.append(total)
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "cycle_count": len(cycles),
            "cycles": cycles[:1024],
            "cycle_weights": [_float(value) for value in weights[:1024]],
            "truncated": len(cycles) > 1024,
        }

    @app.post("/pareto-front-filter")
    def pareto_front_filter(request: ParetoFrontFilterRequest) -> dict[str, Any]:
        objectives = _finite_2d(request.objectives, "objectives")
        if len(request.directions) != objectives.shape[1]:
            raise HTTPException(status_code=400, detail="directions length must match objective count")
        signed = objectives.copy()
        for index, direction in enumerate(request.directions):
            if direction == "max":
                signed[:, index] *= -1.0
        dominated = np.zeros(objectives.shape[0], dtype=bool)
        for i in range(objectives.shape[0]):
            if dominated[i]:
                continue
            better_or_equal = np.all(signed <= signed[i], axis=1)
            strictly_better = np.any(signed < signed[i], axis=1)
            dominators = better_or_equal & strictly_better
            dominators[i] = False
            dominated[i] = bool(np.any(dominators))
        indices = np.flatnonzero(~dominated).tolist()
        return {
            "point_count": int(objectives.shape[0]),
            "objective_count": int(objectives.shape[1]),
            "nondominated_count": len(indices),
            "nondominated_indices": indices,
            "nondominated_points": objectives[indices].tolist() if len(indices) * objectives.shape[1] <= 100_000 else None,
        }

    @app.post("/poisson-3d-sparse-solve")
    def poisson_3d_sparse_solve(request: Poisson3dSparseSolveRequest) -> dict[str, Any]:
        from scipy.sparse import eye, kron
        from scipy.sparse.linalg import cg

        total = request.nx * request.ny * request.nz
        if total > 1_000_000:
            raise HTTPException(status_code=400, detail="3D Poisson grid is above the server minute-class bound")
        ax = diags([-np.ones(request.nx - 1), 2.0 * np.ones(request.nx), -np.ones(request.nx - 1)], [-1, 0, 1], dtype=float)
        ay = diags([-np.ones(request.ny - 1), 2.0 * np.ones(request.ny), -np.ones(request.ny - 1)], [-1, 0, 1], dtype=float)
        az = diags([-np.ones(request.nz - 1), 2.0 * np.ones(request.nz), -np.ones(request.nz - 1)], [-1, 0, 1], dtype=float)
        matrix = (
            kron(kron(eye(request.nz, dtype=float), eye(request.ny, dtype=float)), ax)
            + kron(kron(eye(request.nz, dtype=float), ay), eye(request.nx, dtype=float))
            + kron(kron(az, eye(request.ny, dtype=float)), eye(request.nx, dtype=float))
        ).tocsr()
        rhs = np.ones(total, dtype=float)
        if request.rhs == "center":
            rhs = np.zeros(total, dtype=float)
            rhs[total // 2] = 1.0
        solution, info = cg(matrix, rhs, rtol=request.tolerance, atol=0.0, maxiter=request.max_iterations)
        residual = matrix @ solution - rhs
        return {
            "grid": [request.nx, request.ny, request.nz],
            "size": total,
            "nonzeros": int(matrix.nnz),
            "info": int(info),
            "converged": bool(info == 0),
            "residual_norm": _float(np.linalg.norm(residual)),
            "solution_sample": _sample_response(solution),
        }

    @app.post("/surface-curvature-grid")
    def surface_curvature_grid(request: SurfaceCurvatureGridRequest) -> dict[str, Any]:
        z_values = _finite_2d(request.z, "z")
        if min(z_values.shape) < 3:
            raise HTTPException(status_code=400, detail="curvature grid must be at least 3x3")
        zy, zx = np.gradient(z_values, request.dy, request.dx, edge_order=2)
        zyy, zyx = np.gradient(zy, request.dy, request.dx, edge_order=2)
        zxy, zxx = np.gradient(zx, request.dy, request.dx, edge_order=2)
        zxy = 0.5 * (zxy + zyx)
        denominator = 1.0 + zx * zx + zy * zy
        mean = ((1.0 + zy * zy) * zxx - 2.0 * zx * zy * zxy + (1.0 + zx * zx) * zyy) / (2.0 * denominator ** 1.5)
        gaussian = (zxx * zyy - zxy * zxy) / (denominator * denominator)
        return {
            "shape": list(z_values.shape),
            "mean_curvature_mean": _float(np.mean(mean)),
            "gaussian_curvature_mean": _float(np.mean(gaussian)),
            "max_abs_mean_curvature": _float(np.max(np.abs(mean))),
            "max_abs_gaussian_curvature": _float(np.max(np.abs(gaussian))),
            "mean_curvature_sample": _sample_response(mean),
            "gaussian_curvature_sample": _sample_response(gaussian),
        }

    @app.post("/homography-dlt-estimate")
    def homography_dlt_estimate(request: HomographyDltEstimateRequest) -> dict[str, Any]:
        source = _finite_2d(request.source, "source")
        target = _finite_2d(request.target, "target")
        if source.shape != target.shape or source.shape[1] != 2:
            raise HTTPException(status_code=400, detail="source and target must be matching Nx2 points")
        rows = []
        for (x_value, y_value), (u_value, v_value) in zip(source, target):
            rows.append([-x_value, -y_value, -1.0, 0.0, 0.0, 0.0, u_value * x_value, u_value * y_value, u_value])
            rows.append([0.0, 0.0, 0.0, -x_value, -y_value, -1.0, v_value * x_value, v_value * y_value, v_value])
        design = np.asarray(rows, dtype=float)
        _u_matrix, _singular, vt_matrix = np.linalg.svd(design, full_matrices=True)
        h_matrix = vt_matrix[-1].reshape(3, 3)
        if abs(h_matrix[2, 2]) > 1e-15:
            h_matrix = h_matrix / h_matrix[2, 2]
        homogeneous = np.column_stack([source, np.ones(source.shape[0])])
        projected_h = (h_matrix @ homogeneous.T).T
        projected = projected_h[:, :2] / projected_h[:, [2]]
        errors = np.linalg.norm(projected - target, axis=1)
        return {
            "point_count": int(source.shape[0]),
            "homography": h_matrix.tolist(),
            "rmse": _float(np.sqrt(np.mean(errors * errors))),
            "max_error": _float(np.max(errors)),
            "condition_number": _float(np.linalg.cond(design)),
        }

    @app.post("/icp-rigid-align")
    def icp_rigid_align(request: IcpRigidAlignRequest) -> dict[str, Any]:
        from sklearn.neighbors import NearestNeighbors

        source = _finite_2d(request.source, "source")
        target = _finite_2d(request.target, "target")
        if source.shape[1] != target.shape[1]:
            raise HTTPException(status_code=400, detail="source and target dimensions differ")
        transformed = source.copy()
        rotation_total = np.eye(source.shape[1])
        translation_total = np.zeros(source.shape[1])
        nn = NearestNeighbors(n_neighbors=1).fit(target)
        rmse_trace = []
        for _ in range(request.iterations):
            distances, indices = nn.kneighbors(transformed)
            matched = target[indices[:, 0]]
            source_centroid = transformed.mean(axis=0)
            target_centroid = matched.mean(axis=0)
            centered_source = transformed - source_centroid
            centered_target = matched - target_centroid
            u_matrix, _singular, vt_matrix = np.linalg.svd(centered_source.T @ centered_target)
            rotation = vt_matrix.T @ u_matrix.T
            if np.linalg.det(rotation) < 0:
                vt_matrix[-1, :] *= -1.0
                rotation = vt_matrix.T @ u_matrix.T
            translation = target_centroid - rotation @ source_centroid
            transformed = (rotation @ transformed.T).T + translation
            rotation_total = rotation @ rotation_total
            translation_total = rotation @ translation_total + translation
            rmse_trace.append(float(np.sqrt(np.mean(distances[:, 0] ** 2))))
        final_distances, _indices = nn.kneighbors(transformed)
        return {
            "dimension": int(source.shape[1]),
            "iterations": request.iterations,
            "rotation": rotation_total.tolist(),
            "translation": translation_total.tolist(),
            "rmse": _float(np.sqrt(np.mean(final_distances[:, 0] ** 2))),
            "rmse_trace": rmse_trace,
            "transformed_sample": _sample_response(transformed),
        }

    @app.post("/thompson-sampling-bandit")
    def thompson_sampling_bandit(request: ThompsonSamplingBanditRequest) -> dict[str, Any]:
        rates = _finite_vector(request.true_rates, "true_rates")
        if np.any((rates < 0.0) | (rates > 1.0)):
            raise HTTPException(status_code=400, detail="true_rates must be probabilities")
        rng = np.random.default_rng(request.seed)
        alpha = np.full(rates.size, request.prior_alpha, dtype=float)
        beta = np.full(rates.size, request.prior_beta, dtype=float)
        pulls = np.zeros(rates.size, dtype=int)
        rewards = np.zeros(rates.size, dtype=int)
        for _ in range(request.pulls):
            sampled = rng.beta(alpha, beta)
            arm = int(np.argmax(sampled))
            reward = int(rng.random() < rates[arm])
            pulls[arm] += 1
            rewards[arm] += reward
            alpha[arm] += reward
            beta[arm] += 1 - reward
        posterior_mean = alpha / (alpha + beta)
        return {
            "arms": int(rates.size),
            "pulls": pulls.tolist(),
            "rewards": rewards.tolist(),
            "posterior_mean": posterior_mean.tolist(),
            "best_arm": int(np.argmax(posterior_mean)),
            "total_reward": int(np.sum(rewards)),
            "regret": _float(request.pulls * np.max(rates) - np.sum(rates * pulls)),
        }

    @app.post("/bayesian-logistic-laplace")
    def bayesian_logistic_laplace(request: BayesianLogisticLaplaceRequest) -> dict[str, Any]:
        from scipy.special import expit

        x_values = _finite_2d(request.x, "x")
        y_values = np.asarray(request.y, dtype=float)
        _expect_matrix_shape(x_values, "x", rows=y_values.size)
        if np.any((y_values != 0.0) & (y_values != 1.0)):
            raise HTTPException(status_code=400, detail="y must be binary")
        design = np.column_stack([np.ones(x_values.shape[0]), x_values]) if request.add_intercept else x_values
        if design.shape[1] > MINUTE_CLASS_DENSE_CUBIC_ORDER:
            raise HTTPException(status_code=400, detail="posterior covariance is above the server minute-class dense bound")
        prior_precision = 1.0 / request.prior_variance

        def objective(beta: np.ndarray) -> tuple[float, np.ndarray]:
            logits = design @ beta
            probs = expit(logits)
            loss = float(np.sum(np.logaddexp(0.0, logits) - y_values * logits) + 0.5 * prior_precision * (beta @ beta))
            gradient = design.T @ (probs - y_values) + prior_precision * beta
            return loss, gradient

        result = minimize(lambda beta: objective(beta)[0], np.zeros(design.shape[1]), jac=lambda beta: objective(beta)[1], method="BFGS", options={"maxiter": request.max_iterations})
        beta = np.asarray(result.x, dtype=float)
        probs = expit(design @ beta)
        weights = probs * (1.0 - probs)
        hessian = design.T @ (weights[:, None] * design) + prior_precision * np.eye(design.shape[1])
        covariance = np.linalg.pinv(hessian)
        return {
            "success": bool(result.success),
            "coefficients": beta.tolist(),
            "posterior_std": np.sqrt(np.maximum(np.diag(covariance), 0.0)).tolist(),
            "posterior_covariance": covariance.tolist() if covariance.size <= 100_000 else None,
            "map_loss": _float(result.fun),
            "training_accuracy": _float(np.mean((probs >= 0.5) == y_values)),
        }

    @app.post("/mcmc-diagnostics-rhat-ess")
    def mcmc_diagnostics_rhat_ess(request: McmcDiagnosticsRequest) -> dict[str, Any]:
        chains = _finite_2d(request.chains, "chains")
        if chains.shape[0] < 2 or chains.shape[1] < 4:
            raise HTTPException(status_code=400, detail="diagnostics require at least 2 chains and 4 draws")
        if request.split_chains:
            half = chains.shape[1] // 2
            if half < 2:
                raise HTTPException(status_code=400, detail="not enough draws to split chains")
            chains = np.concatenate([chains[:, :half], chains[:, -half:]], axis=0)
        m, n = chains.shape
        chain_means = np.mean(chains, axis=1)
        chain_vars = np.var(chains, axis=1, ddof=1)
        w_value = float(np.mean(chain_vars))
        b_value = float(n * np.var(chain_means, ddof=1))
        var_hat = ((n - 1.0) / n) * w_value + b_value / n
        rhat = math.sqrt(max(var_hat / max(w_value, 1e-300), 0.0))
        centered = chains - chain_means[:, None]
        max_lag = min(request.max_lag, n - 1)
        rho_sum = 0.0
        for lag in range(1, max_lag + 1):
            covariances = np.mean(centered[:, :-lag] * centered[:, lag:], axis=1)
            rho = float(np.mean(covariances) / max(w_value, 1e-300))
            if rho <= 0.0:
                break
            rho_sum += rho
        ess = (m * n) / max(1.0 + 2.0 * rho_sum, 1e-300)
        return {
            "chain_count": int(m),
            "draws_per_chain": int(n),
            "rhat": _float(rhat),
            "ess": _float(ess),
            "within_chain_variance": _float(w_value),
            "between_chain_variance": _float(b_value),
            "split_chains": request.split_chains,
        }

    @app.post("/effective-resistance-graph")
    def effective_resistance_graph(request: EffectiveResistanceGraphRequest) -> dict[str, Any]:
        nodes = sorted({edge.source for edge in request.edges} | {edge.target for edge in request.edges})
        if request.source not in nodes or request.target not in nodes:
            raise HTTPException(status_code=400, detail="source/target must exist in graph")
        index = {node: idx for idx, node in enumerate(nodes)}
        adjacency = {node: set() for node in nodes}
        laplacian = np.zeros((len(nodes), len(nodes)), dtype=float)
        for edge in request.edges:
            i = index[edge.source]
            j = index[edge.target]
            conductance = edge.weight
            adjacency[edge.source].add(edge.target)
            adjacency[edge.target].add(edge.source)
            laplacian[i, i] += conductance
            laplacian[j, j] += conductance
            laplacian[i, j] -= conductance
            laplacian[j, i] -= conductance
        seen = {request.source}
        stack = [request.source]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if request.target not in seen:
            raise HTTPException(status_code=400, detail="source and target are disconnected")
        if len(nodes) > MINUTE_CLASS_DENSE_CUBIC_ORDER:
            raise HTTPException(status_code=400, detail="effective resistance graph is above the dense pseudoinverse bound")
        pseudoinverse = np.linalg.pinv(laplacian)
        basis = np.zeros(len(nodes), dtype=float)
        basis[index[request.source]] = 1.0
        basis[index[request.target]] = -1.0
        resistance = float(basis @ pseudoinverse @ basis)
        return {
            "node_count": len(nodes),
            "edge_count": len(request.edges),
            "source": request.source,
            "target": request.target,
            "effective_resistance": _float(resistance),
            "laplacian_rank": int(np.linalg.matrix_rank(laplacian)),
        }

    @app.post("/k-core-decomposition")
    def k_core_decomposition(request: KCoreDecompositionRequest) -> dict[str, Any]:
        import networkx as nx

        graph = nx.Graph()
        for edge in request.edges:
            graph.add_edge(edge.source, edge.target, weight=edge.weight)
        if graph.number_of_nodes() == 0:
            raise HTTPException(status_code=400, detail="graph is empty")
        core = nx.core_number(graph)
        max_core = max(core.values()) if core else 0
        return {
            "node_count": graph.number_of_nodes(),
            "edge_count": graph.number_of_edges(),
            "core_numbers": dict(sorted(core.items())),
            "max_core": int(max_core),
            "main_core_nodes": sorted([node for node, value in core.items() if value == max_core]),
        }

    @app.post("/simplex-projection")
    def simplex_projection(request: SimplexProjectionRequest) -> dict[str, Any]:
        vector = _finite_vector(request.vector, "vector")
        sorted_values = np.sort(vector)[::-1]
        cssv = np.cumsum(sorted_values) - request.radius
        rho_candidates = sorted_values - cssv / (np.arange(vector.size) + 1) > 0
        if not np.any(rho_candidates):
            projected = np.full(vector.size, request.radius / vector.size, dtype=float)
        else:
            rho = int(np.flatnonzero(rho_candidates)[-1])
            theta = cssv[rho] / (rho + 1)
            projected = np.maximum(vector - theta, 0.0)
        return {
            "radius": request.radius,
            "projected": projected.tolist() if projected.size <= 100_000 else None,
            "projected_sample": _sample_response(projected),
            "sum": _float(np.sum(projected)),
            "min": _float(np.min(projected)),
            "distance": _float(np.linalg.norm(projected - vector)),
        }

    @app.post("/ransac-line-fit")
    def ransac_line_fit(request: RansacLineFitRequest) -> dict[str, Any]:
        points = _finite_2d(request.points, "points")
        if points.shape[1] != 2:
            raise HTTPException(status_code=400, detail="points must be Nx2")
        rng = np.random.default_rng(request.seed)
        best_inliers = np.zeros(points.shape[0], dtype=bool)
        best_line: np.ndarray | None = None

        def line_from_points(p0: np.ndarray, p1: np.ndarray) -> np.ndarray | None:
            delta = p1 - p0
            norm = float(np.linalg.norm(delta))
            if norm < 1e-12:
                return None
            normal = np.array([delta[1], -delta[0]], dtype=float) / norm
            return np.array([normal[0], normal[1], -float(normal @ p0)], dtype=float)

        for _ in range(request.trials):
            sample = rng.choice(points.shape[0], size=2, replace=False)
            p0, p1 = points[sample]
            candidate = line_from_points(p0, p1)
            if candidate is None:
                continue
            residuals = np.abs(points @ candidate[:2] + candidate[2])
            inliers = residuals <= request.residual_threshold
            if np.sum(inliers) > np.sum(best_inliers):
                best_inliers = inliers
                best_line = candidate
        if best_line is None:
            raise HTTPException(status_code=400, detail="could not sample a nondegenerate line")
        if np.sum(best_inliers) >= 2:
            inlier_points = points[best_inliers]
            centroid = np.mean(inlier_points, axis=0)
            _u, _s, vh = np.linalg.svd(inlier_points - centroid, full_matrices=False)
            normal = vh[-1]
            normal = normal / max(float(np.linalg.norm(normal)), 1e-300)
            best_line = np.array([normal[0], normal[1], -float(normal @ centroid)], dtype=float)
        residuals = points @ best_line[:2] + best_line[2]
        vertical = abs(float(best_line[1])) < 1e-12
        slope = None if vertical else _float(-best_line[0] / best_line[1])
        intercept = None if vertical else _float(-best_line[2] / best_line[1])
        x_intercept = _float(-best_line[2] / best_line[0]) if abs(float(best_line[0])) >= 1e-12 else None
        return {
            "slope": slope,
            "intercept": intercept,
            "vertical": vertical,
            "x_intercept": x_intercept,
            "normal_form": best_line.tolist(),
            "inlier_count": int(np.sum(best_inliers)),
            "inlier_fraction": _float(np.mean(best_inliers)),
            "rmse_all": _float(np.sqrt(np.mean(residuals * residuals))),
            "inlier_indices": np.flatnonzero(best_inliers).tolist()[:100_000],
        }

    @app.post("/helmholtz-2d-solve")
    def helmholtz_2d_solve(request: Helmholtz2dSolveRequest) -> dict[str, Any]:
        from scipy.sparse.linalg import spsolve

        matrix = _sparse_poisson_2d_matrix(request.nx, request.ny) - (request.k * request.k) * diags(np.ones(request.nx * request.ny), 0, dtype=float)
        rhs = np.ones(request.nx * request.ny, dtype=float)
        if request.source == "center":
            rhs = np.zeros(request.nx * request.ny, dtype=float)
            rhs[rhs.size // 2] = 1.0
        if rhs.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Helmholtz grid is above the server minute-class bound")
        try:
            solution = np.asarray(spsolve(matrix.tocsr(), rhs), dtype=float)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Helmholtz solve failed: {exc}") from exc
        residual = matrix @ solution - rhs
        return {
            "grid": [request.nx, request.ny],
            "wavenumber": request.k,
            "residual_norm": _float(np.linalg.norm(residual)),
            "solution_sample": _sample_response(solution.reshape(request.ny, request.nx)),
            "max_amplitude": _float(np.max(np.abs(solution))),
        }

    @app.post("/fourier-optics-fraunhofer")
    def fourier_optics_fraunhofer(request: FourierOpticsFraunhoferRequest) -> dict[str, Any]:
        aperture = _finite_2d(request.aperture, "aperture")
        field = np.fft.fftshift(np.fft.fft2(aperture))
        intensity = np.abs(field) ** 2
        if request.normalize and np.max(intensity) > 0.0:
            intensity = intensity / np.max(intensity)
        peak = np.unravel_index(int(np.argmax(intensity)), intensity.shape)
        return {
            "shape": list(aperture.shape),
            "total_power": _float(np.sum(intensity)),
            "peak_index": [int(peak[0]), int(peak[1])],
            "peak_intensity": _float(intensity[peak]),
            "intensity": intensity.tolist() if intensity.size <= 100_000 else None,
            "intensity_sample": _sample_response(intensity),
        }

    @app.post("/phase-correlation-shift")
    def phase_correlation_shift(request: PhaseCorrelationShiftRequest) -> dict[str, Any]:
        reference = _finite_2d(request.reference, "reference")
        shifted = _finite_2d(request.shifted, "shifted")
        if reference.shape != shifted.shape:
            raise HTTPException(status_code=400, detail="reference and shifted images must have the same shape")
        cross_power = np.fft.fft2(reference) * np.conj(np.fft.fft2(shifted))
        cross_power = cross_power / np.maximum(np.abs(cross_power), 1e-300)
        correlation = np.real(np.fft.ifft2(cross_power))
        peak = np.unravel_index(int(np.argmax(correlation)), correlation.shape)
        shift = np.array(peak, dtype=int)
        for axis, size in enumerate(reference.shape):
            if shift[axis] > size // 2:
                shift[axis] -= size
        return {
            "shape": list(reference.shape),
            "shift_yx": shift.tolist(),
            "peak_correlation": _float(correlation[peak]),
            "correlation_sample": _sample_response(correlation),
        }

    @app.post("/wasserstein-distance-1d-exact")
    def wasserstein_distance_1d_exact(request: WassersteinDistance1dRequest) -> dict[str, Any]:
        from scipy.stats import wasserstein_distance

        a_values = _finite_vector(request.a, "a")
        b_values = _finite_vector(request.b, "b")
        weights_a = None
        weights_b = None
        if request.weights_a is not None:
            weights_a = _normalize_probability_vector(request.weights_a, "weights_a")
            _require_same_length(request.weights_a, a_values.size, "weights_a")
        if request.weights_b is not None:
            weights_b = _normalize_probability_vector(request.weights_b, "weights_b")
            _require_same_length(request.weights_b, b_values.size, "weights_b")
        return {
            "a_count": int(a_values.size),
            "b_count": int(b_values.size),
            "distance": _float(wasserstein_distance(a_values, b_values, u_weights=weights_a, v_weights=weights_b)),
        }

    @app.post("/barycentric-coordinates")
    def barycentric_coordinates(request: BarycentricCoordinatesRequest) -> dict[str, Any]:
        simplex = _finite_2d(request.simplex, "simplex")
        point = _finite_vector(request.point, "point")
        if simplex.shape[1] != point.size:
            raise HTTPException(status_code=400, detail="simplex and point dimensions differ")
        if simplex.shape[0] != point.size + 1:
            raise HTTPException(status_code=400, detail="simplex must contain dimension + 1 vertices")
        system = np.vstack([simplex.T, np.ones(simplex.shape[0])])
        rhs = np.concatenate([point, [1.0]])
        try:
            weights = np.linalg.solve(system, rhs)
        except np.linalg.LinAlgError as exc:
            raise HTTPException(status_code=400, detail=f"barycentric solve failed: {exc}") from exc
        reconstructed = weights @ simplex
        return {
            "dimension": int(point.size),
            "weights": weights.tolist(),
            "inside": bool(np.all(weights >= -1e-12)),
            "sum": _float(np.sum(weights)),
            "reconstruction_error": _float(np.linalg.norm(reconstructed - point)),
        }

    @app.post("/markov-stationary-mixing")
    def markov_stationary_mixing(request: MarkovStationaryMixingRequest) -> dict[str, Any]:
        transition = _finite_2d(request.transition, "transition")
        if transition.shape[0] != transition.shape[1]:
            raise HTTPException(status_code=400, detail="transition must be square")
        if np.any(transition < 0.0):
            raise HTTPException(status_code=400, detail="transition probabilities must be nonnegative")
        row_sums = np.sum(transition, axis=1)
        if not np.allclose(row_sums, 1.0, atol=1e-8):
            raise HTTPException(status_code=400, detail="transition rows must sum to 1")
        n = transition.shape[0]
        if transition.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Markov transition matrix is above the server minute-class bound")
        if n * n * request.max_iterations > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Markov stationary iteration is above the server minute-class bound")
        stationary = np.full(n, 1.0 / n, dtype=float)
        iterations = 0
        delta = math.inf
        for iterations in range(1, request.max_iterations + 1):
            next_stationary = stationary @ transition
            delta = float(np.linalg.norm(next_stationary - stationary, ord=1))
            stationary = next_stationary
            if delta <= request.tolerance:
                break
        if request.initial is None:
            distribution = np.full(n, 1.0 / n, dtype=float)
        else:
            distribution = _normalize_probability_vector(request.initial, "initial")
            _require_same_length(request.initial, n, "initial")
        if n * request.steps > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Markov mixing trajectory is above the server minute-class bound")
        for _ in range(request.steps):
            distribution = distribution @ transition
        eigenvalues_abs = None
        spectral_gap = None
        if n <= MINUTE_CLASS_DENSE_CUBIC_ORDER:
            eigenvalues = np.linalg.eigvals(transition.T)
            sorted_abs = sorted((float(abs(value)) for value in eigenvalues), reverse=True)
            eigenvalues_abs = sorted_abs[: min(16, len(sorted_abs))]
            spectral_gap = _float(1.0 - sorted_abs[1]) if len(sorted_abs) > 1 else 1.0
        stationary_residual = float(np.linalg.norm(stationary @ transition - stationary, ord=1))
        total_variation = 0.5 * float(np.sum(np.abs(distribution - stationary)))
        converged = bool(delta <= request.tolerance and stationary_residual <= max(request.tolerance * 10.0, 1e-12))
        mixing_likely = bool(converged and spectral_gap is not None and spectral_gap > request.tolerance)
        return {
            "state_count": n,
            "stationary": stationary.tolist() if stationary.size <= 100_000 else None,
            "stationary_sample": _sample_response(stationary),
            "stationary_residual_l1": _float(stationary_residual),
            "converged": converged,
            "mixing_likely": mixing_likely,
            "iterations": iterations,
            "last_delta_l1": _float(delta),
            "distribution_after_steps": distribution.tolist() if distribution.size <= 100_000 else None,
            "total_variation_after_steps": _float(total_variation),
            "spectral_gap": spectral_gap,
            "eigenvalues_abs_sample": eigenvalues_abs,
        }

    @app.post("/dirichlet-multinomial-update")
    def dirichlet_multinomial_update(request: DirichletMultinomialUpdateRequest) -> dict[str, Any]:
        from scipy.special import gammaln

        prior = _finite_vector(request.prior_alpha, "prior_alpha")
        counts = _finite_vector(request.counts, "counts")
        _require_same_length(request.counts, prior.size, "counts")
        if np.any(prior <= 0.0):
            raise HTTPException(status_code=400, detail="prior_alpha values must be positive")
        if np.any(counts < 0.0) or not np.allclose(counts, np.rint(counts), atol=1e-9):
            raise HTTPException(status_code=400, detail="counts must be nonnegative integer counts")
        counts = np.rint(counts).astype(float)
        posterior = prior + counts
        total_count = float(np.sum(counts))
        log_marginal = (
            gammaln(total_count + 1.0)
            - float(np.sum(gammaln(counts + 1.0)))
            + gammaln(float(np.sum(prior)))
            - gammaln(float(np.sum(posterior)))
            + float(np.sum(gammaln(posterior) - gammaln(prior)))
        )
        return {
            "category_count": int(prior.size),
            "total_count": _float(total_count),
            "posterior_alpha": posterior.tolist() if posterior.size <= 100_000 else None,
            "posterior_mean": (posterior / np.sum(posterior)).tolist() if posterior.size <= 100_000 else None,
            "posterior_sample": _sample_response(posterior),
            "log_marginal_likelihood": _float(log_marginal),
        }

    @app.post("/power-analysis-test")
    def power_analysis_test(request: PowerAnalysisTestRequest) -> dict[str, Any]:
        from scipy import stats

        def power_for(sample_n: int) -> tuple[float, int, float, float, int]:
            if request.test == "one_sample_t":
                df = sample_n - 1
                base_noncentrality = request.effect_size * math.sqrt(sample_n)
                sample_count = sample_n
            else:
                df = 2 * sample_n - 2
                base_noncentrality = request.effect_size * math.sqrt(sample_n / 2.0)
                sample_count = 2 * sample_n
            critical = float(stats.t.ppf(1.0 - request.alpha / 2.0, df))
            if request.alternative == "two_sided":
                power = float(stats.nct.sf(critical, df, base_noncentrality) + stats.nct.cdf(-critical, df, base_noncentrality))
                noncentrality = base_noncentrality
            elif request.alternative == "greater":
                critical = float(stats.t.ppf(1.0 - request.alpha, df))
                power = float(stats.nct.sf(critical, df, base_noncentrality))
                noncentrality = base_noncentrality
            else:
                critical = float(stats.t.ppf(request.alpha, df))
                noncentrality = -base_noncentrality
                power = float(stats.nct.cdf(critical, df, noncentrality))
            return power, df, noncentrality, critical, sample_count

        power, df, noncentrality, critical, sample_count = power_for(request.n)
        required_n = None
        if request.target_power is not None:
            if request.max_n < request.n:
                raise HTTPException(status_code=400, detail="max_n must be greater than or equal to n")
            low = 2
            high = request.max_n
            if power_for(high)[0] >= request.target_power:
                while low < high:
                    mid = (low + high) // 2
                    if power_for(mid)[0] >= request.target_power:
                        high = mid
                    else:
                        low = mid + 1
                required_n = low
            else:
                required_n = None
        return {
            "test": request.test,
            "alternative": request.alternative,
            "effect_size": request.effect_size,
            "alpha": request.alpha,
            "n": request.n,
            "sample_count": sample_count,
            "degrees_of_freedom": df,
            "noncentrality": _float(noncentrality),
            "critical_value": _float(critical),
            "power": _float(power),
            "target_power": request.target_power,
            "required_n": required_n,
            "required_sample_count": (required_n if request.test == "one_sample_t" else 2 * required_n) if required_n is not None else None,
        }

    @app.post("/mutual-information-knn")
    def mutual_information_knn(request: MutualInformationKnnRequest) -> dict[str, Any]:
        from sklearn.feature_selection import mutual_info_classif, mutual_info_regression

        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        if x.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="mutual information design matrix is above the server minute-class bound")
        neighbors = min(request.neighbors, max(1, x.shape[0] - 1))
        if request.task == "classification":
            labels = np.rint(y).astype(int)
            if not np.allclose(y, labels, atol=1e-9):
                raise HTTPException(status_code=400, detail="classification y must contain integer labels")
            scores = mutual_info_classif(x, labels, n_neighbors=neighbors, random_state=request.seed)
        else:
            scores = mutual_info_regression(x, y, n_neighbors=neighbors, random_state=request.seed)
        scores = np.maximum(np.asarray(scores, dtype=float), 0.0)
        ranking = np.argsort(-scores)
        return {
            "task": request.task,
            "estimator": "sklearn_feature_selection_per_feature_knn",
            "sample_count": int(x.shape[0]),
            "feature_count": int(x.shape[1]),
            "neighbors": int(neighbors),
            "mutual_information": scores.tolist(),
            "top_feature": int(ranking[0]) if ranking.size else None,
            "ranking": [int(index) for index in ranking.tolist()],
            "total_information": _float(np.sum(scores)),
        }

    @app.post("/variogram-fit")
    def variogram_fit(request: VariogramFitRequest) -> dict[str, Any]:
        from scipy.optimize import curve_fit
        from scipy.spatial.distance import pdist

        points = _finite_2d(request.points, "points")
        values = _finite_vector(request.values, "values")
        _require_same_length(request.values, points.shape[0], "values")
        n = points.shape[0]
        if n * n > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="variogram pairwise work is above the server minute-class bound")
        distances = pdist(points)
        semivariances = 0.5 * pdist(values[:, None], metric="sqeuclidean")
        if distances.size == 0 or float(np.max(distances)) <= 0.0:
            raise HTTPException(status_code=400, detail="points must contain at least two distinct locations")
        edges = np.linspace(0.0, float(np.max(distances)), request.bins + 1)
        lags: list[float] = []
        empirical: list[float] = []
        counts: list[int] = []
        for index in range(request.bins):
            left = edges[index]
            right = edges[index + 1]
            mask = (distances > left if index == 0 else distances >= left) & (distances <= right)
            if not np.any(mask):
                continue
            lags.append(float(np.mean(distances[mask])))
            empirical.append(float(np.mean(semivariances[mask])))
            counts.append(int(np.sum(mask)))
        if len(lags) < 2:
            raise HTTPException(status_code=400, detail="not enough nonempty variogram bins")
        lag_array = np.asarray(lags, dtype=float)
        gamma_array = np.asarray(empirical, dtype=float)

        def model_values(h: np.ndarray, nugget: float, sill: float, range_value: float) -> np.ndarray:
            range_value = max(float(range_value), 1e-12)
            if request.model == "spherical":
                ratio = np.minimum(h / range_value, 1.0)
                return nugget + sill * (1.5 * ratio - 0.5 * ratio**3)
            if request.model == "gaussian":
                return nugget + sill * (1.0 - np.exp(-((h / range_value) ** 2)))
            return nugget + sill * (1.0 - np.exp(-(h / range_value)))

        initial = [max(0.0, float(np.min(gamma_array)) * 0.1), max(float(np.max(gamma_array) - np.min(gamma_array)), 1e-9), max(float(np.median(lag_array)), 1e-9)]
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", OptimizeWarning)
                parameters, _covariance = curve_fit(
                    model_values,
                    lag_array,
                    gamma_array,
                    p0=initial,
                    bounds=([0.0, 0.0, 1e-12], [np.inf, np.inf, np.inf]),
                    maxfev=20_000,
                )
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"variogram fit failed: {exc}") from exc
        fitted = model_values(lag_array, *parameters)
        rmse = float(np.sqrt(np.mean((fitted - gamma_array) ** 2)))
        return {
            "model": request.model,
            "pair_count": int(distances.size),
            "lags": lags,
            "empirical_semivariance": empirical,
            "bin_counts": counts,
            "nugget": _float(parameters[0]),
            "partial_sill": _float(parameters[1]),
            "range": _float(parameters[2]),
            "fitted_semivariance": fitted.tolist(),
            "rmse": _float(rmse),
        }

    def _spatial_weight_inputs(values_raw: list[float], weights_raw: list[list[float]]) -> tuple[np.ndarray, np.ndarray, float, np.ndarray, float]:
        values = _finite_vector(values_raw, "values")
        weights = _finite_2d(weights_raw, "weights")
        if weights.shape[0] != weights.shape[1]:
            raise HTTPException(status_code=400, detail="weights must be square")
        _expect_matrix_shape(weights, "weights", rows=values.size, columns=values.size)
        if np.any(weights < 0.0):
            raise HTTPException(status_code=400, detail="weights must be nonnegative")
        if weights.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="spatial weight matrix is above the server minute-class bound")
        np.fill_diagonal(weights, 0.0)
        s0 = float(np.sum(weights))
        if s0 <= 0.0:
            raise HTTPException(status_code=400, detail="weights must contain positive off-diagonal mass")
        centered = values - float(np.mean(values))
        denominator = float(centered @ centered)
        if denominator <= 1e-300:
            raise HTTPException(status_code=400, detail="values must have nonzero variance")
        return values, weights, s0, centered, denominator

    @app.post("/moran-i-spatial-autocorrelation")
    def moran_i_spatial_autocorrelation(request: MoranISpatialAutocorrelationRequest) -> dict[str, Any]:
        values, weights, s0, centered, denominator = _spatial_weight_inputs(request.values, request.weights)
        n = values.size
        statistic = (n / s0) * float(centered @ weights @ centered) / denominator
        expected_random = -1.0 / (n - 1.0)
        p_value = None
        if request.permutations:
            rng = np.random.default_rng(request.seed)
            extreme = 0
            centered_abs = abs(statistic - expected_random)
            for _ in range(request.permutations):
                permuted = rng.permutation(centered)
                perm_stat = (n / s0) * float(permuted @ weights @ permuted) / denominator
                if abs(perm_stat - expected_random) >= centered_abs:
                    extreme += 1
            p_value = (extreme + 1.0) / (request.permutations + 1.0)
        return {
            "n": int(n),
            "moran_i": _float(statistic),
            "expected_random": _float(expected_random),
            "positive_autocorrelation": bool(statistic > expected_random),
            "permutation_p_value": _float(p_value) if p_value is not None else None,
            "weight_sum": _float(s0),
        }

    @app.post("/geary-c-spatial-autocorrelation")
    def geary_c_spatial_autocorrelation(request: GearyCSpatialAutocorrelationRequest) -> dict[str, Any]:
        values, weights, s0, _centered, denominator = _spatial_weight_inputs(request.values, request.weights)
        n = values.size
        differences = values[:, None] - values[None, :]
        statistic = ((n - 1.0) / (2.0 * s0)) * float(np.sum(weights * differences * differences)) / denominator
        p_value = None
        if request.permutations:
            rng = np.random.default_rng(request.seed)
            extreme = 0
            centered_abs = abs(statistic - 1.0)
            for _ in range(request.permutations):
                permuted = rng.permutation(values)
                perm_differences = permuted[:, None] - permuted[None, :]
                perm_stat = ((n - 1.0) / (2.0 * s0)) * float(np.sum(weights * perm_differences * perm_differences)) / denominator
                if abs(perm_stat - 1.0) >= centered_abs:
                    extreme += 1
            p_value = (extreme + 1.0) / (request.permutations + 1.0)
        return {
            "n": int(n),
            "geary_c": _float(statistic),
            "expected_random": 1.0,
            "positive_autocorrelation": bool(statistic < 1.0),
            "permutation_p_value": _float(p_value) if p_value is not None else None,
            "weight_sum": _float(s0),
        }

    @app.post("/idw-interpolation")
    def idw_interpolation(request: IdwInterpolationRequest) -> dict[str, Any]:
        from scipy.spatial.distance import cdist

        points = _finite_2d(request.points, "points")
        values = _finite_vector(request.values, "values")
        query = _finite_2d(request.query, "query")
        _require_same_length(request.values, points.shape[0], "values")
        if points.shape[1] != query.shape[1]:
            raise HTTPException(status_code=400, detail="points and query dimensions differ")
        if points.shape[0] * query.shape[0] > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="IDW distance work is above the server minute-class bound")
        distances = cdist(query, points)
        predictions = np.empty(query.shape[0], dtype=float)
        exact_matches = 0
        for row_index, row in enumerate(distances):
            exact = np.flatnonzero(row <= request.epsilon)
            if exact.size:
                predictions[row_index] = float(np.mean(values[exact]))
                exact_matches += 1
                continue
            weights = 1.0 / np.maximum(row, request.epsilon) ** request.power
            predictions[row_index] = float(np.sum(weights * values) / np.sum(weights))
        return {
            "point_count": int(points.shape[0]),
            "query_count": int(query.shape[0]),
            "power": request.power,
            "exact_match_count": exact_matches,
            "predictions": predictions.tolist() if predictions.size <= 100_000 else None,
            "prediction_sample": _sample_response(predictions),
        }

    @app.post("/total-least-squares")
    def total_least_squares(request: TotalLeastSquaresRequest) -> dict[str, Any]:
        x = _finite_2d(request.x, "x")
        y = _finite_vector(request.y, "y")
        _expect_matrix_shape(x, "x", rows=y.size)
        design = np.column_stack([np.ones(x.shape[0]), x]) if request.add_intercept else x
        if design.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="TLS design matrix is above the server minute-class bound")
        augmented = np.column_stack([design, y])
        _u, singular_values, vt_matrix = np.linalg.svd(augmented, full_matrices=False)
        last_vector = vt_matrix[-1, :]
        if abs(float(last_vector[-1])) < 1e-12:
            raise HTTPException(status_code=400, detail="TLS solution is ill-conditioned")
        tls_coefficients = -last_vector[:-1] / last_vector[-1]
        ols_coefficients, *_rest = np.linalg.lstsq(design, y, rcond=None)
        tls_predictions = design @ tls_coefficients
        ols_predictions = design @ ols_coefficients
        orthogonal_residual_norm = float(singular_values[-1])
        response = {
            "add_intercept": request.add_intercept,
            "rank": int(np.linalg.matrix_rank(augmented)),
            "singular_values": singular_values.tolist() if singular_values.size <= 100_000 else None,
            "coefficients": tls_coefficients.tolist(),
            "ols_coefficients": ols_coefficients.tolist(),
            "residual_norm": _float(np.linalg.norm(y - tls_predictions)),
            "ols_residual_norm": _float(np.linalg.norm(y - ols_predictions)),
            "orthogonal_residual_norm": _float(orthogonal_residual_norm),
        }
        if request.add_intercept:
            response["intercept"] = _float(tls_coefficients[0])
            response["feature_coefficients"] = tls_coefficients[1:].tolist()
        return response

    @app.post("/bounded-linear-least-squares")
    def bounded_linear_least_squares(request: BoundedLinearLeastSquaresRequest) -> dict[str, Any]:
        from scipy.optimize import lsq_linear

        a_matrix = _finite_2d(request.a, "a")
        b_vector = _finite_vector(request.b, "b")
        _expect_matrix_shape(a_matrix, "a", rows=b_vector.size)
        if a_matrix.size > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="bounded least-squares matrix is above the server minute-class bound")
        n = a_matrix.shape[1]

        def bound_vector(raw: float | list[float], name: str) -> np.ndarray:
            if isinstance(raw, list):
                vector = _finite_vector(raw, name)
                _require_same_length(raw, n, name)
                return vector
            return np.full(n, float(raw), dtype=float)

        lower = bound_vector(request.lower, "lower")
        upper = bound_vector(request.upper, "upper")
        if np.any(lower > upper):
            raise HTTPException(status_code=400, detail="lower bounds must be <= upper bounds")
        result = lsq_linear(a_matrix, b_vector, bounds=(lower, upper), tol=request.tolerance, max_iter=request.max_iterations)
        residual = a_matrix @ result.x - b_vector
        return {
            "success": bool(result.success),
            "status": int(result.status),
            "message": result.message,
            "iterations": int(result.nit),
            "cost": _float(result.cost),
            "solution": result.x.tolist() if result.x.size <= 100_000 else None,
            "solution_sample": _sample_response(result.x),
            "residual_norm": _float(np.linalg.norm(residual)),
            "within_bounds": bool(np.all(result.x >= lower - 1e-9) and np.all(result.x <= upper + 1e-9)),
            "active_lower": int(np.sum(np.isclose(result.x, lower, atol=1e-8))),
            "active_upper": int(np.sum(np.isclose(result.x, upper, atol=1e-8))),
        }

    @app.post("/total-variation-denoise-1d")
    def total_variation_denoise_1d(request: TotalVariationDenoise1dRequest) -> dict[str, Any]:
        from scipy.linalg import solve_banded

        samples = _finite_vector(request.samples, "samples")
        n = samples.size
        if n * request.iterations > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="TV denoise iteration work is above the server minute-class bound")
        if request.regularization == 0.0:
            denoised = samples.copy()
            iterations = 0
            primal_residual = 0.0
        else:
            rho = request.rho
            z = np.zeros(n - 1, dtype=float)
            u = np.zeros(n - 1, dtype=float)
            denoised = samples.copy()
            diagonal = np.full(n, 1.0 + 2.0 * rho, dtype=float)
            diagonal[0] = 1.0 + rho
            diagonal[-1] = 1.0 + rho
            ab = np.zeros((3, n), dtype=float)
            ab[0, 1:] = -rho
            ab[1, :] = diagonal
            ab[2, :-1] = -rho

            def d_transpose(vector: np.ndarray) -> np.ndarray:
                result = np.zeros(n, dtype=float)
                result[:-1] -= vector
                result[1:] += vector
                return result

            primal_residual = math.inf
            iterations = 0
            threshold = request.regularization / rho
            for iterations in range(1, request.iterations + 1):
                rhs = samples + rho * d_transpose(z - u)
                denoised = solve_banded((1, 1), ab, rhs)
                differences = np.diff(denoised)
                previous_z = z.copy()
                z = np.sign(differences + u) * np.maximum(np.abs(differences + u) - threshold, 0.0)
                u = u + differences - z
                primal_residual = float(np.linalg.norm(differences - z))
                dual_residual = float(rho * np.linalg.norm(z - previous_z))
                if primal_residual <= request.tolerance and dual_residual <= request.tolerance:
                    break
        variation_before = float(np.sum(np.abs(np.diff(samples))))
        variation_after = float(np.sum(np.abs(np.diff(denoised))))
        return {
            "sample_count": int(n),
            "iterations": int(iterations),
            "regularization": request.regularization,
            "denoised": denoised.tolist() if denoised.size <= 100_000 else None,
            "denoised_sample": _sample_response(denoised),
            "variation_before": _float(variation_before),
            "variation_after": _float(variation_after),
            "variation_reduced": bool(variation_after <= variation_before + 1e-9),
            "primal_residual": _float(primal_residual),
            "l2_change": _float(np.linalg.norm(denoised - samples)),
        }

    @app.post("/fft-convolution-nd")
    def fft_convolution_nd(request: FftConvolutionNdRequest) -> dict[str, Any]:
        from scipy.signal import fftconvolve

        signal = _finite_nd(request.signal, "signal")
        kernel = _finite_nd(request.kernel, "kernel")
        if signal.ndim != kernel.ndim:
            raise HTTPException(status_code=400, detail="signal and kernel must have the same number of dimensions")
        full_shape = tuple(int(a + b - 1) for a, b in zip(signal.shape, kernel.shape))
        if np.prod(full_shape, dtype=np.int64) > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="FFT convolution output is above the server minute-class bound")
        result = np.asarray(fftconvolve(signal, kernel, mode=request.mode), dtype=float)
        return {
            "mode": request.mode,
            "signal_shape": list(signal.shape),
            "kernel_shape": list(kernel.shape),
            "full_shape": list(full_shape),
            "result_shape": list(result.shape),
            "result": result.tolist() if result.size <= 100_000 else None,
            "result_sample": _sample_response(result),
            "sum": _float(np.sum(result)),
        }

    @app.post("/fft-poisson-periodic-2d")
    def fft_poisson_periodic_2d(request: FftPoissonPeriodic2dRequest) -> dict[str, Any]:
        rhs = _finite_2d(request.rhs, "rhs")
        if rhs.shape[0] < 2 or rhs.shape[1] < 2:
            raise HTTPException(status_code=400, detail="rhs must be at least 2x2")
        if rhs.size > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="periodic Poisson grid is above the server minute-class bound")
        centered_rhs = rhs - float(np.mean(rhs))
        ky = 2.0 * math.pi * np.fft.fftfreq(rhs.shape[0], d=request.dy)
        kx = 2.0 * math.pi * np.fft.fftfreq(rhs.shape[1], d=request.dx)
        kx_grid, ky_grid = np.meshgrid(kx, ky)
        k_squared = kx_grid * kx_grid + ky_grid * ky_grid
        rhs_hat = np.fft.fft2(centered_rhs)
        solution_hat = np.zeros_like(rhs_hat, dtype=complex)
        mask = k_squared > 0.0
        solution_hat[mask] = -rhs_hat[mask] / k_squared[mask]
        solution = np.real(np.fft.ifft2(solution_hat))
        laplacian = np.real(np.fft.ifft2(-k_squared * solution_hat))
        residual = laplacian - centered_rhs
        return {
            "grid_shape": list(rhs.shape),
            "rhs_mean_removed": _float(np.mean(rhs)),
            "solution_mean": _float(np.mean(solution)),
            "residual_norm": _float(np.linalg.norm(residual)),
            "solution": solution.tolist() if solution.size <= 100_000 else None,
            "solution_sample": _sample_response(solution),
            "laplacian_sample": _sample_response(laplacian),
        }

    @app.post("/advection-diffusion-2d")
    def advection_diffusion_2d(request: AdvectionDiffusion2dRequest) -> dict[str, Any]:
        values = _finite_2d(request.initial, "initial")
        if values.size * request.steps > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="advection-diffusion grid work is above the server minute-class bound")
        field = values.copy()
        initial_mass = float(np.sum(field) * request.dx * request.dy)
        vx, vy = request.velocity
        for _ in range(request.steps):
            if vx >= 0:
                derivative_x = (field - np.roll(field, 1, axis=1)) / request.dx
            else:
                derivative_x = (np.roll(field, -1, axis=1) - field) / request.dx
            if vy >= 0:
                derivative_y = (field - np.roll(field, 1, axis=0)) / request.dy
            else:
                derivative_y = (np.roll(field, -1, axis=0) - field) / request.dy
            laplacian = (
                (np.roll(field, -1, axis=1) - 2.0 * field + np.roll(field, 1, axis=1)) / (request.dx * request.dx)
                + (np.roll(field, -1, axis=0) - 2.0 * field + np.roll(field, 1, axis=0)) / (request.dy * request.dy)
            )
            field = field + request.dt * (-vx * derivative_x - vy * derivative_y + request.diffusivity * laplacian)
            if not np.all(np.isfinite(field)):
                raise HTTPException(status_code=400, detail="advection-diffusion produced non-finite values")
        final_mass = float(np.sum(field) * request.dx * request.dy)
        return {
            "grid_shape": list(field.shape),
            "steps": request.steps,
            "velocity": [vx, vy],
            "diffusivity": request.diffusivity,
            "mass_initial": _float(initial_mass),
            "mass_final": _float(final_mass),
            "mass_error": _float(final_mass - initial_mass),
            "values": field.tolist() if field.size <= 100_000 else None,
            "values_sample": _sample_response(field),
            "min": _float(np.min(field)),
            "max": _float(np.max(field)),
        }

    @app.post("/schrodinger-1d-eigenstates")
    def schrodinger_1d_eigenstates(request: Schrodinger1dEigenstatesRequest) -> dict[str, Any]:
        from scipy.linalg import eigh_tridiagonal

        potential = _finite_vector(request.potential, "potential")
        n = potential.size
        state_count = min(request.states, n)
        kinetic = (request.hbar * request.hbar) / (2.0 * request.mass * request.dx * request.dx)
        diagonal = 2.0 * kinetic + potential
        off_diagonal = np.full(n - 1, -kinetic, dtype=float)
        if n * state_count > MINUTE_CLASS_DENSE_ELEMENTS:
            raise HTTPException(status_code=400, detail="Schrodinger eigenstate work is above the server minute-class bound")
        eigenvalues, eigenvectors = eigh_tridiagonal(diagonal, off_diagonal, select="i", select_range=(0, state_count - 1))
        norms = np.sqrt(np.sum(eigenvectors * eigenvectors, axis=0) * request.dx)
        normalized_vectors = eigenvectors / np.maximum(norms, 1e-300)
        residuals = []
        for index in range(state_count):
            vector = normalized_vectors[:, index]
            h_psi = diagonal * vector
            h_psi[:-1] += off_diagonal * vector[1:]
            h_psi[1:] += off_diagonal * vector[:-1]
            residuals.append(float(np.linalg.norm(h_psi - eigenvalues[index] * vector)))
        return {
            "grid_points": int(n),
            "states": int(state_count),
            "dx": request.dx,
            "eigenvalues": eigenvalues.tolist(),
            "eigenvectors": normalized_vectors.T.tolist() if normalized_vectors.size <= 100_000 else None,
            "eigenvectors_sample": _sample_response(normalized_vectors.T),
            "normalization_error": _float(np.linalg.norm(np.sum(normalized_vectors * normalized_vectors, axis=0) * request.dx - 1.0)),
            "residual_norms": [_float(value) for value in residuals],
        }

    @app.post("/cepstrum-analysis")
    def cepstrum_analysis(request: CepstrumAnalysisRequest) -> dict[str, Any]:
        samples = _finite_vector(request.samples, "samples")
        spectrum = np.fft.rfft(samples)
        log_magnitude = np.log(np.maximum(np.abs(spectrum), request.epsilon))
        cepstrum = np.fft.irfft(log_magnitude, n=samples.size)
        quefrency = np.arange(samples.size, dtype=float) / request.sample_rate
        if cepstrum.size > 2:
            search = np.abs(cepstrum[1 : samples.size // 2])
            peak_offset = int(np.argmax(search)) + 1 if search.size else 0
        else:
            peak_offset = 0
        return {
            "sample_count": int(samples.size),
            "sample_rate": request.sample_rate,
            "peak_index": int(peak_offset),
            "peak_quefrency": _float(quefrency[peak_offset]) if peak_offset else 0.0,
            "peak_amplitude": _float(cepstrum[peak_offset]) if peak_offset else 0.0,
            "cepstrum": cepstrum.tolist() if cepstrum.size <= 100_000 else None,
            "cepstrum_sample": _sample_response(cepstrum),
            "quefrency_sample": _sample_response(quefrency),
        }

    @app.post("/sobol-sequence-integral")
    def sobol_sequence_integral(request: SobolSequenceIntegralRequest) -> dict[str, Any]:
        from scipy.stats import qmc

        bounds = _finite_2d(request.bounds, "bounds")
        if bounds.shape[1] != 2:
            raise HTTPException(status_code=400, detail="bounds must be [lower, upper] pairs")
        lows = bounds[:, 0]
        highs = bounds[:, 1]
        if np.any(highs <= lows):
            raise HTTPException(status_code=400, detail="each upper bound must be greater than lower bound")
        dimensions = bounds.shape[0]
        sample_count = 2**request.samples_power
        if sample_count * dimensions > MINUTE_CLASS_SOBOL_ELEMENTS:
            raise HTTPException(status_code=400, detail="Sobol integral design is above the server minute-class bound")
        sampler = qmc.Sobol(d=dimensions, scramble=request.scramble, seed=request.seed if request.scramble else None)
        unit = sampler.random_base2(request.samples_power)
        samples = qmc.scale(unit, lows, highs)
        if request.function == "constant":
            values = np.ones(sample_count, dtype=float)
        elif request.function == "sum":
            values = np.sum(samples, axis=1)
        elif request.function == "product":
            values = np.prod(samples, axis=1)
        elif request.function == "sum_squares":
            values = np.sum(samples * samples, axis=1)
        else:
            values = (np.sum(samples * samples, axis=1) <= 1.0).astype(float)
        volume = float(np.prod(highs - lows))
        estimate = volume * float(np.mean(values))
        exact_integral: float | None
        if request.function == "constant":
            exact_integral = volume
        elif request.function == "sum":
            exact_integral = volume * float(np.sum((lows + highs) / 2.0))
        elif request.function == "product":
            exact_integral = float(np.prod((highs**2 - lows**2) / 2.0))
        elif request.function == "sum_squares":
            exact_integral = volume * float(np.sum((highs**3 - lows**3) / (3.0 * (highs - lows))))
        else:
            exact_integral = None
        return {
            "function": request.function,
            "dimensions": int(dimensions),
            "samples": int(sample_count),
            "volume": _float(volume),
            "estimate": _float(estimate),
            "exact_integral": _float(exact_integral) if exact_integral is not None else None,
            "absolute_error": _float(abs(estimate - exact_integral)) if exact_integral is not None else None,
            "mean_value": _float(np.mean(values)),
            "standard_error": _float(volume * np.std(values, ddof=1) / math.sqrt(sample_count)) if sample_count > 1 else 0.0,
            "sample_mean_point": np.mean(samples, axis=0).tolist(),
        }

    @app.post("/hsic-kernel-dependence")
    def hsic_kernel_dependence(request: HsicKernelDependenceRequest) -> dict[str, Any]:
        from sklearn.metrics.pairwise import rbf_kernel

        x = _finite_2d(request.x, "x")
        y = _finite_2d(request.y, "y")
        _expect_matrix_shape(y, "y", rows=x.shape[0])
        n = x.shape[0]
        if n * n > MINUTE_CLASS_PAIRWISE_ELEMENTS:
            raise HTTPException(status_code=400, detail="HSIC kernel work is above the server minute-class bound")

        def median_gamma(matrix: np.ndarray) -> float:
            distances = np.sum((matrix[:, None, :] - matrix[None, :, :]) ** 2, axis=2)
            positive = distances[distances > 1e-15]
            if positive.size == 0:
                return 1.0
            return float(1.0 / max(2.0 * np.median(positive), 1e-12))

        gamma_x = request.gamma_x or median_gamma(x)
        gamma_y = request.gamma_y or median_gamma(y)
        k_matrix = rbf_kernel(x, gamma=gamma_x)
        l_matrix = rbf_kernel(y, gamma=gamma_y)
        centered_k = k_matrix - np.mean(k_matrix, axis=0)[None, :] - np.mean(k_matrix, axis=1)[:, None] + float(np.mean(k_matrix))
        centered_l = l_matrix - np.mean(l_matrix, axis=0)[None, :] - np.mean(l_matrix, axis=1)[:, None] + float(np.mean(l_matrix))
        denominator = max((n - 1) ** 2, 1)
        hsic = float(np.sum(centered_k * centered_l) / denominator)
        hsic_xx = float(np.sum(centered_k * centered_k) / denominator)
        hsic_yy = float(np.sum(centered_l * centered_l) / denominator)
        normalized = hsic / math.sqrt(max(hsic_xx * hsic_yy, 1e-300))
        return {
            "sample_count": int(n),
            "x_dimensions": int(x.shape[1]),
            "y_dimensions": int(y.shape[1]),
            "gamma_x": _float(gamma_x),
            "gamma_y": _float(gamma_y),
            "hsic": _float(hsic),
            "hsic_biased": _float(hsic),
            "normalized_hsic": _float(normalized),
            "dependent_likely": bool(normalized > 0.05),
        }

    @app.post("/brier-score-decomposition")
    def brier_score_decomposition(request: BrierScoreDecompositionRequest) -> dict[str, Any]:
        y_true = np.asarray(request.y_true, dtype=int)
        y_prob = _finite_vector(request.y_prob, "y_prob")
        _require_same_length(request.y_prob, y_true.size, "y_prob")
        if not set(np.unique(y_true)).issubset({0, 1}):
            raise HTTPException(status_code=400, detail="y_true must be binary")
        if np.any((y_prob < 0.0) | (y_prob > 1.0)):
            raise HTTPException(status_code=400, detail="y_prob must be in [0, 1]")
        n = y_true.size
        base_rate = float(np.mean(y_true))
        brier = float(np.mean((y_prob - y_true) ** 2))
        edges = np.linspace(0.0, 1.0, request.bins + 1)
        reliability = 0.0
        resolution = 0.0
        ece = 0.0
        rows = []
        for index in range(request.bins):
            if index == request.bins - 1:
                mask = (y_prob >= edges[index]) & (y_prob <= edges[index + 1])
            else:
                mask = (y_prob >= edges[index]) & (y_prob < edges[index + 1])
            count = int(np.sum(mask))
            if count == 0:
                continue
            confidence = float(np.mean(y_prob[mask]))
            accuracy = float(np.mean(y_true[mask]))
            weight = count / n
            reliability += weight * (confidence - accuracy) ** 2
            resolution += weight * (accuracy - base_rate) ** 2
            ece += weight * abs(confidence - accuracy)
            rows.append({"bin": index, "count": count, "confidence": _float(confidence), "accuracy": _float(accuracy)})
        uncertainty = base_rate * (1.0 - base_rate)
        return {
            "sample_count": int(n),
            "bins": request.bins,
            "base_rate": _float(base_rate),
            "brier_score": _float(brier),
            "uncertainty": _float(uncertainty),
            "reliability": _float(reliability),
            "resolution": _float(resolution),
            "decomposition_brier": _float(reliability - resolution + uncertainty),
            "decomposition_residual": _float(abs(brier - (reliability - resolution + uncertainty))),
            "expected_calibration_error": _float(ece),
            "bins_detail": rows[:100_000],
        }

    @app.post("/roc-pr-curve")
    def roc_pr_curve(request: RocPrCurveRequest) -> dict[str, Any]:
        from sklearn.metrics import auc, average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

        y_true = np.asarray(request.y_true, dtype=int)
        scores = _finite_vector(request.scores, "scores")
        _require_same_length(request.scores, y_true.size, "scores")
        if not set(np.unique(y_true)).issubset({0, 1}) or np.unique(y_true).size != 2:
            raise HTTPException(status_code=400, detail="y_true must contain binary labels 0 and 1")
        fpr, tpr, roc_thresholds = roc_curve(y_true, scores)
        precision, recall, pr_thresholds = precision_recall_curve(y_true, scores)
        return {
            "sample_count": int(y_true.size),
            "roc_auc": _float(roc_auc_score(y_true, scores)),
            "pr_auc": _float(auc(recall, precision)),
            "average_precision": _float(average_precision_score(y_true, scores)),
            "fpr": fpr.tolist() if fpr.size <= 100_000 else None,
            "tpr": tpr.tolist() if tpr.size <= 100_000 else None,
            "roc_thresholds": roc_thresholds.tolist() if roc_thresholds.size <= 100_000 else None,
            "precision": precision.tolist() if precision.size <= 100_000 else None,
            "recall": recall.tolist() if recall.size <= 100_000 else None,
            "pr_thresholds": pr_thresholds.tolist() if pr_thresholds.size <= 100_000 else None,
        }

    @app.post("/groebner-basis")
    def groebner_basis(request: GroebnerBasisRequest) -> dict[str, Any]:
        import sympy as sp

        if sum(len(poly) for poly in request.polynomials) > 16_000:
            raise HTTPException(status_code=400, detail="Groebner input is above the public symbolic bound")
        variables = [sp.symbols(name) for name in request.variables]
        polynomials = [_safe_sympy_expression_multi(poly, request.variables) for poly in request.polynomials]
        try:
            basis = sp.groebner(polynomials, *variables, order=request.order)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Groebner basis failed: {exc}") from exc
        return {
            "variables": request.variables,
            "order": request.order,
            "basis": [str(poly) for poly in basis.polys],
            "basis_latex": [sp.latex(poly.as_expr()) for poly in basis.polys],
            "is_zero_dimensional": bool(basis.is_zero_dimensional),
        }

    @app.post("/polynomial-resultant")
    def polynomial_resultant(request: PolynomialResultantRequest) -> dict[str, Any]:
        import sympy as sp

        variable = sp.symbols(request.variable)
        first = _safe_sympy_expression(request.first, request.variable)
        second = _safe_sympy_expression(request.second, request.variable)
        try:
            resultant = sp.resultant(first, second, variable)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"resultant failed: {exc}") from exc
        return {
            "variable": request.variable,
            "first": str(first),
            "second": str(second),
            "resultant": str(sp.simplify(resultant)),
            "resultant_latex": sp.latex(resultant),
            "common_root_condition": "resultant = 0",
        }

    @app.post("/finite-field-polynomial")
    def finite_field_polynomial(request: FiniteFieldPolynomialRequest) -> dict[str, Any]:
        import galois
        import sympy as sp

        if not sp.isprime(request.characteristic):
            raise HTTPException(status_code=400, detail="characteristic must be prime")
        field_order = request.characteristic**request.extension_degree
        if field_order > 2_000_000:
            raise HTTPException(status_code=400, detail="finite-field order is above the public bound")
        field = galois.GF(field_order)
        first = galois.Poly(field([value % field_order for value in request.first]))
        second = galois.Poly(field([value % field_order for value in request.second]))
        if request.operation == "add":
            result = first + second
            return {"field": f"GF({field_order})", "operation": request.operation, "result": _finite_field_poly_response(result)}
        if request.operation == "subtract":
            result = first - second
            return {"field": f"GF({field_order})", "operation": request.operation, "result": _finite_field_poly_response(result)}
        if request.operation == "multiply":
            result = first * second
            return {"field": f"GF({field_order})", "operation": request.operation, "result": _finite_field_poly_response(result)}
        if request.operation == "gcd":
            result = galois.gcd(first, second)
            return {"field": f"GF({field_order})", "operation": request.operation, "result": _finite_field_poly_response(result)}
        if request.operation == "evaluate":
            value = first(field(request.x % field_order))
            return {"field": f"GF({field_order})", "operation": request.operation, "value": int(value), "polynomial": _finite_field_poly_response(first)}
        quotient, remainder = divmod(first, second)
        return {
            "field": f"GF({field_order})",
            "operation": request.operation,
            "quotient": _finite_field_poly_response(quotient),
            "remainder": _finite_field_poly_response(remainder),
        }

    @app.post("/elliptic-curve-point")
    def elliptic_curve_point(request: EllipticCurvePointRequest) -> dict[str, Any]:
        import sympy as sp

        if not sp.isprime(request.prime):
            raise HTTPException(status_code=400, detail="prime must be prime")
        a = request.a % request.prime
        b = request.b % request.prime
        if (4 * a**3 + 27 * b**2) % request.prime == 0:
            raise HTTPException(status_code=400, detail="elliptic curve is singular over this field")
        first = _ec_point(request.p, request.prime)
        second = _ec_point(request.q, request.prime)
        _ec_check(first, a, b, request.prime, "p")
        _ec_check(second, a, b, request.prime, "q")
        if request.operation == "add":
            result = _ec_add(first, second, a, request.prime)
        elif request.operation == "double":
            result = _ec_add(first, first, a, request.prime)
        elif request.operation == "negate":
            result = None if first is None else (first[0], (-first[1]) % request.prime)
        else:
            result = _ec_multiply(first, request.scalar, a, request.prime)
        return {
            "field": f"GF({request.prime})",
            "curve": f"y^2 = x^3 + {a}x + {b}",
            "operation": request.operation,
            "p": list(first) if first is not None else None,
            "q": list(second) if second is not None else None,
            "scalar": request.scalar,
            "result": list(result) if result is not None else None,
            "infinity": result is None,
        }

    @app.post("/z3-linear-smt")
    def z3_linear_smt(request: Z3LinearSmtRequest) -> dict[str, Any]:
        import z3

        _validate_symbol_names(request.variables)
        if any(len(constraint.coefficients) != len(request.variables) for constraint in request.constraints):
            raise HTTPException(status_code=400, detail="constraint coefficient length must match variables")
        solver = z3.Solver()
        solver.set(timeout=request.timeout_ms)
        variables = {name: z3.Int(name) if request.integer else z3.Real(name) for name in request.variables}
        for constraint in request.constraints:
            expression = sum(z3.RealVal(str(coefficient)) * variables[name] for coefficient, name in zip(constraint.coefficients, request.variables))
            rhs = z3.RealVal(str(constraint.rhs))
            if constraint.sense == "<=":
                solver.add(expression <= rhs)
            elif constraint.sense == ">=":
                solver.add(expression >= rhs)
            elif constraint.sense == "=":
                solver.add(expression == rhs)
            elif constraint.sense == "<":
                solver.add(expression < rhs)
            else:
                solver.add(expression > rhs)
        status = solver.check()
        model_values: dict[str, str] = {}
        if status == z3.sat:
            model = solver.model()
            for name, variable in variables.items():
                value = model.eval(variable, model_completion=True)
                model_values[name] = str(value)
        return {
            "status": str(status),
            "satisfiable": status == z3.sat,
            "unknown": status == z3.unknown,
            "model": model_values,
            "constraint_count": len(request.constraints),
            "integer": request.integer,
        }

    @app.post("/boolean-sat")
    def boolean_sat(request: BooleanSatRequest) -> dict[str, Any]:
        import z3

        _validate_symbol_names(request.variables)
        solver = z3.Solver()
        solver.set(timeout=request.timeout_ms)
        variables = {index + 1: z3.Bool(name) for index, name in enumerate(request.variables)}
        for clause in request.clauses:
            literals = []
            for literal in clause:
                index = abs(literal)
                if index < 1 or index > len(request.variables):
                    raise HTTPException(status_code=400, detail="clause literal index is outside variables")
                literals.append(variables[index] if literal > 0 else z3.Not(variables[index]))
            solver.add(z3.Or(*literals) if literals else z3.BoolVal(False))
        status = solver.check()
        assignment: dict[str, bool] = {}
        if status == z3.sat:
            model = solver.model()
            for index, variable in variables.items():
                assignment[request.variables[index - 1]] = bool(z3.is_true(model.eval(variable, model_completion=True)))
        return {
            "status": str(status),
            "satisfiable": status == z3.sat,
            "unknown": status == z3.unknown,
            "assignment": assignment,
            "clause_count": len(request.clauses),
        }

    return app


app = create_app()
