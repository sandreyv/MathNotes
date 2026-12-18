// Plain-language guides for optional Science backend methods: what each method does,
// how it works, and what to observe when running the built-in sample.
import type { ScienceMethodGuides } from "./learningMode";

export const SCIENCE_METHOD_GUIDES: ScienceMethodGuides = {
 "active_subspace_sensitivity": {
  "plainName": "Active subspace sensitivity",
  "domain": "Sensitivity and Uncertainty",
  "level": "research",
  "what": "Finds the directions along which a function changes most strongly. Useful when a model has many inputs but only a few combinations truly matter.",
  "howItWorks": "At each sample point the server evaluates the gradient (the direction of steepest increase) and averages the outer products into one matrix. The response returns its eigenvalues and eigenvectors showing the dominant directions and their strength.",
  "tryThis": "Run the sample for 3x + 4y at three points. The dominant direction comes out as 0.6 along x and 0.8 along y, matching the ratio of 3 and 4, while the second eigenvalue is 0 because the function stays constant along that perpendicular axis."
 },
 "adjoint_ode_gradient": {
  "plainName": "Adjoint ODE parameter gradient",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Measures how strongly a process outcome depends on a tunable parameter. Useful when calibrating a decay rate such as drug clearance against measurements.",
  "howItWorks": "The server integrates the decay ODE together with its sensitivity equation to compute the loss gradient with respect to the parameter. It returns the final state, loss, adjoint gradient, and an independent finite-difference check.",
  "tryThis": "Run the sample with decay rate 0.5, initial state 1, target 0, and horizon 2. The server returns state 0.37, loss 0.068, and gradient around -0.27, matching the finite-difference check to nearly full precision."
 },
 "advection_diffusion_2d": {
  "plainName": "2D advection and diffusion",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Simulates a substance carried by a flow while spreading outward across a 2D domain. Useful for modeling dye drifting in water or smoke dispersing over a city.",
  "howItWorks": "The server divides the area into grid cells with periodic boundaries and updates concentration step by step as flow shifts it and diffusion smooths neighboring cells. It returns the final grid, min and max values, and total mass before and after.",
  "tryThis": "Run the 3x3 grid sample with 1 in the center, zero flow velocity, and 10 steps. The center stays near 0.996 with 0.001 at neighbors and total mass 1, and adding nonzero velocity shifts the plume across the grid."
 },
 "anova_oneway": {
  "plainName": "One-way ANOVA",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Tests whether the mean values of several groups truly differ. Useful when comparing exam scores across three schools to tell real differences from random noise.",
  "howItWorks": "The server compares variance between groups against variance within groups. It returns the F-ratio, p-value, fraction of variance explained, group means, and a verdict at the 5 percent level.",
  "tryThis": "Run the sample with three groups of three numbers having means 2, 3, and 9. The F-ratio reaches 43 with p-value around 0.0003, showing a genuine difference, and moving the third group closer flips the verdict."
 },
 "arima_sarimax_forecast": {
  "plainName": "ARIMA / SARIMAX forecast",
  "domain": "Time Series and Forecasting",
  "level": "undergrad",
  "what": "Projects a numerical time series forward into the future. Useful for forecasting sales, temperature, or traffic from history including seasonal cycles.",
  "howItWorks": "The server fits a model relating each step to past values and past forecast errors, with optional seasonal terms for repeating patterns. It returns multi-step forecasts, two information criteria (lower is better), and mean error.",
  "tryThis": "Run the sample with 24 points along a rising sine wave, lag 1, and 3 forecast steps. The server forecasts 1.37, 1.43, and 1.47 continuing the upward trend, and you can request a longer horizon."
 },
 "astropy_coordinate_transform": {
  "plainName": "Celestial coordinate transform",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Converts a star's sky position from one celestial coordinate frame to another. Useful when a catalog uses equatorial coordinates while a telescope or Milky Way map needs galactic coordinates.",
  "howItWorks": "The server converts right ascension and declination into galactic longitude and latitude aligned with the Milky Way plane. It returns the transformed coordinates and the round-trip error in arcseconds.",
  "tryThis": "Run the sample at zero right ascension and declination converting to galactic coordinates. The server returns longitude near 96.3 degrees and latitude near -60.2 degrees with negligible round-trip error."
 },
 "autodiff_jvp_vjp": {
  "plainName": "Forward and reverse autodiff (JVP and VJP)",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Computes exact directional derivatives and sensitivities for multi-input functions. Essential in neural network training to see how outputs shift when inputs move.",
  "howItWorks": "The forward pass (JVP) computes the output change along a chosen input direction, while the reverse pass (VJP) gives sensitivity to every input in one sweep. The response includes the function value and both passes.",
  "tryThis": "Run the sample for the sum of squares at (2, 3) along direction (1, 1). The server returns function value 13, JVP 10, and VJP [4, 6] showing the sensitivity to each input."
 },
 "autodiff_local": {
  "plainName": "Local automatic differentiation",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Computes exact gradients and second derivatives without deriving formulas by hand. Useful when minimizing functions too intricate to differentiate manually.",
  "howItWorks": "The server breaks the function into elementary steps and propagates derivatives via the chain rule. It returns the value, gradient vector, and Hessian matrix describing local surface curvature.",
  "tryThis": "Run the Rosenbrock valley sample at (1.2, 1.2). The server returns value 5.8, gradient [115.6, -48], and Hessian entries 1250, -480, and 200."
 },
 "balanced_truncation_reduce": {
  "plainName": "Balanced truncation model reduction",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Simplifies a complex control model while keeping its essential input-output behavior. Useful when an aircraft or power-grid model has hundreds of states but only a few matter for controller design.",
  "howItWorks": "The server ranks state importance using Hankel singular values and discards weak states. It returns the reduced matrices, stability check, and steady-state DC gain error.",
  "tryThis": "Run the sample reducing a two-state system to one state. The Hankel singular values are 0.5 and 0, confirming the second state is redundant and leaving one stable state with 0 steady-state error."
 },
 "barycentric_coordinates": {
  "plainName": "Barycentric coordinates",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Expresses a point's position inside a triangle or simplex as weights on its vertices. Widely used in computer graphics to smoothly interpolate colors or textures across triangles.",
  "howItWorks": "The server solves for vertex weights summing to 1 that place the point at the weighted center of mass. All weights are nonnegative whenever the point lies inside. The response includes weights, inside flag, weight sum, and reconstruction error.",
  "tryThis": "Run the unit right triangle sample with point (0.25, 0.25). The server returns weights 0.5, 0.25, and 0.25 (all positive, so inside), and moving the point outside flips a weight negative."
 },
 "basis_pursuit_l1": {
  "plainName": "Basis pursuit (L1 recovery)",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Finds the sparsest explanation of a measurement using as few dictionary components as possible. Useful in compressed sensing and tomography when signals have few active components.",
  "howItWorks": "Given a dictionary of building blocks, the server solves for coefficients matching the observation while minimizing the sum of absolute values (L1 norm) to promote zeros. It returns coefficients, nonzero count, and residual.",
  "tryThis": "Run the sample with a 2D coordinate dictionary and measurement [3, 0]. The server returns coefficients [3, 0] with 1 nonzero entry, and changing the measurement to [0, 4] shifts weight to the second axis."
 },
 "bayesian_ab_test": {
  "plainName": "Bayesian A/B test",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Compares two variants such as two webpage buttons and reports the probability that variant B beats variant A. Useful when you want an intuitive win probability instead of only a p-value.",
  "howItWorks": "From successes and failures for each variant, the server builds posterior Beta distributions and simulates draws to compare them. It returns posterior means, win probability for B, expected lift, and a credible interval.",
  "tryThis": "Run the sample where A has 20 wins and 80 losses and B has 60 wins and 40 losses. The server returns posterior means 0.21 and 0.6, win probability near 1, and expected lift around 0.39."
 },
 "bayesian_gaussian_mixture": {
  "plainName": "Bayesian Gaussian mixture",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Clusters a point cloud into groups while automatically deciding how many groups are needed. Useful when segmenting customers or measurements without knowing the cluster count upfront.",
  "howItWorks": "The server fits a Dirichlet-process Gaussian mixture that shrinks unused components to near-zero weight. It returns component weights, active cluster count, centers, lower bound fit score, and iteration count.",
  "tryThis": "Run the sample with six points near -2 and 2 allowing up to 4 groups. The server activates 2 of 4 groups in 12 iterations with weight 0.97 on the first component, and adding more points refines both centers."
 },
 "bayesian_linear_update": {
  "plainName": "Bayesian linear regression",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Updates a linear relationship from data while quantifying parameter uncertainty explicitly. Useful when estimating how price scales with apartment area from limited observations.",
  "howItWorks": "Starting from a prior mean and covariance for the weights, the server computes the exact posterior given noisy data. It returns posterior coefficients and covariance matrix where smaller diagonal entries mean higher certainty.",
  "tryThis": "Run the sample with three points where y equals 1, 3, and 5 for x from 0 to 2. The server returns intercept near 1.01 and slope near 1.95 instead of exact 1 and 2 because the prior shrinks slightly toward zero."
 },
 "bayesian_logistic_laplace": {
  "plainName": "Bayesian logistic regression (Laplace)",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Predicts yes-or-no probabilities such as purchase likelihood while reporting uncertainty for every weight. Useful when training data is small and confidence bounds matter.",
  "howItWorks": "The server finds the maximum a posteriori weights under a Gaussian prior and approximates posterior uncertainty from the local Hessian curvature. It returns weights, standard deviations, and training accuracy.",
  "tryThis": "Run the sample with inputs -2 through 3 labeled 0 for the first three and 1 for the rest. The server returns intercept near -1, slope near 2.5, uncertainties 1.5 and 1.8, and accuracy 1."
 },
 "bayesian_network_inference": {
  "plainName": "Bayesian network inference",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Computes the probability of a target event given observed evidence on related variables. Useful in diagnostics when estimating disease probability from symptoms and tests.",
  "howItWorks": "Variables sit at graph nodes with directed arrows showing influence, and the server marginalizes unobserved nodes using conditional probability tables (defaulting to 0.9 chance of true given a true parent). It returns probabilities for false and true.",
  "tryThis": "Run the 32-node chain sample where the first 31 nodes are observed true. The server returns probability 0.1 for false and 0.9 for true on the final node, and removing evidence changes the posterior."
 },
 "bayesian_optimization_acquisition": {
  "plainName": "Bayesian optimization acquisition",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Suggests where to run the next experiment to find the optimum quickly. Useful when every trial is costly, such as tuning neural models, materials, or industrial settings.",
  "howItWorks": "The server fits a surrogate predicting mean and uncertainty from past trials and scores candidate points using one of three acquisition functions. It returns the best candidate along with predictions for all candidates.",
  "tryThis": "Run the sample with three trials at -1, 0, and 1 yielding 0, 1, and 0 and exploration weight 0. Focusing purely on the mean, the server selects candidate 0, and switching acquisition mode changes the trade-off."
 },
 "beam_deflection_euler": {
  "plainName": "Euler-Bernoulli beam deflection",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Calculates how much a simply supported beam bends under a uniform load. Useful when sizing floors, bridges, or shelves so sagging stays within limits.",
  "howItWorks": "Using Euler-Bernoulli beam theory, deflection grows with span and load and shrinks with material stiffness and section inertia. The response returns support reactions, maximum midpoint deflection, and deflection at 33 points.",
  "tryThis": "Run the sample with a 2-meter beam under a uniform load of 1000 per meter. Each support carries 1000 and midpoint deflection equals 0.00013 meters, growing steeply if you increase the span."
 },
 "bessel_zeros": {
  "plainName": "Zeros of Bessel functions",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Finds points where a Bessel function equals zero. Essential for circular geometry problems including drumhead vibration frequencies, cylindrical waveguides, and heat flow in pipes.",
  "howItWorks": "Bessel functions govern radially symmetric waves, and the server locates the first requested zeros of a chosen order or its derivative. It returns the zeros, maximum residual from zero, and monotonicity check.",
  "tryThis": "Run the order-0 sample asking for 1 zero. The server returns 2.405 with near-zero function residual, and increasing the count shows the spacing of higher modes."
 },
 "black_scholes_greeks": {
  "plainName": "Black-Scholes option pricing and Greeks",
  "domain": "Finance and Risk",
  "level": "undergrad",
  "what": "Estimates fair option prices and their sensitivities to market changes. Useful for pricing calls and puts and managing exposure to price moves and volatility.",
  "howItWorks": "Using the Black-Scholes formula, the server computes call and put prices together with delta (price sensitivity), gamma (delta curvature), and vega (volatility sensitivity), plus a put-call parity check.",
  "tryThis": "Run the sample with spot and strike both 100, rate 0.05, volatility 0.2, and maturity 1. The server returns call price near 10.45, put price near 5.57, and call delta near 0.64."
 },
 "bootstrap_ci": {
  "plainName": "Bootstrap confidence interval",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Estimates plausible bounds for a sample mean or median without assuming a parametric error formula. Useful when sample sizes are small or distributions are skewed.",
  "howItWorks": "The server resamples your data with replacement many times, recomputes the statistic each time, and trims the extreme tails to form a confidence interval. It returns the point estimate and lower and upper bounds.",
  "tryThis": "Run the sample with values 1, 2, 3, 4, mean statistic, and 500 resamples. The server returns estimate 2.5 and 95 percent bounds from 1.5 to 3.63, and switching to median lets you compare intervals."
 },
 "bounded_linear_least_squares": {
  "plainName": "Bounded linear least squares",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Fits linear coefficients to data while keeping every parameter inside lower and upper bounds. Useful when shares, prices, or power outputs cannot go negative or exceed caps.",
  "howItWorks": "The server minimizes squared residuals subject to box constraints on each variable. The response includes the solution, residual norm, iteration count, bounds check, and active-bound count.",
  "tryThis": "Run the sample where three measurements equal 5 while the coefficient is capped between 0 and 3. The solution hits the upper cap at 3, and raising the cap above 5 frees it to reach 5."
 },
 "brier_score_decomposition": {
  "plainName": "Brier score decomposition",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Checks whether predicted probabilities match real frequencies. Useful for weather, credit, and clinical probability models where calibration matters.",
  "howItWorks": "The server computes the Brier score (mean squared probability error) and decomposes it into uncertainty, reliability (miscalibration), and resolution (ability to separate outcomes), along with calibration error.",
  "tryThis": "Run the sample with four cases where forecasts 0 and 1 match outcomes exactly. The server returns Brier score 0, calibration error 0, and uncertainty 0.25, and changing one forecast to 0.5 raises the score."
 },
 "bvp_solve": {
  "plainName": "Two-point boundary value problem (BVP)",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Solves an ODE when conditions are given at both endpoints of an interval rather than only at the start. Useful for beams, cables, and steady-state profiles fixed at both ends.",
  "howItWorks": "The server solves y'' = -y by adapting a mesh until the curve matches both endpoint values. It returns mesh node count, boundary residuals, and sampled solution values.",
  "tryThis": "Run the sample on [0, 1.57] with left value 0 and right value 1. The solution matches sin(x) with midpoint near 0.71, refining the mesh from 8 to 29 nodes with zero endpoint residual."
 },
 "casadi_nlp": {
  "plainName": "Constrained nonlinear programming (CasADi)",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Minimizes a nonlinear objective function subject to inequality constraints. Useful when optimal operating settings must obey power, budget, or capacity limits.",
  "howItWorks": "The server runs an interior-point solver (IPOPT) staying inside the feasible region where x + y does not exceed the given bound. It returns the optimal point, objective value, and constraint sum.",
  "tryThis": "Run the Rosenbrock sample starting at (-1.2, 1) with x + y <= 1.5. The server converges to x near 0.82 and y near 0.68 right on the boundary with objective near 0.031."
 },
 "causal_ate_aipw": {
  "plainName": "Doubly robust causal effect (AIPW)",
  "domain": "Causality and Experiments",
  "level": "advanced",
  "what": "Estimates the average treatment effect of a drug, campaign, or policy when groups were not randomized and differ on baseline covariates.",
  "howItWorks": "The server fits both a propensity score model (who receives treatment) and outcome models (with and without treatment) so either model corrects bias in the other. It returns average effect, standard error, and propensity range.",
  "tryThis": "Run the six-person sample where three receive treatment and outcomes grow with a covariate from 0 to 2. The server recovers average treatment effect 2 with propensity 0.5 for every unit."
 },
 "cca_analysis": {
  "plainName": "Canonical correlation analysis (CCA)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Finds shared linear patterns linking two sets of measurements. Useful when comparing lifestyle surveys against lab biomarkers to spot the strongest common axis.",
  "howItWorks": "The server chooses weights for each variable set so their weighted sums correlate as strongly as possible. It returns weights, projected scores for each sample, and canonical correlations.",
  "tryThis": "Run the sample where x is 0, 1, 2, 3 and y is twice x. The server returns correlation 1 with weights equal to 1, and perturbing one y value reduces the correlation."
 },
 "cepstrum_analysis": {
  "plainName": "Cepstrum analysis",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Detects echoes and harmonic spacing in a signal that are hard to read from a plain spectrum. Useful for pitch estimation and echo-delay detection in audio.",
  "howItWorks": "The server takes the inverse Fourier transform of the log power spectrum so periodic ripples become sharp quefrency peaks indicating delay. It returns the cepstrum, peak index, delay time, and amplitude.",
  "tryThis": "Run the sample with a unit pulse and an echo of 0.5 three samples later. The server detects a peak at lag 3 with height near 0.25, and moving the echo shifts the peak accordingly."
 },
 "chance_constrained_qp": {
  "plainName": "Chance-constrained quadratic programming",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Selects an optimal decision that violates a constraint at most a chosen fraction of the time under random noise. Useful when limits must hold reliably despite measurement errors.",
  "howItWorks": "The server tightens the constraint boundary by a safety margin determined by noise spread and required confidence, then solves the resulting convex QP. It returns the solution, tightened bound, and satisfaction flag.",
  "tryThis": "Run the sample with limit 0.8, noise spread 0.1, and confidence 0.95. The margin equals 1.64 standard deviations, tightening the bound to 0.6355 where the optimal solution sits."
 },
 "change_point_cusum": {
  "plainName": "Change-point detection (CUSUM)",
  "domain": "Time Series and Forecasting",
  "level": "undergrad",
  "what": "Pinpoints the moment when a series undergoes a sudden shift in mean. Useful for spotting when sales dropped, a sensor drifted, or a machine changed regime.",
  "howItWorks": "The server tests every candidate split index and compares left and right segment means weighted by segment lengths. It returns the strongest split index, change statistic, and before/after means.",
  "tryThis": "Run the sample with 50 zeros followed by 50 ones. The server identifies change point 50 with left mean 0, right mean 1, and score 5, and raising part of the zeros lowers the score."
 },
 "chebyshev_approximation": {
  "plainName": "Chebyshev polynomial approximation",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Replaces a smooth function on an interval with a compact polynomial whose error stays nearly uniform. Useful for fast, accurate function evaluation in embedded code.",
  "howItWorks": "The server samples Chebyshev nodes on the interval and fits Chebyshev polynomial coefficients that distribute approximation error evenly. It returns coefficients plus maximum and mean errors.",
  "tryThis": "Run the sine sample on [-1, 1] at degree 9. The maximum error drops below one billionth, making the curves visually indistinguishable, while lowering the degree increases the error."
 },
 "circular_orbit": {
  "plainName": "Circular orbit parameters",
  "domain": "Space Mechanics and Navigation",
  "level": "school",
  "what": "Computes orbital speed and period for a satellite on a circular orbit around Earth or Mars. Useful for checking how fast a station travels at a given altitude.",
  "howItWorks": "Using the planet's mass and radius plus altitude, the server finds the speed where gravity supplies the exact centripetal acceleration and divides circumference by speed for the period. It returns radius, speed, and period in seconds and minutes.",
  "tryThis": "Run the Earth sample at 400 km altitude. The server returns speed near 7669 m/s and period 92.6 minutes, and switching the body to Mars lets you compare orbits."
 },
 "classification_metrics": {
  "plainName": "Binary classification metrics",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Evaluates how accurately a model separates two classes such as spam versus normal mail. Useful for understanding error types and threshold trade-offs.",
  "howItWorks": "The server thresholds continuous scores into predicted classes and compares them against true labels. It returns the confusion matrix, precision, recall, F1 score, and ROC-AUC separation score.",
  "tryThis": "Run the four-case sample with scores 0.1, 0.4, 0.35, and 0.8 at threshold 0.5. ROC-AUC comes out 0.75: both negatives are right and one of two positives is caught."
 },
 "classifier_calibration": {
  "plainName": "Classifier probability calibration",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Measures whether a classifier's stated probabilities match actual hit rates. Crucial when predicted probabilities drive decisions such as credit approval.",
  "howItWorks": "The server bins forecasts by predicted probability, compares average forecast against empirical frequency in each bin, and computes expected calibration error alongside the Brier score and bin table.",
  "tryThis": "Run the four-case sample with forecasts 0, 1, 0, 1 matching outcomes in two bins. Calibration error is 0 with two cases per bin, matching 0 in the low bin and 1 in the high bin."
 },
 "cluster_kmeans": {
  "plainName": "K-means clustering",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Partitions points into a chosen number of compact groups without labels. Useful for grouping customers, stores, or items by similarity.",
  "howItWorks": "The server places cluster centroids, assigns each point to its nearest centroid, moves centroids to group averages, and repeats until convergence. It returns centroids, labels, inertia, and iteration count.",
  "tryThis": "Run the sample with four points near x = -1 and x = 1 and two clusters. The server returns labels 0, 0, 1, 1 with centers at y = 0.1 and -0.1."
 },
 "conformal_prediction_calibrate": {
  "plainName": "Conformal prediction calibration",
  "domain": "Probability and Statistics",
  "level": "research",
  "what": "Provides a distribution-free guarantee that prediction errors stay within a threshold at a chosen coverage level. Useful whenever predictions need rigorous error bands.",
  "howItWorks": "The server sorts calibration residuals and picks the finite-sample quantile covering the target rate, then checks how many test residuals fall below it. It returns threshold, nominal coverage, and empirical coverage.",
  "tryThis": "Run the sample with calibration residuals 0.1 through 0.4 and miscoverage alpha 0.25. The server selects threshold 0.4 (nominal coverage 0.75), covering 1 of 2 test errors (0.1 and 0.5) for 0.5 test coverage."
 },
 "control_barrier_filter": {
  "plainName": "Control barrier safety filter",
  "domain": "Control Theory",
  "level": "research",
  "what": "Modifies a control command minimally so a system never crosses a safety boundary. Useful for keeping robots or vehicles out of forbidden regions even under aggressive nominal commands.",
  "howItWorks": "Using the distance to the boundary, the server caps how fast the system may approach it and projects unsafe commands to the closest safe value. It returns barrier value, safe command, adjustment, and safety flag.",
  "tryThis": "Run the sample 0.1 units from the boundary with nominal command -10 driving straight toward it. The filter clips the command to -0.1 (adjustment 9.9) while preserving safety."
 },
 "control_lqr": {
  "plainName": "Linear-quadratic regulator (LQR)",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Computes the optimal feedback gain for a linear system balancing fast convergence against control effort. Widely used for drones, pendulums, and active suspensions.",
  "howItWorks": "The server solves the Riccati equation to minimize quadratic penalties on state error and input effort, then simulates the closed-loop trajectory. It returns gains, closed-loop eigenvalues, and trajectory points.",
  "tryThis": "Run the cart sample starting at position 1 with state penalty 10 and effort penalty 0.1. The server returns gains 10 and 5.48, driving the trajectory smoothly to zero within 5 seconds."
 },
 "controllability_observability": {
  "plainName": "Controllability and observability",
  "domain": "Control Theory",
  "level": "undergrad",
  "what": "Checks whether inputs can steer a linear system to any state and whether sensors can reconstruct the full state. Essential before designing a controller or observer.",
  "howItWorks": "The server builds the controllability and observability matrices and compares their ranks against state dimension. It returns both ranks, boolean flags, and both matrices.",
  "tryThis": "Run the two-state system with one input and one sensor. Both ranks equal 2, confirming the system is both fully controllable and fully observable."
 },
 "convex_hull": {
  "plainName": "Convex hull",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Finds the tight outer boundary wrapping a point cloud like a rubber band around pegs. Useful for outlining territories, footprints, or coverage regions.",
  "howItWorks": "The server selects the extreme boundary vertices and links them into a convex shape while discarding interior points. It returns vertex indices, boundary facets, volume (area in 2D), and surface area (perimeter in 2D).",
  "tryThis": "Run the unit square sample plus a center point. The interior point drops out leaving four corners, with 2D area reported as 1 and perimeter as 4."
 },
 "convex_portfolio": {
  "plainName": "Minimum-variance portfolio",
  "domain": "Finance and Risk",
  "level": "undergrad",
  "what": "Allocates capital across assets to minimize portfolio risk while meeting a target expected return. Useful for balancing stocks or funds without taking excess volatility.",
  "howItWorks": "The server minimizes portfolio variance using the asset covariance matrix subject to nonnegative weights summing to 1 and return at least the target. It returns risk, weights, and achieved return.",
  "tryThis": "Run the three-asset sample with returns 0.08, 0.12, and 0.18 and target 0.11. The server allocates weights near 0.54, 0.25, and 0.21 with return 0.111 and risk near 0.03."
 },
 "convex_qp": {
  "plainName": "Convex quadratic programming",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Minimizes a bowl-shaped quadratic objective subject to linear inequalities. Useful for power dispatch, portfolio optimization, and constrained control.",
  "howItWorks": "Combining a convex quadratic term and linear slope over linear constraints of the form Ax <= b, the server finds the global feasible optimum and returns status, optimal value, and decision vector.",
  "tryThis": "Run the 2-variable sample with x >= 0, y >= 0, and x + y <= 1. The server finds x near 0.143, y near 0.429, and optimal objective -0.286."
 },
 "covariance_shrinkage": {
  "plainName": "Covariance shrinkage (Ledoit-Wolf)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Produces a well-conditioned covariance matrix when sample counts are small relative to variable counts. Common in finance and genomics where raw sample covariances become noisy.",
  "howItWorks": "The server blends the raw sample covariance with a structured target using an automatically chosen shrinkage weight such as Ledoit-Wolf. It returns shrinkage intensity, means, matrix, and positive-semidefinite check.",
  "tryThis": "Run the four-point 2D sample. The server chooses shrinkage 0.44, means 2.5, and a shrunk covariance with 1.25 on the diagonal and 0.42 off-diagonal."
 },
 "cox_proportional_hazards": {
  "plainName": "Cox proportional hazards regression",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Measures how covariates accelerate or slow time-to-event outcomes such as recovery, equipment failure, or churn.",
  "howItWorks": "The server estimates log-hazard coefficients and hazard ratios: values above 1 raise instantaneous event risk while values below 1 lower it. It returns coefficients, hazard ratios, standard errors, and concordance index.",
  "tryThis": "Run the eight-observation sample where every second subject has feature 1 and all experience the event. The hazard ratio comes out near 0.61 with large standard error 0.77, showing high uncertainty."
 },
 "cross_correlation": {
  "plainName": "Cross-correlation",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Slides one signal past another to find the lag where they match best. Useful for echo delay, microphone time-of-arrival differences, and template matching.",
  "howItWorks": "The server computes inner products across all lags and identifies the maximum alignment. It returns lags, correlation values, best lag, and peak value.",
  "tryThis": "Run the sample with two identical [0, 1, 0] signals. Peak correlation 1 occurs at lag 0, and shifting the 1 in the second signal moves the peak lag."
 },
 "cross_validate_model": {
  "plainName": "K-fold cross-validation",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Tests how accurately a model predicts unseen data rather than only memorized training samples. Essential before trusting a regression or demand forecast.",
  "howItWorks": "The server splits data into folds, holds each fold out in turn for validation, trains on the rest, and records RMSE. It returns per-fold errors plus mean and standard deviation.",
  "tryThis": "Run the 3-fold linear model sample on y = 2x. Every fold yields 0 error, and adding noise to y reveals out-of-sample RMSE."
 },
 "ctmc_transition": {
  "plainName": "Continuous-time Markov chain",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Computes state transition probabilities over continuous time for systems jumping randomly between states, such as queues, machine reliability, or subscription plans.",
  "howItWorks": "Given a generator rate matrix, the server computes the matrix exponential exp(Qt) to find transition probabilities over time t and solves for the stationary distribution. It returns transitions, row sums, and long-run probabilities.",
  "tryThis": "Run the two-state sample with exit rates 0.5 and 0.25 at t = 2. Starting in state 1 gives 0.48 chance of staying and 0.52 of switching, converging long-term to 0.33 and 0.67."
 },
 "cvar_portfolio_optimize": {
  "plainName": "Minimum-CVaR portfolio optimization",
  "domain": "Finance and Risk",
  "level": "advanced",
  "what": "Allocates assets to minimize average losses in the worst-case scenarios rather than ordinary variance. Useful when protecting against rare market crashes.",
  "howItWorks": "Given return scenarios, the server solves a linear program for portfolio weights minimizing conditional value-at-risk (tail average loss). It returns weights, expected return, tail loss, and an equal-weight comparison.",
  "tryThis": "Run the two-asset four-scenario sample where asset 2 drops -0.2 in one scenario. The optimizer puts nearly all weight in asset 1, yielding tail loss -0.01 (slight gain) versus 0.095 for equal weights."
 },
 "cvar_risk": {
  "plainName": "Conditional Value-at-Risk (CVaR)",
  "domain": "Finance and Risk",
  "level": "undergrad",
  "what": "Measures average loss across the worst tail of outcomes. Useful in banking and risk management to gauge bad-year severity beyond a simple quantile.",
  "howItWorks": "The server sorts losses, finds the Value-at-Risk quantile threshold, and averages all losses at or above that threshold. It returns VaR threshold, CVaR tail average, and tail sample count.",
  "tryThis": "Run the sample with losses 0, 1, 2, 10 at level 0.75. VaR equals 2, the tail contains two outcomes (2 and 10), and CVaR equals 6."
 },
 "d_optimal_design": {
  "plainName": "D-optimal experimental design",
  "domain": "Causality and Experiments",
  "level": "advanced",
  "what": "Selects the most informative subset of experiments when testing every candidate point is too expensive. Useful for choosing test temperatures or inputs to pin down a model accurately.",
  "howItWorks": "The server greedily adds the candidate maximizing the log-determinant of the information matrix. It returns chosen indices, design points, and log-determinant progress at each step.",
  "tryThis": "Run the sample choosing 2 points from candidates -1, 0, 1, 2. The server picks the extreme endpoints 2 and -1, lifting log-determinant from -19.1 to 2.2."
 },
 "dataframe_stats": {
  "plainName": "Grouped table summary",
  "domain": "Probability and Statistics",
  "level": "start",
  "what": "Computes count, sum, and mean separately for each group in a table. Handy for summarizing sales by store or scores by class.",
  "howItWorks": "The server loads rows into pandas or Polars, groups by category, and calculates group counts, sums, and means alongside overall mean, sum, and spread.",
  "tryThis": "Run the three-row sample with two entries in the first group and one in the second. The first group returns count 2, sum 4, and mean 2, the second returns 10, and the overall mean is 4.67."
 },
 "dbscan_cluster": {
  "plainName": "Density-based clustering (DBSCAN)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Groups tightly packed points into clusters while labeling isolated outliers as noise. Useful for finding spatial hotspots without fixing the cluster count beforehand.",
  "howItWorks": "A point joins a cluster when enough neighbors lie within radius eps, expanding densely connected regions while leaving sparse points as noise (-1). It returns point labels, cluster count, and noise count.",
  "tryThis": "Run the three-point sample with radius 0.2 and minimum 2 points. Two nearby points form cluster 0 while distant point (5, 5) gets noise label -1, and moving it closer pulls it into the cluster."
 },
 "difference_in_differences": {
  "plainName": "Difference-in-differences",
  "domain": "Causality and Experiments",
  "level": "undergrad",
  "what": "Estimates a policy or promotion effect by comparing how a treated group changed over time relative to an untreated control group.",
  "howItWorks": "The server computes before-to-after mean changes for treated and control groups and takes their difference to cancel shared time trends. It returns both changes and the net treatment effect.",
  "tryThis": "Run the sample with before/after measurements for two groups. The treated group rises by 4, the control group rises by 1, and the net effect equals 3."
 },
 "dirichlet_multinomial_update": {
  "plainName": "Dirichlet-multinomial posterior update",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Updates estimated category shares after observing new counts while keeping prior beliefs in account. Useful for vote shares or multi-variant click rates.",
  "howItWorks": "Prior beliefs are positive concentration parameters per category, and the server adds observed counts directly to produce posterior parameters, expected shares, and marginal log-likelihood.",
  "tryThis": "Run the sample with prior [1, 2, 3] and counts [4, 0, 2]. Posterior parameters become [5, 2, 5] with expected shares near 0.42, 0.17, and 0.42."
 },
 "discrete_riccati_solve": {
  "plainName": "Discrete algebraic Riccati equation",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Finds the optimal feedback controller for a discrete-time linear system. Useful for sampled-data satellite attitude control or inventory regulation with minimal effort.",
  "howItWorks": "The server solves the discrete Riccati equation for the cost-to-go matrix and derives the feedback gain. It returns cost matrix, gains, closed-loop eigenvalues, and equation residual.",
  "tryThis": "Run the two-state single-input sample. The server returns gains near 0.42 and 1.24 with closed-loop eigenvalues strictly inside the unit circle, confirming stability."
 },
 "distance_transform_grid": {
  "plainName": "Euclidean distance transform",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Computes each grid cell's Euclidean distance to the nearest zero cell. Useful on floor plans or binary images to measure clearance from walls, exits, or obstacles.",
  "howItWorks": "On a binary grid of ones and zeros with optional axis spacing, the server computes exact straight-line distance from every 1 cell to the nearest 0 cell. It returns grid shape, maximum distance, and full distance map.",
  "tryThis": "Run the 3x3 grid sample with 0 at the center. Orthogonal neighbors get distance 1 and corners get 1.41 (sqrt(2)), and moving the zero to a corner shifts the whole map."
 },
 "distribution_eval": {
  "plainName": "Probability distribution evaluator",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Evaluates density, cumulative probability, quantiles, mean, and variance for standard distributions including normal, Poisson, binomial, beta, and gamma.",
  "howItWorks": "Given a distribution family and parameters, the server computes PDF/PMF at requested points, CDF values, inverse-CDF quantiles for target probabilities, plus analytical mean and variance.",
  "tryThis": "Run the standard normal sample (mean 0, spread 1) at point 0 and probability 0.5. Density is near 0.4, CDF is 0.5, quantile is 0, and variance equals 1."
 },
 "distribution_shift_mmd": {
  "plainName": "Maximum mean discrepancy (MMD)",
  "domain": "Machine Learning",
  "level": "research",
  "what": "Tests whether two data samples come from the same distribution. Useful for detecting dataset drift when live traffic, sensors, or users diverge from training data.",
  "howItWorks": "The server compares average kernel similarity within each sample against cross-sample similarity, yielding 0 when samples match. It returns MMD, squared MMD, and both sample sizes.",
  "tryThis": "Run the sample with two identical sets [0, 1, 2]. MMD equals 0, and replacing the second set with [4, 5, 6] produces a large positive discrepancy."
 },
 "dmd_modes": {
  "plainName": "Dynamic mode decomposition (DMD)",
  "domain": "Dynamical Systems",
  "level": "research",
  "what": "Extracts dominant oscillation and growth modes directly from sequential snapshots of a system. Useful for analyzing fluid flow videos or multivariate sensor time series.",
  "howItWorks": "The server fits the best-fit linear operator mapping each snapshot to the next and analyzes its eigenvalues and spatial modes. It returns mode count, growth multipliers, and mode shapes.",
  "tryThis": "Run the sequence 1, 2, 4, 8, 16 where each term doubles. The server extracts one mode with multiplier 2, and tripling each step shifts the eigenvalue to 3."
 },
 "dynamic_time_warping": {
  "plainName": "Dynamic time warping (DTW)",
  "domain": "Time Series and Forecasting",
  "level": "undergrad",
  "what": "Measures similarity between two time series even when one runs faster or stretches parts in time. Useful for comparing spoken words or gait sensor cycles.",
  "howItWorks": "The server aligns indices across both series by stretching or compressing time to minimize total pairwise distance. It returns total distance, normalized per-step distance, alignment path, and path length.",
  "tryThis": "Run the sample comparing [0, 1, 2, 3] with [0, 1, 1, 2, 3]. Total distance is 0 across a 5-pair path matching the single 1 against both repeated 1s."
 },
 "eclipse_geometry": {
  "plainName": "Satellite Earth-shadow eclipse geometry",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Determines whether a satellite sits in Earth's shadow or in sunlight. Useful for power budgeting when solar arrays lose sunlight and batteries take over.",
  "howItWorks": "Given satellite and Sun positions in km from Earth's center, the server checks if the satellite lies behind Earth within the cylindrical shadow radius. It returns eclipse status, distance to shadow axis, and clearance.",
  "tryThis": "Run the sample with the satellite 7000 km from Earth's center opposite the Sun. The server reports eclipse with axis distance 0, and moving the satellite sideways brings it into sunlight."
 },
 "effective_resistance_graph": {
  "plainName": "Graph effective resistance",
  "domain": "Graphs and Networks",
  "level": "advanced",
  "what": "Computes equivalent electrical resistance between two network nodes when each edge acts as a resistor. Lower resistance indicates stronger, more redundant connectivity.",
  "howItWorks": "Treating edge weights as conductances, the server uses the graph Laplacian pseudoinverse to compute voltage drop per unit current between the chosen nodes. It returns resistance, node count, and edge count.",
  "tryThis": "Run the unit-weight triangle a-b-c querying nodes a and b. Effective resistance equals 0.67 because the direct edge and the two-hop path through c conduct in parallel."
 },
 "empirical_mode_decomposition": {
  "plainName": "Empirical mode decomposition (EMD)",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Separates a nonstationary signal into an intrinsic oscillation and slower trend without pre-picking Fourier frequencies. Useful for heartbeats, seismic records, or financial trends.",
  "howItWorks": "The server interpolates upper and lower envelopes through peaks and troughs and subtracts their mean iteratively to isolate the fast oscillation. It returns the mode, residual, zero-crossing count, and residual energy share.",
  "tryThis": "Run the 9-sample smooth wave with 4 sifting passes. The extracted mode crosses zero 4 times while residual energy share is about 0.23."
 },
 "ensemble_kalman_filter": {
  "plainName": "Ensemble Kalman filter",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Tracks a hidden state from noisy observations using a Monte Carlo ensemble when propagating full covariance matrices is too expensive. Widely used in weather and ocean forecasting.",
  "howItWorks": "The server evolves an ensemble of state copies and updates each member toward incoming measurements based on ensemble spread. It returns final mean, pre- and post-update error, and step-by-step estimates.",
  "tryThis": "Run the sample with measurements 1, 1.1, 0.9 and a 64-member ensemble. The estimate locks onto 1.00 as measurement discrepancy drops from 0.44 to 0.05."
 },
 "entropy_divergence": {
  "plainName": "Entropy and KL divergence",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Measures uncertainty in probability distributions, divergence between two distributions, and mutual information between jointly distributed variables.",
  "howItWorks": "The server computes Shannon entropy in bits for each distribution, Kullback-Leibler divergence between them, and mutual information from a joint probability table.",
  "tryThis": "Run the sample with [0.5, 0.25, 0.25], [0.25, 0.5, 0.25], and a 2x2 joint table. Each distribution has entropy 1.5 bits, divergence is 0.25 bits, and mutual information is near 0.28."
 },
 "euler_buckling_load": {
  "plainName": "Euler critical buckling load",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Computes the compressive load at which a slender column suddenly buckles sideways. Essential when designing structural columns, struts, or support rods.",
  "howItWorks": "Critical force scales with flexural rigidity EI and inversely with squared effective length determined by end boundary conditions. It returns effective length, primary buckling load, and higher buckling modes.",
  "tryThis": "Run the unit-parameter sample requesting 3 buckling modes. The primary buckling load equals 9.87 (pi squared), with higher modes at 39.5 and 88.8."
 },
 "extended_kalman_filter": {
  "plainName": "Extended Kalman filter (EKF)",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Estimates a hidden state from noisy measurements when the sensor equation is nonlinear, such as measuring signal power (squared amplitude) rather than voltage directly.",
  "howItWorks": "At each step the server linearizes the nonlinear measurement map via its local tangent slope and blends prediction with observation. It returns final state, variance, and a step-by-step trace.",
  "tryThis": "Run the sample with squared measurements 1, 4, 9 (squares of 1, 2, 3) starting at 0.9. The filter tracks up to 3.01, matching the square root of the final observation."
 },
 "extreme_value_fit": {
  "plainName": "Extreme value distribution fit",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Models the extreme tails of a series such as peak floods, wind gusts, or severe losses to estimate rare return levels.",
  "howItWorks": "The server fits a Gumbel or generalized extreme value (GEV) curve and computes the quantile at a target non-exceedance probability. It returns fitted parameters, return level, and data min/max.",
  "tryThis": "Run the sample on numbers 1 through 8 at probability 0.9. The return level comes out near 7.3, and raising probability to 0.99 pushes the bound higher."
 },
 "fatigue_rainflow_damage": {
  "plainName": "Rainflow fatigue damage",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Estimates cumulative fatigue wear from repeated cyclic loading on structures such as bridges, wings, or shafts.",
  "howItWorks": "The server extracts turning points, pairs them into stress cycles by rainflow counting, and sums Miner's damage using the material S-N curve. It returns reversal count, cycle count, total damage, and cycles.",
  "tryThis": "Run the load history [0, 1, -1, 1, -1, 0]. The server identifies 6 reversals and 2.5 cycles with minimal damage, and increasing load amplitude sharply increases wear."
 },
 "fem_elasticity_2d": {
  "plainName": "2D plane elasticity (FEM)",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Computes how a flat elastic part deforms under loads when specific nodes are pinned or fixed.",
  "howItWorks": "The server triangulates the part, assembles the global stiffness matrix from element elasticity, applies boundary constraints and loads, and solves for nodal displacements. It returns displacements, peak shift, and total area.",
  "tryThis": "Run the single right-triangle sample fixed at the bottom with downward load 1 on the top vertex. Maximum displacement equals 0.002 and scales linearly with applied force."
 },
 "fem_heat_2d_transient": {
  "plainName": "2D transient heat diffusion (FEM)",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Simulates temperature evolving across a flat plate over time. Useful for tracking cooling slabs, wall heating, or chip warm-up.",
  "howItWorks": "On a triangular mesh, the server advances nodal temperatures implicitly at each time step with optional fixed boundary temperatures. It returns nodal temperatures plus min and max values.",
  "tryThis": "Run the two-triangle square sample initialized uniformly at 2 over two steps of 0.1. Every node stays at 2 because no gradient exists, while raising one node lets heat diffuse outward."
 },
 "fem_poisson_1d": {
  "plainName": "1D Poisson finite element solve",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Solves for the profile of a string, rod, or beam pinned at zero at both ends under uniform loading.",
  "howItWorks": "Dividing the interval into equal piecewise-linear elements, the server assembles the tridiagonal system with zero endpoint values and solves for nodal heights. It returns coordinates, values, and peak height.",
  "tryThis": "Run the sample with 8 elements and load 1. The solution forms a symmetric arch pinned at 0 at both ends with peak 0.125 at the midpoint."
 },
 "fem_poisson_2d": {
  "plainName": "2D Poisson finite element solve",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Solves for the deflection of a square membrane pinned along all edges under uniform load, or equivalently steady heat or electrostatic potential.",
  "howItWorks": "The server refines a unit square into triangular elements, assembles the stiffness system with zero boundary conditions, and solves it. It returns node and element counts, min/max values, and residual.",
  "tryThis": "Run the sample with 2 refinement levels and load 1. It builds 25 nodes and 32 triangles with maximum near 0.07 in the center and 0 on the boundary."
 },
 "fft_convolution_nd": {
  "plainName": "Fast FFT convolution",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Filters a signal or image by sliding a kernel across neighbors quickly via Fourier transforms. Useful for blurring, smoothing, or pattern matching.",
  "howItWorks": "Instead of direct sliding sums, the server multiplies transformed arrays in frequency space and transforms back. It returns the convolved output, its shape, and sum.",
  "tryThis": "Run the sample with signal [1, 2, 3] and identity kernel [0, 1, 0] in same-size mode. Output stays [1, 2, 3] with sum 6, and changing the kernel smooths or shifts the signal."
 },
 "fft_poisson_periodic_2d": {
  "plainName": "Periodic 2D Poisson solve (FFT)",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Solves the 2D Poisson equation on a periodic wrap-around grid to find potential from sources of charge, heat, or mass.",
  "howItWorks": "The server removes the source mean for solvability, transforms sources with 2D FFT, divides each mode by its squared wavenumber, and transforms back. It returns solution, mean, and residual.",
  "tryThis": "Run the 2x2 alternating source sample [1, -1, -1, 1]. The server returns values near -0.05 and 0.05 with residual 0."
 },
 "fft_spectrum": {
  "plainName": "FFT frequency spectrum",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Identifies the dominant frequencies present inside a sampled signal such as audio, vibration, or periodic sensor readings.",
  "howItWorks": "The fast Fourier transform decomposes time-domain samples into component frequencies and amplitudes. It returns sample count, sample rate, and the strongest frequency peaks.",
  "tryThis": "Run the 64-sample sum of two sine waves sampled at 64 Hz. The server pinpoints peaks at 2 Hz (amplitude 1) and 5 Hz (amplitude 0.5)."
 },
 "finite_horizon_lqr": {
  "plainName": "Finite-horizon LQR",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Computes time-varying optimal control gains over a fixed number of steps for steering a system to target with minimum cost.",
  "howItWorks": "The server runs the Riccati recursion backward from the terminal step to step 0 to determine each feedback gain. It returns the initial gain and initial cost-to-go matrix.",
  "tryThis": "Run the scalar system over a 3-step horizon. The server returns gain near 0.62 and initial cost near 1.62, and changing the horizon adjusts both values."
 },
 "finite_volume_advection_1d": {
  "plainName": "1D finite-volume advection",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Tracks how a flow transports a substance along a pipe or channel while strictly conserving total mass.",
  "howItWorks": "The domain is split into cells and upwind fluxes shift mass between neighboring cells at each step with periodic or open boundaries. It returns the updated profile and a mass conservation check.",
  "tryThis": "Run the 4-cell sample with all mass in cell 1, velocity 1, and step matching one cell width. The pulse moves cleanly into cell 2 while total mass stays exactly 1."
 },
 "finite_volume_burgers_1d": {
  "plainName": "1D Burgers equation (finite volume)",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Simulates nonlinear waves where faster regions overtake slower ones to form shocks, modeling gas shocks or shallow-water waves.",
  "howItWorks": "Using conservative finite-volume fluxes across cell edges, the server advances the wave profile and checks stability via the Courant number. It returns the final profile, Courant number, and mass check.",
  "tryThis": "Run the 64-cell sine wave sample over 20 steps of 0.0005. Total mass stays 0.5 with Courant number near 0.024, and trying a step initial profile reveals shock evolution."
 },
 "fisher_information_metric": {
  "plainName": "Fisher information metric",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Quantifies how sharply observed data pins down an unknown model parameter such as coin bias or normal variance.",
  "howItWorks": "Fisher information measures the curvature of the log-likelihood peak: sharper curvature means tighter parameter precision. It supports Bernoulli and normal models and returns Fisher information, score slope, and log-likelihood.",
  "tryThis": "Run the coin sample [0, 1, 1, 0] at p = 0.5. The server returns Fisher information 16 and score 0 because 0.5 maximizes the likelihood."
 },
 "fourier_optics_fraunhofer": {
  "plainName": "Fraunhofer diffraction pattern",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Computes the far-field diffraction intensity pattern produced when light passes through an aperture mask.",
  "howItWorks": "Given a binary aperture grid where 1 passes light and 0 blocks it, the server takes the squared magnitude of the centered 2D FFT. It returns the intensity grid, brightest peak location, and total power.",
  "tryThis": "Run the fully open 2x2 square aperture sample. Intensity peaks at index (1, 1) with value 1 and 0 elsewhere, and blocking one cell reshapes the diffraction pattern."
 },
 "fourier_series": {
  "plainName": "Fourier series expansion",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Breaks a periodic waveform into a sum of cosine and sine harmonics. Useful for analyzing musical timbres or square pulses in circuits.",
  "howItWorks": "The server projects the waveform onto cosines and sines of increasing harmonic frequencies and returns the constant offset plus cosine and sine coefficients.",
  "tryThis": "Run the sin + cos sample with 3 harmonics. Both first-harmonic coefficients equal 1 while higher harmonics vanish, and switching to a square wave activates odd harmonics."
 },
 "fractional_derivative": {
  "plainName": "Fractional derivative",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Computes derivatives of non-integer order such as 0.5 or 1.5. Useful for systems with memory including viscoelastic materials, porous diffusion, and long-memory series.",
  "howItWorks": "Unlike an ordinary derivative that checks only adjacent points, the Grunwald-Letnikov fractional derivative combines weighted past values. It returns the derivative series and binomial weights.",
  "tryThis": "Run the sample [0, 1, 2, 3] with step 1 and order 1 (standard derivative). The server returns [0, 1, 1, 1], and changing order to 0.5 reveals the half-derivative."
 },
 "frequency_response_bode": {
  "plainName": "Bode frequency response",
  "domain": "Control Theory",
  "level": "undergrad",
  "what": "Shows how a linear system amplifies or attenuates oscillations across frequencies and how much phase lag it introduces.",
  "howItWorks": "From four state-space matrices, the server evaluates magnitude gain and phase shift across a frequency grid plus the zero-frequency DC gain.",
  "tryThis": "Run the second-order system at frequencies 0.1, 1, and 10. DC gain equals 0.5 while response gain drops from 0.50 to 0.32 and 0.01 as frequency rises."
 },
 "gaussian_copula_fit": {
  "plainName": "Gaussian copula fit",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Models dependence between multiple variables separately from their individual marginal shapes. Useful when assets crash together or variables have skewed distributions.",
  "howItWorks": "The server transforms each column's ranks into standard normal scores and estimates their correlation matrix. It returns the copula correlation matrix and its eigenvalues.",
  "tryThis": "Run the four-pair monotonic sample where larger values in column 1 always pair with larger values in column 2. Correlation equals 1, and swapping one pair lowers it."
 },
 "gaussian_hmm_fit": {
  "plainName": "Gaussian HMM fitting",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Discovers hidden regimes inside a measurement sequence such as calm versus volatile markets or walking versus running from wearable sensors.",
  "howItWorks": "Assuming observations follow state-specific Gaussian distributions with Markov transitions, the server fits means and transition probabilities via Baum-Welch. It returns means, decoded states, and transition matrix.",
  "tryThis": "Run the eight-value sample alternating around -2 and 2 with two states. The server recovers means -2 and 2 and separates the two regimes cleanly."
 },
 "gaussian_kde_density": {
  "plainName": "Gaussian kernel density estimate (KDE)",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Turns raw measurements into a smooth probability density curve without sharp histogram bins.",
  "howItWorks": "The server places a Gaussian bell over every observation with automatic or chosen bandwidth and sums them. It returns density values at query points and the peak density.",
  "tryThis": "Run the sample [-1, 0, 1] queried at 0. Density at 0 comes out near 0.32, and adding more samples reshapes the smooth curve."
 },
 "gaussian_mixture_fit": {
  "plainName": "Gaussian mixture model (GMM)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Separates mixed data into a chosen number of bell-shaped subpopulations such as customer segments or overlapping measurement clusters.",
  "howItWorks": "The server fits component weights, means, and variances via expectation-maximization and assigns each point to its most likely component. It returns weights, centers, spread, and labels.",
  "tryThis": "Run the two-group sample with points at -2, -1.8, 2, and 2.2. The server finds centers near -1.9 and 2.1, equal 0.5 weights, and labels 0, 0, 1, 1."
 },
 "gaussian_process_classifier": {
  "plainName": "Gaussian process classifier",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Predicts class probabilities for new points from labeled examples while producing calibrated confidence.",
  "howItWorks": "The server builds a smooth kernel-based latent function where nearby points share similar probabilities. It returns class probabilities and predicted labels for query points.",
  "tryThis": "Run the sample with class 0 at -2 and -1 and class 1 at 1 and 2, querying -2 and 2. The server predicts classes 0 and 1 with probability near 0.62 each."
 },
 "gaussian_process_surrogate": {
  "plainName": "Gaussian process surrogate",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Builds a fast surrogate model from a few expensive evaluations while reporting prediction uncertainty everywhere.",
  "howItWorks": "The server interpolates smoothly through known points with uncertainty growing farther from observed data. It returns predicted means and standard deviations at query locations.",
  "tryThis": "Run the sample with values 0, 1, 0 at x = 0, 1, 2 querying 1 and 3. At x = 1 prediction equals 1 with near-zero spread, while far away at x = 3 it predicts near -0.55 with spread 0.72."
 },
 "gaussian_quadrature": {
  "plainName": "Gaussian quadrature nodes and weights",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Provides optimal nodes and weights to integrate smooth functions accurately with very few function evaluations.",
  "howItWorks": "Depending on the chosen rule (Legendre on [-1, 1], Hermite on the full line, or Laguerre on the positive half-line), the server computes quadrature points, weights, and total weight sum.",
  "tryThis": "Run the 4-point Legendre rule on [-1, 1]. The server returns symmetric nodes from -0.86 to 0.86, weights 0.35 and 0.65, and weight sum 2 matching the interval length."
 },
 "geary_c_spatial_autocorrelation": {
  "plainName": "Geary's C spatial autocorrelation",
  "domain": "Spatial Statistics",
  "level": "advanced",
  "what": "Checks whether nearby locations have similar values or differ systematically across a map.",
  "howItWorks": "The server averages squared value differences across weighted neighbor pairs: values near 1 indicate randomness, below 1 mean positive clustering, and above 1 mean dispersion. It returns Geary's C, clustering flag, and weight sum.",
  "tryThis": "Run the four-location sample [0, 0, 1, 1] with neighbor pairs 1-2 and 3-4. Geary's C equals 0 (perfect local similarity) with weight sum 4, and shuffling values raises C."
 },
 "generalized_eigen_solve": {
  "plainName": "Generalized eigenvalue problem",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Solves Av = lambda Bv to find vibration modes and natural frequencies when both stiffness and mass matrices are present.",
  "howItWorks": "The server computes generalized eigenvalues and eigenvectors (reducing to the standard problem when B is the identity) along with a verification residual.",
  "tryThis": "Run the 2x2 sample with diagonal entries 2 and 3 and identity B. Eigenvalues come out 2 and 3 along the coordinate axes with residual 0."
 },
 "geodetic_ecef": {
  "plainName": "Geodetic to ECEF coordinates",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Converts latitude, longitude, and altitude into Earth-centered Earth-fixed Cartesian coordinates in meters.",
  "howItWorks": "Using the WGS-84 oblate Earth ellipsoid, the server computes X, Y, Z coordinates rotating with Earth plus total distance to Earth's center.",
  "tryThis": "Run the equator prime-meridian sample at (0, 0, 0). The server returns X = 6378137 meters (Earth's equatorial radius) and 0 for Y and Z."
 },
 "geometry_overlay": {
  "plainName": "Polygon overlay and intersection",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Computes intersection area, union area, and overlap bounds for two planar polygons. Useful for land parcels, flood zones, or viewport clipping.",
  "howItWorks": "From two vertex lists, the server constructs intersection and union polygons and measures areas, perimeter, and bounding box.",
  "tryThis": "Run the sample with a 4x3 rectangle and a 3x3 square overlapping on a 2x2 region. Areas come out 12 and 9, intersection is 4, and union is 17."
 },
 "glm_family_fit": {
  "plainName": "Generalized linear model (GLM)",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Fits regression models when outcomes are continuous numbers, event counts (Poisson), or binary probabilities.",
  "howItWorks": "Using maximum likelihood for the selected exponential family, the server returns coefficients, standard errors, deviance, and AIC (lower indicates better fit).",
  "tryThis": "Run the Gaussian sample with outcomes 1, 2, 3, 4 on feature 0, 1, 2, 3. Intercept and slope both equal 1 with near-zero standard errors."
 },
 "global_optimization": {
  "plainName": "Global optimization",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Searches for the global minimum of a multimodal function with many local valleys instead of getting trapped in the first valley.",
  "howItWorks": "Across box bounds, the server uses simplicial homology global optimization up to 4 dimensions or differential evolution in higher dimensions. It returns best point, objective value, and evaluation count.",
  "tryThis": "Run the 2D Rastrigin sample on [-5.12, 5.12]. The server locates the global minimum near the origin with value 0 in 65 evaluations."
 },
 "gmres_solve": {
  "plainName": "GMRES iterative linear solver",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Solves large non-symmetric linear systems iteratively when direct elimination is impractical.",
  "howItWorks": "Starting from an initial guess, GMRES builds an expanding Krylov subspace and minimizes the residual norm at each iteration until convergence. It returns solution, steps, residual, and convergence flag.",
  "tryThis": "Run the sample 4x = 8 and 2y = 6. The server converges in 2 steps to x = 2 and y = 3 with near-zero residual."
 },
 "granger_causality": {
  "plainName": "Granger causality test",
  "domain": "Time Series and Forecasting",
  "level": "advanced",
  "what": "Tests whether past values of one time series improve forecasts of another, such as checking if oil prices or ad spend lead downstream metrics.",
  "howItWorks": "The server compares autoregressive forecasts of series Y alone versus forecasts adding lagged values of X. It returns the strongest lag, p-value, and verdict at threshold 0.05.",
  "tryThis": "Run the 48-step sample where series 2 copies series 1 shifted by one lag. The server detects lag 1 with p-value 0."
 },
 "graph_analysis": {
  "plainName": "Graph path and centrality analysis",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Computes shortest paths together with PageRank and betweenness centrality to identify both fast routes and critical hubs in a network.",
  "howItWorks": "On a weighted directed or undirected graph, the server finds the minimum-weight path and ranks nodes by incoming prestige and shortest-path traffic.",
  "tryThis": "Run the five-node sample S, A, B, C, T seeking a path from S to T. The shortest path is S-B-C-T of length 7, with C highest in betweenness and T highest in PageRank."
 },
 "graph_community_louvain": {
  "plainName": "Louvain community detection",
  "domain": "Graphs and Networks",
  "level": "advanced",
  "what": "Partitions a network into tightly knit communities with dense internal ties and sparse ties between groups.",
  "howItWorks": "The server moves nodes iteratively to maximize modularity over weighted edges and returns communities, community count, and modularity score.",
  "tryThis": "Run the sample where pairs a-b and c-d have weight 3 while bridge b-c has weight 0.1. The server splits into {a, b} and {c, d} with modularity near 0.48."
 },
 "graph_laplacian_eigenmaps": {
  "plainName": "Laplacian eigenmaps embedding",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Projects high-dimensional points into low-dimensional coordinates while preserving local neighborhood structure.",
  "howItWorks": "The server builds a k-nearest-neighbor affinity graph and extracts the smoothest non-trivial eigenvectors of its graph Laplacian. It returns coordinates, eigenvalues, and kernel scale.",
  "tryThis": "Run the 1D sample with points 0, 1, 2, 3 and 2 neighbors. The embedding places them in order from -0.59 to 0.59, preserving sequence."
 },
 "graph_maximum_matching": {
  "plainName": "Maximum-weight graph matching",
  "domain": "Graphs and Networks",
  "level": "advanced",
  "what": "Pairs up graph nodes so no node appears twice while maximizing pair count and total edge weight.",
  "howItWorks": "On a weighted graph, the server finds a maximum-cardinality matching with highest weight sum and returns counts, total weight, and matched pairs.",
  "tryThis": "Run the four-node sample a, b, c, d with weights 4, 1, and 3. The server matches (a, b) and (c, d) for total weight 7, skipping edge a-c of weight 1."
 },
 "graph_message_passing": {
  "plainName": "Graph message passing",
  "domain": "Graphs and Networks",
  "level": "research",
  "what": "Updates node feature vectors by aggregating information from neighboring nodes, forming the core step of graph neural networks.",
  "howItWorks": "At each step the server averages weighted neighbor features with optional self-loop weight. It returns graph counts, step count, feature dimension, and updated node embeddings.",
  "tryThis": "Run the 3-node chain a-b-c with self-weight 0 for one step. Nodes a and c receive b's vector [0, 1] while b receives the average of a and c, [1, 0]."
 },
 "graph_minimum_spanning_tree": {
  "plainName": "Minimum spanning tree",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Finds the cheapest subset of edges connecting every node in a network with no redundant cycles. Useful for cables, pipes, or road backbones.",
  "howItWorks": "Adding edges in ascending weight order while skipping cycle-forming links, the server returns node/edge counts, connectivity status, total weight, and tree edges.",
  "tryThis": "Run the triangle sample a, b, c with weights 1, 2, and 10. The tree keeps edges a-b and b-c for total weight 3 and drops edge a-c."
 },
 "graph_shortest_path": {
  "plainName": "Shortest path in a graph",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Computes the lowest-cost route between two nodes in a weighted network such as roads, transit lines, or communication links.",
  "howItWorks": "Using Dijkstra's algorithm over undirected weighted edges, the server returns the sequence of nodes, total distance, and graph size.",
  "tryThis": "Run the sample routing from A to D across five edges. Route A-B-C-D wins at length 5, beating direct edge A-C of length 6."
 },
 "graphical_lasso_precision": {
  "plainName": "Graphical Lasso precision matrix",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Separates direct conditional links between variables from indirect correlations via sparse inverse covariance estimation.",
  "howItWorks": "The server estimates both covariance and L1-penalized precision matrix where zeros mean conditional independence. It returns both matrices, iteration count, and nonzero link count.",
  "tryThis": "Run the 8-sample two-variable case with penalty 0.1. Diagonal covariances are 5.25 and 0.61 while precision off-diagonal stays small near -0.03."
 },
 "ground_track_geodetic": {
  "plainName": "Satellite geodetic ground track",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Computes the latitude, longitude, and altitude beneath an orbiting satellite at specified timestamps for coverage and contact planning.",
  "howItWorks": "The server propagates the orbit, rotates inertial positions into Earth-fixed coordinates, and converts to geodetic coordinates. It returns track points, radius bounds, and mean motion.",
  "tryThis": "Run the 6778 km circular orbit inclined 51.6 degrees at 0 and 600 seconds. The satellite moves from latitude 0 and longitude -100.7 up to latitude near 29.6 degrees."
 },
 "hamiltonian_monte_carlo": {
  "plainName": "Hamiltonian Monte Carlo (HMC)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Draws samples from high-dimensional target distributions efficiently using gradient-guided momentum proposals.",
  "howItWorks": "Simulating Hamiltonian trajectories with leapfrog steps and Metropolis accept/reject checks after warmup, the server returns acceptance rate, divergence count, sample mean, spread, and draws.",
  "tryThis": "Run the 2D standard normal sample with 120 draws after 20 warmup steps. All steps are accepted with 0 divergences, sample means near -0.4 and -0.07, and spreads 0.45 and 0.85."
 },
 "hankel_singular_values": {
  "plainName": "Hankel singular values",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Ranks which internal states of a linear dynamical system contribute most to its input-output energy so negligible states can be truncated.",
  "howItWorks": "The server computes controllability and observability Gramians and takes square roots of their product eigenvalues. It returns singular values, poles, and both Gramians.",
  "tryThis": "Run the scalar stable system with pole -1. The Hankel singular value equals 0.5 with both Gramians 0.5, while unstable systems are rejected."
 },
 "hausdorff_distance": {
  "plainName": "Hausdorff distance",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Measures worst-case discrepancy in shape and position between two point sets, useful for comparing contours or GPS routes.",
  "howItWorks": "For every point in each set, the server finds the nearest point in the other set and takes the maximum across both directions. It returns set sizes, directed distances, and symmetric Hausdorff distance.",
  "tryThis": "Run the sample with one pair of points at y = 0 and another at y = 1. Both directed distances and the final Hausdorff distance equal 1."
 },
 "heat_equation_1d": {
  "plainName": "1D heat equation",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Simulates temperature diffusing along a thin rod whose ends are held at zero temperature.",
  "howItWorks": "Dividing the rod into segments, the server steps heat flow between adjacent cells and compares the peak against the analytical solution. It returns profile, peak, integrated heat, and exact peak.",
  "tryThis": "Run the unit-length sine-arch sample with diffusivity 0.1 and time 0.5. Peak temperature decays to 0.6107 versus exact 0.6105."
 },
 "helmholtz_2d_solve": {
  "plainName": "2D Helmholtz wave equation",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Computes steady-state wave or field amplitudes across a flat 2D grid driven by a point source, modeling acoustics, optics, or vibrating membranes.",
  "howItWorks": "The server discretizes the Helmholtz operator on a finite-difference grid at the chosen wavenumber and solves the linear system. It returns grid size, residual, solution slice, and peak amplitude.",
  "tryThis": "Run the 4x4 grid sample with central source and wavenumber 0. Peak amplitude equals 0.34 at the source with near-zero residual."
 },
 "hilbert_envelope": {
  "plainName": "Hilbert signal envelope",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Extracts the instantaneous amplitude envelope and phase of an oscillating signal to track swelling and decay over time.",
  "howItWorks": "Applying the Hilbert transform constructs the analytic signal, from which instantaneous magnitude and phase follow directly. It returns envelope, phase, and mean/min/max envelope values.",
  "tryThis": "Run the 8-sample square oscillation [0, 1, 0, -1, 0, 1, 0, -1] at 8 Hz. The envelope stays constant at 1, and doubling the second half reveals the rise."
 },
 "hinf_norm_estimate": {
  "plainName": "H-infinity norm estimate",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Estimates a linear system's worst-case frequency amplification to verify that noise or disturbances will not excite excessive resonance.",
  "howItWorks": "Evaluating the transfer function gain across a logarithmic frequency grid, the server returns the peak gain estimate, peak frequency, DC gain, and stability check.",
  "tryThis": "Run 1 / (s + 1) across 256 frequencies from 0.0001 to 1000. The H-infinity estimate is near 1, peaking at 0.0001 with a stable system."
 },
 "hmm_forward": {
  "plainName": "HMM forward filtering",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Computes hidden-state probabilities step by step as new noisy observations arrive.",
  "howItWorks": "Using known transition and emission matrices, the forward recursion updates state beliefs after every observation. It returns step-by-step beliefs, final posterior, and observation sequence likelihood.",
  "tryThis": "Run the two-state sample with observations [0, 1, 1]. State-2 probability rises from 0.25 to 0.85 and 0.95, with sequence likelihood near 0.12."
 },
 "hohmann_transfer": {
  "plainName": "Hohmann orbital transfer",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Computes the fuel-optimal two-burn elliptical transfer between two coplanar circular orbits.",
  "howItWorks": "The server places a transfer ellipse tangent to both circular orbits and calculates departure burn, arrival burn, total delta-v, semi-major axis, and transfer duration.",
  "tryThis": "Run the Earth sample from radius 6678 km to 42164 km. Burns require 2.43 and 1.47 km/s (total 3.89 km/s) over 18990 seconds (over 5 hours)."
 },
 "homography_dlt_estimate": {
  "plainName": "Planar homography (DLT)",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Estimates the 3x3 projective transformation mapping one planar image view onto another for document rectification or panorama stitching.",
  "howItWorks": "From at least four point correspondences, the server solves the direct linear transform via SVD and returns the 3x3 matrix, mean and max reprojection errors, and condition number.",
  "tryThis": "Run the sample mapping the unit square to a 2x2 square shifted by (1, 2). The server recovers scale 2 and translation (1, 2) with near-zero error."
 },
 "hsic_kernel_dependence": {
  "plainName": "HSIC kernel dependence test",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Detects nonlinear statistical dependence between two variables even when ordinary linear correlation misses curved links like y = x^2.",
  "howItWorks": "The server compares centered kernel similarity matrices for X and Y and flags likely dependence when normalized HSIC exceeds 0.05. It returns raw HSIC, normalized HSIC, and verdict.",
  "tryThis": "Run the sample with [0, 1, 2, 3, 4] and squares [0, 1, 4, 9, 16]. Normalized HSIC reaches 0.92 and flags likely dependence."
 },
 "hypothesis_test": {
  "plainName": "Classical hypothesis test",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Tests whether sample data contradicts a statistical claim such as a target mean, equal two-group means, or normality.",
  "howItWorks": "The server computes the test statistic and p-value and reports a reject/fail-to-reject verdict at alpha = 0.05.",
  "tryThis": "Run the one-sample test checking whether [1, 2, 3] has mean 2. Statistic is 0, p-value is 1, and changing the hypothesized mean to 4 shifts the test."
 },
 "ica_unmix": {
  "plainName": "Independent component analysis (ICA)",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Separates mixed multivariate signals back into statistically independent source components, as in separating overlapping voices from multiple microphones.",
  "howItWorks": "The server finds an unmixing matrix maximizing statistical independence across recovered components and returns sources, mixing matrix, unmixing matrix, and source covariance.",
  "tryThis": "Run the five-sample two-channel mixture with 2 components. The server recovers sources with variance near 1.25 and near-zero cross-covariance."
 },
 "icp_rigid_align": {
  "plainName": "Iterative closest point alignment (ICP)",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Finds the rotation and translation aligning one point cloud onto another for 3D scans, LiDAR frames, or map matching.",
  "howItWorks": "Iteratively matching each point to its nearest neighbor and solving for optimal rigid motion, the server returns rotation, translation, final RMSE, and error history.",
  "tryThis": "Run the triangle (0, 0), (1, 0), (0, 1) shifted by (2, 3) over 5 steps. Translation (2, 3) is recovered with error dropping from 3.21 to 0.47 and 0."
 },
 "idw_interpolation": {
  "plainName": "Inverse distance weighting (IDW)",
  "domain": "Spatial Statistics",
  "level": "undergrad",
  "what": "Interpolates missing values at unmeasured coordinates from nearby gauges or weather stations.",
  "howItWorks": "The server averages known observations weighted inversely by squared distance, returning exact matches at measured sites. Output includes predictions and exact-hit count.",
  "tryThis": "Run the sample with values 0 and 10 separated by distance 1, querying the first site and the midpoint. Output returns exact 0 and midpoint 5."
 },
 "implicit_function_sensitivity": {
  "plainName": "Implicit function sensitivity",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Measures how an implicitly defined equation root moves when a parameter changes slightly.",
  "howItWorks": "Solving x^2 + p = c, the server computes dx/dp via the implicit function theorem and cross-checks it with a finite-difference perturbation. It returns root, residual, both sensitivities, and difference.",
  "tryThis": "Run x^2 + 0 = 4 starting from 1. The root is x = 2 and sensitivity is -0.25 with both methods agreeing closely."
 },
 "incompressible_flow_projection_2d": {
  "plainName": "2D incompressible flow projection",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Removes artificial divergence from a 2D velocity field so simulated fluid remains incompressible.",
  "howItWorks": "Using a Helmholtz-Hodge Fourier projection, the server subtracts the divergent gradient component and returns divergence before/after, reduction ratio, and projected velocity.",
  "tryThis": "Run the 4x4 grid with horizontal velocity [0, 1, 0, -1] and zero vertical flow. Divergence drops from 4.44 to 0 as all divergent motion vanishes."
 },
 "integer_program": {
  "plainName": "Integer linear programming",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Finds the optimal plan when decision variables must be whole numbers such as machines purchased or trucks dispatched.",
  "howItWorks": "Given linear objective, constraints, and integer bounds, the branch-and-bound solver finds an optimal integer solution and returns status, objective value, and integer variables.",
  "tryThis": "Run the sample maximizing 3x + 5y subject to 2x + y <= 14 and x + 3y <= 18. The optimal integer solution is x = 5, y = 4 with objective 35."
 },
 "interpolation": {
  "plainName": "1D curve interpolation",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Constructs a smooth curve through measured points to evaluate intermediate values and slopes.",
  "howItWorks": "Supports piecewise linear, cubic spline, or shape-preserving PCHIP interpolation, returning interpolated values and first derivatives at query points.",
  "tryThis": "Run the parabola points (0, 0), (1, 1), (2, 4), (3, 9) querying x = 1.5. The cubic spline returns exact value 2.25 and slope 3."
 },
 "isolation_forest_anomaly": {
  "plainName": "Isolation Forest anomaly detection",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Detects unusual outlier points among transactions, sensor streams, or orders without labeled anomalies.",
  "howItWorks": "Random partition trees isolate rare outliers in fewer splits, giving them lower anomaly scores. It returns scores, normal/outlier labels, most anomalous index, and outlier count.",
  "tryThis": "Run the sample [0, 0.1, -0.1, 10] with contamination 0.25. Point 10 is flagged as an outlier with score near -0.69 versus -0.33 to -0.39 for the rest."
 },
 "isomap_embedding": {
  "plainName": "Isomap manifold embedding",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Unrolls data lying along a curved manifold into flat low-dimensional coordinates preserving geodesic distances.",
  "howItWorks": "The server builds a k-nearest-neighbor graph, computes shortest-path distances along the manifold, and embeds them via multidimensional scaling. It returns coordinates and reconstruction error.",
  "tryThis": "Run the six-point circular arc with 2 neighbors in 1D. Isomap unrolls the arc smoothly from -1.21 to 1.21 with error 0.003."
 },
 "isotonic_regression_calibrate": {
  "plainName": "Isotonic monotonic regression",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Fits a non-decreasing or non-increasing step curve to noisy observations for monotonic relationships or probability calibration.",
  "howItWorks": "The pool-adjacent-violators algorithm averages out-of-order neighbors to produce the closest monotonic fit. It returns point count, training error, predictions, and monotonicity flag.",
  "tryThis": "Run values [0, 2, 1, 4] at x = 0, 1, 2, 3. The inverted pair (2, 1) merges to 1.5, giving predictions 0, 1.5, and 4 at 0, 1.5, and 3."
 },
 "j2_orbit_precession": {
  "plainName": "J2 orbital precession",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Computes the slow rotation of a satellite's orbital plane and perigee caused by Earth's equatorial bulge.",
  "howItWorks": "Using orbit geometry, inclination, and the J2 oblateness coefficient, the server calculates nodal and apsidal precession rates in rad/s and deg/day plus mean motion.",
  "tryThis": "Run the sample with J2 = 0: both precession rates equal 0 on a perfect sphere, and setting J2 = 0.00108 (Earth) shows real orbital drift."
 },
 "job_shop_schedule": {
  "plainName": "Job-shop scheduling",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Builds a factory schedule finishing all multi-step machine jobs in minimum total makespan.",
  "howItWorks": "Encoding job precedence and single-machine non-overlap constraints in a constraint solver, the server minimizes total completion time and returns status, makespan, and operation timings.",
  "tryThis": "Run the two-job two-machine sample. The optimal schedule completes in makespan 5, matching the 3 + 2 length of job 1."
 },
 "k_core_decomposition": {
  "plainName": "Graph k-core decomposition",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Peels away peripheral low-degree nodes to expose the most densely connected core of a network.",
  "howItWorks": "Repeatedly removing nodes with fewer than k connections assigns each node its maximum surviving core number. It returns node cores, maximum core, and main-core nodes.",
  "tryThis": "Run the triangle a-b-c with tail node d attached to c. Triangle nodes get core 2, d gets core 1, and the main core is the triangle."
 },
 "kalman_1d": {
  "plainName": "1D Kalman filter",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Filters noisy position measurements to estimate both true position and velocity of a moving object.",
  "howItWorks": "At each step the filter predicts motion, compares against the new measurement, and blends them by uncertainty weights. It returns the step-by-step position/velocity sequence and final state.",
  "tryThis": "Run measurements [1, 2, 3, 4] with initial velocity 1. The estimates match 1, 2, 3, 4 with velocity 1, and adding a noisy spike shows smoothing."
 },
 "kalman_em_1d": {
  "plainName": "Kalman filter with EM noise learning",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Smooths a noisy sequence while simultaneously estimating unknown process and measurement noise variances.",
  "howItWorks": "Alternating Kalman smoothing with expectation-maximization variance updates to raise log-likelihood, it returns learned variances, likelihood history, and smoothed states.",
  "tryThis": "Run [0, 0.1, 0.2, 0.3] over 3 EM passes. Measurement variance settles near 0.025, process variance near 0.053, and log-likelihood rises from -1.87 to -0.42."
 },
 "kalman_rts_smoother_1d": {
  "plainName": "Rauch-Tung-Striebel Kalman smoother",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Refines an object's historical trajectory offline once all measurements have been collected.",
  "howItWorks": "After a forward Kalman filter pass, a backward RTS pass updates every past estimate using later observations. It returns filter and smoother summaries, smoothed positions, and residuals.",
  "tryThis": "Run measurements [0, 1, 2, 3] with velocity 1. Smoothed position starts at 0.01 and ends at 2.995 with lower residual (0.012) than the forward filter (0.013)."
 },
 "kaplan_meier_survival": {
  "plainName": "Kaplan-Meier survival curve",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Estimates the fraction of subjects or devices surviving past each time point even when some leave observation early (right-censored).",
  "howItWorks": "At each event timestamp the server multiplies survival probability by the fraction of at-risk subjects surviving that step. It returns at-risk counts, events, censored counts, and survival curve.",
  "tryThis": "Run durations [1, 2, 3] with event flags [1, 0, 1]. Survival drops to 0.67 at t = 1, stays flat at censored t = 2, and drops to 0 at t = 3."
 },
 "kepler_propagate": {
  "plainName": "Kepler two-body orbit propagation",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Propagates a satellite's position and velocity forward in time under pure two-body gravity.",
  "howItWorks": "Solving Kepler's equation from orbital elements, the server computes Cartesian position and velocity, orbital radius, true anomaly, and specific mechanical energy.",
  "tryThis": "Run the 7000 km semi-major axis orbit inclined 28.5 degrees after 600 seconds. Radius is 6944 km, speed 7.61 km/s, true anomaly 37.76 degrees, and energy -28.47."
 },
 "kernel_pca_embed": {
  "plainName": "Kernel PCA embedding",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Extracts principal directions in nonlinear feature space for curved data structures like rings or spirals where linear PCA fails.",
  "howItWorks": "Computing pairwise kernel similarities and extracting top eigenvectors of the centered Gram matrix, the server returns embedded coordinates and their means.",
  "tryThis": "Run four points around a circle with an RBF kernel in 2D. The embedding maps them onto a circle of radius 0.7 centered near zero."
 },
 "koopman_edmd": {
  "plainName": "Koopman operator (EDMD)",
  "domain": "Dynamical Systems",
  "level": "research",
  "what": "Learns a linear predictive model in lifted polynomial observables directly from time-series trajectories without knowing the governing equations.",
  "howItWorks": "Lifting each state into polynomial powers up to a chosen degree, the server fits the linear transition operator and returns feature count, one-step error, predictions, and eigenvalues.",
  "tryThis": "Run [1, 2, 4, 8]. The server predicts 2, 4, 8 nearly exactly with eigenvalues 1 and 2 capturing the doubling factor."
 },
 "lambert_transfer": {
  "plainName": "Lambert orbital transfer",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Finds the launch velocity needed to travel from one position vector to another in a fixed flight time under central gravity.",
  "howItWorks": "Shooting from an initial velocity guess and iterating until the propagated endpoint hits the target, the server returns departure and arrival velocities, target miss, and iteration count.",
  "tryThis": "Run the transfer from (7000, 0, 0) km to (0, 7000, 0) km in 1200 seconds around Earth. Departure velocity is near (-1.50, 8.33) km/s with sub-millimeter miss in 5 iterations."
 },
 "lasso_regression": {
  "plainName": "Lasso sparse regression",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Fits a linear predictor while shrinking irrelevant feature weights all the way to zero for automatic feature selection.",
  "howItWorks": "Minimizing squared error plus an L1 penalty on weight magnitudes, the server returns coefficients, intercept, R-squared, error, and nonzero coefficient count.",
  "tryThis": "Run the two-feature sample where feature 2 is all zeros and y equals feature 1 (0, 1, 2, 3). Lasso zeroes feature 2 and sets feature 1 to 0.992 under penalty 0.01."
 },
 "latin_hypercube_design": {
  "plainName": "Latin hypercube sampling",
  "domain": "Sensitivity and Uncertainty",
  "level": "undergrad",
  "what": "Spreads sample points evenly across every coordinate axis for efficient exploration of expensive simulations.",
  "howItWorks": "Dividing each axis into N equal strata and placing exactly one point in every stratum per dimension, the server returns points, stratum indices, and a stratification check.",
  "tryThis": "Run the 2D 4-point unshuffled sample. Each axis uses centers 0.125, 0.375, 0.625, and 0.875 once, passing the stratification check."
 },
 "level_set_marching_squares": {
  "plainName": "Marching squares level contours",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Traces isolines of a chosen level across a 2D value grid for topographic contours, temperature boundaries, or image edges.",
  "howItWorks": "Inspecting each grid cell where the target level crosses between corner values, the server interpolates edge crossings and connects segments. It returns grid shape, level, and line segments.",
  "tryThis": "Run the 2x2 grid with -1 on the left, 1 on the right, and level 0. The server traces one vertical segment at x = 0.5 from y = 0 to y = 1."
 },
 "lie_bracket_2d": {
  "plainName": "2D Lie bracket of vector fields",
  "domain": "Dynamical Systems",
  "level": "advanced",
  "what": "Measures whether two flows fail to commute: a nonzero Lie bracket means alternating two motions can generate movement in a new direction, crucial in nonholonomic robotics.",
  "howItWorks": "The server evaluates both vector fields and differentiates each along the other via finite differences. It returns field values at the point, Lie bracket vector, and its norm.",
  "tryThis": "Run the rotation field and uniform x-flow at (1, 2). Field values are (-2, 1) and (1, 0), giving Lie bracket (0, -1) with norm 1."
 },
 "linalg_decompose": {
  "plainName": "Matrix spectral and SVD diagnostics",
  "domain": "Linear Algebra and Matrices",
  "level": "undergrad",
  "what": "Computes core diagnostics of a square matrix including rank, determinant, trace, condition number, eigenvalues, and singular values.",
  "howItWorks": "Eigenvalues show stretching along invariant directions while singular values give the semi-axes of the transformed unit circle. It returns all diagnostics together.",
  "tryThis": "Run the symmetric 2x2 matrix with 3 on the diagonal and 1 off-diagonal. Eigenvalues are 2 and 4, determinant 8, rank 2, trace 6, and condition number 2."
 },
 "linear_assignment": {
  "plainName": "Linear assignment problem",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Assigns tasks one-to-one to workers so total cost is minimized.",
  "howItWorks": "From a cost matrix, the Hungarian algorithm picks one entry per row and column with minimum sum. It returns matrix shape, chosen pairs, individual costs, and total cost.",
  "tryThis": "Run the 3x3 cost matrix sample. The solver selects columns 1, 0, and 2 (zero-indexed) with costs 1, 2, and 2 for total cost 5."
 },
 "linear_program": {
  "plainName": "Linear programming",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Finds the highest-profit or lowest-cost plan subject to linear resource constraints.",
  "howItWorks": "Solving a linear objective over linear inequalities with HiGHS, the server returns solver status, optimal objective, and variable values.",
  "tryThis": "Run the sample maximizing 3x + 4y subject to x + 2y <= 14, 3x - y >= 0, and x - y <= 2. Optimal values are x = 6, y = 4, and objective 34."
 },
 "linear_solve": {
  "plainName": "Linear system solver",
  "domain": "Linear Algebra and Matrices",
  "level": "school",
  "what": "Solves a system of simultaneous linear equations Ax = b for multiple unknowns.",
  "howItWorks": "The server solves Ax = b, substitutes back to check residual error, and reports the condition number gauging sensitivity to input noise.",
  "tryThis": "Run 2x + y = 5 and x - y = 1. The solution is x = 2, y = 1 with residual 0 and condition number 1.77."
 },
 "lmi_stability_certify": {
  "plainName": "Lyapunov LMI stability certificate",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Certifies that a linear system or family of uncertain systems is asymptotically stable via linear matrix inequalities.",
  "howItWorks": "Using semidefinite programming, the server searches for a common positive-definite Lyapunov matrix P whose quadratic energy strictly decreases. It returns status, P, minimum eigenvalue, and verdict.",
  "tryThis": "Run the diagonal system (-1, -2) with margin 0.1. The solver finds P with diagonal 0.05 and 0.025 (minimum eigenvalue 0.025) and certifies stability."
 },
 "logistic_regression_fit": {
  "plainName": "Logistic regression fit",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Trains a binary classifier from labeled examples and predicts calibrated probabilities for new inputs.",
  "howItWorks": "The server fits logistic weights maximizing class likelihood and returns classes, coefficients, training accuracy, predicted labels, and probabilities.",
  "tryThis": "Run class 0 at -2, -1 and class 1 at 1, 2. At 1.5 class-1 probability reaches 0.97, at -1.5 it is 0.03, and training accuracy is 1."
 },
 "lomb_scargle_periodogram": {
  "plainName": "Lomb-Scargle periodogram",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Detects periodic oscillations in unevenly sampled measurements with gaps, where standard FFT cannot be applied.",
  "howItWorks": "Scanning a frequency grid, the server fits least-squares sinusoids at each frequency to measure spectral power. It returns counts, peak frequency, peak power, and full spectrum.",
  "tryThis": "Run 12 uneven samples of a 1.5 Hz sine over 4.2 seconds scanning 0.5 to 2.5 Hz. The peak lands cleanly at 1.50 Hz with power 0.995."
 },
 "low_rank_svd": {
  "plainName": "Low-rank SVD approximation",
  "domain": "Linear Algebra and Matrices",
  "level": "undergrad",
  "what": "Compresses a data table onto its top principal directions to remove noise or extract latent factors.",
  "howItWorks": "Centering columns and computing SVD, the server keeps the requested rank and returns singular values, explained variance ratio, principal directions, and reconstruction error.",
  "tryThis": "Run four collinear 2D points at rank 1. First singular value is 4.47, explained variance equals 1, direction is [0.71, 0.71], and reconstruction error is near 0."
 },
 "lyapunov_solve": {
  "plainName": "Continuous Lyapunov equation",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Solves the matrix Lyapunov equation A^T P + P A + Q = 0 to construct a quadratic energy function proving system damping.",
  "howItWorks": "The server solves for P, checks the equation residual, and verifies positive-definiteness so the energy remains nonnegative.",
  "tryThis": "Run decoupled decay rates -1 and -2 with identity Q. Solution P has diagonal 0.5 and 0.25 with residual 0 and positive-definiteness confirmed."
 },
 "markov_absorption": {
  "plainName": "Absorbing Markov chain",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Computes absorption probabilities and expected step counts until a random walk hits a terminal state.",
  "howItWorks": "Separating transient and absorbing states, the server computes the fundamental matrix of expected visits, absorption probabilities, and mean steps to absorption.",
  "tryThis": "Run the three-state chain where states 1 and 2 advance or stay with probability 0.5 and state 3 absorbs. Absorption probability is 1 in an expected 4 steps from state 1."
 },
 "markov_stationary_mixing": {
  "plainName": "Markov stationary distribution and mixing",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Finds a Markov chain's long-run state proportions and measures how quickly it forgets its initial state.",
  "howItWorks": "Iterating the transition matrix until convergence, the server returns stationary shares, iteration count, distance after requested steps, and spectral gap.",
  "tryThis": "Run the two-state chain with self-loop probabilities 0.9 and 0.8 over 80 steps. Stationary shares reach 0.667 and 0.333 in 73 iterations with spectral gap 0.3."
 },
 "matrix_completion_low_rank": {
  "plainName": "Low-rank matrix completion",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Fills missing entries in a table such as user-movie ratings by discovering low-rank latent factors.",
  "howItWorks": "Alternating updates on low-rank row and column factors to fit observed cells, the server returns the completed matrix and error on known entries.",
  "tryThis": "Run the rank-1 2x2 sample [[1, 2], [2, 4]]. Reconstruction error is near 0, and removing one cell lets you watch the solver impute it."
 },
 "matrix_exponential_action": {
  "plainName": "Matrix exponential action",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Computes exp(tA)v directly to evolve linear differential systems without forming the full dense matrix exponential.",
  "howItWorks": "Applying the Krylov/scaling action of exp(tA) to the state vector v, the server returns time, dimensions, vector norm before/after, and evolved vector.",
  "tryThis": "Run the 2D rotation generator on [1, 0] for t = 1.57 (quarter turn). The vector rotates to near [0, 1] while preserving norm 1."
 },
 "matrix_functions": {
  "plainName": "Matrix functions (sqrt, log, power)",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Evaluates matrix square root, logarithm, or fractional power, such as finding a half-step transformation whose square matches a given matrix.",
  "howItWorks": "The server computes the requested matrix function, verifies it with the inverse operation, and reports reconstruction error plus any imaginary magnitude.",
  "tryThis": "Run the square root of diag(4, 9). The result is diag(2, 3) with zero error, and switching to matrix log shows the natural logs."
 },
 "matrix_pencil_modes": {
  "plainName": "Matrix pencil damped modes",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Extracts decay rates and oscillation frequencies from damped ring-down recordings such as bells or structural impulses.",
  "howItWorks": "Forming a shifted Hankel pencil, the server extracts complex poles showing per-step decay and oscillation, returning poles, decay rates, and fit error.",
  "tryThis": "Run the five-term halving decay starting from 1. The method finds a single pole at 0.5 with decay rate near -0.69."
 },
 "max_flow_min_cut": {
  "plainName": "Maximum flow and minimum cut",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Finds maximum throughput from source to sink across a capacitated network together with the bottleneck cut limiting flow.",
  "howItWorks": "Solving max-flow and min-cut jointly, the server returns both values, verifies equality, lists both cut partitions, and reports flow on every edge.",
  "tryThis": "Run the sample from s to t via branches a and b with capacities 2 to 4. Max flow equals 4 (2 per branch), bottlenecked by edges s-b and a-t."
 },
 "mcmc_diagnostics_rhat_ess": {
  "plainName": "MCMC convergence diagnostics (R-hat and ESS)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Checks whether independent Markov chain Monte Carlo runs converged to the same target distribution and how many effective independent draws they provide.",
  "howItWorks": "Comparing within-chain variance against between-chain variance, the server returns the R-hat convergence ratio (near 1 when converged), effective sample size (ESS), and both variances.",
  "tryThis": "Run two similar 8-sample chains. R-hat comes out near 0.94, ESS near 16, with within-chain variance 0.63 versus 0.01 between chains."
 },
 "mcmc_metropolis": {
  "plainName": "Metropolis MCMC sampler",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Generates random samples from a target probability density via random-walk proposals when direct sampling formulas are unavailable.",
  "howItWorks": "Proposing random moves and accepting each step with Metropolis probability ratio after burn-in, the server returns acceptance rate, sample mean, spread, and draws.",
  "tryThis": "Run 2000 steps targeting a normal distribution with mean 2 and spread 1. Acceptance rate is near 0.69 with sample mean near 1.88 and spread near 0.99."
 },
 "mesh_laplacian_smooth_2d": {
  "plainName": "2D Laplacian mesh smoothing",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Improves distorted 2D meshes by relaxing interior vertices toward cleaner, more uniform element shapes before finite-element simulation.",
  "howItWorks": "Iteratively moving each free vertex toward the average of its neighbors while holding pinned vertices fixed, the server returns updated coordinates and final step size.",
  "tryThis": "Run the 3-node chain with a raised midpoint and pinned ends. The midpoint relaxes down to (1, 0) with displacement 1."
 },
 "mesh_quality_2d": {
  "plainName": "2D triangular mesh quality",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Checks triangle aspect ratios and orientations before numerical simulation to catch skinny or inverted elements.",
  "howItWorks": "Scoring each triangle relative to an equilateral triangle (score 1) and checking signed areas for inversions, the server returns min/mean/max scores, inverted count, and total area.",
  "tryThis": "Run a single unit equilateral triangle. Quality equals 1 with 0 inverted triangles and area near 0.433, and moving the apex lowers quality."
 },
 "milp_knapsack": {
  "plainName": "0-1 knapsack optimization (MILP)",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Selects whole items maximizing total value without exceeding a weight or budget limit.",
  "howItWorks": "Solving a binary integer program where each item is either taken or left, the server returns status, chosen items, total weight, and total value.",
  "tryThis": "Run capacity 5 with items a, b, and c. The solver picks a and b (weight 5, value 9), beating item c alone."
 },
 "min_cost_flow": {
  "plainName": "Minimum-cost network flow",
  "domain": "Graphs and Networks",
  "level": "undergrad",
  "what": "Finds the cheapest routing of supplies from sources to demands across capacitated links with per-unit shipping costs.",
  "howItWorks": "Respecting node supplies/demands and edge capacities, the solver minimizes total shipping cost and returns optimal cost, edge flows, and flow conservation error.",
  "tryThis": "Run sending 2 units from s to t where path s-a-t costs 1 + 2 per unit versus direct edge cost 5. All 2 units route through a for total cost 6."
 },
 "minimum_cycle_basis": {
  "plainName": "Minimum cycle basis",
  "domain": "Graphs and Networks",
  "level": "advanced",
  "what": "Finds the lightest independent set of closed loops in a graph from which every other cycle can be formed, useful for pipe networks or molecular rings.",
  "howItWorks": "Over a weighted undirected graph, the server extracts a minimum-weight independent cycle basis and returns node/edge counts, basis size, cycles, and cycle weights.",
  "tryThis": "Run the unit-weight triangle a-b-c. The basis holds one cycle (b, c, a) of weight 3, and adding a fourth node tied to two vertices adds a second basis cycle."
 },
 "mixed_effects_regression": {
  "plainName": "Linear mixed-effects model",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Fits regression trends on grouped observations such as patients within clinics or students within classes, separating global slope from group baselines.",
  "howItWorks": "Estimating fixed effects alongside random group intercepts, the server returns fixed coefficients, between-group variance, group count, and log-likelihood.",
  "tryThis": "Run four groups of two observations with feature 0 or 1. Fixed slope equals 1, mean intercept is near 2.1, and between-group variance is near 0.5."
 },
 "ml_classifier": {
  "plainName": "Logistic ML classifier",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Trains a probabilistic classifier from labeled examples and predicts labels and class probabilities on new query points.",
  "howItWorks": "Fitting linear log-odds weights, the server returns class labels, query predictions, class probabilities, training accuracy, coefficients, and intercept.",
  "tryThis": "Run four labeled points in classes 0 and 1 with two queries. Query 1 maps to class 1 (probability 0.74), query 2 to class 0, with training accuracy 1."
 },
 "modal_analysis": {
  "plainName": "Structural modal analysis",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Finds natural vibration frequencies and mode shapes of a mechanical structure to guard against resonance.",
  "howItWorks": "Solving the generalized eigenproblem of stiffness and mass matrices, the server returns eigenvalues, angular frequencies in rad/s, mode shapes, and mass-orthogonality check.",
  "tryThis": "Run masses [2, 1] with stiffness [[6, -2], [-2, 4]]. Natural frequencies come out near 1.41 and 2.24 rad/s for in-phase and out-of-phase modes."
 },
 "monte_carlo_uncertainty_propagation": {
  "plainName": "Monte Carlo uncertainty propagation",
  "domain": "Sensitivity and Uncertainty",
  "level": "undergrad",
  "what": "Simulates how uncertainty in input measurements propagates into the mean, variance, and quantiles of a combined output.",
  "howItWorks": "Drawing random inputs from specified means and spreads and evaluating their sum or product across many trials, the server returns sample mean, variance, quantiles, and analytical check for sums.",
  "tryThis": "Run 5000 trials summing two variables with means 1, 2 and spreads 0.1, 0.2. Sample mean is near 3 and variance near 0.05, matching exact theory."
 },
 "moran_i_spatial_autocorrelation": {
  "plainName": "Moran's I spatial autocorrelation",
  "domain": "Spatial Statistics",
  "level": "undergrad",
  "what": "Measures whether neighboring map locations cluster with similar values or scatter randomly.",
  "howItWorks": "Computing weighted cross-products of deviations from the mean, the server returns Moran's I, random expectation, positive-clustering flag, and permutation p-value when requested.",
  "tryThis": "Run values [0, 0, 1, 1] across two adjacent pairs. Moran's I equals 1 versus random expectation -0.33, showing strong positive spatial clustering."
 },
 "morlet_scalogram": {
  "plainName": "Morlet wavelet scalogram",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Maps which frequencies appear at which instants in a signal using continuous wavelet analysis, ideal for ECG or speech bursts.",
  "howItWorks": "Convolving the signal with stretched Morlet wavelets at chosen scales, the server returns equivalent frequency per scale, mean power, and time-scale power matrix.",
  "tryThis": "Run the 64-sample sine at 16 Hz with scales 2 and 4. Equivalent frequencies come out near 7.64 and 3.82 Hz with finite energy confirmed."
 },
 "mpc_quadratic": {
  "plainName": "Quadratic model predictive control (MPC)",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Computes a finite-horizon control sequence steering a linear system to target while strictly obeying actuator limits.",
  "howItWorks": "Solving a constrained quadratic program over predicted future states and bounded inputs, the server returns state trajectory, control sequence, peak input, and total cost.",
  "tryThis": "Run the 2-state system starting at (2, 0) over 8 steps with input capped at 1. State norm shrinks from 2 down to 0.0002 while respecting the input cap of 1."
 },
 "multiple_testing_fdr": {
  "plainName": "False discovery rate control (Benjamini-Hochberg)",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Adjusts p-values when running many statistical tests simultaneously so false positives remain below a chosen discovery rate.",
  "howItWorks": "Applying Benjamini-Hochberg adjustment across p-values, the server returns adjusted p-values, rejected hypotheses, rejection count, and the stricter Bonferroni threshold for comparison.",
  "tryThis": "Run p-values [0.001, 0.01, 0.2, 0.9] at FDR 0.05. The first two remain significant (adjusted 0.004 and 0.02) compared to Bonferroni cutoff 0.0125."
 },
 "multitaper_psd": {
  "plainName": "Multitaper power spectral density",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Estimates clean power spectra on short or noisy recordings such as EEG by averaging spectra across orthogonal Slepian tapers.",
  "howItWorks": "Multiplying the signal by multiple orthogonal tapers and averaging periodograms cuts spectral variance without excess leakage. It returns taper count, peak frequency and power, and full PSD.",
  "tryThis": "Run an 8 Hz sine sampled at 128 Hz with 4 tapers. The peak lands cleanly at 8 Hz with power near 0.05."
 },
 "mutual_information_knn": {
  "plainName": "K-NN mutual information feature scoring",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Ranks features by how much information each carries about a target outcome, capturing both linear and nonlinear dependencies.",
  "howItWorks": "Using k-nearest-neighbor entropy estimators per feature, the server returns mutual information scores, ranked indices, top feature, and total score.",
  "tryThis": "Run eight two-feature points with binary targets matching feature 1. Feature 1 scores near 1.2 while irrelevant feature 2 scores 0."
 },
 "nbody_propagate": {
  "plainName": "Gravitational N-body propagation",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Simulates multiple bodies moving under mutual Newtonian gravity, such as asteroids passing planets or multi-moon orbits.",
  "howItWorks": "Integrating pairwise gravitational accelerations forward to the target time, the server returns final positions, velocities, and momentum/energy drift diagnostics.",
  "tryThis": "Run a unit-mass primary at the origin and a 0.001-mass body at (1, 0) with transverse velocity 1 for time 1. The light body reaches (0.54, 0.84) with tiny energy drift."
 },
 "nearest_correlation_sdp": {
  "plainName": "Nearest valid correlation matrix",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Repairs an invalid or noisy empirical correlation table into the closest positive-semidefinite correlation matrix with unit diagonal.",
  "howItWorks": "Projecting via semidefinite optimization onto valid correlation matrices, the server returns the repaired matrix, Frobenius distance, and minimum eigenvalue (>= 0).",
  "tryThis": "Run a 2x2 table with impossible correlation 1.2. The solver projects it down to near 1 at distance 0.28."
 },
 "nearest_neighbors": {
  "plainName": "K-nearest neighbors search",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Finds the closest known points to a query point in Euclidean space for similarity search or nearest-location lookup.",
  "howItWorks": "Computing exact distances from the query to all reference points, the server returns neighbor indices and sorted distances from nearest to farthest.",
  "tryThis": "Run three planar points querying (0.9, 0.1) for 2 neighbors. Indices 1 and 0 return at distances near 0.14 and 0.91."
 },
 "neural_tangent_kernel": {
  "plainName": "Empirical neural tangent kernel (NTK)",
  "domain": "Machine Learning",
  "level": "research",
  "what": "Measures how training a neural network on one input shifts predictions on other inputs in the wide-network limit.",
  "howItWorks": "Evaluating parameter gradients of a randomly initialized network on every input and taking pairwise inner products, the server returns the Gram matrix, eigenvalues, and minimum eigenvalue.",
  "tryThis": "Run three 2D inputs with 8 hidden units. The symmetric 3x3 NTK matrix has positive minimum eigenvalue near 0.24."
 },
 "newmark_beta_response": {
  "plainName": "Newmark-beta structural dynamics",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Integrates damped multi-degree-of-freedom structural vibrations over time under external dynamic loads such as earthquakes or moving trains.",
  "howItWorks": "Using mass, damping, and stiffness matrices with Newmark-beta time stepping, the server returns final displacement, velocity, energy, and displacement time history.",
  "tryThis": "Run unit mass and unit stiffness with zero damping and zero forcing for 3 steps of 0.1. Displacement, velocity, and energy stay 0, and adding initial offset excites harmonic oscillation."
 },
 "newton_krylov_system": {
  "plainName": "Newton-Krylov nonlinear solver",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Solves nonlinear equation systems without forming an explicit dense Jacobian matrix, demonstrated here on componentwise square roots.",
  "howItWorks": "At each Newton step, a Krylov solver approximates the linear update using directional evaluations. It returns the solution vector, residual norm, and max component residual.",
  "tryThis": "Run the sample solving x^2 = 4 and y^2 = 9 from guess (1, 1). The solver converges to (2, 3) with zero residual."
 },
 "nmf_factorization": {
  "plainName": "Nonnegative matrix factorization (NMF)",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Decomposes a nonnegative table into additive parts-based components, such as topics in document-word counts or constituent spectra.",
  "howItWorks": "Factoring the input into nonnegative weights W and basis components H of chosen rank, the server returns W, H, reconstruction error, and iteration count.",
  "tryThis": "Run a rank-1 factorization of a 2x2 all-ones matrix. Weights equal 1, component equals [1, 1], and error is 0 in 2 iterations."
 },
 "nnls_fit": {
  "plainName": "Nonnegative least squares (NNLS)",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Fits linear combinations to observations while constraining every coefficient to be nonnegative, ideal for mixture weights or physical source strengths.",
  "howItWorks": "Solving min ||Ax - b||^2 with x >= 0 via active-set Lawson-Hanson, the server returns problem dimensions, coefficients, residual norm, and nonnegativity verification.",
  "tryThis": "Run two factors with observations 1, 2, 3 where the third is their sum. Coefficients come out 1 and 2 with near-zero residual."
 },
 "nonlinear_least_squares": {
  "plainName": "Nonlinear least squares curve fit",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Fits parameters of nonlinear curves such as exponential growth, saturation, or sinusoids to noisy measurements.",
  "howItWorks": "Iterative trust-region least squares adjusts parameters until squared errors reach a minimum. It returns fitted parameters, cost, residuals, and evaluation count.",
  "tryThis": "Run the growth model on values 2, 4, 8 at x = 0, 1, 2. Parameters match 2 and 0.69 (ln 2) for exact doubling per step."
 },
 "nonlinear_mpc_casadi": {
  "plainName": "Nonlinear model predictive control (CasADi)",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Computes optimal control moves over a horizon for nonlinear dynamics (cubic damping) subject to hard actuator bounds.",
  "howItWorks": "Solving a nonlinear program with IPOPT over predicted dynamics x_{k+1} = x_k + dt*(u_k - x_k^3), the server returns state trajectory, bounded controls, and dynamics check.",
  "tryThis": "Run from state 1 toward target 0 over 4 steps of 0.1 with |u| <= 2. State drops to 0.33 while peak control stays near 1.96."
 },
 "numba_logistic": {
  "plainName": "Logistic map iteration (Numba)",
  "domain": "Dynamical Systems",
  "level": "undergrad",
  "what": "Iterates the classic nonlinear logistic map x_{n+1} = r * x_n * (1 - x_n) to explore fixed points, oscillations, and deterministic chaos.",
  "howItWorks": "JIT-compiled iteration rapidly evaluates the map from an initial state and growth rate r, returning final value and leading trajectory terms.",
  "tryThis": "Run r = 3.7 from x = 0.2 for 8 steps. Values bounce chaotically through 0.59, 0.89, 0.35, ending near 0.71."
 },
 "nystroem_kernel_ridge_surrogate": {
  "plainName": "Nystrom kernel ridge surrogate",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Builds a fast nonlinear surrogate regressor using kernel similarities to a compact set of landmark points.",
  "howItWorks": "Approximating an RBF kernel feature map via Nystrom landmarks and fitting ridge regression, the server returns feature count, training error, and query predictions.",
  "tryThis": "Run points 0, 1, 2, 3 with squares 0, 1, 4, 9 querying 1.5. Prediction lands near 2.04 with near-zero training error."
 },
 "ode": {
  "plainName": "Ordinary differential equation solver (ODE)",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Integrates coupled two-variable dynamical systems over time including harmonic oscillators, damped oscillators, and predator-prey models.",
  "howItWorks": "Numerically stepping the chosen ODE model over the time grid, the server returns sampled trajectory points and final state.",
  "tryThis": "Run the undamped oscillator from (1, 0) across 32 points over [0, 6.28]. After one full period it returns near (1, 0), and switching to damped shows amplitude decay."
 },
 "ode_parameter_sensitivity": {
  "plainName": "Forward ODE parameter sensitivity",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Computes how sensitive an ODE trajectory is to small perturbations in a model parameter such as growth rate.",
  "howItWorks": "Integrating the state and forward sensitivity equations simultaneously, the server returns final state, sensitivity derivative, and analytical error check for exponential growth.",
  "tryThis": "Run growth rate 0.5 from initial state 1 for time 2. Final state is near 2.72 and sensitivity is near 5.44 with negligible error against exact theory."
 },
 "optimal_transport_sinkhorn": {
  "plainName": "Entropic optimal transport (Sinkhorn)",
  "domain": "Optimization",
  "level": "research",
  "what": "Computes a fast minimum-cost transport plan moving mass from supply locations to demand locations.",
  "howItWorks": "Adding small entropic regularization allows Sinkhorn matrix scaling to alternate row and column normalization rapidly. It returns the transport plan, cost, marginals, and iterations.",
  "tryThis": "Run two equal supplies [0.5, 0.5] and demands [0.25, 0.75] with cost 0 directly and 1 diagonally. Only 0.25 crosses over for cost near 0.25 in 40 iterations."
 },
 "optimize_quadratic": {
  "plainName": "Unconstrained BFGS minimization",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Locates the minimum of a smooth quadratic bowl using quasi-Newton curvature updates.",
  "howItWorks": "Starting from an initial point, BFGS estimates inverse Hessian curvature from gradient steps and descends straight to the center. It returns minimizer, value, and iteration count.",
  "tryThis": "Run starting at (0, 0) with bowl center (2, -1). BFGS reaches (2, -1) with objective near 0 in 2 iterations."
 },
 "orbit_batch_least_squares": {
  "plainName": "Batch least-squares orbit determination",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Estimates a spacecraft's initial position and velocity from multiple noisy tracking observations.",
  "howItWorks": "Iteratively refining an initial state guess by fitting propagated two-body positions to observed coordinates, the server returns fitted state, before/after error, and predicted positions.",
  "tryThis": "Run four circular-orbit measurements with a perturbed initial guess. The solver recovers position (1, 0) and velocity (0, 1) as error drops from 0.14 to near 0."
 },
 "ordinary_kriging_predict": {
  "plainName": "Ordinary kriging spatial prediction",
  "domain": "Spatial Statistics",
  "level": "advanced",
  "what": "Predicts values at unmeasured locations from spatial observations while providing kriging error variance at every query point.",
  "howItWorks": "Using a spatial covariance kernel that decays with distance, the server computes best linear unbiased weights and returns predictions alongside kriging variance.",
  "tryThis": "Run observations 0, 1, 4 at coordinates 0, 1, 2 querying x = 1. At a measured point kriging returns exact 1 with near-zero uncertainty."
 },
 "orthogonal_matching_pursuit": {
  "plainName": "Orthogonal matching pursuit (OMP)",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Reconstructs a signal greedily using a small chosen number of dictionary atoms.",
  "howItWorks": "Repeatedly picking the dictionary column most correlated with the current residual and re-solving least squares on selected atoms, it returns coefficients, selected indices, and residual.",
  "tryThis": "Run the 2D axis dictionary on signal [0, 4] allowing 1 atom. OMP selects atom 1 with coefficient 4 and residual 0."
 },
 "pareto_front_filter": {
  "plainName": "Pareto frontier filter",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Extracts non-dominated options in multi-objective trade-offs where improving one criterion requires sacrificing another.",
  "howItWorks": "Discarding any candidate dominated by another that is at least as good on every objective and strictly better on one, the server returns count, indices, and frontier points.",
  "tryThis": "Run five 2-objective minimization candidates. Four survive (indices 0, 1, 2, 3) while the fifth is dominated by index 0."
 },
 "partial_dependence_ice": {
  "plainName": "Partial dependence and ICE curves",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Shows how a fitted model's prediction changes as one feature varies while holding all other features fixed.",
  "howItWorks": "Evaluating the model across a grid of values for the chosen feature on every sample, the server averages individual ICE curves into partial dependence alongside model R-squared.",
  "tryThis": "Run five points on y = 2x over grid [0, 2, 4]. Mean predictions return [0, 4, 8] with R-squared equal to 1."
 },
 "partial_least_squares_regression": {
  "plainName": "Partial least squares regression (PLS)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Predicts targets from many strongly collinear features such as spectral wavelengths where ordinary regression becomes unstable.",
  "howItWorks": "Extracting latent components that maximize covariance between predictors and response, the server returns component count, training error, predictions, and latent scores.",
  "tryThis": "Run four points where y equals the sum of two features querying (2, 2) with 1 component. Prediction equals 4 with zero training error."
 },
 "particle_filter_1d": {
  "plainName": "1D particle filter",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Tracks a hidden state from noisy observations using weighted Monte Carlo particles when dynamics or noise are non-Gaussian.",
  "howItWorks": "Propagating a cloud of particles, reweighting each particle by observation likelihood, and resampling, the server returns step-by-step means, spreads, and final estimate.",
  "tryThis": "Run four measurements all equal to 1 with 512 particles starting at 0. Estimates converge smoothly through 0.94, 0.96, 0.97, and 0.98 as spread shrinks."
 },
 "pca_decompose": {
  "plainName": "Principal component analysis (PCA)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Finds orthogonal axes of maximum variance to compress high-dimensional tables into a few principal components.",
  "howItWorks": "Projecting centered data onto top covariance eigenvectors, the server returns component axes, explained variance ratios, projected coordinates, and reconstruction error.",
  "tryThis": "Run three horizontal points at x = -1, 0, 1 with 1 component. PCA recovers the horizontal axis explaining 100 percent of variance (ratio 1) with 0 reconstruction error."
 },
 "peak_detection": {
  "plainName": "Signal peak detection",
  "domain": "Signals and Frequencies",
  "level": "school",
  "what": "Locates local maxima in a 1D series such as heartbeats in a pulse trace or demand spikes.",
  "howItWorks": "Scanning the series for points higher than both neighbors with optional height, spacing, and prominence filters, the server returns peak indices, count, and peak heights.",
  "tryThis": "Run [0, 1, 0, 2, 0] with height threshold 0.5. Two peaks appear at zero-based indices 1 and 3 with heights 1 and 2."
 },
 "permutation_importance": {
  "plainName": "Permutation feature importance",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Measures how much each input feature truly drives a model's accuracy by shuffling features one by one.",
  "howItWorks": "After fitting a decision tree, the server randomly permutes each column repeatedly and records accuracy drops. It returns mean importances, spreads, feature ranking, and baseline accuracy.",
  "tryThis": "Run four two-feature samples whose label depends solely on feature 1. Feature 1 scores 0.625 while feature 2 scores 0."
 },
 "persistent_homology_h0": {
  "plainName": "Persistent homology H0 (connected components)",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Tracks how points merge into connected clusters as the neighbor radius expands, revealing multi-scale clustering structure.",
  "howItWorks": "Linking point pairs in ascending distance order via union-find, the server records merge death radii and returns point count, merge radii, surviving component count, and maximum distance.",
  "tryThis": "Run points (0, 0), (0, 1), and (5, 5). Two merges occur at radii 1 and 6.4 while one component persists forever."
 },
 "persistent_homology_h1": {
  "plainName": "Persistent homology H1 (loops)",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Detects hollow rings or loops in a point cloud and measures how long each topological hole persists across scales.",
  "howItWorks": "Building a Vietoris-Rips filtration of edges and filled triangles, a loop is born when a cycle closes and dies when triangles fill it in. It returns birth, death, and persistence per loop.",
  "tryThis": "Run eight points around the unit circle. One loop is born at radius 0.77, dies at 1.85, and has persistence 1.08."
 },
 "phase_correlation_shift": {
  "plainName": "Phase correlation image shift",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Measures the exact pixel translation separating two shifted frames for image registration or stabilization.",
  "howItWorks": "Comparing normalized FFT cross-power phase spectra produces a sharp correlation impulse at the shift offset. It returns image shape, row/column shift, and peak height.",
  "tryThis": "Run two 5x5 frames containing a bright dot shifted by 1 row and 2 columns. Phase correlation recovers shift (-1, -2) with peak 1."
 },
 "pid_step_response": {
  "plainName": "PID closed-loop step response",
  "domain": "Control Theory",
  "level": "undergrad",
  "what": "Simulates how a plant controlled by proportional, integral, and derivative feedback responds to a unit setpoint step.",
  "howItWorks": "Closing the loop around a rational transfer function with Kp, Ki, and Kd gains, the server returns steady-state value, peak response, overshoot ratio, and response curve.",
  "tryThis": "Run plant 1 / (s + 1)^2 with gains Kp = 2, Ki = 1, Kd = 0. Output settles near 1 after peaking at 1.06 (overshoot near 0.07)."
 },
 "poisson_3d_sparse_solve": {
  "plainName": "3D sparse Poisson solver",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Solves for steady 3D temperature, electrostatic potential, or pressure inside a volume with zero boundary conditions.",
  "howItWorks": "Assembling the 7-point 3D finite-difference Laplacian and solving with conjugate gradients, the server returns unknown count, convergence flag, residual, and sample values.",
  "tryThis": "Run a 3x3x3 grid (27 unknowns) with a central source. The center reaches near 0.22 and tapers toward the boundary with near-zero residual."
 },
 "pole_placement": {
  "plainName": "State-feedback pole placement",
  "domain": "Control Theory",
  "level": "undergrad",
  "what": "Designs linear state-feedback gains that move closed-loop eigenvalues to chosen locations for desired damping and speed.",
  "howItWorks": "Given controllable matrices A and B and target poles, the server computes gain K and checks achieved closed-loop poles and placement error.",
  "tryThis": "Run the second-order system targeting poles -2 and -3. Gains come out 4 and 2, matching the desired poles exactly."
 },
 "polynomial_chaos_expansion": {
  "plainName": "Polynomial chaos expansion (PCE)",
  "domain": "Sensitivity and Uncertainty",
  "level": "research",
  "what": "Builds an orthogonal polynomial surrogate over uncertain inputs for rapid uncertainty analysis of costly models.",
  "howItWorks": "Fitting Legendre polynomial coefficients to input-output samples on [-1, 1], the server returns expansion coefficients, R-squared, and residual.",
  "tryThis": "Run degree-1 fit on (-1, -1), (0, 1), and (1, 3). Coefficients equal 1 and 2, reproducing 1 + 2x exactly with R-squared 1."
 },
 "polynomial_roots_companion": {
  "plainName": "Polynomial roots (companion matrix)",
  "domain": "Algebra and Symbolic Computing",
  "level": "undergrad",
  "what": "Finds all real and complex roots of arbitrary-degree polynomials where closed-form formulas are unavailable.",
  "howItWorks": "Forming the companion matrix whose eigenvalues equal the polynomial roots, the server returns degree, roots, and maximum substitution residual.",
  "tryThis": "Run x^2 - 5x + 6. The roots return as 3 and 2 with near-zero substitution error."
 },
 "power_analysis_test": {
  "plainName": "Statistical power and sample size",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Computes the probability an experiment will detect a true effect of given size, or solves for the required participant count.",
  "howItWorks": "From effect size, significance alpha, and sample size (or target power), the server evaluates the non-central test distribution and returns achieved power and required N if requested.",
  "tryThis": "Run a one-sample test with effect size 0.5, N = 20, and alpha = 0.05. Power comes out near 0.56, and adding target power 0.8 shows how many participants are needed."
 },
 "preconditioned_cg_solve": {
  "plainName": "Preconditioned conjugate gradients (PCG)",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Solves large symmetric positive-definite sparse systems iteratively using Jacobi diagonal preconditioning for faster convergence.",
  "howItWorks": "Scaling rows by diagonal entries accelerates conjugate-gradient descent. It returns the solution, convergence flag, final residual, and residual history.",
  "tryThis": "Run diagonal entries [4, 5, 6] with right-hand side [8, 10, 12]. The solver returns [2, 2, 2] with zero residual."
 },
 "principal_inertia_axes": {
  "plainName": "Principal moments and axes of inertia",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Finds the center of mass, principal rotation axes without wobble, and rotational inertia around each axis for a system of point masses.",
  "howItWorks": "Assembling the 3x3 inertia tensor around the center of mass and diagonalizing it, the server returns center of mass, principal moments, and principal axis eigenvectors.",
  "tryThis": "Run two unit masses at (-1, 0, 0) and (1, 0, 0). Center of mass is (0, 0, 0) and principal moments are 0, 2, and 2 (zero inertia about the connecting x-axis)."
 },
 "procrustes_align": {
  "plainName": "Orthogonal Procrustes alignment",
  "domain": "Geometry and Topology",
  "level": "advanced",
  "what": "Finds the optimal rigid rotation and translation matching one labeled point set onto another for shape comparison.",
  "howItWorks": "Centering both sets and solving the orthogonal rotation via SVD (excluding reflections unless enabled), the server returns rotation, translation, residual error, and aligned points.",
  "tryThis": "Run triangle (0, 0), (1, 0), (0, 1) against its rotated and shifted copy. The server recovers a 90-degree rotation and translation (1, 1) with near-zero error."
 },
 "propensity_score_matching": {
  "plainName": "Propensity score matching",
  "domain": "Causality and Experiments",
  "level": "advanced",
  "what": "Estimates treatment impact in observational studies by pairing treated and untreated individuals who have similar baseline likelihood of treatment.",
  "howItWorks": "Estimating propensity scores from covariates and matching each treated unit to its closest control score, the server returns average treatment effect on the treated, group sizes, and mean match distance.",
  "tryThis": "Run four treated and four control subjects with one covariate. The estimated treatment effect equals 2."
 },
 "pseudospectrum_grid": {
  "plainName": "Matrix pseudospectrum",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Tests how sensitive a matrix's eigenvalues are to small perturbations, warning when nominally stable non-normal systems can amplify disturbances.",
  "howItWorks": "Evaluating the smallest singular value of (zI - A) across complex grid points z, the server returns the grid, minimum singular value, and peak resolvent norm.",
  "tryThis": "Run diagonal matrix (-1, -2) evaluated at z = 0. Minimum singular value equals 1, matching the distance from 0 to eigenvalue -1."
 },
 "pyomo_energy_dispatch": {
  "plainName": "Economic power dispatch (Pyomo)",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Determines how much electricity each generator should produce to meet demand at minimum total cost within capacity bounds.",
  "howItWorks": "Formulating and solving a linear dispatch model in Pyomo, the server loads cheaper generators first and returns per-unit output, total generation, and total cost.",
  "tryThis": "Run demand 7 with unit 1 costing 1 (cap 5) and unit 2 costing 3 (cap 10). Output assigns 5 and 2 for total cost 11."
 },
 "quad_integral": {
  "plainName": "Adaptive numerical integration",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Computes definite integrals of symbolic expressions over finite bounds when closed-form antiderivatives are hard or unavailable.",
  "howItWorks": "Adaptive Gauss-Kronrod quadrature subdivides difficult intervals automatically and returns the integral value alongside an error estimate.",
  "tryThis": "Run sin(x) from 0 to pi. The integral equals 2 with negligible error estimate, and changing the upper limit to pi/2 gives 1."
 },
 "quantile_regression": {
  "plainName": "Quantile regression",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Fits a regression line through a chosen conditional quantile such as the median or 90th percentile instead of the mean.",
  "howItWorks": "Minimizing asymmetric pinball loss (yielding the conditional median at q = 0.5), the server returns coefficients, mean pinball loss, and residuals.",
  "tryThis": "Run four collinear points at quantile 0.5. The server recovers y = 1 + 2x (intercept 1, slope 2) with near-zero loss."
 },
 "quasi_monte_carlo": {
  "plainName": "Quasi-Monte Carlo integration",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Estimates expectations or integrals using low-discrepancy Sobol sequences that converge much faster than pseudorandom draws.",
  "howItWorks": "Sampling uniform low-discrepancy points across the unit hypercube and averaging function values, the server returns point count, estimate, exact reference, and error.",
  "tryThis": "Run the 2D sum-of-squares sample with 256 Sobol points. The estimate hits 0.663 versus exact 0.667 (error 0.004)."
 },
 "quaternion_slerp": {
  "plainName": "Quaternion spherical linear interpolation (SLERP)",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Interpolates smoothly at constant angular velocity between two 3D orientations for cameras, robotic arms, or spacecraft.",
  "howItWorks": "Following the shortest geodesic arc on the unit quaternion hypersphere at requested fractions t in [0, 1], it returns interpolated quaternions, unit norms, and rotation angles in radians.",
  "tryThis": "Run from [0, 0, 0, 1] to [0, 0, 1, 0] at t = 0, 0.5, 1. Midpoint components equal 0.71 and 0.71 with angles 0, 1.57, and 3.14 radians."
 },
 "radial_basis_interpolation": {
  "plainName": "Radial basis function interpolation (RBF)",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Interpolates scattered measurements in 1D, 2D, or 3D without needing a regular grid, useful for terrain or weather maps.",
  "howItWorks": "Placing radially symmetric basis kernels at each data site and solving for interpolation weights, the server returns query predictions and training-site residual.",
  "tryThis": "Run observations 0, 1, 4 at x = 0, 1, 2 with linear kernel querying x = 1. Output matches exact 1 with zero training error."
 },
 "random_forest_classifier": {
  "plainName": "Random Forest classifier",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Classifies observations by majority vote across an ensemble of randomized decision trees with little hyperparameter tuning.",
  "howItWorks": "Training multiple bootstrap trees on random subsets of data and averaging their class votes, the server returns classes, accuracy, feature importances, and predictions.",
  "tryThis": "Run four 1D points (zeros on left, ones on right) with 20 trees. Queries -1.5 and 1.5 predict classes 0 and 1 with probabilities 0.95 and 1."
 },
 "randomized_svd": {
  "plainName": "Randomized SVD",
  "domain": "Linear Algebra and Matrices",
  "level": "research",
  "what": "Rapidly extracts top singular values and patterns from large matrices where full deterministic SVD is slow.",
  "howItWorks": "Projecting the matrix onto a low-dimensional random sketch before running a small SVD, the server returns top singular values and approximation error.",
  "tryThis": "Run the 3x2 sample with entries 1 and 2 requesting 2 modes. Singular values return 2 and 1 with near-zero approximation error."
 },
 "ransac_line_fit": {
  "plainName": "RANSAC robust line fitting",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Fits a straight line through noisy data while automatically ignoring severe outliers.",
  "howItWorks": "Repeatedly fitting lines through random point pairs, counting nearby inliers, and refitting on the largest inlier consensus set, it returns slope, intercept, inlier count, and inlier ratio.",
  "tryThis": "Run four points on y = 1 + 2x plus one outlier at 100. RANSAC recovers slope 2, intercept 1, and 4 of 5 inliers (ratio 0.8)."
 },
 "reachability_zonotope_linear": {
  "plainName": "Linear reachability zonotope",
  "domain": "Control Theory",
  "level": "research",
  "what": "Propagates a bounded set of uncertain initial states forward in time to verify that a system stays inside safe limits.",
  "howItWorks": "Representing the uncertain region as a center plus generator vectors (a zonotope), the server maps them through exp(tA) and returns the new center, generators, and bounding-box radii.",
  "tryThis": "Run a zero-dynamics matrix with center 1, spread 2, and time 5. Center stays 1 with box radius 2, and setting matrix entry to -1 shrinks the reachable set."
 },
 "reaction_diffusion_1d": {
  "plainName": "1D reaction-diffusion PDE",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Simulates a quantity that both diffuses along a line and grows logistically toward a ceiling, modeling flames, epidemics, or biological waves.",
  "howItWorks": "Discretizing the interval with zero boundary conditions, the server steps diffusion and reaction terms forward and returns final profile, max, and min values.",
  "tryThis": "Run 21 cells with a central pulse for time 0.1. The center evolves near 0.82 with 0 at both edges, and raising the reaction coefficient boosts growth."
 },
 "regression": {
  "plainName": "Ordinary linear regression",
  "domain": "Probability and Statistics",
  "level": "school",
  "what": "Fits the best straight line through (x, y) data points to capture linear trends.",
  "howItWorks": "Minimizing squared vertical errors, the server returns slope, intercept, R-squared share of variance explained, and point residuals.",
  "tryThis": "Run five collinear points from (-4, -2) to (4, 2). Slope is 0.5, intercept is 0, and R-squared equals 1."
 },
 "relative_orbit_cw": {
  "plainName": "Clohessy-Wiltshire relative orbit",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Computes relative motion of a chaser spacecraft near a circular reference orbit for rendezvous and formation flying.",
  "howItWorks": "Applying the linearized Clohessy-Wiltshire equations from initial relative position and velocity, the server returns trajectory points, final state, and maximum range.",
  "tryThis": "Run zero initial offset and velocity over 7200 seconds in 8 steps. The chaser stays identically at zero, while nonzero initial velocity opens a relative drift or loop."
 },
 "reliability_form_index": {
  "plainName": "First-order reliability index (FORM)",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Computes structural failure probability and safety margin when loads and material strengths are random.",
  "howItWorks": "Given means, covariance, linear limit-state weights, and failure threshold, the server computes the Hasofer-Lind reliability index (standard deviations to failure), failure probability, and most probable design point.",
  "tryThis": "Run two standard normal variables failing when variable 1 exceeds 2. Reliability index equals 2 with failure probability near 0.023."
 },
 "riccati_solve": {
  "plainName": "Continuous algebraic Riccati equation",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Solves the continuous-time Riccati equation to obtain optimal stabilizing LQR feedback gains.",
  "howItWorks": "Balancing state penalty Q and control penalty R for linear dynamics (A, B), the server returns solution matrix P, feedback gain K, closed-loop eigenvalues, and equation residual.",
  "tryThis": "Run the second-order single-input system with unit weights. Gains equal 0.24 and 0.24 with negative eigenvalues -1 and -2.24 confirming stability."
 },
 "rigid_body_attitude": {
  "plainName": "Rigid-body attitude integration",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Updates a satellite, aircraft, or camera's 3D orientation given initial Euler angles and body angular rates over time.",
  "howItWorks": "Integrating the rotation increment and composing it with initial attitude, the server returns final Euler angles, quaternion, rotation matrix, and orthogonality checks.",
  "tryThis": "Run angles (30, 20, 10) deg with rates (0.01, -0.02, 0.03) rad/s for 10 seconds. Final angles reach near (43.7, 14.3, 21.9) degrees."
 },
 "rl_grid": {
  "plainName": "Gridworld value iteration (RL)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Computes the optimal navigation policy from every grid cell toward a goal using reinforcement learning value iteration.",
  "howItWorks": "Assigning goal reward and step penalty while iterating Bellman updates, the server returns the value table and best action arrow for each cell.",
  "tryThis": "Run the 4x3 grid with goal (3, 2) over 12 iterations. Neighbors of the goal reach value 1.9, the farthest corner reaches 1.1, and arrows route right then up."
 },
 "robust_pca_decompose": {
  "plainName": "Robust PCA (low-rank plus sparse)",
  "domain": "Machine Learning",
  "level": "research",
  "what": "Splits a matrix into a smooth low-rank background plus rare sparse spikes, ideal for video foreground extraction or sensor glitch separation.",
  "howItWorks": "Alternating singular-value thresholding and soft-thresholding, the server returns low-rank matrix L, sparse matrix S, rank, spike count, and iterations.",
  "tryThis": "Run the 3x3 all-ones matrix with a center spike of 6. Robust PCA isolates 4.79 in the sparse spike while leaving 1.21 in the smooth background."
 },
 "robust_regression_huber": {
  "plainName": "Huber robust regression",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Fits a linear trend that resists gross outliers such as typos or sensor glitches.",
  "howItWorks": "Using quadratic loss for small errors and linear loss beyond a threshold keeps distant points from tilting the line. It returns intercept, slope, outlier count, and residual.",
  "tryThis": "Run five collinear points plus a sixth outlier at 100. Huber recovers slope near 2, intercept near 1, and flags 1 outlier."
 },
 "roc_pr_curve": {
  "plainName": "ROC and precision-recall curves",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Evaluates binary classifier ranking quality across all decision thresholds rather than relying on a single cutoff.",
  "howItWorks": "Sweeping thresholds over predicted scores to compute true-positive, false-positive, and precision rates, the server returns ROC-AUC, PR-AUC, average precision, and curve points.",
  "tryThis": "Run four cases where negatives score 0.1, 0.2 and positives score 0.8, 0.9. Perfect separation yields area 1 on every metric."
 },
 "root_system": {
  "plainName": "Nonlinear system root finder",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Finds coordinates that simultaneously satisfy multiple nonlinear equations, such as curve intersections or equilibrium states.",
  "howItWorks": "Starting from an initial guess on a selectable system, a hybrid Powell solver drives equation residuals to zero and returns root coordinates, residuals, and evaluation count.",
  "tryThis": "Run the unit circle and y = x starting from (0.7, 0.7). The solver finds (0.707, 0.707) in 9 evaluations."
 },
 "savitzky_golay_smooth": {
  "plainName": "Savitzky-Golay polynomial filter",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Smooths noisy instrument traces or spectra while preserving peak heights and widths better than a simple moving average.",
  "howItWorks": "Fitting a low-degree polynomial inside each sliding window and taking its central value (or derivative), the server returns the smoothed series and mean change.",
  "tryThis": "Run [0, 1, 2, 3, 4, 5, 6] with window 5 and degree 1. A straight line passes unchanged, while adding a single spike shows noise suppression."
 },
 "schrodinger_1d_eigenstates": {
  "plainName": "1D Schrodinger energy eigenstates",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Computes quantized energy levels and wavefunctions for a quantum particle in a 1D potential well.",
  "howItWorks": "Discretizing the Hamiltonian into a symmetric tridiagonal matrix and diagonalizing it, the server returns energy eigenvalues, normalized wavefunctions, and accuracy checks.",
  "tryThis": "Run a zero-potential box on 5 interior points (step 1/6) for 2 states. Energies equal 4.82 and 18: the ground wave has no node while the second flips sign once."
 },
 "schur_decompose": {
  "plainName": "Schur triangular decomposition",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Transforms any square matrix via an orthogonal similarity rotation into upper quasi-triangular form while preserving all eigenvalues.",
  "howItWorks": "Computing A = Z T Z^T exposes eigenvalues cleanly along T's diagonal blocks. It returns T, eigenvalues, and reconstruction and orthogonality errors.",
  "tryThis": "Run the already-triangular matrix [[1, 2], [0, 3]]. The matrix stays unchanged with eigenvalues 1 and 3 on the diagonal and zero checks."
 },
 "se3_exp_log": {
  "plainName": "SE(3) rigid-motion exp and log",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Maps 6D twist velocities (translation plus rotation) to 4x4 homogeneous rigid transforms and back for robotics and camera trajectories.",
  "howItWorks": "Applying the matrix exponential from Lie algebra se(3) to SE(3) and inverting via the logarithm, the server returns the 4x4 matrix, recovered twist, and round-trip error.",
  "tryThis": "Run linear rates [1, 2, 3] and angular rates [0.01, -0.02, 0.03]. Translation comes out near [0.94, 2.0, 3.02] with near-zero round-trip error."
 },
 "second_order_cone_program": {
  "plainName": "Second-order cone programming (SOCP)",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Optimizes a linear objective subject to Euclidean norm ball or cone bounds such as signal power, thrust magnitude, or uncertainty ellipsoids.",
  "howItWorks": "Solving a convex cone program with optional linear equalities, the server returns status, optimal objective, solution vector, and vector norm.",
  "tryThis": "Run minimizing -x1 subject to vector norm <= 2. The optimum hits the boundary at (2, 0) with objective -2."
 },
 "shapley_kernel_explain": {
  "plainName": "Shapley feature attributions",
  "domain": "Machine Learning",
  "level": "research",
  "what": "Explains how much each input feature pushed a model prediction above or below a baseline reference.",
  "howItWorks": "For a linear model, baseline, and target instance, the server decomposes the prediction gap into additive Shapley feature contributions and identifies zero-impact features.",
  "tryThis": "Run y = 1 + 2*x1 on point (3, 9) versus baseline (1, 9). Predictions are 3 and 7 with feature contributions 4 and 0."
 },
 "signal_filter": {
  "plainName": "Butterworth low-pass signal filter",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Removes high-frequency hiss or jitter while keeping slower oscillations intact.",
  "howItWorks": "Passing the recording through a digital Butterworth low-pass filter at the chosen cutoff frequency and order, the server returns RMS amplitude before/after and the filtered series.",
  "tryThis": "Run a 2 Hz plus 30 Hz sum (200 samples at 100 Hz) with 5 Hz cutoff and order 4. RMS drops from 0.79 to 0.71 as the 30 Hz tone disappears."
 },
 "simplex_projection": {
  "plainName": "Euclidean projection onto the simplex",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Finds the closest nonnegative probability or budget vector summing to a target total.",
  "howItWorks": "Sorting entries to compute the exact water-filling threshold and clamping negatives to zero, the server returns the projected vector, sum, minimum entry, and projection distance.",
  "tryThis": "Run [-1, 2, 0] with sum 1. Projection returns [0, 1, 0] at Euclidean distance near 1.41."
 },
 "site_altaz": {
  "plainName": "Sky altitude and azimuth",
  "domain": "Space Mechanics and Navigation",
  "level": "undergrad",
  "what": "Computes where a star appears above the horizon and in which compass direction from a given Earth location and UTC timestamp.",
  "howItWorks": "Transforming equatorial sky coordinates to local horizon coordinates for the observer's latitude, longitude, elevation, and time, it returns altitude and clockwise azimuth from north.",
  "tryThis": "Run latitude 51.5, longitude 0 observing Polaris (declination 89.26) at midnight on Jan 1, 2026. Altitude comes out near 51.9 degrees and azimuth 359.2 degrees (due north)."
 },
 "sobol_sensitivity": {
  "plainName": "Sobol variance sensitivity indices",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Quantifies what fraction of a model's output variance is driven by each uncertain input variable.",
  "howItWorks": "Evaluating Saltelli/Sobol quasi-random designs across input bounds, the server returns first-order sensitivity shares, normalized shares summing to 1, and output variance.",
  "tryThis": "Run y = x1 + 2*x2 on [0, 1]^2. The second input receives roughly 0.92 of variance share versus 0.08 for the first."
 },
 "sobol_sequence_integral": {
  "plainName": "Multidimensional Sobol box integral",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Integrates a function over an axis-aligned box in arbitrary dimensions using low-discrepancy Sobol points.",
  "howItWorks": "Evaluating the integrand on evenly spread Sobol samples and multiplying the mean by box volume, it returns estimate, exact reference, error, and standard error.",
  "tryThis": "Run the constant function 1 over a 2x3 rectangle with 32 points. The integral equals exact area 6 with 0 error."
 },
 "sparse_eigenmodes_2d": {
  "plainName": "2D membrane vibration eigenmodes",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Computes the lowest resonant frequencies and standing-wave shapes of a square membrane clamped along its edges.",
  "howItWorks": "Building the sparse 2D finite-difference Laplacian and solving for its smallest eigenvalues, the server returns eigenvalues, residuals, and the fundamental mode shape.",
  "tryThis": "Run a 4x4 grid requesting 3 modes. Eigenvalues are 0.76, 1.76, and 1.76, showing the symmetric degeneracy of the second and third modes."
 },
 "sparse_lobpcg_eigenpairs": {
  "plainName": "Sparse LOBPCG eigenpairs",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Finds extreme smallest or largest eigenvalues and eigenvectors of huge sparse symmetric matrices.",
  "howItWorks": "Block conjugate-gradient refinement iteratively improves trial vectors until residuals vanish. It returns eigenvalues, sample eigenvector entries, and verification residuals.",
  "tryThis": "Run the 20x20 diagonal matrix 1..20 requesting the 2 smallest eigenvalues. LOBPCG returns 1 and 2 with near-zero residuals."
 },
 "sparse_lsmr_least_squares": {
  "plainName": "Sparse LSMR least squares",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Finds the best-fit least-squares solution to large sparse overdetermined linear systems in tomography or calibration.",
  "howItWorks": "Iterating on sparse matrix-vector products without forming A^T A, the server returns solution vector, residual norm, iteration count, and stop code.",
  "tryThis": "Run equations x = 1, y = 2, and x + y = 3. The solver returns x = 1, y = 2 with near-zero residual, and shifting the third RHS shows the least-squares compromise."
 },
 "sparse_lu_factor": {
  "plainName": "Sparse LU factorization",
  "domain": "Linear Algebra and Matrices",
  "level": "undergrad",
  "what": "Factors a large sparse matrix into lower and upper triangular matrices to solve linear systems quickly and reuse the factorization.",
  "howItWorks": "Using SuperLU sparse factorization, the server solves for x and reports residual, factor nonzeros, and fill-in ratio.",
  "tryThis": "Run diagonal entries [2, 3, 4] with RHS [2, 6, 8]. Solution is [1, 2, 2] with zero residual and fill-in ratio 2 (3 nonzeros each in L and U)."
 },
 "sparse_poisson_2d_cg": {
  "plainName": "2D sparse Poisson solve (CG)",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Solves the 2D Poisson equation on a rectangular grid with zero boundaries for steady heat, electrostatic potential, or membrane sag.",
  "howItWorks": "Assembling the 5-point sparse Laplacian and running conjugate gradients, the server returns center value, min/max values, iterations, and residual.",
  "tryThis": "Run a 4x4 grid with uniform source. Conjugate gradients converges in 3 iterations with center 1.67 and corners 0.83."
 },
 "sparse_solve": {
  "plainName": "Direct sparse linear solve",
  "domain": "Linear Algebra and Matrices",
  "level": "undergrad",
  "what": "Solves linear systems where almost all coefficients are zero, common in pipe networks, circuits, and PDE meshes.",
  "howItWorks": "Storing only nonzero entries and applying direct sparse elimination, the server returns matrix size, nonzero count, solution vector, and residual.",
  "tryThis": "Run three equations with 7 nonzeros and RHS [1, 1, 1]. The solution is [1.5, 2, 1.5] with near-zero residual."
 },
 "spatial_triangulation": {
  "plainName": "Delaunay triangulation",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Connects scattered 2D points into non-overlapping well-shaped triangles for terrain surfaces or finite-element meshes.",
  "howItWorks": "Enforcing the empty-circumcircle Delaunay criterion, the server returns triangle vertex lists, outer convex hull vertices, and hull area.",
  "tryThis": "Run the four unit-square corners plus center point. Output builds 4 triangles inside the 4-corner square of area 1."
 },
 "special_functions": {
  "plainName": "Special mathematical functions",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Evaluates classical special functions absent from basic calculators: Gamma, error function (erf), Bessel functions, and Airy functions.",
  "howItWorks": "Computing each requested special function across query points, the server returns values and flags poles or undefined points cleanly with null and a warning.",
  "tryThis": "Run Gamma, erf, and Bessel at 0 and 5. Gamma(5) equals 24 (4 factorial), Gamma(0) warns as undefined, and erf(5) sits near 1."
 },
 "spectral_coherence": {
  "plainName": "Spectral coherence",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Measures frequency-by-frequency linear coupling between two signals, such as heart rate versus respiration or paired motor sensors.",
  "howItWorks": "Segmenting both signals to compare cross-spectral density against auto-spectra yields coherence from 0 to 1 at each frequency plus peak coherence.",
  "tryThis": "Run two identical 8-sample signals at 8 Hz. Coherence equals 1 across all active interior frequencies."
 },
 "spectral_differentiation": {
  "plainName": "Chebyshev spectral differentiation",
  "domain": "Calculus and Numerical Methods",
  "level": "advanced",
  "what": "Computes ultra-accurate derivatives from function values on a small set of clustered Chebyshev nodes.",
  "howItWorks": "Constructing the Chebyshev differentiation matrix on [-1, 1], the server multiplies sampled values to get derivative estimates and reports max error against the exact derivative.",
  "tryThis": "Run exp(x) on 17 Chebyshev nodes. Maximum derivative error stays below one billionth, and switching to sin(x) lets you test convergence."
 },
 "spectral_graph_partition": {
  "plainName": "Spectral graph bisection",
  "domain": "Graphs and Networks",
  "level": "advanced",
  "what": "Splits a network into two weakly connected communities while cutting as little total edge weight as possible.",
  "howItWorks": "Partitioning nodes by the sign of the Laplacian Fiedler eigenvector, the server returns both groups, cut weight, and algebraic connectivity.",
  "tryThis": "Run strong pairs a-b and c-d (weight 3) joined by weak bridge 0.1. Bisection separates {a, b} from {c, d} with cut weight 0.1."
 },
 "sphere_geodesic": {
  "plainName": "Great-circle geodesic on a sphere",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Computes the shortest great-circle arc and initial heading between two points on a sphere, as used for flight routes.",
  "howItWorks": "Normalizing both 3D vectors to unit radius, the server returns angular distance in radians and degrees, initial tangent direction, and endpoint verification.",
  "tryThis": "Run points along the x and y axes (a quarter great circle). Arc length equals exactly 90 degrees (1.57 radians)."
 },
 "spherical_harmonics": {
  "plainName": "Spherical harmonics evaluation",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Evaluates canonical orthogonal patterns on the sphere used to expand Earth gravity fields, cosmic sky maps, and atomic orbitals.",
  "howItWorks": "Given degree l, order m, and spherical angles, the server returns harmonic values, peak magnitude, and mean squared power.",
  "tryThis": "Run degree 0, order 0 at angles (0, 0). The isotropic sphere yields constant value near 0.28, while degree 1 introduces directional lobes."
 },
 "spline_smoothing_regression": {
  "plainName": "Smoothing spline regression",
  "domain": "Calculus and Numerical Methods",
  "level": "undergrad",
  "what": "Fits a smooth piecewise-polynomial curve through noisy points to evaluate denoised values and slopes anywhere.",
  "howItWorks": "Balancing closeness to data against curvature roughness via smoothing factor s, the server returns values, derivatives, knot count, and squared residual.",
  "tryThis": "Run parabola points (0, 0) through (3, 9) with smoothing 0. At x = 1.5 the spline returns exact value 2.25 and slope 3."
 },
 "stat_model": {
  "plainName": "OLS linear regression with inference",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Fits linear regression while reporting standard errors, p-values, and R-squared so you can judge statistical significance.",
  "howItWorks": "Solving ordinary least squares with statsmodels, the server returns parameter estimates, standard errors, p-values, R-squared, and residuals.",
  "tryThis": "Run five nearly collinear points. Intercept and slope both land near 1.02 with R-squared 0.995."
 },
 "state_space_discretize": {
  "plainName": "State-space discretization",
  "domain": "Control Theory",
  "level": "undergrad",
  "what": "Converts continuous-time linear dynamics into discrete difference equations for digital controllers sampling at fixed intervals.",
  "howItWorks": "Applying zero-order hold (or bilinear/Euler options) at sample period dt, the server returns discrete matrices (Ad, Bd, Cd, Dd) and step size.",
  "tryThis": "Run a pure integrator (velocity equals input) at dt = 0.5. Discrete matrices give coefficient 1 on position and 0.5 on input."
 },
 "stft_spectrogram": {
  "plainName": "Short-time Fourier spectrogram (STFT)",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Tracks how a signal's frequency spectrum changes over time, showing when tones or vibrations start and stop.",
  "howItWorks": "Windowing the signal into overlapping frames and running FFT on each frame, the server returns frequency bins, timestamps, magnitude table, and peak time-frequency location.",
  "tryThis": "Run 8 samples at 8 Hz with window length 8. Output returns 5 frequency bins and 3 time frames peaking at 2 Hz at t = 0.5."
 },
 "stiff_ode_bdf": {
  "plainName": "Stiff ODE solver (BDF)",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Integrates stiff systems combining ultra-fast and ultra-slow timescales such as chemical reaction kinetics.",
  "howItWorks": "Solving Robertson's three-species chemical kinetics with implicit backward differentiation formulas, the server returns final concentrations, mass conservation error, evaluations, and trajectory sample.",
  "tryThis": "Run Robertson kinetics up to t = 1. Species 1 drops to 0.966 with small species 3 and trace species 2 while total mass stays 1."
 },
 "stl_decompose": {
  "plainName": "Trend and seasonal decomposition (STL)",
  "domain": "Time Series and Forecasting",
  "level": "undergrad",
  "what": "Splits a time series into slow trend, repeating seasonal cycle, and irregular residual.",
  "howItWorks": "Using locally weighted smoothing at the given seasonal period, the server returns trend, seasonal, residual arrays, and exact additive reconstruction check.",
  "tryThis": "Run the 8-value alternating series with period 2. Trend rises smoothly from 11 to 12, seasonal alternates near +/-1, and components sum back to the series."
 },
 "stochastic_differential_equation": {
  "plainName": "Stochastic differential equation (SDE)",
  "domain": "Differential Equations",
  "level": "advanced",
  "what": "Simulates random trajectories driven by drift and Brownian noise such as stock prices or noisy physical systems.",
  "howItWorks": "Integrating multiple sample paths via Euler-Maruyama under geometric Brownian motion or mean-reverting Ornstein-Uhlenbeck dynamics, it returns terminal mean, spread, and paths.",
  "tryThis": "Run 4 paths from 1 with zero drift and zero noise over 8 steps. Every path stays flat at 1 (spread 0), and turning on noise makes paths fan out."
 },
 "subspace_system_identification": {
  "plainName": "Output-only subspace identification",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Recovers a discrete linear state-transition model directly from a recorded output time series without knowing internal equations.",
  "howItWorks": "Stacking time-shifted Hankel copies of the output series and fitting the transition operator, the server returns the transition matrix, eigenvalues, and prediction error.",
  "tryThis": "Run six numbers decaying by factor 0.8 each step. The method recovers eigenvalue 0.8 with near-zero prediction error."
 },
 "surface_curvature_grid": {
  "plainName": "Surface mean and Gaussian curvature",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Computes mean and Gaussian curvature across a height grid to distinguish peaks, valleys, flat regions, and saddle points.",
  "howItWorks": "Evaluating first and second finite-difference derivatives on the height table, the server returns mean curvature, Gaussian curvature (positive on hills, negative on saddles), summaries, and full grids.",
  "tryThis": "Run the flat 3x3 grid of ones: both curvatures equal 0 everywhere, and raising the center cell to 2 introduces positive curvature."
 },
 "svm_margin_classifier": {
  "plainName": "Linear support vector machine (SVM)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Finds the separating boundary between two classes that maximizes the empty margin around the nearest training points.",
  "howItWorks": "Solving the max-margin quadratic objective determines support vectors and margin width. It returns query labels, signed distances to the hyperplane, training accuracy, and margin width.",
  "tryThis": "Run two -1 points on the left and two +1 points on the right. The boundary passes through 0 with margin width 2, cleanly separating -0.5 and 0.5."
 },
 "sylvester_solve": {
  "plainName": "Sylvester matrix equation",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Solves the matrix equation AX + XB = C arising in control theory, observer design, and stability analysis.",
  "howItWorks": "Using Bartels-Stewart Schur reduction, the server computes X and reports dimensions, solution matrix, and equation residual.",
  "tryThis": "Run scalar matrices A = 1, B = 2, C = 9. Since X + 2X = 9, the solver returns X = 3 with residual 0."
 },
 "symbolic_calculus": {
  "plainName": "Symbolic differentiation and integration",
  "domain": "Algebra and Symbolic Computing",
  "level": "undergrad",
  "what": "Computes exact closed-form simplified expressions, symbolic derivatives, and symbolic antiderivatives.",
  "howItWorks": "Parsing the formula with SymPy and applying exact algebraic and calculus rules, the server returns simplified form, derivative, integral, and LaTeX representations.",
  "tryThis": "Run sin(x)^2 + x^3. Derivative equals 3x^2 + sin(2x) and integral equals x^4/4 + x/2 - sin(2x)/4."
 },
 "symplectic_verlet": {
  "plainName": "Symplectic Velocity Verlet integrator",
  "domain": "Physics and Engineering",
  "level": "advanced",
  "what": "Integrates Hamiltonian mechanics over long horizons without artificial energy drift, ideal for orbits, oscillators, and molecular dynamics.",
  "howItWorks": "Splitting half-step momentum updates around each position update preserves phase-space area so total energy oscillates tightly. It returns initial/final energy, energy error, and final state.",
  "tryThis": "Run a unit harmonic spring from x = 1 over 100 steps of 0.01. Energy stays near 0.5 with drift near 0.00002 and final position 0.54."
 },
 "system_identification_arx": {
  "plainName": "ARX input-output system identification",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Fits a discrete input-output difference equation from historical command and sensor logs.",
  "howItWorks": "Building lagged output and input regressors and solving least squares, the server returns named coefficients, sample count, error, and one-step predictions.",
  "tryThis": "Run data generated by 0.5 times previous output plus 2 times previous input. The solver recovers coefficients 0.5 and 2 with near-zero intercept."
 },
 "tensor_contract": {
  "plainName": "Einstein tensor contraction",
  "domain": "Linear Algebra and Matrices",
  "level": "undergrad",
  "what": "Multiplies and sums multi-dimensional arrays using concise Einstein index notation common in physics and deep learning.",
  "howItWorks": "Summing over repeated indices specified in the einsum string such as ij,jk->ik, the server returns input shapes, output shape, and contracted tensor.",
  "tryThis": "Run identity multiplied by [[1, 2], [3, 4]] using ij,jk->ik. Output stays identical, while ij,jk->ki transposes the result."
 },
 "tensor_cp_decomposition": {
  "plainName": "CP tensor decomposition",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Factors a 3D data tensor into a sum of rank-1 outer products to uncover latent multi-way patterns across dimensions like user, item, and time.",
  "howItWorks": "Alternating least squares updates the three factor matrices iteratively to minimize reconstruction error. It returns factor shapes, relative error, and a reconstructed slice.",
  "tryThis": "Run a rank-1 2x2x2 outer-product tensor for 25 steps. Relative error drops near 0 because one component captures the entire tensor."
 },
 "theil_sen_regression": {
  "plainName": "Theil-Sen median-slope regression",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Fits a robust straight line immune to isolated outliers by taking the median of pairwise slopes.",
  "howItWorks": "Computing slopes across all pairs of points and taking their median shields the fit from extreme errors. It returns intercept, slope, and residual norm.",
  "tryThis": "Run five points on y = 2x + 1 plus a sixth outlier at 100. Slope stays exact 2 and intercept 1, isolating the residual of 89 on the outlier."
 },
 "thompson_sampling_bandit": {
  "plainName": "Multi-armed bandit (Thompson sampling)",
  "domain": "Causality and Experiments",
  "level": "advanced",
  "what": "Balances exploration and exploitation when choosing repeatedly among ads, headlines, or treatments with unknown success rates.",
  "howItWorks": "Maintaining Beta posterior distributions per arm and sampling from each arm every round to pick the highest draw, it returns pull counts, wins, estimates, best arm, and regret.",
  "tryThis": "Run 500 rounds with true win rates 0.1 and 0.9. Arm 2 wins nearly all pulls with total regret near 2.4."
 },
 "time_series_forecast": {
  "plainName": "Autoregressive time-series forecast",
  "domain": "Time Series and Forecasting",
  "level": "undergrad",
  "what": "Forecasts upcoming values of a series from its own lagged history and trend for inventory or demand planning.",
  "howItWorks": "Fitting an AutoReg model with constant and linear trend, the server rolls forecasts forward and returns parameters, predictions, in-sample error, and quality criterion.",
  "tryThis": "Run numbers 1 through 10 forecasting 2 steps ahead. The forecast continues cleanly with 11 and 12."
 },
 "torch_conv2d": {
  "plainName": "2D convolution (PyTorch)",
  "domain": "Machine Learning",
  "level": "undergrad",
  "what": "Slides a small weight kernel across a 2D image grid to compute weighted pixel sums for edge detection, blurring, or CNN layers.",
  "howItWorks": "Applying PyTorch conv2d with configurable stride and padding, the server returns input/output dimensions, stride, padding, and output feature map.",
  "tryThis": "Run the 3x3 image 1..9 with 2x2 kernel [[1, 0], [0, -1]]. Every output cell equals -4 (diagonal difference), and setting padding 1 expands the output."
 },
 "total_least_squares": {
  "plainName": "Total least squares (orthogonal regression)",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Fits a linear relation when both x and y contain measurement noise, unlike ordinary regression which assumes noise only in y.",
  "howItWorks": "Minimizing perpendicular distances to the fitted line via SVD of the augmented data matrix, it returns TLS coefficients, OLS comparison, residuals, and rank.",
  "tryThis": "Run four points exactly on y = 1 + 2x. Both TLS and OLS return intercept 1 and slope 2 with near-zero residual."
 },
 "total_variation_denoise_1d": {
  "plainName": "1D total variation denoising",
  "domain": "Signals and Frequencies",
  "level": "advanced",
  "what": "Removes jagged measurement noise from a 1D signal while preserving sharp step edges instead of blurring them.",
  "howItWorks": "Minimizing data fidelity plus the sum of absolute neighbor jumps iteratively, the server returns the denoised series, total variation before/after, and iteration count.",
  "tryThis": "Run [0, 1, 0, 1, 0] with smoothing weight 1. Oscillations flatten to 0.4 as total variation falls from 4 to near 0 in 21 iterations."
 },
 "trajectory_collocation": {
  "plainName": "Minimum-effort trajectory collocation",
  "domain": "Control Theory",
  "level": "advanced",
  "what": "Plans a fuel-minimal rest-to-rest trajectory moving a body from start to target in fixed time.",
  "howItWorks": "Discretizing time into collocation intervals and minimizing squared thrust subject to double-integrator dynamics, it returns positions, velocities, forces, and residuals.",
  "tryThis": "Run moving from 0 to 1 in time 1 over 8 steps. Force starts near +5.3 to accelerate and mirrors negative to brake, with total effort cost near 12.2."
 },
 "truss_static_analysis": {
  "plainName": "2D pin-jointed truss statics",
  "domain": "Physics and Engineering",
  "level": "undergrad",
  "what": "Computes nodal displacements and support reaction forces for a loaded bar-and-joint structural truss.",
  "howItWorks": "Assembling element axial stiffness matrices into the global stiffness system K u = F and solving with pinned supports, it returns displacements, reactions, residual, and symmetry check.",
  "tryThis": "Run a unit bar pinned on the left and pulled right by force 1000. Right-node displacement equals 1 and support reaction equals -1000."
 },
 "trust_constr_nlp": {
  "plainName": "Trust-region constrained NLP",
  "domain": "Optimization",
  "level": "advanced",
  "what": "Minimizes a nonlinear objective subject to inequality constraints using local trust-region approximations.",
  "howItWorks": "Taking guarded steps inside a local trust radius while tracking constraint feasibility, the server returns solution, objective value, constraint violation, iterations, and status.",
  "tryThis": "Run minimizing x^2 + y^2 subject to x + y >= 1 from (0.2, 0.2). The solver reaches (0.5, 0.5) with objective 0.5 and zero constraint violation."
 },
 "tsne_embed": {
  "plainName": "t-SNE similarity map",
  "domain": "Machine Learning",
  "level": "advanced",
  "what": "Maps high-dimensional points onto 2D so similar items land near each other for visual cluster discovery.",
  "howItWorks": "Matching high-dimensional neighbor probabilities with a Student-t layout in 2D at the chosen perplexity, it returns 2D coordinates and KL divergence loss.",
  "tryThis": "Run four points (two near 0, two near 8) at perplexity 2. The layout returns four 2D coordinates with KL loss 0.67."
 },
 "tsp_route_ortools": {
  "plainName": "Traveling salesman route (OR-Tools)",
  "domain": "Optimization",
  "level": "undergrad",
  "what": "Finds a short closed tour visiting every stop exactly once and returning to the start for delivery or PCB drilling routes.",
  "howItWorks": "Building an initial greedy tour from the distance matrix and refining it with local search in OR-Tools, the server returns visit order, total length, and single-visit check.",
  "tryThis": "Run four stops with distances 1 or 2 starting at 0. The optimal tour visits 0, 3, 2, 1, 0 with total length 4."
 },
 "tucker_hosvd": {
  "plainName": "Tucker / HOSVD tensor compression",
  "domain": "Linear Algebra and Matrices",
  "level": "advanced",
  "what": "Compresses a multi-way array into a compact core tensor plus orthogonal factor matrices along every mode.",
  "howItWorks": "Extracting top singular vectors from each mode unfolding and projecting the tensor onto them, it returns sizes, reconstruction error, core tensor, and approximation.",
  "tryThis": "Run a rank-1 2x2x2 tensor with ranks (1, 1, 1). Reconstruction error vanishes while a single core scalar near -11.2 captures the array."
 },
 "two_stage_least_squares": {
  "plainName": "Two-stage least squares (2SLS / IV)",
  "domain": "Causality and Experiments",
  "level": "advanced",
  "what": "Estimates causal effects despite confounding or reverse causality by using an instrumental variable.",
  "howItWorks": "Stage 1 predicts the endogenous treatment from the instrument alone, and stage 2 regresses the outcome on that predicted component. It returns coefficients, first-stage R-squared, and residuals.",
  "tryThis": "Run the sample where instrument matches treatment and y = 1 + 2x. Intercept equals 1, slope equals 2, and first-stage R-squared equals 1."
 },
 "unscented_kalman_filter": {
  "plainName": "Unscented Kalman filter (UKF)",
  "domain": "Filtering and State Estimation",
  "level": "advanced",
  "what": "Tracks a hidden state through nonlinear sensor equations without needing manual Jacobians by propagating sigma points.",
  "howItWorks": "Transforming a deterministic sigma-point set through the nonlinear measurement (here squaring) and updating mean and variance, it returns step-by-step states, variances, and nonnegativity check.",
  "tryThis": "Run measurements 1, 4, 9 starting from 0.9. Estimates track through 0.62, 2.36, and 3.05 with final variance near 0.0016."
 },
 "unscented_transform": {
  "plainName": "Unscented uncertainty transform",
  "domain": "Sensitivity and Uncertainty",
  "level": "advanced",
  "what": "Propagates mean and variance through a nonlinear function more accurately than linear tangent approximations.",
  "howItWorks": "Evaluating the nonlinear map on a compact set of weighted sigma points around the input mean, the server returns sigma points, weights, transformed mean, and transformed variance.",
  "tryThis": "Run squaring on mean 2 with variance 0.25. Using sigma points 2, 2.5, and 1.5, the transformed mean equals 4.25 rather than 4 because variance adds 0.25."
 },
 "var_impulse_response": {
  "plainName": "Vector autoregression impulse response (VAR)",
  "domain": "Time Series and Forecasting",
  "level": "advanced",
  "what": "Traces how a shock to one variable ripples across multiple coupled time series over upcoming periods, such as rate hikes affecting prices and employment.",
  "howItWorks": "Fitting a multivariate autoregressive model and applying a unit shock to each variable, the server returns stability check, quality score, and step-by-step impulse responses.",
  "tryThis": "Run 40 samples of coupled sine and cosine at lag 1. The model is stable with unit diagonal at step 0 decaying to 0.95 and 0.97 at step 1."
 },
 "variogram_fit": {
  "plainName": "Empirical and spherical variogram",
  "domain": "Spatial Statistics",
  "level": "advanced",
  "what": "Measures how rapidly similarity decays with distance between spatial samples in mining or environmental surveys.",
  "howItWorks": "Binning pairwise squared differences by separation distance and fitting a spherical curve, the server returns lag distances, semivariances, nugget/sill/range parameters, and fit error.",
  "tryThis": "Run four collinear points with values 0, 1, 2, 3. Across 6 pairs semivariance climbs steadily from 0.5 to nearly 3 without plateauing."
 },
 "viterbi_decode": {
  "plainName": "Viterbi HMM decoding",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Finds the single most likely sequence of hidden states that generated a series of noisy observations.",
  "howItWorks": "Dynamic programming tracks the highest-probability path ending in each state at every step, returning the optimal hidden path and its log-probability.",
  "tryThis": "Run two hidden states on observations [0, 0, 1, 1] with initial probabilities [0.7, 0.3]. The decoded path is [0, 0, 1, 1] with log-probability near -3.64."
 },
 "voronoi_cell_areas": {
  "plainName": "Clipped Voronoi cell areas",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Partitions a bounding rectangle into nearest-site service zones and computes each zone's exact area for store or tower planning.",
  "howItWorks": "Clipping every site's half-plane Voronoi polygon against the rectangle, the server returns cell vertices, individual areas, total cell area, and rectangle area.",
  "tryThis": "Run four symmetric sites in each quadrant of the unit square. Each site receives an equal 0.25 area summing to 1."
 },
 "voronoi_diagram": {
  "plainName": "Voronoi tessellation",
  "domain": "Geometry and Topology",
  "level": "undergrad",
  "what": "Divides the plane into regions closest to each seed point for spatial influence maps in geography, biology, or games.",
  "howItWorks": "Computing Voronoi vertices equidistant from three or more seeds along with finite and infinite ridge edges, the server returns vertex count, coordinates, ridge count, and centroid.",
  "tryThis": "Run the four corners of the unit square. All four zones meet at a single central vertex (0.5, 0.5) separated by four ridges."
 },
 "wahba_attitude_determination": {
  "plainName": "Wahba attitude determination",
  "domain": "Space Mechanics and Navigation",
  "level": "advanced",
  "what": "Computes the optimal 3D rotation aligning measured sensor directions (Sun or star vectors) with known reference catalog directions.",
  "howItWorks": "Normalizing vector pairs and solving Wahba's least-squares rotation problem via SVD, it returns rotation matrix, quaternion, determinant (+1), and alignment residual.",
  "tryThis": "Run three coordinate axes rotated 90 degrees about z. Both matrix and quaternion recover the quarter turn with near-zero residual."
 },
 "wasserstein_barycenter_sinkhorn": {
  "plainName": "Wasserstein barycenter (Sinkhorn)",
  "domain": "Probability and Statistics",
  "level": "research",
  "what": "Averages probability distributions geometrically by shifting mass rather than blending peaks, placing the average of left and right spikes cleanly in the middle.",
  "howItWorks": "Using entropic Sinkhorn scaling over transport costs between bins, the server returns the barycenter distribution, total mass, center of mass, and nonnegativity check.",
  "tryThis": "Run one spike at x = 0 and another at x = 2. Nearly all barycenter mass concentrates at x = 1 with mean 1 and total mass 1."
 },
 "wasserstein_distance_1d_exact": {
  "plainName": "Exact 1D Wasserstein distance",
  "domain": "Probability and Statistics",
  "level": "advanced",
  "what": "Measures earth-mover's distance between two 1D distributions as the minimum work required to reshape one into the other.",
  "howItWorks": "Sorting values and integrating the absolute gap between cumulative distribution functions (with optional weights), the server returns sample sizes and exact Wasserstein-1 distance.",
  "tryThis": "Run point mass [0] against point mass [2]. Moving unit mass by 2 gives exact distance 2."
 },
 "wave_equation_1d": {
  "plainName": "1D wave equation on a string",
  "domain": "Differential Equations",
  "level": "undergrad",
  "what": "Simulates transverse waves traveling along a taut string fixed at both ends for acoustics and structural vibration.",
  "howItWorks": "Stepping the finite-difference wave scheme within the CFL stability limit (Courant <= 1), it returns Courant number, initial/final energy, energy drift, endpoints, and final shape.",
  "tryThis": "Run a 33-node half-sine string for 100 steps. Courant number is 0.064 and energy holds steady from 2.465 to 2.458."
 },
 "welch_psd": {
  "plainName": "Welch power spectral density",
  "domain": "Signals and Frequencies",
  "level": "undergrad",
  "what": "Estimates signal power across frequencies on noisy recordings by averaging windowed segment spectra.",
  "howItWorks": "Splitting the signal into overlapping windowed segments and averaging their periodograms reduces noise variance. It returns frequencies, PSD values, peak frequency/power, and total power.",
  "tryThis": "Run 8 samples at 8 Hz. Peak power 0.33 occurs at 2 Hz with total power 0.5 matching a unit-amplitude sine."
 },
 "wetgrass_bayes": {
  "plainName": "Wet grass Bayesian network",
  "domain": "Probability and Statistics",
  "level": "undergrad",
  "what": "Demonstrates backward probabilistic inference from effect to cause: estimating the chance it rained given that the grass is wet.",
  "howItWorks": "In the classic three-node Rain-Sprinkler-WetGrass network, the server conditions on observed evidence and returns posterior probabilities of rain and no rain.",
  "tryThis": "Run wet grass observed with sprinkler unknown. Rain probability rises from prior 0.20 to 0.39, and observing sprinkler on explains away part of the rain probability."
 }
};
