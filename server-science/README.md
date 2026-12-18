# Server Science Layer

This layer is for heavy scientific runtimes that must not be shipped inside the browser bundle.

It covers the first server-side stack for numerical computing, symbolic math, statistics, ML, optimization,
graph algorithms, control, probabilistic models, astronomy/orbital math, and FEM/mesh work.

The request caps are intentionally sized for heavy server work, not tiny browser demos. Large FFT/Kalman/OLS inputs,
graph requests, QP matrices, LQR trajectories, FEM meshes, sparse PDE/eigenmode jobs, SVD, CTMC/Markov chains,
information metrics, quadrature, nonlinear fitting, roots, interpolation, probability distributions, quasi-Monte Carlo,
signal filtering, state-space conversion, classical ML classification, time-series forecasting, spatial triangulation,
tensor contraction, special functions, clustering, max-margin classifiers, exact Gaussian-process surrogates, tensor
convolutions, Bayesian updates, entropic optimal transport, orbital mechanics, control analysis, graph algorithms,
probabilistic inference, modern statistics, decompositions, computational geometry, finance/risk, nonlinear PDEs,
Sobol sensitivity, bounded global optimization, sequence decoding, fixed-interval smoothing, DTW alignment,
spectral approximation/differentiation, robust and causal estimators, spectral graph partitioning, low-rank matrix
completion, Lie brackets, discrete Riccati control equations, JVP/VJP autodiff, neural tangent kernels,
parameter sensitivities, nonlinear Kalman filtering, relative-orbit dynamics, Wahba attitude determination,
dynamic mode decomposition, SOCP, Krylov solvers, matrix functions, multitaper spectra, change-point detection,
FDR control, doubly robust causal ATE, Hankel singular values, sparse inverse covariance, rectangular sparse
least squares, Bayesian-optimization acquisition rules, compressed sensing, randomized SVD, manifold embedding,
Bayesian mixture models, Gaussian quadrature, stochastic differential equations, Gaussian-process classification,
nonlinear MPC, J2 orbital precession, unscented Kalman filtering, truss static analysis, extreme-value tail fitting,
trust-region constrained NLP, Wasserstein barycenters, Hamiltonian Monte Carlo, Fisher information geometry,
SE(3) Lie-group maps, Savitzky-Golay polynomial smoothing, smoothing splines, Kalman EM parameter learning,
fractional calculus, polynomial chaos expansions, Morlet scalograms, Koopman/EDMD operators, spherical harmonics,
spherical geodesics, quaternion SLERP, finite-volume advection, radial basis interpolation, Granger causality,
VAR impulse responses, robust PCA, symplectic integration, Bessel zeros, stiff BDF integration,
ensemble Kalman filtering, LMI stability certificates, H-infinity norm estimates, conformal prediction,
Shapley explanations, sparse LU factorization, direct trajectory collocation, H1 persistent homology,
balanced truncation, finite-horizon LQR, control-barrier filters, adjoint ODE gradients,
implicit-function sensitivities, pseudospectra, zonotope reachability, chance-constrained QP,
2D mesh quality, principal inertia axes, Monte Carlo uncertainty propagation, Newton-Krylov solves, Sylvester
equations, Schur decompositions, sparse LOBPCG eigenpairs, Laplacian mesh smoothing, marching-squares level sets,
distance transforms, ordinary kriging, FORM reliability indices, minimum spanning trees, and companion-matrix
polynomial roots, MMD distribution-shift tests, classifier calibration, scalable Nystroem kernel surrogates,
graph message passing, active-subspace sensitivity, D-optimal experiment design, subspace system identification,
incompressible-flow projection, astropy coordinate transforms, CVaR portfolio optimization, 2D elasticity FEM,
orbit batch least-squares fitting, Euler buckling loads, matrix-pencil modal extraction, isotonic calibration,
cross-validation, graph Laplacian eigenmaps, empirical-mode decomposition, Hausdorff distances, Bayesian A/B
posteriors, generalized eigenproblems, preconditioned conjugate-gradient solves, Newmark-beta structural response,
rainflow fatigue damage, transient 2D FEM heat solves, finite-volume Burgers conservation laws, Lomb-Scargle
periodograms, SARIMAX forecasts, Cox proportional hazards, mixed-effects regression, partial least squares, and
partial-dependence/ICE curves, GLM family fits, CP and Tucker tensor decompositions, graph maximum matching,
minimum cycle bases, Pareto-front filtering, 3D sparse Poisson solves, surface curvature on grids, homography
estimation, ICP rigid alignment, Thompson-sampling bandits, Bayesian logistic Laplace approximations,
MCMC Rhat/ESS diagnostics, graph effective resistance, k-core decompositions, simplex projections, robust RANSAC
line fitting, 2D Helmholtz solves, Fraunhofer Fourier optics, phase-correlation registration, exact 1D
Wasserstein distances, barycentric coordinates, Markov stationary/mixing diagnostics, Dirichlet-multinomial
Bayesian updates, statistical power analysis, kNN mutual-information feature scoring, variogram fitting,
Moran I and Geary C spatial autocorrelation, inverse-distance weighted interpolation, total least squares,
bounded linear least squares, 1D total-variation denoising, and N-D FFT convolution are allowed.
Periodic FFT Poisson solves, 2D advection-diffusion, 1D Schrodinger eigenstates, and cepstrum analysis are
also allowed. Sobol sequence integration, HSIC kernel-dependence diagnostics, Brier score decomposition,
ROC/precision-recall validation curves, Groebner bases, polynomial resultants, finite-field polynomial
arithmetic, elliptic-curve group operations, Z3 linear SMT, and Boolean SAT are allowed.

Minute-class public policy: solver-backed heavy endpoints default to 60 seconds and accept explicit
`time_limit_seconds` values up to 600 seconds where the underlying solver or endpoint loop supports it. Dense QP,
MPC, SDP, TSP, job-shop, graph, PDE, Sobol, Monte Carlo, control, and global optimization endpoints use finite but
serious bounds, and large result tensors are sampled instead of forcing the API to serialize unbounded JSON payloads.

Install locally:

```bash
server-science/install.sh
```

The frontend remains browser-first. By default, the local API listens on:

```text
http://127.0.0.1:8472/
```

Run the local API:

```bash
.venv-science/bin/uvicorn server_science_api:app --app-dir server-science --host 127.0.0.1 --port 8472
```

Smoke endpoints:

- `GET /health`
- `POST /linear-solve`
- `POST /regression`
- `POST /ode`
- `POST /hmm-forward`
- `POST /rl-grid`
- `POST /symbolic-calculus`
- `POST /fft-spectrum`
- `POST /optimize-quadratic`
- `POST /convex-portfolio`
- `POST /convex-qp`
- `POST /autodiff-local`
- `POST /control-lqr`
- `POST /stat-model`
- `POST /linear-program`
- `POST /integer-program`
- `POST /milp-knapsack`
- `POST /pyomo-energy-dispatch`
- `POST /casadi-nlp`
- `POST /wetgrass-bayes`
- `POST /gaussian-hmm-fit`
- `POST /geometry-overlay`
- `POST /dataframe-stats`
- `POST /numba-logistic`
- `POST /graph-shortest-path`
- `POST /graph-analysis`
- `POST /kalman-1d`
- `POST /circular-orbit`
- `POST /fem-poisson-1d`
- `POST /linalg-decompose`
- `POST /sparse-solve`
- `POST /quad-integral`
- `POST /low-rank-svd`
- `POST /entropy-divergence`
- `POST /ctmc-transition`
- `POST /markov-absorption`
- `POST /sparse-poisson-2d-cg`
- `POST /sparse-eigenmodes-2d`
- `POST /fem-poisson-2d`
- `POST /nonlinear-least-squares`
- `POST /root-system`
- `POST /interpolation`
- `POST /distribution-eval`
- `POST /quasi-monte-carlo`
- `POST /signal-filter`
- `POST /state-space-discretize`
- `POST /ml-classifier`
- `POST /time-series-forecast`
- `POST /spatial-triangulation`
- `POST /tensor-contract`
- `POST /special-functions`
- `POST /cluster-kmeans`
- `POST /svm-margin-classifier`
- `POST /gaussian-process-surrogate`
- `POST /torch-conv2d`
- `POST /bayesian-linear-update`
- `POST /optimal-transport-sinkhorn`
- `POST /kepler-propagate`
- `POST /rigid-body-attitude`
- `POST /heat-equation-1d`
- `POST /beam-deflection-euler`
- `POST /latin-hypercube-design`
- `POST /nearest-neighbors`
- `POST /classification-metrics`
- `POST /covariance-shrinkage`
- `POST /bvp-solve`
- `POST /matrix-exponential-action`
- `POST /modal-analysis`
- `POST /controllability-observability`
- `POST /geodetic-ecef`
- `POST /procrustes-align`
- `POST /linear-assignment`
- `POST /nnls-fit`
- `POST /unscented-transform`
- `POST /frequency-response-bode`
- `POST /mpc-quadratic`
- `POST /system-identification-arx`
- `POST /particle-filter-1d`
- `POST /nbody-propagate`
- `POST /hohmann-transfer`
- `POST /site-altaz`
- `POST /dbscan-cluster`
- `POST /gaussian-mixture-fit`
- `POST /isolation-forest-anomaly`
- `POST /kernel-pca-embed`
- `POST /spectral-coherence`
- `POST /hilbert-envelope`
- `POST /lambert-transfer`
- `POST /ground-track-geodetic`
- `POST /eclipse-geometry`
- `POST /pid-step-response`
- `POST /lyapunov-solve`
- `POST /wave-equation-1d`
- `POST /max-flow-min-cut`
- `POST /graph-community-louvain`
- `POST /persistent-homology-h0`
- `POST /lasso-regression`
- `POST /permutation-importance`
- `POST /tsne-embed`
- `POST /bayesian-network-inference`
- `POST /mcmc-metropolis`
- `POST /welch-psd`
- `POST /pca-decompose`
- `POST /nmf-factorization`
- `POST /cca-analysis`
- `POST /logistic-regression-fit`
- `POST /random-forest-classifier`
- `POST /gaussian-kde-density`
- `POST /hypothesis-test`
- `POST /bootstrap-ci`
- `POST /anova-oneway`
- `POST /stft-spectrogram`
- `POST /cross-correlation`
- `POST /peak-detection`
- `POST /convex-hull`
- `POST /voronoi-diagram`
- `POST /pole-placement`
- `POST /riccati-solve`
- `POST /quantile-regression`
- `POST /stl-decompose`
- `POST /kaplan-meier-survival`
- `POST /gaussian-copula-fit`
- `POST /ica-unmix`
- `POST /nearest-correlation-sdp`
- `POST /tsp-route-ortools`
- `POST /job-shop-schedule`
- `POST /min-cost-flow`
- `POST /voronoi-cell-areas`
- `POST /black-scholes-greeks`
- `POST /cvar-risk`
- `POST /reaction-diffusion-1d`
- `POST /sobol-sensitivity`
- `POST /global-optimization`
- `POST /viterbi-decode`
- `POST /kalman-rts-smoother-1d`
- `POST /dynamic-time-warping`
- `POST /chebyshev-approximation`
- `POST /spectral-differentiation`
- `POST /fourier-series`
- `POST /robust-regression-huber`
- `POST /theil-sen-regression`
- `POST /propensity-score-matching`
- `POST /difference-in-differences`
- `POST /two-stage-least-squares`
- `POST /spectral-graph-partition`
- `POST /matrix-completion-low-rank`
- `POST /lie-bracket-2d`
- `POST /discrete-riccati-solve`
- `POST /autodiff-jvp-vjp`
- `POST /neural-tangent-kernel`
- `POST /ode-parameter-sensitivity`
- `POST /extended-kalman-filter`
- `POST /relative-orbit-cw`
- `POST /wahba-attitude-determination`
- `POST /dmd-modes`
- `POST /second-order-cone-program`
- `POST /gmres-solve`
- `POST /matrix-functions`
- `POST /multitaper-psd`
- `POST /change-point-cusum`
- `POST /multiple-testing-fdr`
- `POST /causal-ate-aipw`
- `POST /hankel-singular-values`
- `POST /graphical-lasso-precision`
- `POST /sparse-lsmr-least-squares`
- `POST /bayesian-optimization-acquisition`
- `POST /basis-pursuit-l1`
- `POST /orthogonal-matching-pursuit`
- `POST /randomized-svd`
- `POST /isomap-embedding`
- `POST /bayesian-gaussian-mixture`
- `POST /gaussian-quadrature`
- `POST /stochastic-differential-equation`
- `POST /gaussian-process-classifier`
- `POST /nonlinear-mpc-casadi`
- `POST /j2-orbit-precession`
- `POST /unscented-kalman-filter`
- `POST /truss-static-analysis`
- `POST /extreme-value-fit`
- `POST /trust-constr-nlp`
- `POST /wasserstein-barycenter-sinkhorn`
- `POST /hamiltonian-monte-carlo`
- `POST /fisher-information-metric`
- `POST /se3-exp-log`
- `POST /savitzky-golay-smooth`
- `POST /spline-smoothing-regression`
- `POST /kalman-em-1d`
- `POST /fractional-derivative`
- `POST /polynomial-chaos-expansion`
- `POST /morlet-scalogram`
- `POST /koopman-edmd`
- `POST /spherical-harmonics`
- `POST /sphere-geodesic`
- `POST /quaternion-slerp`
- `POST /finite-volume-advection-1d`
- `POST /radial-basis-interpolation`
- `POST /granger-causality`
- `POST /var-impulse-response`
- `POST /robust-pca-decompose`
- `POST /symplectic-verlet`
- `POST /bessel-zeros`
- `POST /stiff-ode-bdf`
- `POST /ensemble-kalman-filter`
- `POST /lmi-stability-certify`
- `POST /hinf-norm-estimate`
- `POST /conformal-prediction-calibrate`
- `POST /shapley-kernel-explain`
- `POST /sparse-lu-factor`
- `POST /trajectory-collocation`
- `POST /persistent-homology-h1`
- `POST /balanced-truncation-reduce`
- `POST /finite-horizon-lqr`
- `POST /control-barrier-filter`
- `POST /adjoint-ode-gradient`
- `POST /implicit-function-sensitivity`
- `POST /pseudospectrum-grid`
- `POST /reachability-zonotope-linear`
- `POST /chance-constrained-qp`
- `POST /mesh-quality-2d`
- `POST /principal-inertia-axes`
- `POST /monte-carlo-uncertainty-propagation`
- `POST /newton-krylov-system`
- `POST /sylvester-solve`
- `POST /schur-decompose`
- `POST /sparse-lobpcg-eigenpairs`
- `POST /mesh-laplacian-smooth-2d`
- `POST /level-set-marching-squares`
- `POST /distance-transform-grid`
- `POST /ordinary-kriging-predict`
- `POST /reliability-form-index`
- `POST /graph-minimum-spanning-tree`
- `POST /polynomial-roots-companion`
- `POST /distribution-shift-mmd`
- `POST /classifier-calibration`
- `POST /nystroem-kernel-ridge-surrogate`
- `POST /graph-message-passing`
- `POST /active-subspace-sensitivity`
- `POST /d-optimal-design`
- `POST /subspace-system-identification`
- `POST /incompressible-flow-projection-2d`
- `POST /astropy-coordinate-transform`
- `POST /cvar-portfolio-optimize`
- `POST /fem-elasticity-2d`
- `POST /orbit-batch-least-squares`
- `POST /euler-buckling-load`
- `POST /matrix-pencil-modes`
- `POST /isotonic-regression-calibrate`
- `POST /cross-validate-model`
- `POST /graph-laplacian-eigenmaps`
- `POST /empirical-mode-decomposition`
- `POST /hausdorff-distance`
- `POST /bayesian-ab-test`
- `POST /generalized-eigen-solve`
- `POST /preconditioned-cg-solve`
- `POST /newmark-beta-response`
- `POST /fatigue-rainflow-damage`
- `POST /fem-heat-2d-transient`
- `POST /finite-volume-burgers-1d`
- `POST /lomb-scargle-periodogram`
- `POST /arima-sarimax-forecast`
- `POST /cox-proportional-hazards`
- `POST /mixed-effects-regression`
- `POST /partial-least-squares-regression`
- `POST /partial-dependence-ice`
- `POST /glm-family-fit`
- `POST /tensor-cp-decomposition`
- `POST /tucker-hosvd`
- `POST /graph-maximum-matching`
- `POST /minimum-cycle-basis`
- `POST /pareto-front-filter`
- `POST /poisson-3d-sparse-solve`
- `POST /surface-curvature-grid`
- `POST /homography-dlt-estimate`
- `POST /icp-rigid-align`
- `POST /thompson-sampling-bandit`
- `POST /bayesian-logistic-laplace`
- `POST /mcmc-diagnostics-rhat-ess`
- `POST /effective-resistance-graph`
- `POST /k-core-decomposition`
- `POST /simplex-projection`
- `POST /ransac-line-fit`
- `POST /helmholtz-2d-solve`
- `POST /fourier-optics-fraunhofer`
- `POST /phase-correlation-shift`
- `POST /wasserstein-distance-1d-exact`
- `POST /barycentric-coordinates`
- `POST /markov-stationary-mixing`
- `POST /dirichlet-multinomial-update`
- `POST /power-analysis-test`
- `POST /mutual-information-knn`
- `POST /variogram-fit`
- `POST /moran-i-spatial-autocorrelation`
- `POST /geary-c-spatial-autocorrelation`
- `POST /idw-interpolation`
- `POST /total-least-squares`
- `POST /bounded-linear-least-squares`
- `POST /total-variation-denoise-1d`
- `POST /fft-convolution-nd`
- `POST /fft-poisson-periodic-2d`
- `POST /advection-diffusion-2d`
- `POST /schrodinger-1d-eigenstates`
- `POST /cepstrum-analysis`
- `POST /sobol-sequence-integral`
- `POST /hsic-kernel-dependence`
- `POST /brier-score-decomposition`
- `POST /roc-pr-curve`
- `POST /groebner-basis`
- `POST /polynomial-resultant`
- `POST /finite-field-polynomial`
- `POST /elliptic-curve-point`
- `POST /z3-linear-smt`
- `POST /boolean-sat`
