import math

from fastapi.testclient import TestClient

from server_science_api import create_app


client = TestClient(create_app())


def test_health_reports_science_stack_without_eager_imports():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["dependencyProbe"] == "deferred"
    assert "torch" in body["imports"]
    assert "galois" in body["imports"]
    assert "z3" in body["imports"]
    assert set(body["imports"].values()) == {"available-on-demand"}
    assert "linear_solve" in body["capabilities"]
    assert "symbolic_calculus" in body["capabilities"]
    assert "fem_poisson_1d" in body["capabilities"]
    assert "autodiff_local" in body["capabilities"]
    assert "control_lqr" in body["capabilities"]
    assert "linear_program" in body["capabilities"]
    assert "milp_knapsack" in body["capabilities"]
    assert "pyomo_energy_dispatch" in body["capabilities"]
    assert "sparse_poisson_2d_cg" in body["capabilities"]
    assert "fem_poisson_2d" in body["capabilities"]
    assert "entropy_divergence" in body["capabilities"]
    assert "ctmc_transition" in body["capabilities"]
    assert "root_system" in body["capabilities"]
    assert "state_space_discretize" in body["capabilities"]
    assert "tensor_contract" in body["capabilities"]
    assert "cluster_kmeans" in body["capabilities"]
    assert "svm_margin_classifier" in body["capabilities"]
    assert "gaussian_process_surrogate" in body["capabilities"]
    assert "optimal_transport_sinkhorn" in body["capabilities"]
    assert "kepler_propagate" in body["capabilities"]
    assert "heat_equation_1d" in body["capabilities"]
    assert "nearest_neighbors" in body["capabilities"]
    assert "classification_metrics" in body["capabilities"]
    assert "covariance_shrinkage" in body["capabilities"]
    assert "bvp_solve" in body["capabilities"]
    assert "modal_analysis" in body["capabilities"]
    assert "geodetic_ecef" in body["capabilities"]
    assert "frequency_response_bode" in body["capabilities"]
    assert "mpc_quadratic" in body["capabilities"]
    assert "system_identification_arx" in body["capabilities"]
    assert "particle_filter_1d" in body["capabilities"]
    assert "nbody_propagate" in body["capabilities"]
    assert "hohmann_transfer" in body["capabilities"]
    assert "site_altaz" in body["capabilities"]
    assert "dbscan_cluster" in body["capabilities"]
    assert "gaussian_mixture_fit" in body["capabilities"]
    assert "isolation_forest_anomaly" in body["capabilities"]
    assert "kernel_pca_embed" in body["capabilities"]
    assert "spectral_coherence" in body["capabilities"]
    assert "hilbert_envelope" in body["capabilities"]
    assert "lambert_transfer" in body["capabilities"]
    assert "ground_track_geodetic" in body["capabilities"]
    assert "eclipse_geometry" in body["capabilities"]
    assert "pid_step_response" in body["capabilities"]
    assert "lyapunov_solve" in body["capabilities"]
    assert "wave_equation_1d" in body["capabilities"]
    assert "max_flow_min_cut" in body["capabilities"]
    assert "graph_community_louvain" in body["capabilities"]
    assert "persistent_homology_h0" in body["capabilities"]
    assert "lasso_regression" in body["capabilities"]
    assert "permutation_importance" in body["capabilities"]
    assert "tsne_embed" in body["capabilities"]
    assert "bayesian_network_inference" in body["capabilities"]
    assert "mcmc_metropolis" in body["capabilities"]
    assert "welch_psd" in body["capabilities"]
    assert "pca_decompose" in body["capabilities"]
    assert "nmf_factorization" in body["capabilities"]
    assert "cca_analysis" in body["capabilities"]
    assert "logistic_regression_fit" in body["capabilities"]
    assert "random_forest_classifier" in body["capabilities"]
    assert "gaussian_kde_density" in body["capabilities"]
    assert "hypothesis_test" in body["capabilities"]
    assert "bootstrap_ci" in body["capabilities"]
    assert "anova_oneway" in body["capabilities"]
    assert "stft_spectrogram" in body["capabilities"]
    assert "cross_correlation" in body["capabilities"]
    assert "peak_detection" in body["capabilities"]
    assert "convex_hull" in body["capabilities"]
    assert "voronoi_diagram" in body["capabilities"]
    assert "pole_placement" in body["capabilities"]
    assert "riccati_solve" in body["capabilities"]
    assert "quantile_regression" in body["capabilities"]
    assert "stl_decompose" in body["capabilities"]
    assert "kaplan_meier_survival" in body["capabilities"]
    assert "gaussian_copula_fit" in body["capabilities"]
    assert "ica_unmix" in body["capabilities"]
    assert "nearest_correlation_sdp" in body["capabilities"]
    assert "tsp_route_ortools" in body["capabilities"]
    assert "job_shop_schedule" in body["capabilities"]
    assert "min_cost_flow" in body["capabilities"]
    assert "voronoi_cell_areas" in body["capabilities"]
    assert "black_scholes_greeks" in body["capabilities"]
    assert "cvar_risk" in body["capabilities"]
    assert "reaction_diffusion_1d" in body["capabilities"]
    assert "sobol_sensitivity" in body["capabilities"]
    assert "global_optimization" in body["capabilities"]
    assert "viterbi_decode" in body["capabilities"]
    assert "kalman_rts_smoother_1d" in body["capabilities"]
    assert "dynamic_time_warping" in body["capabilities"]
    assert "chebyshev_approximation" in body["capabilities"]
    assert "spectral_differentiation" in body["capabilities"]
    assert "fourier_series" in body["capabilities"]
    assert "robust_regression_huber" in body["capabilities"]
    assert "theil_sen_regression" in body["capabilities"]
    assert "propensity_score_matching" in body["capabilities"]
    assert "difference_in_differences" in body["capabilities"]
    assert "two_stage_least_squares" in body["capabilities"]
    assert "spectral_graph_partition" in body["capabilities"]
    assert "matrix_completion_low_rank" in body["capabilities"]
    assert "lie_bracket_2d" in body["capabilities"]
    assert "discrete_riccati_solve" in body["capabilities"]
    assert "autodiff_jvp_vjp" in body["capabilities"]
    assert "neural_tangent_kernel" in body["capabilities"]
    assert "ode_parameter_sensitivity" in body["capabilities"]
    assert "extended_kalman_filter" in body["capabilities"]
    assert "relative_orbit_cw" in body["capabilities"]
    assert "wahba_attitude_determination" in body["capabilities"]
    assert "dmd_modes" in body["capabilities"]
    assert "second_order_cone_program" in body["capabilities"]
    assert "gmres_solve" in body["capabilities"]
    assert "matrix_functions" in body["capabilities"]
    assert "multitaper_psd" in body["capabilities"]
    assert "change_point_cusum" in body["capabilities"]
    assert "multiple_testing_fdr" in body["capabilities"]
    assert "causal_ate_aipw" in body["capabilities"]
    assert "hankel_singular_values" in body["capabilities"]
    assert "graphical_lasso_precision" in body["capabilities"]
    assert "sparse_lsmr_least_squares" in body["capabilities"]
    assert "bayesian_optimization_acquisition" in body["capabilities"]
    assert "basis_pursuit_l1" in body["capabilities"]
    assert "orthogonal_matching_pursuit" in body["capabilities"]
    assert "randomized_svd" in body["capabilities"]
    assert "isomap_embedding" in body["capabilities"]
    assert "bayesian_gaussian_mixture" in body["capabilities"]
    assert "gaussian_quadrature" in body["capabilities"]
    assert "stochastic_differential_equation" in body["capabilities"]
    assert "gaussian_process_classifier" in body["capabilities"]
    assert "nonlinear_mpc_casadi" in body["capabilities"]
    assert "j2_orbit_precession" in body["capabilities"]
    assert "unscented_kalman_filter" in body["capabilities"]
    assert "truss_static_analysis" in body["capabilities"]
    assert "extreme_value_fit" in body["capabilities"]
    assert "trust_constr_nlp" in body["capabilities"]
    assert "wasserstein_barycenter_sinkhorn" in body["capabilities"]
    assert "hamiltonian_monte_carlo" in body["capabilities"]
    assert "fisher_information_metric" in body["capabilities"]
    assert "se3_exp_log" in body["capabilities"]
    assert "savitzky_golay_smooth" in body["capabilities"]
    assert "spline_smoothing_regression" in body["capabilities"]
    assert "kalman_em_1d" in body["capabilities"]
    assert "fractional_derivative" in body["capabilities"]
    assert "polynomial_chaos_expansion" in body["capabilities"]
    assert "morlet_scalogram" in body["capabilities"]
    assert "koopman_edmd" in body["capabilities"]
    assert "spherical_harmonics" in body["capabilities"]
    assert "sphere_geodesic" in body["capabilities"]
    assert "quaternion_slerp" in body["capabilities"]
    assert "finite_volume_advection_1d" in body["capabilities"]
    assert "radial_basis_interpolation" in body["capabilities"]
    assert "granger_causality" in body["capabilities"]
    assert "var_impulse_response" in body["capabilities"]
    assert "robust_pca_decompose" in body["capabilities"]
    assert "symplectic_verlet" in body["capabilities"]
    assert "bessel_zeros" in body["capabilities"]
    assert "stiff_ode_bdf" in body["capabilities"]
    assert "ensemble_kalman_filter" in body["capabilities"]
    assert "lmi_stability_certify" in body["capabilities"]
    assert "hinf_norm_estimate" in body["capabilities"]
    assert "conformal_prediction_calibrate" in body["capabilities"]
    assert "shapley_kernel_explain" in body["capabilities"]
    assert "sparse_lu_factor" in body["capabilities"]
    assert "trajectory_collocation" in body["capabilities"]
    assert "persistent_homology_h1" in body["capabilities"]
    assert "balanced_truncation_reduce" in body["capabilities"]
    assert "finite_horizon_lqr" in body["capabilities"]
    assert "control_barrier_filter" in body["capabilities"]
    assert "adjoint_ode_gradient" in body["capabilities"]
    assert "implicit_function_sensitivity" in body["capabilities"]
    assert "pseudospectrum_grid" in body["capabilities"]
    assert "reachability_zonotope_linear" in body["capabilities"]
    assert "chance_constrained_qp" in body["capabilities"]
    assert "mesh_quality_2d" in body["capabilities"]
    assert "principal_inertia_axes" in body["capabilities"]
    assert "monte_carlo_uncertainty_propagation" in body["capabilities"]
    assert "newton_krylov_system" in body["capabilities"]
    assert "sylvester_solve" in body["capabilities"]
    assert "schur_decompose" in body["capabilities"]
    assert "sparse_lobpcg_eigenpairs" in body["capabilities"]
    assert "mesh_laplacian_smooth_2d" in body["capabilities"]
    assert "level_set_marching_squares" in body["capabilities"]
    assert "distance_transform_grid" in body["capabilities"]
    assert "ordinary_kriging_predict" in body["capabilities"]
    assert "reliability_form_index" in body["capabilities"]
    assert "graph_minimum_spanning_tree" in body["capabilities"]
    assert "polynomial_roots_companion" in body["capabilities"]
    assert "distribution_shift_mmd" in body["capabilities"]
    assert "classifier_calibration" in body["capabilities"]
    assert "nystroem_kernel_ridge_surrogate" in body["capabilities"]
    assert "graph_message_passing" in body["capabilities"]
    assert "active_subspace_sensitivity" in body["capabilities"]
    assert "d_optimal_design" in body["capabilities"]
    assert "subspace_system_identification" in body["capabilities"]
    assert "incompressible_flow_projection_2d" in body["capabilities"]
    assert "astropy_coordinate_transform" in body["capabilities"]
    assert "cvar_portfolio_optimize" in body["capabilities"]
    assert "fem_elasticity_2d" in body["capabilities"]
    assert "orbit_batch_least_squares" in body["capabilities"]
    assert "euler_buckling_load" in body["capabilities"]
    assert "matrix_pencil_modes" in body["capabilities"]
    assert "isotonic_regression_calibrate" in body["capabilities"]
    assert "cross_validate_model" in body["capabilities"]
    assert "graph_laplacian_eigenmaps" in body["capabilities"]
    assert "empirical_mode_decomposition" in body["capabilities"]
    assert "hausdorff_distance" in body["capabilities"]
    assert "bayesian_ab_test" in body["capabilities"]
    assert "generalized_eigen_solve" in body["capabilities"]
    assert "preconditioned_cg_solve" in body["capabilities"]
    assert "newmark_beta_response" in body["capabilities"]
    assert "fatigue_rainflow_damage" in body["capabilities"]
    assert "fem_heat_2d_transient" in body["capabilities"]
    assert "finite_volume_burgers_1d" in body["capabilities"]
    assert "lomb_scargle_periodogram" in body["capabilities"]
    assert "arima_sarimax_forecast" in body["capabilities"]
    assert "cox_proportional_hazards" in body["capabilities"]
    assert "mixed_effects_regression" in body["capabilities"]
    assert "partial_least_squares_regression" in body["capabilities"]
    assert "partial_dependence_ice" in body["capabilities"]
    assert "glm_family_fit" in body["capabilities"]
    assert "tensor_cp_decomposition" in body["capabilities"]
    assert "tucker_hosvd" in body["capabilities"]
    assert "graph_maximum_matching" in body["capabilities"]
    assert "minimum_cycle_basis" in body["capabilities"]
    assert "pareto_front_filter" in body["capabilities"]
    assert "poisson_3d_sparse_solve" in body["capabilities"]
    assert "surface_curvature_grid" in body["capabilities"]
    assert "homography_dlt_estimate" in body["capabilities"]
    assert "icp_rigid_align" in body["capabilities"]
    assert "thompson_sampling_bandit" in body["capabilities"]
    assert "bayesian_logistic_laplace" in body["capabilities"]
    assert "mcmc_diagnostics_rhat_ess" in body["capabilities"]
    assert "effective_resistance_graph" in body["capabilities"]
    assert "k_core_decomposition" in body["capabilities"]
    assert "simplex_projection" in body["capabilities"]
    assert "ransac_line_fit" in body["capabilities"]
    assert "helmholtz_2d_solve" in body["capabilities"]
    assert "fourier_optics_fraunhofer" in body["capabilities"]
    assert "phase_correlation_shift" in body["capabilities"]
    assert "wasserstein_distance_1d_exact" in body["capabilities"]
    assert "barycentric_coordinates" in body["capabilities"]
    assert "markov_stationary_mixing" in body["capabilities"]
    assert "dirichlet_multinomial_update" in body["capabilities"]
    assert "power_analysis_test" in body["capabilities"]
    assert "mutual_information_knn" in body["capabilities"]
    assert "variogram_fit" in body["capabilities"]
    assert "moran_i_spatial_autocorrelation" in body["capabilities"]
    assert "geary_c_spatial_autocorrelation" in body["capabilities"]
    assert "idw_interpolation" in body["capabilities"]
    assert "total_least_squares" in body["capabilities"]
    assert "bounded_linear_least_squares" in body["capabilities"]
    assert "total_variation_denoise_1d" in body["capabilities"]
    assert "fft_convolution_nd" in body["capabilities"]
    assert "fft_poisson_periodic_2d" in body["capabilities"]
    assert "advection_diffusion_2d" in body["capabilities"]
    assert "schrodinger_1d_eigenstates" in body["capabilities"]
    assert "cepstrum_analysis" in body["capabilities"]
    assert "sobol_sequence_integral" in body["capabilities"]
    assert "hsic_kernel_dependence" in body["capabilities"]
    assert "brier_score_decomposition" in body["capabilities"]
    assert "roc_pr_curve" in body["capabilities"]
    assert "groebner_basis" in body["capabilities"]
    assert "polynomial_resultant" in body["capabilities"]
    assert "finite_field_polynomial" in body["capabilities"]
    assert "elliptic_curve_point" in body["capabilities"]
    assert "z3_linear_smt" in body["capabilities"]
    assert "boolean_sat" in body["capabilities"]


def test_health_capabilities_match_registered_post_routes():
    response = client.get("/health")
    assert response.status_code == 200
    capabilities = set(response.json()["capabilities"])
    post_routes = {
        route.path.strip("/").replace("-", "_")
        for route in client.app.routes
        if "POST" in getattr(route, "methods", set())
    }
    assert capabilities == post_routes


def test_linear_solve_and_regression():
    linear = client.post("/linear-solve", json={"matrix": [[2, 1], [1, -1]], "vector": [5, 1]})
    assert linear.status_code == 200
    assert linear.json()["solution"][0] == 2
    assert linear.json()["solution"][1] == 1

    regression = client.post("/regression", json={"points": [[-4, -2], [-2, -1], [0, 0], [2, 1], [4, 2]]})
    assert regression.status_code == 200
    assert abs(regression.json()["slope"] - 0.5) < 1e-9


def test_ode_hmm_and_rl():
    ode = client.post("/ode", json={"system": "harmonic", "initial": [1, 0], "steps": 32})
    assert ode.status_code == 200
    assert len(ode.json()["path"]) == 32

    hmm = client.post(
        "/hmm-forward",
        json={"transition": [[0.7, 0.3], [0.2, 0.8]], "emission": [[0.9, 0.1], [0.25, 0.75]], "observations": [0, 1, 1]},
    )
    assert hmm.status_code == 200
    assert abs(sum(hmm.json()["final_belief"]) - 1) < 1e-9

    rl = client.post("/rl-grid", json={"width": 4, "height": 3, "goal": [3, 2], "gamma": 0.9, "iterations": 12})
    assert rl.status_code == 200
    assert rl.json()["policy"][2][3] == "G"


def test_symbolic_fft_and_optimization_capabilities():
    symbolic = client.post("/symbolic-calculus", json={"expression": "sin(x)^2 + x^3", "variable": "x"})
    assert symbolic.status_code == 200
    assert "3*x**2" in symbolic.json()["derivative"]

    import math

    samples = [math.sin(2 * math.pi * 2 * index / 64) + 0.5 * math.sin(2 * math.pi * 5 * index / 64) for index in range(64)]
    fft = client.post("/fft-spectrum", json={"samples": samples, "sample_rate": 64, "top_n": 3})
    assert fft.status_code == 200
    peaks = fft.json()["peaks"]
    assert peaks[0]["frequency"] == 2
    assert abs(peaks[0]["magnitude"] - 1) < 1e-9
    assert any(abs(peak["frequency"] - 5) < 1e-9 for peak in peaks)

    optimized = client.post("/optimize-quadratic", json={"start": [0, 0], "center": [2, -1]})
    assert optimized.status_code == 200
    assert optimized.json()["success"] is True
    assert abs(optimized.json()["minimum"][0] - 2) < 1e-5
    assert abs(optimized.json()["minimum"][1] + 1) < 1e-5


def test_convex_graph_filter_orbit_and_fem_capabilities():
    portfolio = client.post(
        "/convex-portfolio",
        json={
            "expected_returns": [0.08, 0.12, 0.18],
            "covariance": [[0.05, 0.01, 0.0], [0.01, 0.08, 0.02], [0.0, 0.02, 0.12]],
            "target_return": 0.11,
        },
    )
    assert portfolio.status_code == 200
    body = portfolio.json()
    assert body["status"] == "optimal"
    assert abs(sum(body["weights"]) - 1) < 1e-6
    assert body["expected_return"] >= 0.11

    graph = client.post(
        "/graph-shortest-path",
        json={
            "edges": [
                {"source": "A", "target": "B", "weight": 2},
                {"source": "B", "target": "C", "weight": 1},
                {"source": "A", "target": "C", "weight": 6},
                {"source": "C", "target": "D", "weight": 2},
                {"source": "B", "target": "D", "weight": 7},
            ],
            "source": "A",
            "target": "D",
        },
    )
    assert graph.status_code == 200
    assert graph.json()["path"] == ["A", "B", "C", "D"]
    assert graph.json()["length"] == 5

    kalman = client.post("/kalman-1d", json={"measurements": [1, 2, 3, 4], "initial_position": 0, "initial_velocity": 1})
    assert kalman.status_code == 200
    assert abs(kalman.json()["final"]["position"] - 4) < 1e-6
    assert abs(kalman.json()["final"]["velocity"] - 1) < 1e-6

    orbit = client.post("/circular-orbit", json={"body": "earth", "altitude_km": 400})
    assert orbit.status_code == 200
    assert 7600 < orbit.json()["velocity_mps"] < 7800
    assert 91 < orbit.json()["period_minutes"] < 94

    fem = client.post("/fem-poisson-1d", json={"elements": 8, "load": 1})
    assert fem.status_code == 200
    assert abs(fem.json()["max_value"] - 0.125) < 1e-9


def test_generic_qp_autodiff_control_stats_and_graph_analysis():
    qp = client.post(
        "/convex-qp",
        json={
            "p": [[4, 1], [1, 2]],
            "q": [-1, -1],
            "g": [[-1, 0], [0, -1], [1, 1]],
            "h": [0, 0, 1],
        },
    )
    assert qp.status_code == 200
    assert qp.json()["status"] == "optimal"
    assert abs(qp.json()["solution"][0] - (1 / 7)) < 1e-5
    assert abs(qp.json()["solution"][1] - (3 / 7)) < 1e-5

    autodiff = client.post("/autodiff-local", json={"function": "rosenbrock", "point": [1.2, 1.2], "order": 2})
    assert autodiff.status_code == 200
    assert abs(autodiff.json()["value"] - 5.8) < 1e-5
    assert abs(autodiff.json()["gradient"][0] - 115.6) < 1e-3
    assert len(autodiff.json()["hessian"]) == 2

    lqr = client.post(
        "/control-lqr",
        json={
            "a": [[0, 1], [0, 0]],
            "b": [[0], [1]],
            "q": [[10, 0], [0, 1]],
            "r": [[0.1]],
            "x0": [1, 0],
            "t1": 5,
            "steps": 24,
        },
    )
    assert lqr.status_code == 200
    assert abs(lqr.json()["gain"][0][0] - 10) < 1e-6
    assert len(lqr.json()["trajectory"]) == 24

    stats = client.post(
        "/stat-model",
        json={"y": [1.1, 2.0, 2.9, 4.2, 5.1], "x": [[0], [1], [2], [3], [4]], "add_intercept": True},
    )
    assert stats.status_code == 200
    assert abs(stats.json()["coefficients"][0] - 1.02) < 1e-9
    assert abs(stats.json()["coefficients"][1] - 1.02) < 1e-9
    assert stats.json()["r2"] > 0.99

    graph = client.post(
        "/graph-analysis",
        json={
            "directed": False,
            "edges": [
                {"source": "S", "target": "A", "weight": 3},
                {"source": "S", "target": "B", "weight": 2},
                {"source": "A", "target": "C", "weight": 2},
                {"source": "B", "target": "C", "weight": 1},
                {"source": "C", "target": "T", "weight": 4},
                {"source": "B", "target": "T", "weight": 9},
            ],
            "source": "S",
            "target": "T",
            "metrics": ["shortest_path", "pagerank", "betweenness"],
        },
    )
    assert graph.status_code == 200
    assert graph.json()["shortest_path"]["path"] == ["S", "B", "C", "T"]
    assert graph.json()["shortest_path"]["length"] == 7
    assert graph.json()["pagerank"][0]["score"] > 0
    assert graph.json()["betweenness_mode"] == "exact"
    assert graph.json()["betweenness"][0]["score"] > 0


def test_minute_class_models_allow_non_tiny_science_jobs():
    size = 32
    identity = [[1.0 if row == col else 0.0 for col in range(size)] for row in range(size)]
    qp = client.post(
        "/convex-qp",
        json={
            "p": identity,
            "q": [-1.0] * size,
            "g": [[-1.0 if row == col else 0.0 for col in range(size)] for row in range(size)]
            + [[1.0 if row == col else 0.0 for col in range(size)] for row in range(size)],
            "h": [0.0] * size + [2.0] * size,
            "time_limit_seconds": 60,
        },
    )
    assert qp.status_code == 200
    assert len(qp.json()["solution"]) == size
    assert max(abs(value - 1.0) for value in qp.json()["solution"]) < 1e-5

    point = [float(index) for index in range(size)]
    autodiff = client.post("/autodiff-local", json={"function": "sphere", "point": point, "order": 1})
    assert autodiff.status_code == 200
    assert len(autodiff.json()["gradient"]) == size
    assert autodiff.json()["gradient"][31] == 62

    control_size = 18
    control_identity = [[1.0 if row == col else 0.0 for col in range(control_size)] for row in range(control_size)]
    stable_a = [[-1.0 if row == col else 0.0 for col in range(control_size)] for row in range(control_size)]
    lqr = client.post(
        "/control-lqr",
        json={
            "a": stable_a,
            "b": control_identity,
            "q": control_identity,
            "r": control_identity,
            "x0": [1.0] * control_size,
            "t1": 0.2,
            "steps": 12,
        },
    )
    assert lqr.status_code == 200
    assert len(lqr.json()["gain"]) == control_size
    assert lqr.json()["trajectory_sample"]["shape"] == [12, control_size]

    chain_edges = [[f"v{index}", f"v{index + 1}"] for index in range(31)]
    bayes = client.post(
        "/bayesian-network-inference",
        json={"edges": chain_edges, "query": "v31", "evidence": {f"v{index}": 1 for index in range(31)}},
    )
    assert bayes.status_code == 200
    assert len(bayes.json()["variables"]) == 32
    assert abs(sum(bayes.json()["posterior"]) - 1) < 1e-12

    too_many = client.post(
        "/bayesian-network-inference",
        json={"edges": [], "query": "v32", "evidence": {f"v{index}": 1 for index in range(32)}},
    )
    assert too_many.status_code == 400


def test_operations_research_nlp_probability_geometry_data_and_numba():
    lp = client.post(
        "/linear-program",
        json={
            "objective": [3, 4],
            "constraints": [
                {"coefficients": [1, 2], "sense": "<=", "rhs": 14},
                {"coefficients": [3, -1], "sense": ">=", "rhs": 0},
                {"coefficients": [1, -1], "sense": "<=", "rhs": 2},
            ],
            "maximize": True,
        },
    )
    assert lp.status_code == 200
    assert abs(lp.json()["solution"][0] - 6) < 1e-6
    assert abs(lp.json()["solution"][1] - 4) < 1e-6
    assert abs(lp.json()["objective_value"] - 34) < 1e-6

    integer = client.post(
        "/integer-program",
        json={
            "objective": [3, 5],
            "constraints": [
                {"coefficients": [2, 1], "sense": "<=", "rhs": 14},
                {"coefficients": [1, 3], "sense": "<=", "rhs": 18},
            ],
            "upper_bounds": [10, 10],
            "maximize": True,
        },
    )
    assert integer.status_code == 200
    assert integer.json()["solution"] == [5, 4]
    assert integer.json()["objective_value"] == 35

    knapsack = client.post(
        "/milp-knapsack",
        json={
            "capacity": 5,
            "items": [
                {"id": "a", "weight": 2, "value": 4},
                {"id": "b", "weight": 3, "value": 5},
                {"id": "c", "weight": 4, "value": 6},
            ],
        },
    )
    assert knapsack.status_code == 200
    assert knapsack.json()["selected"] == ["a", "b"]
    assert knapsack.json()["total_value"] == 9

    dispatch = client.post(
        "/pyomo-energy-dispatch",
        json={
            "demand": 7,
            "generators": [
                {"id": "g1", "cost": 1, "min": 0, "max": 5},
                {"id": "g2", "cost": 3, "min": 0, "max": 10},
            ],
        },
    )
    assert dispatch.status_code == 200
    assert dispatch.json()["generation"] == {"g1": 5.0, "g2": 2.0}
    assert dispatch.json()["cost"] == 11

    casadi = client.post("/casadi-nlp", json={"function": "rosenbrock", "start": [-1.2, 1], "x_plus_y_max": 1.5})
    assert casadi.status_code == 200
    assert casadi.json()["objective_value"] < 0.04
    assert casadi.json()["constraint_value"] <= 1.500001

    bayes = client.post("/wetgrass-bayes", json={"wet_grass": "wet"})
    assert bayes.status_code == 200
    assert abs(sum(bayes.json()["probabilities"]) - 1) < 1e-9
    assert bayes.json()["probabilities"][1] > 0.35

    hmm = client.post("/gaussian-hmm-fit", json={"observations": [-2.0, -1.8, -2.2, 2.0, 2.2, 1.8, -2.1, -1.9], "components": 2, "iterations": 25})
    assert hmm.status_code == 200
    assert sorted(round(mean, 1) for mean in hmm.json()["means"]) == [-2.0, 2.0]

    geometry = client.post(
        "/geometry-overlay",
        json={"polygon": [[0, 0], [4, 0], [4, 3], [0, 3]], "clip": [[2, -1], [5, -1], [5, 2], [2, 2]]},
    )
    assert geometry.status_code == 200
    assert geometry.json()["area"] == 12
    assert geometry.json()["intersection_area"] == 4

    data = client.post(
        "/dataframe-stats",
        json={"engine": "polars", "rows": [{"group": "a", "value": 1}, {"group": "a", "value": 3}, {"group": "b", "value": 10}]},
    )
    assert data.status_code == 200
    assert data.json()["groups"] == [
        {"group": "a", "count": 2, "mean": 2.0, "sum": 4.0},
        {"group": "b", "count": 1, "mean": 10.0, "sum": 10.0},
    ]

    logistic = client.post("/numba-logistic", json={"r": 3.7, "x0": 0.2, "steps": 8})
    assert logistic.status_code == 200
    assert abs(logistic.json()["final"] - 0.7087044902879637) < 1e-12


def test_numerical_linear_algebra_sparse_integral_and_svd():
    decompose = client.post("/linalg-decompose", json={"matrix": [[3, 1], [1, 3]], "symmetric": True})
    assert decompose.status_code == 200
    assert [round(value["real"], 6) for value in decompose.json()["eigenvalues"]] == [2.0, 4.0]
    assert decompose.json()["rank"] == 2

    sparse = client.post(
        "/sparse-solve",
        json={
            "size": 3,
            "entries": [
                {"row": 0, "col": 0, "value": 2},
                {"row": 0, "col": 1, "value": -1},
                {"row": 1, "col": 0, "value": -1},
                {"row": 1, "col": 1, "value": 2},
                {"row": 1, "col": 2, "value": -1},
                {"row": 2, "col": 1, "value": -1},
                {"row": 2, "col": 2, "value": 2},
            ],
            "vector": [1, 1, 1],
        },
    )
    assert sparse.status_code == 200
    assert all(abs(actual - expected) < 1e-9 for actual, expected in zip(sparse.json()["solution"], [1.5, 2.0, 1.5]))
    assert sparse.json()["residual_norm"] < 1e-12

    integral = client.post("/quad-integral", json={"expression": "sin(x)", "variable": "x", "lower": 0, "upper": math.pi})
    assert integral.status_code == 200
    assert abs(integral.json()["value"] - 2) < 1e-10

    svd = client.post("/low-rank-svd", json={"matrix": [[-2, -2], [-1, -1], [1, 1], [2, 2]], "rank": 1})
    assert svd.status_code == 200
    assert svd.json()["explained_variance_ratio"][0] > 0.999999
    assert svd.json()["reconstruction_error"] < 1e-12


def test_information_markov_sparse_pde_and_nonlinear_capabilities():
    entropy = client.post(
        "/entropy-divergence",
        json={"p": [0.5, 0.25, 0.25], "q": [0.25, 0.5, 0.25], "joint": [[0.4, 0.1], [0.1, 0.4]], "base": "bits"},
    )
    assert entropy.status_code == 200
    assert abs(entropy.json()["entropy_p"] - 1.5) < 1e-12
    assert entropy.json()["kl_pq"] >= 0
    assert entropy.json()["mutual_information"] > 0

    ctmc = client.post("/ctmc-transition", json={"generator": [[-0.5, 0.5], [0.25, -0.25]], "t": 2})
    assert ctmc.status_code == 200
    assert all(abs(row_sum - 1) < 1e-12 for row_sum in ctmc.json()["row_sums"])
    assert abs(ctmc.json()["stationary"][0] - (1 / 3)) < 1e-12
    assert abs(ctmc.json()["stationary"][1] - (2 / 3)) < 1e-12

    absorption = client.post(
        "/markov-absorption",
        json={"transition": [[0.5, 0.5, 0], [0, 0.5, 0.5], [0, 0, 1]], "absorbing": [2], "start": 0},
    )
    assert absorption.status_code == 200
    assert abs(absorption.json()["absorption_probabilities"][0] - 1) < 1e-12
    assert abs(absorption.json()["expected_absorption_time"] - 4) < 1e-12

    poisson = client.post("/sparse-poisson-2d-cg", json={"nx": 4, "ny": 4, "rhs": "ones", "tolerance": 1e-10})
    assert poisson.status_code == 200
    assert poisson.json()["cg_info"] == 0
    assert poisson.json()["residual_norm"] < 1e-9
    assert poisson.json()["max_value"] > 0

    eigenmodes = client.post("/sparse-eigenmodes-2d", json={"nx": 4, "ny": 4, "k": 3})
    assert eigenmodes.status_code == 200
    assert eigenmodes.json()["eigenvalues"] == sorted(eigenmodes.json()["eigenvalues"])
    assert max(eigenmodes.json()["residual_norms"]) < 1e-8

    fem = client.post("/fem-poisson-2d", json={"refinement": 2, "load": 1})
    assert fem.status_code == 200
    assert fem.json()["node_count"] == 25
    assert fem.json()["element_count"] == 32
    assert abs(fem.json()["max_value"] - 0.0703125) < 1e-12
    assert fem.json()["boundary_max_abs"] == 0

    fit = client.post("/nonlinear-least-squares", json={"model": "exp", "x": [0, 1, 2], "y": [2, 4, 8], "initial": [1, 0.5]})
    assert fit.status_code == 200
    assert abs(fit.json()["parameters"][0] - 2) < 1e-6
    assert abs(fit.json()["parameters"][1] - math.log(2)) < 1e-6
    assert fit.json()["residual_norm"] < 1e-8


def test_modern_applied_math_root_interpolation_distribution_qmc_signal_control_ml():
    root = client.post("/root-system", json={"system": "circle_line", "start": [0.7, 0.7]})
    assert root.status_code == 200
    assert abs(root.json()["solution"][0] - math.sqrt(0.5)) < 1e-9
    assert abs(root.json()["solution"][1] - math.sqrt(0.5)) < 1e-9
    assert root.json()["residual_norm"] < 1e-12

    spline = client.post("/interpolation", json={"x": [0, 1, 2, 3], "y": [0, 1, 4, 9], "query": [1.5], "method": "cubic"})
    assert spline.status_code == 200
    assert abs(spline.json()["values"][0] - 2.25) < 1e-12
    assert abs(spline.json()["derivatives"][0] - 3) < 1e-12

    normal = client.post("/distribution-eval", json={"distribution": "normal", "parameters": {"mean": 0, "std": 1}, "points": [0], "quantiles": [0.5]})
    assert normal.status_code == 200
    assert abs(normal.json()["cdf"][0] - 0.5) < 1e-12
    assert abs(normal.json()["ppf"][0]) < 1e-12

    qmc = client.post("/quasi-monte-carlo", json={"function": "sum_squares", "dimensions": 2, "samples_power": 8})
    assert qmc.status_code == 200
    assert qmc.json()["samples"] == 256
    assert qmc.json()["absolute_error"] < 0.004

    samples = [
        math.sin(2 * math.pi * 2 * index / 100) + 0.5 * math.sin(2 * math.pi * 30 * index / 100)
        for index in range(200)
    ]
    filtered = client.post("/signal-filter", json={"samples": samples, "sample_rate": 100, "cutoff": 5, "order": 4})
    assert filtered.status_code == 200
    assert filtered.json()["rms_after"] < filtered.json()["rms_before"]

    discrete = client.post(
        "/state-space-discretize",
        json={"a": [[0]], "b": [[1]], "c": [[1]], "d": [[0]], "dt": 0.5, "method": "zoh"},
    )
    assert discrete.status_code == 200
    assert discrete.json()["a"] == [[1.0]]
    assert discrete.json()["b"] == [[0.5]]

    classifier = client.post(
        "/ml-classifier",
        json={
            "points": [[-2, -1], [-1, -2], [1, 2], [2, 1]],
            "labels": [0, 0, 1, 1],
            "query": [[0.5, 1.0], [-1.0, -0.5]],
        },
    )
    assert classifier.status_code == 200
    assert classifier.json()["predictions"] == [1, 0]
    assert classifier.json()["training_accuracy"] == 1


def test_time_series_spatial_tensor_and_special_functions():
    forecast = client.post("/time-series-forecast", json={"series": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], "lags": 1, "steps": 2, "trend": "ct"})
    assert forecast.status_code == 200
    assert abs(forecast.json()["forecast"][0] - 11) < 1e-9
    assert abs(forecast.json()["forecast"][1] - 12) < 1e-9
    assert forecast.json()["residual_norm"] < 1e-12

    triangulation = client.post(
        "/spatial-triangulation",
        json={"points": [[0, 0], [1, 0], [1, 1], [0, 1], [0.5, 0.5]]},
    )
    assert triangulation.status_code == 200
    assert triangulation.json()["simplex_count"] == 4
    assert abs(triangulation.json()["hull_measure"] - 1) < 1e-12

    tensor = client.post(
        "/tensor-contract",
        json={"equation": "ij,jk->ik", "operands": [[[1, 0], [0, 1]], [[1, 2], [3, 4]]]},
    )
    assert tensor.status_code == 200
    assert tensor.json()["result_shape"] == [2, 2]
    assert tensor.json()["result"] == [[1.0, 2.0], [3.0, 4.0]]

    special = client.post("/special-functions", json={"functions": ["gamma", "erf", "j0"], "x": [0, 5]})
    assert special.status_code == 200
    assert special.json()["values"]["gamma"][1] == 24
    assert special.json()["values"]["erf"][0] == 0
    assert special.json()["values"]["j0"][0] == 1


def test_ai_surrogates_transport_and_torch_capabilities():
    kmeans = client.post(
        "/cluster-kmeans",
        json={"points": [[-1, 0], [-1, 0.2], [1, 0], [1, -0.2]], "k": 2, "init_centers": [[-1, 0], [1, 0]]},
    )
    assert kmeans.status_code == 200
    centers = sorted(kmeans.json()["centers"], key=lambda row: row[0])
    assert abs(centers[0][0] + 1) < 1e-12
    assert abs(centers[0][1] - 0.1) < 1e-12
    assert abs(centers[1][0] - 1) < 1e-12
    assert abs(centers[1][1] + 0.1) < 1e-12

    svm = client.post(
        "/svm-margin-classifier",
        json={"x": [[-2, 0], [-1, 0], [1, 0], [2, 0]], "y": [-1, -1, 1, 1], "query": [[-0.5, 0], [0.5, 0], [0, 0]]},
    )
    assert svm.status_code == 200
    assert svm.json()["predictions"][:2] == [-1, 1]
    assert abs(svm.json()["decision_values"][2]) < 1e-12
    assert abs(svm.json()["margin_width"] - 2) < 1e-6

    gp = client.post(
        "/gaussian-process-surrogate",
        json={"x": [[0], [1], [2]], "y": [0, 1, 0], "query": [[1], [3]], "length_scale": 1, "alpha": 1e-10},
    )
    assert gp.status_code == 200
    assert abs(gp.json()["mean"][0] - 1) < 1e-8
    assert gp.json()["std"][0] < 1e-4
    assert gp.json()["std"][1] > 0.7

    conv = client.post(
        "/torch-conv2d",
        json={
            "image": [[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]]],
            "kernel": [[[[1, 0], [0, -1]]]],
        },
    )
    assert conv.status_code == 200
    assert conv.json()["output_shape"] == [1, 1, 2, 2]
    assert conv.json()["output"] == [[[[-4.0, -4.0], [-4.0, -4.0]]]]

    bayes = client.post(
        "/bayesian-linear-update",
        json={
            "prior_mean": [0, 0],
            "prior_cov": [[10, 0], [0, 10]],
            "x": [[1, 0], [1, 1], [1, 2]],
            "y": [1, 3, 5],
            "noise_variance": 1,
        },
    )
    assert bayes.status_code == 200
    assert abs(bayes.json()["posterior_mean"][0] - 1.01321586) < 1e-6
    assert abs(bayes.json()["posterior_mean"][1] - 1.95301028) < 1e-6
    assert max(bayes.json()["covariance_eigenvalues"]) < 1.1

    sinkhorn = client.post(
        "/optimal-transport-sinkhorn",
        json={"a": [0.5, 0.5], "b": [0.25, 0.75], "cost": [[0, 1], [1, 0]], "epsilon": 0.1, "tolerance": 1e-12},
    )
    assert sinkhorn.status_code == 200
    assert max(abs(actual - expected) for actual, expected in zip(sinkhorn.json()["row_sums"], [0.5, 0.5])) < 1e-9
    assert max(abs(actual - expected) for actual, expected in zip(sinkhorn.json()["col_sums"], [0.25, 0.75])) < 1e-9
    assert abs(sinkhorn.json()["transport_cost"] - 0.25) < 1e-6


def test_orbital_attitude_heat_beam_and_design_capabilities():
    kepler = client.post(
        "/kepler-propagate",
        json={"mu": 398600.4418, "a_km": 7000, "e": 0.01, "i_deg": 28.5, "raan_deg": 40, "argp_deg": 20, "nu_deg": 0, "dt_s": 600},
    )
    assert kepler.status_code == 200
    assert 6930 < kepler.json()["radius_km"] < 7070
    assert abs(kepler.json()["specific_energy"] - kepler.json()["expected_specific_energy"]) < 1e-10
    assert abs(kepler.json()["expected_specific_energy"] + 28.471460128571426) < 1e-12

    attitude = client.post(
        "/rigid-body-attitude",
        json={"euler_deg": [30, 20, 10], "sequence": "zyx", "dt_s": 10, "body_rate": [0.01, -0.02, 0.03]},
    )
    assert attitude.status_code == 200
    assert abs(attitude.json()["quaternion_norm"] - 1) < 1e-12
    assert abs(attitude.json()["determinant"] - 1) < 1e-12
    assert attitude.json()["orthogonality_error"] < 1e-12

    heat = client.post("/heat-equation-1d", json={"nx": 33, "alpha": 0.1, "length": 1, "dt": 0.01, "steps": 50, "initial": "sin_pi"})
    assert heat.status_code == 200
    assert abs(heat.json()["max_value"] - math.exp(-(math.pi**2) * 0.1 * 0.5)) < 5e-4
    assert heat.json()["boundary_values"] == [0.0, 0.0]

    beam = client.post(
        "/beam-deflection-euler",
        json={"beam": "simply_supported", "load": "uniform", "L": 2, "w": 1000, "E": 200000000000, "I": 0.000008},
    )
    assert beam.status_code == 200
    assert beam.json()["reaction_left"] == 1000
    assert beam.json()["reaction_right"] == 1000
    assert abs(beam.json()["midspan_deflection_m"] - 0.00013020833333333333) < 1e-15

    lhs = client.post("/latin-hypercube-design", json={"dimensions": 2, "samples": 4, "scramble": False, "seed": 7})
    assert lhs.status_code == 200
    assert lhs.json()["strata_ok"] is True
    assert lhs.json()["points"] == [[0.125, 0.875], [0.625, 0.375], [0.375, 0.625], [0.875, 0.125]]


def test_metrics_neighbors_covariance_bvp_and_matrix_action():
    nearest = client.post("/nearest-neighbors", json={"points": [[0, 0], [1, 0], [0, 2]], "query": [[0.9, 0.1]], "k": 2})
    assert nearest.status_code == 200
    assert nearest.json()["indices"] == [[1, 0]]
    assert abs(nearest.json()["distances"][0][0] - math.sqrt(0.02)) < 1e-12

    metrics = client.post(
        "/classification-metrics",
        json={"y_true": [0, 0, 1, 1], "y_score": [0.1, 0.4, 0.35, 0.8], "threshold": 0.5},
    )
    assert metrics.status_code == 200
    assert abs(metrics.json()["roc_auc"] - 0.75) < 1e-12
    assert metrics.json()["confusion_matrix"] == [[2, 0], [1, 1]]
    assert abs(metrics.json()["f1"][0] - 0.8) < 1e-12

    covariance = client.post(
        "/covariance-shrinkage",
        json={"samples": [[1, 2], [2, 1], [3, 4], [4, 3]], "method": "ledoit_wolf"},
    )
    assert covariance.status_code == 200
    assert abs(covariance.json()["shrinkage"] - (4 / 9)) < 1e-12
    assert covariance.json()["is_psd"] is True
    assert covariance.json()["eigenvalues"][0] > 0

    bvp = client.post(
        "/bvp-solve",
        json={"problem": "sin_dirichlet", "x0": 0, "x1": math.pi / 2, "ya": 0, "yb": 1, "nodes": 8},
    )
    assert bvp.status_code == 200
    assert bvp.json()["success"] is True
    midpoint = min(bvp.json()["sample"], key=lambda item: abs(item["x"] - math.pi / 4))
    assert abs(midpoint["y"] - math.sqrt(0.5)) < 0.01
    assert max(abs(value) for value in bvp.json()["boundary_residual"]) < 1e-8

    action = client.post("/matrix-exponential-action", json={"matrix": [[0, -1], [1, 0]], "vector": [1, 0], "t": math.pi / 2})
    assert action.status_code == 200
    assert abs(action.json()["action"][0]) < 1e-12
    assert abs(action.json()["action"][1] - 1) < 1e-12
    assert abs(action.json()["output_norm"] - action.json()["input_norm"]) < 1e-12


def test_modal_control_geodesy_alignment_assignment_nnls_and_unscented():
    modal = client.post("/modal-analysis", json={"mass": [[2, 0], [0, 1]], "stiffness": [[6, -2], [-2, 4]]})
    assert modal.status_code == 200
    assert all(abs(actual - expected) < 1e-12 for actual, expected in zip(modal.json()["eigenvalues"], [2, 5]))
    assert modal.json()["mass_orthogonality_error"] < 1e-12

    control = client.post(
        "/controllability-observability",
        json={"a": [[0, 1], [-2, -3]], "b": [[0], [1]], "c": [[1, 0]]},
    )
    assert control.status_code == 200
    assert control.json()["controllability_rank"] == 2
    assert control.json()["observability_rank"] == 2
    assert control.json()["is_controllable"] is True
    assert control.json()["is_observable"] is True

    ecef = client.post("/geodetic-ecef", json={"lat_deg": 0, "lon_deg": 0, "height_m": 0})
    assert ecef.status_code == 200
    assert abs(ecef.json()["ecef_m"][0] - 6378137) < 1e-6
    assert abs(ecef.json()["ecef_m"][1]) < 1e-9
    assert abs(ecef.json()["ecef_m"][2]) < 1e-9

    procrustes = client.post(
        "/procrustes-align",
        json={"source": [[0, 0], [1, 0], [0, 1]], "target": [[1, 1], [1, 2], [0, 1]], "allow_reflection": False},
    )
    assert procrustes.status_code == 200
    assert procrustes.json()["rmsd"] < 1e-12
    assert abs(procrustes.json()["determinant"] - 1) < 1e-12

    assignment = client.post("/linear-assignment", json={"cost": [[4, 1, 3], [2, 0, 5], [3, 2, 2]]})
    assert assignment.status_code == 200
    assert assignment.json()["row_indices"] == [0, 1, 2]
    assert assignment.json()["col_indices"] == [1, 0, 2]
    assert assignment.json()["total_cost"] == 5

    nnls = client.post("/nnls-fit", json={"a": [[1, 0], [0, 1], [1, 1]], "b": [1, 2, 3]})
    assert nnls.status_code == 200
    assert abs(nnls.json()["solution"][0] - 1) < 1e-12
    assert abs(nnls.json()["solution"][1] - 2) < 1e-12
    assert nnls.json()["residual_norm"] < 1e-12
    assert nnls.json()["all_nonnegative"] is True

    unscented = client.post("/unscented-transform", json={"mean": [2], "covariance": [[0.25]], "function": "square"})
    assert unscented.status_code == 200
    assert abs(unscented.json()["weights_mean_sum"] - 1) < 1e-12
    assert abs(unscented.json()["transformed_mean"][0] - 4.25) < 1e-12
    assert abs(unscented.json()["transformed_covariance"][0][0] - 4.125) < 1e-12


def test_dynamics_mpc_arx_particles_orbits_and_altaz():
    bode = client.post(
        "/frequency-response-bode",
        json={"a": [[0, 1], [-2, -3]], "b": [[0], [1]], "c": [[1, 0]], "d": [[0]], "w": [0.1, 1, 10]},
    )
    assert bode.status_code == 200
    assert abs(bode.json()["dc_gain"][0][0] - 0.5) < 1e-12
    assert abs(bode.json()["magnitude"][1][0][0] - 0.316227766016838) < 1e-12
    assert bode.json()["phase_rad"][1][0][0] < -1

    mpc = client.post(
        "/mpc-quadratic",
        json={
            "a": [[1, 1], [0, 1]],
            "b": [[0.5], [1]],
            "x0": [2, 0],
            "horizon": 8,
            "u_max": 1,
            "q_weight": 1,
            "r_weight": 0.1,
            "terminal_weight": 10,
        },
    )
    assert mpc.status_code == 200
    assert mpc.json()["status"] in {"optimal", "optimal_inaccurate"}
    assert mpc.json()["max_abs_control"] <= 1.000001
    assert mpc.json()["terminal_norm"] < 0.01 * mpc.json()["initial_norm"]

    arx = client.post(
        "/system-identification-arx",
        json={"y": [0, 2, 5, 8.5, 12.25], "u": [1, 2, 3, 4, 5], "na": 1, "nb": 1, "include_intercept": True},
    )
    assert arx.status_code == 200
    assert arx.json()["coefficient_names"] == ["intercept", "y_lag_1", "u_lag_1"]
    assert arx.json()["residual_norm"] < 1e-10
    assert abs(arx.json()["coefficients"][1] - 0.5) < 1e-10
    assert abs(arx.json()["coefficients"][2] - 2) < 1e-10

    particles = client.post(
        "/particle-filter-1d",
        json={"measurements": [1, 1, 1, 1], "particles": 512, "seed": 7, "process_std": 0.05, "measurement_std": 0.25},
    )
    assert particles.status_code == 200
    assert 0.8 < particles.json()["final_mean"] < 1.1
    assert abs(particles.json()["weight_sum"] - 1) < 1e-12
    assert particles.json()["effective_particles"] > 100

    nbody = client.post(
        "/nbody-propagate",
        json={"masses": [1, 0.001], "positions": [[0, 0], [1, 0]], "velocities": [[0, 0], [0, 1]], "t1": 1, "steps": 64},
    )
    assert nbody.status_code == 200
    assert nbody.json()["body_count"] == 2
    assert nbody.json()["momentum_drift"] < 1e-8
    assert nbody.json()["energy_drift"] < 1e-8

    hohmann = client.post("/hohmann-transfer", json={"r1_km": 6678, "r2_km": 42164, "mu": 398600.4418})
    assert hohmann.status_code == 200
    assert abs(hohmann.json()["total_delta_v_km_s"] - 3.8926077435913125) < 1e-12
    assert abs(hohmann.json()["time_of_flight_s"] - 18990.05183848129) < 1e-8

    altaz = client.post(
        "/site-altaz",
        json={"lat_deg": 51.5, "lon_deg": 0, "height_m": 0, "ra_deg": 37.95, "dec_deg": 89.26, "time": "2026-01-01T00:00:00"},
    )
    assert altaz.status_code == 200
    assert 50 < altaz.json()["altitude_deg"] < 53
    assert altaz.json()["azimuth_deg"] > 350


def test_ml_clustering_anomaly_kernel_and_signal_capabilities():
    dbscan = client.post("/dbscan-cluster", json={"points": [[0, 0], [0.1, 0], [5, 5]], "eps": 0.2, "min_samples": 2})
    assert dbscan.status_code == 200
    assert dbscan.json()["labels"] == [0, 0, -1]
    assert dbscan.json()["cluster_count"] == 1
    assert dbscan.json()["noise_count"] == 1

    gmm = client.post("/gaussian-mixture-fit", json={"points": [[-2], [-1.8], [2], [2.2]], "components": 2, "seed": 7})
    assert gmm.status_code == 200
    assert gmm.json()["converged"] is True
    means = sorted(row[0] for row in gmm.json()["means"])
    assert abs(means[0] + 1.9) < 1e-12
    assert abs(means[1] - 2.1) < 1e-12
    assert all(abs(weight - 0.5) < 1e-12 for weight in gmm.json()["weights"])

    isolation = client.post("/isolation-forest-anomaly", json={"points": [[0], [0.1], [-0.1], [10]], "contamination": 0.25, "seed": 7})
    assert isolation.status_code == 200
    assert isolation.json()["most_anomalous_index"] == 3
    assert isolation.json()["predictions"][3] == -1

    kpca = client.post(
        "/kernel-pca-embed",
        json={"points": [[1, 0], [0, 1], [-1, 0], [0, -1]], "kernel": "rbf", "components": 2, "gamma": 1},
    )
    assert kpca.status_code == 200
    assert len(kpca.json()["embedding"]) == 4
    assert len(kpca.json()["embedding"][0]) == 2
    assert max(abs(value) for value in kpca.json()["component_means"]) < 1e-12

    samples = [0, 1, 0, -1, 0, 1, 0, -1]
    coherence = client.post("/spectral-coherence", json={"x": samples, "y": samples, "fs": 8, "nperseg": 8})
    assert coherence.status_code == 200
    assert abs(coherence.json()["max_coherence"] - 1) < 1e-12
    assert any(value is None for value in coherence.json()["coherence"])

    hilbert = client.post("/hilbert-envelope", json={"samples": samples, "fs": 8})
    assert hilbert.status_code == 200
    assert abs(hilbert.json()["mean_envelope"] - 1) < 1e-12
    assert abs(hilbert.json()["min_envelope"] - 1) < 1e-12
    assert abs(hilbert.json()["max_envelope"] - 1) < 1e-12


def test_orbital_control_pde_graph_and_topology_next_wave():
    lambert = client.post(
        "/lambert-transfer",
        json={"mu": 398600.4418, "r1_km": [7000, 0, 0], "r2_km": [0, 7000, 0], "tof_s": 1200},
    )
    assert lambert.status_code == 200
    assert lambert.json()["success"] is True
    assert lambert.json()["position_residual_km"] < 1e-3

    ground = client.post("/ground-track-geodetic", json={"a_km": 6778, "e": 0, "i_deg": 51.6, "epochs_s": [0, 600]})
    assert ground.status_code == 200
    assert ground.json()["point_count"] == 2
    assert all(-90 <= point["lat_deg"] <= 90 for point in ground.json()["track"])
    assert all(-180 <= point["lon_deg"] <= 180 for point in ground.json()["track"])
    assert abs(ground.json()["radius_min_km"] - 6778) < 1e-9
    assert abs(ground.json()["radius_max_km"] - 6778) < 1e-9

    eclipse = client.post("/eclipse-geometry", json={"sat_eci_km": [-7000, 0, 0], "sun_eci_km": [149597870, 0, 0]})
    assert eclipse.status_code == 200
    assert eclipse.json()["state"] == "umbra"
    assert eclipse.json()["in_umbra"] is True

    pid = client.post("/pid-step-response", json={"num": [1], "den": [1, 2, 1], "kp": 2, "ki": 1, "kd": 0})
    assert pid.status_code == 200
    assert abs(pid.json()["final_value"] - 1) < 0.01
    assert pid.json()["overshoot_ratio"] < 0.1

    lyapunov = client.post("/lyapunov-solve", json={"a": [[-1, 0], [0, -2]], "q": [[1, 0], [0, 1]]})
    assert lyapunov.status_code == 200
    assert lyapunov.json()["residual_norm"] < 1e-12
    assert lyapunov.json()["is_psd"] is True
    assert lyapunov.json()["p"] == [[0.5, 0.0], [0.0, 0.25]]

    wave = client.post("/wave-equation-1d", json={"nx": 33, "c": 1, "dt": 0.002, "steps": 100, "initial": "sin_pi"})
    assert wave.status_code == 200
    assert wave.json()["boundary_values"] == [0.0, 0.0]
    assert wave.json()["cfl"] < 1
    assert wave.json()["energy_drift"] < 0.02

    flow = client.post(
        "/max-flow-min-cut",
        json={
            "edges": [
                {"source": "s", "target": "a", "capacity": 3},
                {"source": "s", "target": "b", "capacity": 2},
                {"source": "a", "target": "t", "capacity": 2},
                {"source": "b", "target": "t", "capacity": 4},
            ],
            "source": "s",
            "sink": "t",
        },
    )
    assert flow.status_code == 200
    assert flow.json()["max_flow"] == 4
    assert flow.json()["min_cut"] == 4
    assert flow.json()["flow_equals_cut"] is True

    community = client.post(
        "/graph-community-louvain",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 3},
                {"source": "c", "target": "d", "weight": 3},
                {"source": "b", "target": "c", "weight": 0.1},
            ]
        },
    )
    assert community.status_code == 200
    assert community.json()["communities"] == [["a", "b"], ["c", "d"]]

    h0 = client.post("/persistent-homology-h0", json={"points": [[0, 0], [0, 1], [5, 5]]})
    assert h0.status_code == 200
    assert h0.json()["point_count"] == 3
    assert h0.json()["finite_deaths"] == [1.0, math.sqrt(41)]
    assert h0.json()["infinite_components"] == 1


def test_sparse_ml_inference_sampling_and_psd_next_wave():
    lasso = client.post("/lasso-regression", json={"x": [[0, 0], [1, 0], [2, 0], [3, 0]], "y": [0, 1, 2, 3], "alpha": 0.01})
    assert lasso.status_code == 200
    assert lasso.json()["coefficients"][1] == 0
    assert lasso.json()["coefficients"][0] > 0.98
    assert lasso.json()["nonzero_count"] == 1

    importance = client.post("/permutation-importance", json={"x": [[0, 0], [0, 1], [2, 0], [2, 1]], "y": [0, 0, 1, 1]})
    assert importance.status_code == 200
    assert importance.json()["training_accuracy"] == 1
    assert importance.json()["ranking"][0] == 0
    assert importance.json()["importances_mean"][0] > importance.json()["importances_mean"][1]

    tsne = client.post("/tsne-embed", json={"points": [[0, 0], [0, 1], [8, 8], [8, 9]], "perplexity": 2})
    assert tsne.status_code == 200
    assert tsne.json()["embedding_sample"]["shape"] == [4, 2]
    assert tsne.json()["kl_divergence"] >= 0

    bayes = client.post("/bayesian-network-inference", json={"edges": [["A", "B"]], "query": "B", "evidence": {"A": 1}})
    assert bayes.status_code == 200
    assert abs(sum(bayes.json()["posterior"]) - 1) < 1e-12
    assert bayes.json()["posterior"][1] == 0.9

    mcmc = client.post("/mcmc-metropolis", json={"target": "normal", "mean": 2, "std": 1, "steps": 2000, "seed": 7})
    assert mcmc.status_code == 200
    assert 0.4 < mcmc.json()["acceptance_rate"] < 0.9
    assert abs(mcmc.json()["sample_mean"] - 2) < 0.2
    assert 0.7 < mcmc.json()["sample_std"] < 1.3

    welch = client.post("/welch-psd", json={"samples": [0, 1, 0, -1, 0, 1, 0, -1], "sample_rate": 8})
    assert welch.status_code == 200
    assert welch.json()["peak_frequency"] == 2
    assert welch.json()["peak_power"] > 0
    assert all(value >= 0 for value in welch.json()["psd"])


def test_decomposition_classification_density_and_statistical_inference_wave():
    pca = client.post("/pca-decompose", json={"x": [[-1, 0], [0, 0], [1, 0]], "components": 1})
    assert pca.status_code == 200
    assert pca.json()["explained_variance_ratio"] == [1.0]
    assert abs(abs(pca.json()["components"][0][0]) - 1) < 1e-12
    assert abs(pca.json()["components"][0][1]) < 1e-12

    nmf = client.post("/nmf-factorization", json={"matrix": [[1, 1], [1, 1]], "rank": 1, "iterations": 1000, "seed": 7})
    assert nmf.status_code == 200
    assert nmf.json()["reconstruction_error"] < 1e-12

    cca = client.post("/cca-analysis", json={"x": [[0], [1], [2], [3]], "y": [[0], [2], [4], [6]], "components": 1})
    assert cca.status_code == 200
    assert abs(cca.json()["canonical_correlations"][0] - 1) < 1e-12

    logistic = client.post(
        "/logistic-regression-fit",
        json={"x": [[-2], [-1], [1], [2]], "y": [0, 0, 1, 1], "query": [[-1.5], [1.5]], "c": 10},
    )
    assert logistic.status_code == 200
    assert logistic.json()["predictions"] == [0, 1]
    assert logistic.json()["training_accuracy"] == 1

    forest = client.post(
        "/random-forest-classifier",
        json={"x": [[-2], [-1], [1], [2]], "y": [0, 0, 1, 1], "query": [[-1.5], [1.5]], "trees": 20, "seed": 7},
    )
    assert forest.status_code == 200
    assert forest.json()["predictions"] == [0, 1]
    assert forest.json()["training_accuracy"] == 1
    assert forest.json()["feature_importances"] == [1.0]

    kde = client.post("/gaussian-kde-density", json={"samples": [[-1], [0], [1]], "points": [[0]]})
    assert kde.status_code == 200
    assert abs(kde.json()["density"][0] - 0.31815622092640145) < 1e-12
    assert kde.json()["max_density"] == kde.json()["density"][0]

    ttest = client.post("/hypothesis-test", json={"test": "ttest_1samp", "sample": [1, 2, 3], "popmean": 2})
    assert ttest.status_code == 200
    assert abs(ttest.json()["statistic"]) < 1e-12
    assert abs(ttest.json()["pvalue"] - 1) < 1e-12

    bootstrap = client.post("/bootstrap-ci", json={"sample": [1, 2, 3, 4], "statistic": "mean", "resamples": 500, "seed": 7})
    assert bootstrap.status_code == 200
    assert bootstrap.json()["estimate"] == 2.5
    assert bootstrap.json()["lower"] < bootstrap.json()["estimate"] < bootstrap.json()["upper"]

    anova = client.post("/anova-oneway", json={"groups": [[1, 2, 3], [2, 3, 4], [8, 9, 10]]})
    assert anova.status_code == 200
    assert anova.json()["f_statistic"] == 43
    assert anova.json()["pvalue"] < 0.001
    assert anova.json()["reject_5pct"] is True


def test_signal_geometry_and_control_design_wave():
    samples = [0, 1, 0, -1, 0, 1, 0, -1]
    stft = client.post("/stft-spectrogram", json={"samples": samples, "sample_rate": 8, "nperseg": 8})
    assert stft.status_code == 200
    assert stft.json()["peak_frequency"] == 2
    assert stft.json()["magnitude_sample"]["shape"] == [5, 3]

    correlation = client.post("/cross-correlation", json={"x": [0, 1, 0], "y": [0, 1, 0]})
    assert correlation.status_code == 200
    assert correlation.json()["peak_lag"] == 0
    assert correlation.json()["peak_value"] == 1

    peaks = client.post("/peak-detection", json={"samples": [0, 1, 0, 2, 0], "height": 0.5})
    assert peaks.status_code == 200
    assert peaks.json()["peaks"] == [1, 3]
    assert peaks.json()["peak_count"] == 2

    hull = client.post("/convex-hull", json={"points": [[0, 0], [1, 0], [1, 1], [0, 1], [0.5, 0.5]]})
    assert hull.status_code == 200
    assert abs(hull.json()["volume"] - 1) < 1e-12
    assert abs(hull.json()["area"] - 4) < 1e-12

    voronoi = client.post("/voronoi-diagram", json={"points": [[0, 0], [1, 0], [1, 1], [0, 1]]})
    assert voronoi.status_code == 200
    assert voronoi.json()["vertex_count"] == 1
    assert voronoi.json()["finite_vertex_centroid"] == [0.5, 0.5]

    poles = client.post("/pole-placement", json={"a": [[0, 1], [-2, -3]], "b": [[0], [1]], "poles": [-2, -3]})
    assert poles.status_code == 200
    assert poles.json()["residual_norm"] < 1e-12
    assert sorted(round(item["real"], 8) for item in poles.json()["computed_poles"]) == [-3.0, -2.0]

    care = client.post(
        "/riccati-solve",
        json={"a": [[0, 1], [-2, -3]], "b": [[0], [1]], "q": [[1, 0], [0, 1]], "r": [[1]]},
    )
    assert care.status_code == 200
    assert care.json()["residual_norm"] < 1e-12
    assert care.json()["is_psd"] is True
    assert all(item["real"] < 0 for item in care.json()["closed_loop_eigenvalues"])


def test_robust_survival_copula_ica_and_sdp_wave():
    quantile = client.post("/quantile-regression", json={"x": [[0], [1], [2], [3]], "y": [1, 3, 5, 7], "quantile": 0.5})
    assert quantile.status_code == 200
    assert abs(quantile.json()["coefficients"][0] - 1) < 1e-10
    assert abs(quantile.json()["coefficients"][1] - 2) < 1e-12
    assert quantile.json()["pinball_loss"] < 1e-12

    stl = client.post("/stl-decompose", json={"series": [10, 12, 10, 12, 11, 13, 11, 13], "period": 2})
    assert stl.status_code == 200
    assert stl.json()["reconstruction_error"] < 1e-12

    survival = client.post("/kaplan-meier-survival", json={"durations": [1, 2, 3], "events": [1, 0, 1]})
    assert survival.status_code == 200
    values = [item["survival"] for item in survival.json()["timeline"]]
    assert values == sorted(values, reverse=True)
    assert survival.json()["survival_at_last_event"] == 0

    copula = client.post("/gaussian-copula-fit", json={"samples": [[0.1, 0.2], [0.4, 0.5], [0.9, 0.8], [0.7, 0.6]]})
    assert copula.status_code == 200
    matrix = copula.json()["correlation"]
    assert abs(matrix[0][0] - 1) < 1e-12
    assert abs(matrix[1][1] - 1) < 1e-12
    assert abs(matrix[0][1] - matrix[1][0]) < 1e-12
    assert copula.json()["min_eigenvalue"] >= -1e-9

    ica = client.post("/ica-unmix", json={"samples": [[0, 0], [1, 2], [2, 1], [-1, -2], [-2, -1]], "components": 2})
    assert ica.status_code == 200
    assert ica.json()["sources_sample"]["shape"] == [5, 2]
    assert ica.json()["max_abs_offdiag_covariance"] < 1e-10

    sdp = client.post("/nearest-correlation-sdp", json={"matrix": [[1, 1.2], [1.2, 1]]})
    assert sdp.status_code == 200
    assert sdp.json()["status"] in {"optimal", "optimal_inaccurate"}
    assert max(abs(value - 1) for value in sdp.json()["diag"]) < 1e-9
    assert sdp.json()["min_eigenvalue"] >= -1e-6


def test_routing_scheduling_flow_finance_risk_pde_sensitivity_and_global_opt_wave():
    tsp = client.post(
        "/tsp-route-ortools",
        json={"distance": [[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]], "start": 0},
    )
    assert tsp.status_code == 200
    assert tsp.json()["total_cost"] == 4
    assert sorted(tsp.json()["route"][:-1]) == [0, 1, 2, 3]
    assert tsp.json()["route"][0] == tsp.json()["route"][-1] == 0
    assert tsp.json()["visited_once"] is True

    job = client.post("/job-shop-schedule", json={"jobs": [[[0, 3], [1, 2]], [[1, 2], [0, 1]]]})
    assert job.status_code == 200
    assert job.json()["status"] == "OPTIMAL"
    assert job.json()["makespan"] == 5
    assert job.json()["operation_count"] == 4
    assert job.json()["schedule_truncated"] is False

    flow = client.post(
        "/min-cost-flow",
        json={
            "supplies": {"s": 2, "a": 0, "t": -2},
            "edges": [
                {"source": "s", "target": "a", "capacity": 2, "cost": 1},
                {"source": "a", "target": "t", "capacity": 2, "cost": 2},
                {"source": "s", "target": "t", "capacity": 2, "cost": 5},
            ],
        },
    )
    assert flow.status_code == 200
    assert flow.json()["total_cost"] == 6
    assert flow.json()["balance_residual"] == 0
    assert flow.json()["flow_sample"]["nonzero_count"] == 2

    cells = client.post(
        "/voronoi-cell-areas",
        json={"points": [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]], "bbox": [0, 0, 1, 1]},
    )
    assert cells.status_code == 200
    assert abs(cells.json()["total_area"] - 1) < 1e-12
    assert all(abs(cell["area"] - 0.25) < 1e-12 for cell in cells.json()["cells"])

    greeks = client.post("/black-scholes-greeks", json={"spot": 100, "strike": 100, "rate": 0.05, "vol": 0.2, "time": 1})
    assert greeks.status_code == 200
    assert abs(greeks.json()["put_call_parity_residual"]) < 1e-12
    assert greeks.json()["gamma"] > 0
    assert greeks.json()["vega"] > 0

    cvar = client.post("/cvar-risk", json={"losses": [0, 1, 2, 10], "alpha": 0.75})
    assert cvar.status_code == 200
    assert cvar.json()["var"] == 2
    assert cvar.json()["cvar"] == 6
    assert cvar.json()["cvar_ge_var"] is True

    reaction = client.post("/reaction-diffusion-1d", json={"nx": 21, "diffusion": 0.01, "reaction": 1, "t1": 0.1, "initial": "pulse"})
    assert reaction.status_code == 200
    assert reaction.json()["finite"] is True
    assert reaction.json()["boundary_values"] == [0.0, 0.0]
    assert 0 < reaction.json()["max_value"] < 2

    sobol = client.post("/sobol-sensitivity", json={"function": "linear_1_2", "bounds": [[0, 1], [0, 1]], "samples_power": 8})
    assert sobol.status_code == 200
    assert sobol.json()["dimensions"] == 2
    assert sobol.json()["normalized_first_order"][1] > sobol.json()["normalized_first_order"][0]
    assert abs(sum(sobol.json()["normalized_first_order"]) - 1) < 1e-12

    ishigami = client.post(
        "/sobol-sensitivity",
        json={"function": "ishigami", "bounds": [[-math.pi, math.pi], [-math.pi, math.pi], [-math.pi, math.pi]], "samples_power": 6},
    )
    assert ishigami.status_code == 200
    assert ishigami.json()["dimensions"] == 3
    assert len(ishigami.json()["normalized_first_order"]) == 3

    bad_ishigami = client.post("/sobol-sensitivity", json={"function": "ishigami", "bounds": [[-1, 1], [-1, 1]], "samples_power": 4})
    assert bad_ishigami.status_code == 400

    optimum = client.post("/global-optimization", json={"function": "rastrigin", "bounds": [[-5.12, 5.12], [-5.12, 5.12]], "seed": 7})
    assert optimum.status_code == 200
    assert optimum.json()["success"] is True
    assert optimum.json()["best_value"] < 1e-8
    assert max(abs(value) for value in optimum.json()["best_x"]) < 1e-5
    assert optimum.json()["elapsed_seconds"] >= 0

    high_dim = client.post(
        "/global-optimization",
        json={"function": "sphere", "bounds": [[-1, 1]] * 5, "max_iterations": 10, "time_limit_seconds": 1, "seed": 7},
    )
    assert high_dim.status_code == 200
    assert math.isfinite(high_dim.json()["best_value"])
    assert len(high_dim.json()["best_x"]) == 5


def test_sequence_spectral_and_smoothing_wave():
    viterbi = client.post(
        "/viterbi-decode",
        json={
            "transition": [[0.9, 0.1], [0.2, 0.8]],
            "emission": [[0.8, 0.2], [0.1, 0.9]],
            "observations": [0, 0, 1, 1],
            "start": [0.7, 0.3],
        },
    )
    assert viterbi.status_code == 200
    assert viterbi.json()["path"] == [0, 0, 1, 1]
    assert viterbi.json()["observation_count"] == 4

    smoother = client.post("/kalman-rts-smoother-1d", json={"measurements": [0, 1, 2, 3], "initial_velocity": 1, "process_variance": 0.001})
    assert smoother.status_code == 200
    assert abs(smoother.json()["smoothed_final"]["position"] - smoother.json()["filtered_final"]["position"]) < 1e-12
    assert smoother.json()["smoothed_residual_norm"] <= smoother.json()["filtered_residual_norm"] + 1e-9

    dtw = client.post("/dynamic-time-warping", json={"x": [0, 1, 2, 3], "y": [0, 1, 1, 2, 3]})
    assert dtw.status_code == 200
    assert dtw.json()["distance"] == 0
    assert dtw.json()["path_length"] >= 4

    cheb = client.post("/chebyshev-approximation", json={"function": "sin", "degree": 9, "domain": [-1, 1], "samples": 129})
    assert cheb.status_code == 200
    assert cheb.json()["max_abs_error"] < 1e-8

    spectral = client.post("/spectral-differentiation", json={"function": "exp", "nodes": 17})
    assert spectral.status_code == 200
    assert spectral.json()["max_abs_error"] < 1e-8

    fourier = client.post("/fourier-series", json={"function": "sin_plus_cos", "harmonics": 3, "samples": 1024})
    assert fourier.status_code == 200
    assert abs(fourier.json()["a"][0] - 1) < 1e-12
    assert abs(fourier.json()["b"][0] - 1) < 1e-12
    assert max(abs(value) for value in fourier.json()["a"][1:] + fourier.json()["b"][1:]) < 1e-12


def test_robust_causal_graph_geometry_and_control_wave():
    x = [[0], [1], [2], [3], [4], [5]]
    y = [1, 3, 5, 7, 9, 100]
    huber = client.post("/robust-regression-huber", json={"x": x, "y": y})
    assert huber.status_code == 200
    assert abs(huber.json()["coefficients"][0] - 2) < 0.5
    assert huber.json()["outlier_count"] >= 1

    theil = client.post("/theil-sen-regression", json={"x": x, "y": y, "seed": 7})
    assert theil.status_code == 200
    assert abs(theil.json()["coefficients"][0] - 2) < 0.5

    psm = client.post(
        "/propensity-score-matching",
        json={
            "treatment": [0, 0, 0, 0, 1, 1, 1, 1],
            "outcome": [0, 1, 2, 3, 2, 3, 4, 5],
            "covariates": [[0], [1], [2], [3], [0.2], [1.2], [2.2], [3.2]],
        },
    )
    assert psm.status_code == 200
    assert abs(psm.json()["att"] - 2) < 1e-9

    did = client.post("/difference-in-differences", json={"treated_pre": [1, 2], "treated_post": [5, 6], "control_pre": [1, 1], "control_post": [2, 2]})
    assert did.status_code == 200
    assert did.json()["effect"] == 3

    tsls = client.post(
        "/two-stage-least-squares",
        json={"y": [1, 3, 5, 7, 9], "x_endog": [0, 1, 2, 3, 4], "instruments": [[0], [1], [2], [3], [4]]},
    )
    assert tsls.status_code == 200
    assert abs(tsls.json()["coefficients"][1] - 2) < 1e-12
    assert abs(tsls.json()["first_stage_r2"] - 1) < 1e-12

    partition = client.post(
        "/spectral-graph-partition",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 3},
                {"source": "c", "target": "d", "weight": 3},
                {"source": "b", "target": "c", "weight": 0.1},
            ]
        },
    )
    assert partition.status_code == 200
    assert partition.json()["algebraic_connectivity"] > 0
    assert abs(partition.json()["cut_weight"] - 0.1) < 1e-12

    completion = client.post(
        "/matrix-completion-low-rank",
        json={
            "rows": 2,
            "cols": 2,
            "rank": 1,
            "iterations": 20,
            "observations": [
                {"row": 0, "col": 0, "value": 1},
                {"row": 0, "col": 1, "value": 2},
                {"row": 1, "col": 0, "value": 2},
                {"row": 1, "col": 1, "value": 4},
            ],
        },
    )
    assert completion.status_code == 200
    assert completion.json()["observed_rmse"] < 1e-3
    assert abs(completion.json()["matrix"][1][1] - 4) < 1e-2

    bracket = client.post("/lie-bracket-2d", json={"f": "rotation", "g": "constant_x", "point": [1, 2]})
    assert bracket.status_code == 200
    assert max(abs(actual - expected) for actual, expected in zip(bracket.json()["bracket"], [0, -1])) < 1e-6

    dare = client.post("/discrete-riccati-solve", json={"a": [[1, 1], [0, 1]], "b": [[0], [1]], "q": [[1, 0], [0, 1]], "r": [[1]]})
    assert dare.status_code == 200
    assert dare.json()["residual_norm"] < 1e-10
    assert dare.json()["is_psd"] is True
    assert all(abs(item["real"]) < 1 for item in dare.json()["closed_loop_eigenvalues"])


def test_autodiff_ntk_sensitivity_and_nonlinear_estimation_wave():
    autodiff = client.post("/autodiff-jvp-vjp", json={"function": "square_sum", "point": [2, 3], "direction": [1, 1]})
    assert autodiff.status_code == 200
    assert abs(autodiff.json()["value"]["values"][0] - 13) < 1e-6
    assert abs(autodiff.json()["jvp"]["values"][0] - 10) < 1e-5
    assert max(abs(actual - expected) for actual, expected in zip(autodiff.json()["vjp"]["values"], [4, 6])) < 1e-5

    ntk = client.post("/neural-tangent-kernel", json={"samples": [[0, 0], [1, 0], [0, 1]], "hidden_units": 8, "seed": 3})
    assert ntk.status_code == 200
    assert ntk.json()["symmetry_error"] < 1e-10
    assert ntk.json()["min_eigenvalue"] > -1e-8

    sensitivity = client.post("/ode-parameter-sensitivity", json={"model": "exponential", "parameter": 0.5, "initial": 1, "t1": 2, "steps": 32})
    assert sensitivity.status_code == 200
    assert sensitivity.json()["analytic_error"] < 1e-7

    ekf = client.post("/extended-kalman-filter", json={"measurements": [1, 4, 9], "initial_state": 0.9, "measurement_variance": 0.001})
    assert ekf.status_code == 200
    assert abs(ekf.json()["final_state"] - 3) < 0.05
    assert ekf.json()["final_variance"] < 1


def test_space_modes_conic_and_sparse_numerics_wave():
    cw = client.post("/relative-orbit-cw", json={"state0": [0, 0, 0, 0, 0, 0], "t1": 7200, "steps": 8})
    assert cw.status_code == 200
    assert max(abs(value) for value in cw.json()["final_state"]) < 1e-12

    wahba = client.post(
        "/wahba-attitude-determination",
        json={
            "reference_vectors": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            "body_vectors": [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
        },
    )
    assert wahba.status_code == 200
    assert wahba.json()["rms_residual"] < 1e-12
    assert abs(wahba.json()["determinant"] - 1) < 1e-12

    dmd = client.post("/dmd-modes", json={"snapshots": [[1], [2], [4], [8], [16]], "rank": 1})
    assert dmd.status_code == 200
    assert abs(dmd.json()["eigenvalues"][0]["real"] - 2) < 1e-12
    assert abs(dmd.json()["eigenvalues"][0]["imag"]) < 1e-12

    socp = client.post("/second-order-cone-program", json={"objective": [-1, 0], "norm_bound": 2})
    assert socp.status_code == 200
    assert abs(socp.json()["solution"][0] - 2) < 1e-5
    assert socp.json()["norm"] <= 2 + 1e-6

    gmres = client.post("/gmres-solve", json={"matrix": [[4, 0], [0, 2]], "vector": [8, 6], "rtol": 1e-10})
    assert gmres.status_code == 200
    assert gmres.json()["converged"] is True
    assert gmres.json()["residual_norm"] < 1e-9
    assert max(abs(actual - expected) for actual, expected in zip(gmres.json()["solution"], [2, 3])) < 1e-9

    matrix_sqrt = client.post("/matrix-functions", json={"matrix": [[4, 0], [0, 9]], "function": "sqrt"})
    assert matrix_sqrt.status_code == 200
    assert matrix_sqrt.json()["reconstruction_error"] < 1e-10
    assert abs(matrix_sqrt.json()["result_real"][0][0] - 2) < 1e-12
    assert abs(matrix_sqrt.json()["result_real"][1][1] - 3) < 1e-12


def test_signal_causal_multiple_testing_and_model_reduction_wave():
    samples = [math.sin(2 * math.pi * 8 * index / 128) for index in range(128)]
    multitaper = client.post("/multitaper-psd", json={"samples": samples, "sample_rate": 128, "time_bandwidth": 3, "tapers": 4})
    assert multitaper.status_code == 200
    assert abs(multitaper.json()["peak_frequency"] - 8) <= 1

    cusum = client.post("/change-point-cusum", json={"series": [0] * 50 + [1] * 50, "min_segment": 5})
    assert cusum.status_code == 200
    assert abs(cusum.json()["change_index"] - 50) <= 1

    fdr = client.post("/multiple-testing-fdr", json={"p_values": [0.001, 0.01, 0.2, 0.9], "alpha": 0.05})
    assert fdr.status_code == 200
    assert fdr.json()["reject_count"] == 2
    assert fdr.json()["reject"][:2] == [True, True]

    aipw = client.post(
        "/causal-ate-aipw",
        json={
            "treatment": [0, 0, 0, 1, 1, 1],
            "outcome": [0, 1, 2, 2, 3, 4],
            "covariates": [[0], [1], [2], [0], [1], [2]],
        },
    )
    assert aipw.status_code == 200
    assert abs(aipw.json()["ate"] - 2) < 1e-9

    hsv = client.post("/hankel-singular-values", json={"a": [[-1]], "b": [[1]], "c": [[1]]})
    assert hsv.status_code == 200
    assert abs(hsv.json()["hankel_singular_values"][0] - 0.5) < 1e-12
    assert hsv.json()["gramian_psd"] is True


def test_sparse_graphical_bayesopt_and_compressed_sensing_wave():
    samples = [[-3, 0], [-2, 1], [-1, -1], [0, 0], [1, 1], [2, -1], [3, 0], [4, 1]]
    glasso = client.post("/graphical-lasso-precision", json={"samples": samples, "alpha": 0.1})
    assert glasso.status_code == 200
    assert glasso.json()["precision_psd"] is True
    assert glasso.json()["dimensions"] == 2

    lsmr = client.post("/sparse-lsmr-least-squares", json={"matrix": [[1, 0], [0, 1], [1, 1]], "vector": [1, 2, 3]})
    assert lsmr.status_code == 200
    assert lsmr.json()["residual_norm"] < 1e-10
    assert max(abs(actual - expected) for actual, expected in zip(lsmr.json()["solution"], [1, 2])) < 1e-8

    acquisition = client.post(
        "/bayesian-optimization-acquisition",
        json={
            "observed_x": [[-1], [0], [1]],
            "observed_y": [0, 1, 0],
            "candidates": [[0], [0.5], [2]],
            "kind": "upper_confidence_bound",
            "kappa": 0,
        },
    )
    assert acquisition.status_code == 200
    assert acquisition.json()["best_candidate"] == [0]

    dictionary = [[1, 0], [0, 1]]
    observation = [3, 0]
    basis = client.post("/basis-pursuit-l1", json={"dictionary": dictionary, "observation": observation, "tolerance": 1e-7})
    assert basis.status_code == 200
    assert basis.json()["residual_norm"] < 1e-6
    assert basis.json()["nonzero_count"] <= 1

    omp = client.post("/orthogonal-matching-pursuit", json={"dictionary": dictionary, "observation": [0, 4], "nonzero_count": 1})
    assert omp.status_code == 200
    assert omp.json()["support"] == [1]
    assert omp.json()["residual_norm"] < 1e-10


def test_randomized_manifold_bayesian_mixture_and_quadrature_wave():
    svd = client.post("/randomized-svd", json={"matrix": [[1, 0], [0, 2], [0, 0]], "components": 2, "seed": 3})
    assert svd.status_code == 200
    assert svd.json()["relative_error"] < 1e-12
    assert abs(svd.json()["singular_values"][0] - 2) < 1e-12
    assert abs(svd.json()["singular_values"][1] - 1) < 1e-12

    points = [[math.cos(theta), math.sin(theta)] for theta in [0, 0.5, 1.0, 1.5, 2.0, 2.5]]
    isomap = client.post("/isomap-embedding", json={"points": points, "neighbors": 2, "components": 1})
    assert isomap.status_code == 200
    assert isomap.json()["components"] == 1
    assert len(isomap.json()["embedding"]) == 6

    mixture_samples = [[-2], [-2.1], [-1.9], [2], [2.1], [1.9]]
    mixture = client.post("/bayesian-gaussian-mixture", json={"samples": mixture_samples, "components": 4, "seed": 4})
    assert mixture.status_code == 200
    assert mixture.json()["converged"] is True
    assert mixture.json()["active_components"] >= 2

    legendre = client.post("/gaussian-quadrature", json={"rule": "legendre", "order": 4})
    assert legendre.status_code == 200
    assert abs(legendre.json()["weight_sum"] - 2) < 1e-12

    hermite = client.post("/gaussian-quadrature", json={"rule": "hermite", "order": 5})
    assert hermite.status_code == 200
    assert abs(hermite.json()["weight_sum"] - math.sqrt(math.pi)) < 1e-12


def test_stochastic_gp_nonlinear_control_orbit_and_ukf_wave():
    sde = client.post(
        "/stochastic-differential-equation",
        json={"model": "geometric_brownian", "x0": 1, "drift": 0, "volatility": 0, "steps": 8, "paths": 4, "seed": 1},
    )
    assert sde.status_code == 200
    assert abs(sde.json()["final_mean"] - 1) < 1e-12
    assert abs(sde.json()["final_variance"]) < 1e-12

    gpc = client.post(
        "/gaussian-process-classifier",
        json={"x": [[-2], [-1], [1], [2]], "y": [0, 0, 1, 1], "predict": [[-2], [2]]},
    )
    assert gpc.status_code == 200
    assert gpc.json()["predictions"] == [0, 1]
    assert max(abs(total - 1) for total in gpc.json()["row_probability_sums"]) < 1e-12

    mpc = client.post("/nonlinear-mpc-casadi", json={"x0": 1, "target": 0, "horizon": 4, "dt": 0.1, "u_bound": 2})
    assert mpc.status_code == 200
    assert mpc.json()["max_dynamics_residual"] < 1e-9
    assert abs(mpc.json()["terminal_state"]) < 1
    assert mpc.json()["max_abs_control"] <= 2 + 1e-9

    j2 = client.post("/j2-orbit-precession", json={"j2": 0})
    assert j2.status_code == 200
    assert abs(j2.json()["raan_rate_rad_s"]) < 1e-18
    assert abs(j2.json()["arg_perigee_rate_rad_s"]) < 1e-18

    ukf = client.post("/unscented-kalman-filter", json={"measurements": [1, 4, 9], "initial_state": 0.9, "measurement_variance": 0.001})
    assert ukf.status_code == 200
    assert abs(ukf.json()["final_state"] - 3) < 0.1
    assert ukf.json()["covariance_psd"] is True


def test_structural_extreme_trust_region_and_ot_barycenter_wave():
    truss = client.post(
        "/truss-static-analysis",
        json={
            "nodes": [[0, 0], [1, 0]],
            "elements": [{"node_i": 0, "node_j": 1, "area": 1, "young_modulus": 1000}],
            "fixed_dofs": [0, 1, 3],
            "loads": [0, 0, 1000, 0],
        },
    )
    assert truss.status_code == 200
    assert truss.json()["stiffness_symmetric"] is True
    assert truss.json()["residual_norm"] < 1e-9
    assert abs(truss.json()["displacements"][2] - 1) < 1e-12

    extreme = client.post("/extreme-value-fit", json={"samples": [1, 2, 3, 4, 5, 6, 7, 8], "distribution": "genextreme", "probability": 0.9})
    assert extreme.status_code == 200
    assert abs(extreme.json()["cdf_at_quantile"] - 0.9) < 1e-8
    assert extreme.json()["quantile"] > extreme.json()["sample_min"]

    trust = client.post("/trust-constr-nlp", json={"problem": "sphere_linear", "start": [0.2, 0.2], "maxiter": 100})
    assert trust.status_code == 200
    assert trust.json()["constraint_violation"] < 1e-8
    assert abs(trust.json()["solution"][0] - 0.5) < 1e-3
    assert abs(trust.json()["solution"][1] - 0.5) < 1e-3

    barycenter = client.post(
        "/wasserstein-barycenter-sinkhorn",
        json={"histograms": [[1, 0, 0], [0, 0, 1]], "support": [0, 1, 2], "regularization": 0.05, "iterations": 200},
    )
    assert barycenter.status_code == 200
    assert barycenter.json()["nonnegative"] is True
    assert abs(barycenter.json()["mass"] - 1) < 1e-12
    assert abs(barycenter.json()["mean"] - 1) < 0.15


def test_hmc_information_geometry_se3_and_smoothing_wave():
    hmc = client.post(
        "/hamiltonian-monte-carlo",
        json={"target": "standard_normal", "initial": [0, 0], "samples": 120, "burn_in": 20, "step_size": 0.15, "leapfrog_steps": 4, "seed": 2},
    )
    assert hmc.status_code == 200
    assert hmc.json()["dimensions"] == 2
    assert hmc.json()["divergence_count"] == 0
    assert 0 < hmc.json()["acceptance_rate"] <= 1
    assert hmc.json()["sample_variance"][0] > 0

    fisher = client.post("/fisher-information-metric", json={"model": "bernoulli_probability", "observations": [0, 1, 1, 0], "parameter": [0.5]})
    assert fisher.status_code == 200
    assert fisher.json()["metric"] == [[16.0]]
    assert fisher.json()["positive_semidefinite"] is True

    se3 = client.post("/se3-exp-log", json={"twist": [1, 2, 3, 0.01, -0.02, 0.03]})
    assert se3.status_code == 200
    assert se3.json()["exp_log_residual"] < 1e-10
    assert abs(se3.json()["rotation_det"] - 1) < 1e-12

    savgol = client.post("/savitzky-golay-smooth", json={"samples": [0, 1, 2, 3, 4, 5, 6], "window_length": 5, "polyorder": 1})
    assert savgol.status_code == 200
    assert max(abs(actual - expected) for actual, expected in zip(savgol.json()["values"], [0, 1, 2, 3, 4, 5, 6])) < 1e-12

    spline = client.post(
        "/spline-smoothing-regression",
        json={"x": [0, 1, 2, 3], "y": [0, 1, 4, 9], "query": [1.5], "smoothing": 0, "derivative": 1},
    )
    assert spline.status_code == 200
    assert abs(spline.json()["values"][0] - 2.25) < 1e-9
    assert abs(spline.json()["derivative_values"][0] - 3.0) < 1e-9


def test_kalman_fractional_chaos_wavelet_and_koopman_wave():
    kalman = client.post("/kalman-em-1d", json={"measurements": [0, 0.1, 0.2, 0.3], "iterations": 3})
    assert kalman.status_code == 200
    assert kalman.json()["process_variance"] > 0
    assert kalman.json()["measurement_variance"] > 0
    assert kalman.json()["log_likelihood_non_decreasing"] is True

    fractional = client.post("/fractional-derivative", json={"samples": [0, 1, 2, 3], "order": 1, "dt": 1, "terms": 4})
    assert fractional.status_code == 200
    assert abs(fractional.json()["values"][0]) < 1e-9
    assert abs(fractional.json()["values"][2] - 1) < 1e-9

    chaos = client.post(
        "/polynomial-chaos-expansion",
        json={"samples": [[-1], [0], [1]], "values": [-1, 1, 3], "basis": "legendre", "order": 1},
    )
    assert chaos.status_code == 200
    assert chaos.json()["feature_count"] == 2
    assert abs(chaos.json()["coefficients"][0] - 1) < 1e-12
    assert abs(chaos.json()["coefficients"][1] - 2) < 1e-12
    assert chaos.json()["r2"] > 0.999999

    samples = [math.sin(2 * math.pi * index / 16) for index in range(64)]
    scalogram = client.post("/morlet-scalogram", json={"samples": samples, "sample_rate": 16, "scales": [2, 4]})
    assert scalogram.status_code == 200
    assert scalogram.json()["finite_energy"] is True
    assert scalogram.json()["scale_count"] == 2

    koopman = client.post("/koopman-edmd", json={"states": [[1], [2], [4], [8]], "degree": 1, "regularization": 0})
    assert koopman.status_code == 200
    assert koopman.json()["feature_count"] == 2
    assert koopman.json()["one_step_rmse"] < 1e-8


def test_spherical_geometry_quaternion_pde_and_rbf_wave():
    harmonic = client.post("/spherical-harmonics", json={"degree": 0, "order": 0, "theta": [0], "phi": [0]})
    assert harmonic.status_code == 200
    assert abs(harmonic.json()["max_abs"] - (1 / math.sqrt(4 * math.pi))) < 1e-12

    geodesic = client.post("/sphere-geodesic", json={"point": [1, 0, 0], "target": [0, 1, 0]})
    assert geodesic.status_code == 200
    assert abs(geodesic.json()["distance_rad"] - math.pi / 2) < 1e-12
    assert geodesic.json()["exp_log_residual"] < 1e-12
    assert geodesic.json()["tangent_orthogonal_residual"] < 1e-12

    slerp = client.post("/quaternion-slerp", json={"start_xyzw": [0, 0, 0, 1], "end_xyzw": [0, 0, 1, 0], "times": [0, 0.5, 1]})
    assert slerp.status_code == 200
    assert slerp.json()["max_norm_error"] < 1e-12
    assert abs(slerp.json()["quaternions_xyzw"][1][2] - math.sqrt(0.5)) < 1e-12

    advection = client.post(
        "/finite-volume-advection-1d",
        json={"initial": [1, 0, 0, 0], "velocity": 1, "dx": 1, "dt": 1, "steps": 1, "boundary": "periodic"},
    )
    assert advection.status_code == 200
    assert abs(advection.json()["mass_error"]) < 1e-12
    assert advection.json()["values"] == [0, 1, 0, 0]

    rbf = client.post(
        "/radial-basis-interpolation",
        json={"points": [[0], [1], [2]], "values": [0, 1, 4], "query": [[1]], "kernel": "linear"},
    )
    assert rbf.status_code == 200
    assert abs(rbf.json()["values"][0] - 1) < 1e-12
    assert rbf.json()["train_rmse"] < 1e-12


def test_time_series_robust_pca_symplectic_and_special_functions_wave():
    cause = [math.sin(index * 1.7) + 0.3 * math.cos(index * 0.4) for index in range(48)]
    effect = [0.0] + cause[:-1]
    granger = client.post("/granger-causality", json={"cause": cause, "effect": effect, "max_lag": 1})
    assert granger.status_code == 200
    assert granger.json()["best_lag"] == 1
    assert granger.json()["min_p_value"] < 0.001

    series = [[math.sin(index / 3), math.cos(index / 4)] for index in range(40)]
    var = client.post("/var-impulse-response", json={"series": series, "lags": 1, "steps": 2})
    assert var.status_code == 200
    assert var.json()["variables"] == 2
    assert var.json()["identity_step_residual"] < 1e-12

    robust = client.post(
        "/robust-pca-decompose",
        json={"matrix": [[1, 1, 1], [1, 6, 1], [1, 1, 1]], "iterations": 500, "tolerance": 1e-8},
    )
    assert robust.status_code == 200
    assert robust.json()["relative_residual"] < 1e-6
    assert robust.json()["sparsity"] >= 1

    verlet = client.post("/symplectic-verlet", json={"position": [1], "momentum": [0], "dt": 0.01, "steps": 100})
    assert verlet.status_code == 200
    assert verlet.json()["relative_energy_error"] < 1e-4

    zeros = client.post("/bessel-zeros", json={"function": "jv", "order": 0, "count": 1})
    assert zeros.status_code == 200
    assert abs(zeros.json()["zeros"][0] - 2.404825557695773) < 1e-12
    assert zeros.json()["max_residual"] < 1e-15


def test_stiff_filter_control_uncertainty_and_explainability_wave():
    stiff = client.post("/stiff-ode-bdf", json={"problem": "robertson", "t1": 1, "points": 20})
    assert stiff.status_code == 200
    assert stiff.json()["mass_error_max"] < 1e-7
    assert stiff.json()["nonnegative"] is True

    enkf = client.post(
        "/ensemble-kalman-filter",
        json={
            "measurements": [[1], [1.1], [0.9]],
            "transition": [[1]],
            "observation": [[1]],
            "initial_mean": [0],
            "initial_covariance": [[1]],
            "process_covariance": [[0.0]],
            "measurement_covariance": [[0.01]],
            "ensemble_size": 64,
            "seed": 3,
        },
    )
    assert enkf.status_code == 200
    assert enkf.json()["covariance_psd"] is True
    assert enkf.json()["analysis_improved"] is True
    assert abs(enkf.json()["final_mean"][0] - 1) < 0.15

    lmi = client.post("/lmi-stability-certify", json={"matrices": [[[-1, 0], [0, -2]]], "alpha": 0.1, "time_limit_seconds": 10})
    assert lmi.status_code == 200
    assert lmi.json()["certified"] is True
    assert lmi.json()["p_min_eigenvalue"] > 0
    assert lmi.json()["max_lmi_eigenvalue"] <= 1e-6

    hinf = client.post("/hinf-norm-estimate", json={"numerator": [1], "denominator": [1, 1], "w_min": 1e-4, "w_max": 1e3, "grid": 256})
    assert hinf.status_code == 200
    assert hinf.json()["stable"] is True
    assert abs(hinf.json()["hinf_norm_estimate"] - 1) < 1e-3

    conformal = client.post("/conformal-prediction-calibrate", json={"calibration_scores": [0.1, 0.2, 0.3, 0.4], "test_scores": [0.1, 0.5], "alpha": 0.25})
    assert conformal.status_code == 200
    assert abs(conformal.json()["threshold"] - 0.4) < 1e-12
    assert conformal.json()["covered_count"] == 1

    shapley = client.post("/shapley-kernel-explain", json={"coefficients": [2, 0], "intercept": 1, "instance": [3, 9], "baseline": [1, 9]})
    assert shapley.status_code == 200
    assert abs(shapley.json()["prediction"] - 7) < 1e-12
    assert shapley.json()["shapley_values"] == [4.0, 0.0]
    assert shapley.json()["efficiency_residual"] < 1e-12
    assert shapley.json()["dummy_features"] == [1]


def test_sparse_lu_trajectory_collocation_and_h1_topology_wave():
    sparse_lu = client.post(
        "/sparse-lu-factor",
        json={
            "size": 3,
            "entries": [
                {"row": 0, "col": 0, "value": 2},
                {"row": 1, "col": 1, "value": 3},
                {"row": 2, "col": 2, "value": 4},
            ],
            "vector": [2, 6, 8],
        },
    )
    assert sparse_lu.status_code == 200
    assert sparse_lu.json()["residual_norm"] < 1e-12
    assert sparse_lu.json()["solution"] == [1.0, 2.0, 2.0]

    trajectory = client.post(
        "/trajectory-collocation",
        json={"x0": 0, "v0": 0, "x1": 1, "v1": 0, "horizon": 1, "nodes": 8, "control_bound": 100, "time_limit_seconds": 10},
    )
    assert trajectory.status_code == 200
    assert trajectory.json()["max_dynamics_residual"] < 1e-8
    assert trajectory.json()["boundary_residual"] < 1e-8
    assert trajectory.json()["max_abs_control"] <= 100 + 1e-8

    points = [[math.cos(2 * math.pi * index / 8), math.sin(2 * math.pi * index / 8)] for index in range(8)]
    homology = client.post("/persistent-homology-h1", json={"points": points, "max_radius": 2.0})
    assert homology.status_code == 200
    assert homology.json()["interval_count"] >= 1
    assert homology.json()["max_finite_persistence"] is not None
    assert homology.json()["max_finite_persistence"] > 0.1


def test_model_reduction_control_safety_and_sensitivity_wave():
    balanced = client.post(
        "/balanced-truncation-reduce",
        json={"a": [[-1, 0], [0, -2]], "b": [[1], [0]], "c": [[1, 0]], "d": [[0]], "order": 1},
    )
    assert balanced.status_code == 200
    assert balanced.json()["reduced_order"] == 1
    assert balanced.json()["stable_reduced"] is True
    assert balanced.json()["dc_gain_residual"] < 1e-10

    lqr = client.post(
        "/finite-horizon-lqr",
        json={"a": [[1]], "b": [[1]], "q": [[1]], "r": [[1]], "q_terminal": [[1]], "horizon": 3},
    )
    assert lqr.status_code == 200
    assert lqr.json()["symmetric_psd"] is True
    assert lqr.json()["terminal_p"] == [[1.0]]
    assert lqr.json()["first_gain"][0][0] > 0

    barrier = client.post("/control-barrier-filter", json={"state": 0.1, "nominal_control": -10, "lower_bound": 0, "alpha": 1})
    assert barrier.status_code == 200
    assert barrier.json()["safe"] is True
    assert abs(barrier.json()["safe_control"] + 0.1) < 1e-12

    adjoint = client.post("/adjoint-ode-gradient", json={"theta": 0.5, "initial": 1, "target": 0, "t1": 2})
    assert adjoint.status_code == 200
    assert adjoint.json()["gradient_residual"] < 1e-8

    implicit = client.post("/implicit-function-sensitivity", json={"parameter": 0, "constant": 4, "initial": 1})
    assert implicit.status_code == 200
    assert abs(implicit.json()["solution"] - 2) < 1e-12
    assert abs(implicit.json()["sensitivity"] + 0.25) < 1e-12
    assert implicit.json()["sensitivity_residual"] < 1e-9


def test_pseudospectrum_reachability_chance_mesh_inertia_uq_and_krylov_wave():
    pseudo = client.post("/pseudospectrum-grid", json={"matrix": [[-1, 0], [0, -2]], "real": [0], "imag": [0]})
    assert pseudo.status_code == 200
    assert abs(pseudo.json()["global_min_sigma"] - 1) < 1e-12

    reach = client.post("/reachability-zonotope-linear", json={"a": [[0]], "center": [1], "generators": [[2]], "t": 5})
    assert reach.status_code == 200
    assert reach.json()["center"] == [1.0]
    assert reach.json()["box_radii"] == [2.0]

    chance = client.post(
        "/chance-constrained-qp",
        json={"objective_linear": [-1], "constraint_normal": [1], "bound": 0.8, "sigma": 0.1, "probability": 0.95, "time_limit_seconds": 10},
    )
    assert chance.status_code == 200
    assert chance.json()["chance_satisfied"] is True
    assert abs(chance.json()["deterministic_slack"]) < 1e-6

    height = math.sqrt(3) / 2
    mesh = client.post("/mesh-quality-2d", json={"vertices": [[0, 0], [1, 0], [0.5, height]], "triangles": [[0, 1, 2]]})
    assert mesh.status_code == 200
    assert abs(mesh.json()["min_quality"] - 1) < 1e-12
    assert mesh.json()["inverted_count"] == 0

    inertia = client.post("/principal-inertia-axes", json={"points": [[-1, 0, 0], [1, 0, 0]], "masses": [1, 1]})
    assert inertia.status_code == 200
    assert inertia.json()["center_of_mass"] == [0.0, 0.0, 0.0]
    assert max(abs(actual - expected) for actual, expected in zip(inertia.json()["principal_moments"], [0, 2, 2])) < 1e-12
    assert inertia.json()["orthonormal_residual"] < 1e-12

    mc = client.post("/monte-carlo-uncertainty-propagation", json={"function": "linear_sum", "means": [1, 2], "stds": [0.1, 0.2], "samples": 5000, "seed": 4})
    assert mc.status_code == 200
    assert abs(mc.json()["analytic_mean"] - 3) < 1e-12
    assert abs(mc.json()["mean"] - 3) < 0.02

    krylov = client.post("/newton-krylov-system", json={"initial": [1, 1], "target": [4, 9], "maxiter": 20})
    assert krylov.status_code == 200
    assert krylov.json()["residual_norm"] < 1e-8
    assert max(abs(actual - expected) for actual, expected in zip(krylov.json()["solution"], [2, 3])) < 1e-6


def test_schur_sparse_mesh_levelset_geostat_reliability_graph_and_roots_wave():
    sylvester = client.post("/sylvester-solve", json={"a": [[1]], "b": [[2]], "c": [[9]]})
    assert sylvester.status_code == 200
    assert abs(sylvester.json()["solution"][0][0] - 3) < 1e-12
    assert sylvester.json()["residual_norm"] < 1e-12

    schur = client.post("/schur-decompose", json={"matrix": [[1, 2], [0, 3]], "output": "real"})
    assert schur.status_code == 200
    assert schur.json()["reconstruction_residual"] < 1e-12
    assert schur.json()["unitary_residual"] < 1e-12

    lobpcg = client.post(
        "/sparse-lobpcg-eigenpairs",
        json={
            "size": 20,
            "entries": [{"row": index, "col": index, "value": index + 1} for index in range(20)],
            "k": 2,
            "largest": False,
            "tolerance": 1e-8,
            "maxiter": 100,
            "seed": 3,
        },
    )
    assert lobpcg.status_code == 200
    assert lobpcg.json()["eigenvalues"][0] < 1.000001
    assert lobpcg.json()["max_residual_norm"] < 1e-5

    smooth = client.post(
        "/mesh-laplacian-smooth-2d",
        json={"vertices": [[0, 0], [1, 1], [2, 0]], "edges": [[0, 1], [1, 2]], "fixed": [0, 2], "iterations": 1, "alpha": 1},
    )
    assert smooth.status_code == 200
    assert smooth.json()["vertices"][1] == [1.0, 0.0]

    contour = client.post("/level-set-marching-squares", json={"values": [[-1, 1], [-1, 1]], "level": 0, "dx": 1, "dy": 1})
    assert contour.status_code == 200
    assert contour.json()["segment_count"] == 1
    xs = [point[0] for point in contour.json()["segments"][0]]
    assert max(abs(x - 0.5) for x in xs) < 1e-12

    distance = client.post("/distance-transform-grid", json={"mask": [[1, 1, 1], [1, 0, 1], [1, 1, 1]], "sampling": [1, 1]})
    assert distance.status_code == 200
    assert abs(distance.json()["max_distance"] - math.sqrt(2)) < 1e-12

    kriging = client.post(
        "/ordinary-kriging-predict",
        json={"points": [[0], [1], [2]], "values": [0, 1, 4], "query": [[1]], "range": 1.5, "sill": 1, "nugget": 0},
    )
    assert kriging.status_code == 200
    assert abs(kriging.json()["predictions"][0] - 1) < 1e-6

    reliability = client.post(
        "/reliability-form-index",
        json={"mean": [0, 0], "covariance": [[1, 0], [0, 1]], "coefficients": [1, 0], "threshold": 2},
    )
    assert reliability.status_code == 200
    assert abs(reliability.json()["beta"] - 2) < 1e-12
    assert abs(reliability.json()["limit_state_at_design_point"]) < 1e-12

    mst = client.post(
        "/graph-minimum-spanning-tree",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 1},
                {"source": "b", "target": "c", "weight": 2},
                {"source": "a", "target": "c", "weight": 10},
            ]
        },
    )
    assert mst.status_code == 200
    assert mst.json()["connected"] is True
    assert abs(mst.json()["total_weight"] - 3) < 1e-12

    roots = client.post("/polynomial-roots-companion", json={"coefficients": [1, -5, 6]})
    assert roots.status_code == 200
    real_roots = sorted(round(root["real"], 8) for root in roots.json()["roots"])
    assert real_roots == [2.0, 3.0]
    assert roots.json()["max_abs_residual"] < 1e-10


def test_ai_monitoring_kernel_graph_design_cfd_space_and_risk_wave():
    same = client.post("/distribution-shift-mmd", json={"reference": [[0], [1], [2]], "candidate": [[0], [1], [2]], "gamma": 1})
    shifted = client.post("/distribution-shift-mmd", json={"reference": [[0], [1], [2]], "candidate": [[4], [5], [6]], "gamma": 1})
    assert same.status_code == 200
    assert shifted.status_code == 200
    assert same.json()["mmd_squared"] < 1e-12
    assert shifted.json()["mmd_squared"] > same.json()["mmd_squared"]

    calibration = client.post("/classifier-calibration", json={"y_true": [0, 1, 0, 1], "y_prob": [0, 1, 0, 1], "bins": 2})
    assert calibration.status_code == 200
    assert calibration.json()["brier_score"] == 0
    assert calibration.json()["expected_calibration_error"] == 0

    nystroem = client.post(
        "/nystroem-kernel-ridge-surrogate",
        json={"x": [[0], [1], [2], [3]], "y": [0, 1, 4, 9], "query": [[1.5]], "components": 4, "gamma": 1, "alpha": 1e-9, "seed": 2},
    )
    assert nystroem.status_code == 200
    assert nystroem.json()["training_rmse"] < 1e-3
    assert len(nystroem.json()["predictions"]) == 1

    message = client.post(
        "/graph-message-passing",
        json={
            "features": {"a": [1, 0], "b": [0, 1], "c": [1, 0]},
            "edges": [{"source": "a", "target": "b", "weight": 1}, {"source": "b", "target": "c", "weight": 1}],
            "steps": 1,
            "self_loop_weight": 0,
        },
    )
    assert message.status_code == 200
    assert message.json()["embeddings"]["a"] == [0.0, 1.0]
    assert message.json()["embeddings"]["c"] == [0.0, 1.0]

    active = client.post(
        "/active-subspace-sensitivity",
        json={"function": "linear", "points": [[0, 0], [1, 2], [2, 3]], "coefficients": [3, 4]},
    )
    assert active.status_code == 200
    assert active.json()["dominant_alignment"] > 0.999999
    assert active.json()["eigenvalues"][0] > active.json()["eigenvalues"][1]

    design = client.post(
        "/d-optimal-design",
        json={"candidates": [[-1], [0], [1], [2]], "select": 2, "add_intercept": True},
    )
    assert design.status_code == 200
    assert len(design.json()["selected_indices"]) == 2
    assert design.json()["nondecreasing"] is True

    outputs = [1.0, 0.8, 0.64, 0.512, 0.4096, 0.32768]
    subspace = client.post("/subspace-system-identification", json={"outputs": outputs, "order": 1})
    assert subspace.status_code == 200
    assert abs(subspace.json()["eigenvalues"][0]["real"] - 0.8) < 1e-12
    assert subspace.json()["rmse"] < 1e-12

    flow = client.post(
        "/incompressible-flow-projection-2d",
        json={"u": [[0, 1, 0, -1], [0, 1, 0, -1], [0, 1, 0, -1], [0, 1, 0, -1]], "v": [[0, 0, 0, 0]] * 4},
    )
    assert flow.status_code == 200
    assert flow.json()["divergence_norm_after"] < flow.json()["divergence_norm_before"]

    astrometry = client.post("/astropy-coordinate-transform", json={"ra_deg": 0, "dec_deg": 0, "target_frame": "galactic"})
    assert astrometry.status_code == 200
    assert astrometry.json()["roundtrip_error_arcsec"] < 1e-9

    cvar = client.post(
        "/cvar-portfolio-optimize",
        json={"returns": [[0.01, 0.03], [0.01, -0.2], [0.01, 0.04], [0.01, 0.02]], "alpha": 0.75, "long_only": True, "time_limit_seconds": 10},
    )
    assert cvar.status_code == 200
    assert abs(cvar.json()["weight_sum"] - 1) < 1e-8
    assert cvar.json()["empirical_cvar"] <= cvar.json()["equal_weight_cvar"] + 1e-8


def test_elasticity_orbit_modes_monotone_embedding_signal_geometry_and_bayes_wave():
    fem = client.post(
        "/fem-elasticity-2d",
        json={
            "nodes": [[0, 0], [1, 0], [0, 1]],
            "elements": [[0, 1, 2]],
            "young": 1000,
            "poisson": 0.25,
            "fixed_dofs": [[0, 0], [0, 1], [1, 1]],
            "forces": [[2, 1, -1]],
        },
    )
    assert fem.status_code == 200
    assert fem.json()["max_displacement"] > 0
    assert fem.json()["free_residual_norm"] < 1e-8
    assert fem.json()["stiffness_symmetry_residual"] < 1e-8

    epochs = [0, 0.2, 0.4, 0.6]
    observed = [[math.cos(t), math.sin(t)] for t in epochs]
    orbit = client.post(
        "/orbit-batch-least-squares",
        json={"mu": 1, "initial_guess": [1.05, -0.02, 0.02, 0.95], "epochs": epochs, "observed_positions": observed, "max_evaluations": 80},
    )
    assert orbit.status_code == 200
    assert orbit.json()["residual_norm"] < orbit.json()["initial_residual_norm"]

    buckling = client.post("/euler-buckling-load", json={"young": 1, "inertia": 1, "length": 1, "effective_length_factor": 1, "modes": 3})
    assert buckling.status_code == 200
    assert abs(buckling.json()["critical_load"] - math.pi * math.pi) < 1e-12
    assert abs(buckling.json()["mode_loads"][1] - 4 * math.pi * math.pi) < 1e-12

    pencil = client.post("/matrix-pencil-modes", json={"samples": [1, 0.5, 0.25, 0.125, 0.0625], "order": 1, "dt": 1})
    assert pencil.status_code == 200
    assert abs(pencil.json()["poles"][0]["real"] - 0.5) < 1e-12
    assert pencil.json()["rmse"] < 1e-12

    isotonic = client.post("/isotonic-regression-calibrate", json={"x": [0, 1, 2, 3], "y": [0, 2, 1, 4], "query": [0, 1.5, 3]})
    assert isotonic.status_code == 200
    assert isotonic.json()["monotone"] is True
    assert isotonic.json()["predictions"][0] <= isotonic.json()["predictions"][-1]

    cv = client.post(
        "/cross-validate-model",
        json={"x": [[0], [1], [2], [3], [4], [5]], "y": [0, 2, 4, 6, 8, 10], "folds": 3, "model": "linear_regression"},
    )
    assert cv.status_code == 200
    assert cv.json()["mean_rmse"] < 1e-12

    eigenmap = client.post("/graph-laplacian-eigenmaps", json={"points": [[0], [1], [2], [3]], "neighbors": 2, "components": 1})
    assert eigenmap.status_code == 200
    assert eigenmap.json()["eigenvalues"][0] >= -1e-9
    assert eigenmap.json()["embedding_sample"]["shape"] == [4, 1]

    samples = [0, 1, 0, -1, 0, 1, 0, -1, 0]
    emd = client.post("/empirical-mode-decomposition", json={"samples": samples, "siftings": 4})
    assert emd.status_code == 200
    assert len(emd.json()["imf"]) == len(samples)
    assert len(emd.json()["residual"]) == len(samples)

    hausdorff = client.post("/hausdorff-distance", json={"a": [[0, 0], [1, 0]], "b": [[0, 1], [1, 1]]})
    assert hausdorff.status_code == 200
    assert abs(hausdorff.json()["hausdorff"] - 1) < 1e-12

    ab = client.post(
        "/bayesian-ab-test",
        json={"a_successes": 20, "a_failures": 80, "b_successes": 60, "b_failures": 40, "samples": 20000, "seed": 4},
    )
    assert ab.status_code == 200
    assert ab.json()["probability_b_better"] > 0.999
    assert ab.json()["expected_uplift"] > 0


def test_generalized_sparse_structural_fatigue_pde_timeseries_survival_and_ml_wave():
    generalized = client.post("/generalized-eigen-solve", json={"a": [[2, 0], [0, 3]], "b": [[1, 0], [0, 1]], "symmetric": True})
    assert generalized.status_code == 200
    eigenvalues = sorted(value["real"] for value in generalized.json()["eigenvalues"])
    assert eigenvalues == [2.0, 3.0]
    assert generalized.json()["max_residual_norm"] < 1e-12

    cg = client.post(
        "/preconditioned-cg-solve",
        json={
            "size": 3,
            "entries": [{"row": 0, "col": 0, "value": 4}, {"row": 1, "col": 1, "value": 5}, {"row": 2, "col": 2, "value": 6}],
            "vector": [8, 10, 12],
            "tolerance": 1e-12,
        },
    )
    assert cg.status_code == 200
    assert cg.json()["converged"] is True
    assert max(abs(actual - 2) for actual in cg.json()["solution"]) < 1e-12

    newmark = client.post(
        "/newmark-beta-response",
        json={"mass": [[1]], "damping": [[0]], "stiffness": [[1]], "force": [[0], [0], [0]], "dt": 0.1},
    )
    assert newmark.status_code == 200
    assert abs(newmark.json()["final_displacement"][0]) < 1e-12
    assert abs(newmark.json()["final_energy"]) < 1e-12

    fatigue = client.post("/fatigue-rainflow-damage", json={"series": [0, 1, -1, 1, -1, 0], "sn_intercept": 1000, "sn_slope": 3})
    assert fatigue.status_code == 200
    assert fatigue.json()["cycle_count"] > 0
    assert fatigue.json()["damage"] > 0

    heat = client.post(
        "/fem-heat-2d-transient",
        json={
            "nodes": [[0, 0], [1, 0], [1, 1], [0, 1]],
            "elements": [[0, 1, 2], [0, 2, 3]],
            "initial_temperature": [2, 2, 2, 2],
            "diffusivity": 1,
            "dt": 0.1,
            "steps": 2,
        },
    )
    assert heat.status_code == 200
    assert max(abs(value - 2) for value in heat.json()["temperature"]) < 1e-10
    assert heat.json()["mass_symmetry_residual"] < 1e-12

    burgers = client.post("/finite-volume-burgers-1d", json={"cells": 64, "dt": 0.0005, "steps": 20, "initial": "sine"})
    assert burgers.status_code == 200
    assert abs(burgers.json()["mass_error"]) < 1e-12

    times = [0, 0.13, 0.41, 0.9, 1.22, 1.71, 2.05, 2.53, 2.91, 3.4, 3.83, 4.2]
    values = [math.sin(2 * math.pi * 1.5 * t) for t in times]
    lomb = client.post("/lomb-scargle-periodogram", json={"times": times, "values": values, "min_frequency": 0.5, "max_frequency": 2.5, "samples": 256})
    assert lomb.status_code == 200
    assert abs(lomb.json()["peak_frequency"] - 1.5) < 0.05

    series = [math.sin(index * 0.2) + 0.1 * index for index in range(24)]
    arima = client.post("/arima-sarimax-forecast", json={"series": series, "order": [1, 0, 0], "seasonal_order": [0, 0, 0, 0], "steps": 3})
    assert arima.status_code == 200
    assert len(arima.json()["forecast"]) == 3

    cox = client.post(
        "/cox-proportional-hazards",
        json={"durations": [1, 2, 3, 4, 5, 6, 7, 8], "events": [1] * 8, "x": [[0], [1], [0], [1], [0], [1], [0], [1]]},
    )
    assert cox.status_code == 200
    assert cox.json()["hazard_ratios"][0] > 0

    mixed = client.post(
        "/mixed-effects-regression",
        json={"y": [1, 2, 1.2, 2.2, 3, 4, 3.2, 4.2], "x": [[0], [1], [0], [1], [0], [1], [0], [1]], "groups": ["a", "a", "b", "b", "c", "c", "d", "d"]},
    )
    assert mixed.status_code == 200
    assert len(mixed.json()["fixed_effects"]) == 2
    assert mixed.json()["group_count"] == 4

    pls = client.post(
        "/partial-least-squares-regression",
        json={"x": [[0, 0], [1, 0], [0, 1], [1, 1]], "y": [[0], [1], [1], [2]], "query": [[2, 2]], "components": 1},
    )
    assert pls.status_code == 200
    assert len(pls.json()["predictions"]) == 1
    assert pls.json()["training_rmse"] < 1e-9

    pdp = client.post(
        "/partial-dependence-ice",
        json={"x": [[0], [1], [2], [3], [4]], "y": [0, 2, 4, 6, 8], "feature": 0, "grid": [0, 2, 4], "model": "linear_regression"},
    )
    assert pdp.status_code == 200
    assert pdp.json()["partial_dependence"] == [0.0, 4.0, 8.0]
    assert pdp.json()["training_r2"] > 0.999999


def test_glm_tensor_graph_pareto_3d_geometry_registration_and_bandit_wave():
    glm = client.post("/glm-family-fit", json={"y": [1, 2, 3, 4], "x": [[0], [1], [2], [3]], "family": "gaussian"})
    assert glm.status_code == 200
    assert abs(glm.json()["coefficients"][1] - 1) < 1e-12
    assert glm.json()["deviance"] < 1e-20

    cp_tensor = [[[float((i + 1) * (j + 1) * (k + 1)) for k in range(2)] for j in range(2)] for i in range(2)]
    cp = client.post("/tensor-cp-decomposition", json={"tensor": cp_tensor, "rank": 1, "iterations": 25, "seed": 3})
    assert cp.status_code == 200
    assert cp.json()["relative_error"] < 1e-10

    tucker = client.post("/tucker-hosvd", json={"tensor": cp_tensor, "ranks": [1, 1, 1]})
    assert tucker.status_code == 200
    assert tucker.json()["relative_error"] < 1e-12

    matching = client.post(
        "/graph-maximum-matching",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 4},
                {"source": "a", "target": "c", "weight": 1},
                {"source": "d", "target": "c", "weight": 3},
            ]
        },
    )
    assert matching.status_code == 200
    assert matching.json()["matching_size"] == 2
    assert abs(matching.json()["total_weight"] - 7) < 1e-12

    cycles = client.post(
        "/minimum-cycle-basis",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 1},
                {"source": "b", "target": "c", "weight": 1},
                {"source": "c", "target": "a", "weight": 1},
            ]
        },
    )
    assert cycles.status_code == 200
    assert cycles.json()["cycle_count"] == 1
    assert abs(cycles.json()["cycle_weights"][0] - 3) < 1e-12

    pareto = client.post("/pareto-front-filter", json={"objectives": [[1, 5], [2, 3], [3, 2], [4, 1], [5, 5]], "directions": ["min", "min"]})
    assert pareto.status_code == 200
    assert pareto.json()["nondominated_indices"] == [0, 1, 2, 3]

    poisson3d = client.post("/poisson-3d-sparse-solve", json={"nx": 3, "ny": 3, "nz": 3, "rhs": "center", "tolerance": 1e-12})
    assert poisson3d.status_code == 200
    assert poisson3d.json()["converged"] is True
    assert poisson3d.json()["residual_norm"] < 1e-10

    curvature = client.post("/surface-curvature-grid", json={"z": [[1, 1, 1], [1, 1, 1], [1, 1, 1]], "dx": 1, "dy": 1})
    assert curvature.status_code == 200
    assert curvature.json()["max_abs_mean_curvature"] < 1e-12
    assert curvature.json()["max_abs_gaussian_curvature"] < 1e-12

    homography = client.post(
        "/homography-dlt-estimate",
        json={"source": [[0, 0], [1, 0], [1, 1], [0, 1]], "target": [[1, 2], [3, 2], [3, 4], [1, 4]]},
    )
    assert homography.status_code == 200
    assert homography.json()["rmse"] < 1e-10

    icp = client.post("/icp-rigid-align", json={"source": [[0, 0], [1, 0], [0, 1]], "target": [[2, 3], [3, 3], [2, 4]], "iterations": 5})
    assert icp.status_code == 200
    assert icp.json()["rmse"] < 1e-7
    assert max(abs(actual - expected) for actual, expected in zip(icp.json()["translation"], [2, 3])) < 1e-7

    bandit = client.post("/thompson-sampling-bandit", json={"true_rates": [0.1, 0.9], "pulls": 500, "seed": 5})
    assert bandit.status_code == 200
    assert bandit.json()["best_arm"] == 1
    assert bandit.json()["pulls"][1] > bandit.json()["pulls"][0]


def test_bayesian_mcmc_graph_projection_robust_pde_optics_transport_and_geometry_wave():
    bayes = client.post(
        "/bayesian-logistic-laplace",
        json={
            "x": [[-2], [-1], [0], [1], [2], [3]],
            "y": [0, 0, 0, 1, 1, 1],
            "prior_variance": 10,
            "max_iterations": 200,
        },
    )
    assert bayes.status_code == 200
    assert bayes.json()["training_accuracy"] > 0.99
    assert bayes.json()["coefficients"][1] > 0
    assert all(value > 0 for value in bayes.json()["posterior_std"])

    diagnostics = client.post(
        "/mcmc-diagnostics-rhat-ess",
        json={
            "chains": [[-1, 0, 1, 0, -1, 0, 1, 0], [-1.1, 0.1, 1.1, 0.1, -1.1, 0.1, 1.1, 0.1]],
            "split_chains": False,
        },
    )
    assert diagnostics.status_code == 200
    assert diagnostics.json()["rhat"] < 1.05
    assert diagnostics.json()["ess"] > 2

    resistance = client.post(
        "/effective-resistance-graph",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 1},
                {"source": "b", "target": "c", "weight": 1},
                {"source": "a", "target": "c", "weight": 1},
            ],
            "source": "a",
            "target": "b",
        },
    )
    assert resistance.status_code == 200
    assert abs(resistance.json()["effective_resistance"] - 2 / 3) < 1e-12

    disconnected = client.post(
        "/effective-resistance-graph",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 1},
                {"source": "c", "target": "d", "weight": 1},
            ],
            "source": "a",
            "target": "d",
        },
    )
    assert disconnected.status_code == 400

    kcore = client.post(
        "/k-core-decomposition",
        json={
            "edges": [
                {"source": "a", "target": "b", "weight": 1},
                {"source": "b", "target": "c", "weight": 1},
                {"source": "c", "target": "a", "weight": 1},
                {"source": "c", "target": "d", "weight": 1},
            ]
        },
    )
    assert kcore.status_code == 200
    assert kcore.json()["max_core"] == 2
    assert set(kcore.json()["main_core_nodes"]) == {"a", "b", "c"}

    simplex = client.post("/simplex-projection", json={"vector": [-1, 2, 0], "radius": 1})
    assert simplex.status_code == 200
    assert simplex.json()["projected"] == [0.0, 1.0, 0.0]
    assert abs(simplex.json()["sum"] - 1) < 1e-12

    points = [[0, 1], [1, 3], [2, 5], [3, 7], [4, 100]]
    ransac = client.post("/ransac-line-fit", json={"points": points, "residual_threshold": 0.1, "trials": 64, "seed": 1})
    assert ransac.status_code == 200
    assert ransac.json()["inlier_count"] >= 4
    assert abs(ransac.json()["slope"] - 2) < 1e-12
    assert abs(ransac.json()["intercept"] - 1) < 1e-12

    vertical = client.post("/ransac-line-fit", json={"points": [[2, 0], [2, 1], [2, 2], [7, 9]], "residual_threshold": 0.1, "trials": 32, "seed": 2})
    assert vertical.status_code == 200
    assert vertical.json()["vertical"] is True
    assert abs(vertical.json()["x_intercept"] - 2) < 1e-12

    helmholtz = client.post("/helmholtz-2d-solve", json={"nx": 4, "ny": 4, "k": 0, "source": "center"})
    assert helmholtz.status_code == 200
    assert helmholtz.json()["residual_norm"] < 1e-12

    optics = client.post("/fourier-optics-fraunhofer", json={"aperture": [[1, 1], [1, 1]], "normalize": True})
    assert optics.status_code == 200
    assert optics.json()["peak_intensity"] == 1.0
    assert optics.json()["peak_index"] == [1, 1]

    reference = [[0, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    shifted = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    phase = client.post("/phase-correlation-shift", json={"reference": reference, "shifted": shifted})
    assert phase.status_code == 200
    assert phase.json()["shift_yx"] == [-1, -2]

    wasserstein = client.post("/wasserstein-distance-1d-exact", json={"a": [0], "b": [2]})
    assert wasserstein.status_code == 200
    assert abs(wasserstein.json()["distance"] - 2) < 1e-12

    bary = client.post("/barycentric-coordinates", json={"simplex": [[0, 0], [1, 0], [0, 1]], "point": [0.25, 0.25]})
    assert bary.status_code == 200
    assert bary.json()["inside"] is True
    assert bary.json()["weights"] == [0.5, 0.25, 0.25]
    assert bary.json()["reconstruction_error"] < 1e-12


def test_markov_dirichlet_power_and_mutual_information_wave():
    markov = client.post(
        "/markov-stationary-mixing",
        json={"transition": [[0.9, 0.1], [0.2, 0.8]], "initial": [1, 0], "steps": 80, "tolerance": 1e-12},
    )
    assert markov.status_code == 200
    assert abs(markov.json()["stationary"][0] - (2 / 3)) < 1e-9
    assert abs(markov.json()["stationary"][1] - (1 / 3)) < 1e-9
    assert markov.json()["stationary_residual_l1"] < 1e-10
    assert markov.json()["total_variation_after_steps"] < 1e-8
    assert markov.json()["converged"] is True
    assert markov.json()["mixing_likely"] is True

    periodic = client.post(
        "/markov-stationary-mixing",
        json={"transition": [[0, 1], [1, 0]], "initial": [1, 0], "steps": 5, "tolerance": 1e-12},
    )
    assert periodic.status_code == 200
    assert periodic.json()["converged"] is True
    assert periodic.json()["mixing_likely"] is False
    assert periodic.json()["spectral_gap"] == 0.0

    dirichlet = client.post("/dirichlet-multinomial-update", json={"prior_alpha": [1, 2, 3], "counts": [4, 0, 2]})
    assert dirichlet.status_code == 200
    assert dirichlet.json()["posterior_alpha"] == [5.0, 2.0, 5.0]
    assert abs(sum(dirichlet.json()["posterior_mean"]) - 1) < 1e-12
    assert dirichlet.json()["log_marginal_likelihood"] < 0

    low_power = client.post("/power-analysis-test", json={"test": "one_sample_t", "effect_size": 0.5, "n": 20, "alpha": 0.05})
    high_power = client.post("/power-analysis-test", json={"test": "one_sample_t", "effect_size": 0.5, "n": 100, "alpha": 0.05, "target_power": 0.8, "max_n": 200})
    assert low_power.status_code == 200
    assert high_power.status_code == 200
    assert 0 < low_power.json()["power"] < high_power.json()["power"] < 1
    assert high_power.json()["required_n"] is not None
    assert high_power.json()["required_n"] < 100

    less_power = client.post("/power-analysis-test", json={"test": "two_sample_t", "effect_size": 0.4, "n": 40, "alpha": 0.05, "alternative": "less"})
    assert less_power.status_code == 200
    assert less_power.json()["sample_count"] == 80
    assert less_power.json()["power"] > 0

    mi = client.post(
        "/mutual-information-knn",
        json={
            "x": [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2], [1, 3], [0, 3]],
            "y": [0, 0, 0, 1, 1, 1, 1, 0],
            "task": "classification",
            "neighbors": 2,
            "seed": 3,
        },
    )
    assert mi.status_code == 200
    assert mi.json()["estimator"] == "sklearn_feature_selection_per_feature_knn"
    assert mi.json()["top_feature"] == 0
    assert mi.json()["mutual_information"][0] > mi.json()["mutual_information"][1]


def test_variogram_moran_geary_and_idw_geostat_wave():
    variogram = client.post(
        "/variogram-fit",
        json={"points": [[0], [1], [2], [3]], "values": [0, 1, 2, 3], "bins": 3, "model": "exponential"},
    )
    assert variogram.status_code == 200
    assert variogram.json()["pair_count"] == 6
    assert variogram.json()["empirical_semivariance"][0] < variogram.json()["empirical_semivariance"][-1]
    assert variogram.json()["partial_sill"] >= 0
    assert variogram.json()["range"] > 0

    clustered_weights = [[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
    moran = client.post(
        "/moran-i-spatial-autocorrelation",
        json={"values": [0, 0, 1, 1], "weights": clustered_weights, "permutations": 0},
    )
    assert moran.status_code == 200
    assert abs(moran.json()["moran_i"] - 1) < 1e-12
    assert moran.json()["positive_autocorrelation"] is True

    geary = client.post(
        "/geary-c-spatial-autocorrelation",
        json={"values": [0, 0, 1, 1], "weights": clustered_weights, "permutations": 0},
    )
    assert geary.status_code == 200
    assert geary.json()["geary_c"] == 0.0
    assert geary.json()["positive_autocorrelation"] is True

    idw = client.post(
        "/idw-interpolation",
        json={"points": [[0, 0], [1, 0]], "values": [0, 10], "query": [[0, 0], [0.5, 0]], "power": 2},
    )
    assert idw.status_code == 200
    assert idw.json()["exact_match_count"] == 1
    assert idw.json()["predictions"][0] == 0.0
    assert abs(idw.json()["predictions"][1] - 5) < 1e-12


def test_total_least_squares_bounded_lsq_tv_denoise_and_fft_convolution_wave():
    tls = client.post("/total-least-squares", json={"x": [[0], [1], [2], [3]], "y": [1, 3, 5, 7]})
    assert tls.status_code == 200
    assert abs(tls.json()["intercept"] - 1) < 1e-10
    assert abs(tls.json()["feature_coefficients"][0] - 2) < 1e-10
    assert tls.json()["orthogonal_residual_norm"] < 1e-10

    bounded = client.post(
        "/bounded-linear-least-squares",
        json={"a": [[1], [1], [1]], "b": [5, 5, 5], "lower": [0], "upper": [3]},
    )
    assert bounded.status_code == 200
    assert bounded.json()["within_bounds"] is True
    assert abs(bounded.json()["solution"][0] - 3) < 1e-8
    assert bounded.json()["active_upper"] == 1

    tv = client.post(
        "/total-variation-denoise-1d",
        json={"samples": [0, 1, 0, 1, 0], "regularization": 1.0, "iterations": 500, "tolerance": 1e-8},
    )
    assert tv.status_code == 200
    assert tv.json()["variation_reduced"] is True
    assert tv.json()["variation_after"] < tv.json()["variation_before"]

    convolution = client.post("/fft-convolution-nd", json={"signal": [1, 2, 3], "kernel": [0, 1, 0], "mode": "same"})
    assert convolution.status_code == 200
    assert max(abs(actual - expected) for actual, expected in zip(convolution.json()["result"], [1, 2, 3])) < 1e-12
    assert abs(convolution.json()["sum"] - 6) < 1e-12


def test_fft_poisson_advection_diffusion_schrodinger_and_cepstrum_wave():
    poisson = client.post(
        "/fft-poisson-periodic-2d",
        json={"rhs": [[1, -1], [-1, 1]], "dx": 1, "dy": 1},
    )
    assert poisson.status_code == 200
    assert poisson.json()["residual_norm"] < 1e-12
    assert abs(poisson.json()["solution_mean"]) < 1e-12

    advection = client.post(
        "/advection-diffusion-2d",
        json={"initial": [[0, 0, 0], [0, 1, 0], [0, 0, 0]], "velocity": [0, 0], "diffusivity": 0.01, "dt": 0.01, "steps": 10},
    )
    assert advection.status_code == 200
    assert abs(advection.json()["mass_error"]) < 1e-12
    assert advection.json()["max"] < 1

    schrodinger = client.post(
        "/schrodinger-1d-eigenstates",
        json={"potential": [0, 0, 0, 0, 0], "dx": 1 / 6, "states": 2},
    )
    assert schrodinger.status_code == 200
    assert schrodinger.json()["eigenvalues"][0] < schrodinger.json()["eigenvalues"][1]
    assert schrodinger.json()["normalization_error"] < 1e-12
    assert max(schrodinger.json()["residual_norms"]) < 1e-10

    cepstrum = client.post(
        "/cepstrum-analysis",
        json={"samples": [1, 0, 0, 0.5, 0, 0, 0, 0], "sample_rate": 1},
    )
    assert cepstrum.status_code == 200
    assert cepstrum.json()["peak_index"] == 3
    assert cepstrum.json()["peak_quefrency"] == 3.0


def test_sobol_hsic_brier_and_roc_pr_ai_validation_wave():
    sobol = client.post(
        "/sobol-sequence-integral",
        json={"function": "constant", "bounds": [[0, 2], [0, 3]], "samples_power": 5},
    )
    assert sobol.status_code == 200
    assert sobol.json()["samples"] == 32
    assert abs(sobol.json()["estimate"] - 6) < 1e-12
    assert sobol.json()["exact_integral"] == 6.0
    assert sobol.json()["absolute_error"] == 0.0

    hsic = client.post(
        "/hsic-kernel-dependence",
        json={"x": [[0], [1], [2], [3], [4]], "y": [[0], [1], [4], [9], [16]]},
    )
    assert hsic.status_code == 200
    assert hsic.json()["hsic"] > 0
    assert hsic.json()["normalized_hsic"] > 0.5
    assert hsic.json()["dependent_likely"] is True

    brier = client.post(
        "/brier-score-decomposition",
        json={"y_true": [0, 1, 0, 1], "y_prob": [0, 1, 0, 1], "bins": 2},
    )
    assert brier.status_code == 200
    assert brier.json()["brier_score"] == 0.0
    assert brier.json()["reliability"] == 0.0
    assert brier.json()["expected_calibration_error"] == 0.0
    assert brier.json()["decomposition_residual"] < 1e-12

    roc = client.post("/roc-pr-curve", json={"y_true": [0, 0, 1, 1], "scores": [0.1, 0.2, 0.8, 0.9]})
    assert roc.status_code == 200
    assert roc.json()["roc_auc"] == 1.0
    assert roc.json()["average_precision"] == 1.0
    assert roc.json()["pr_auc"] == 1.0


def test_cas_finite_field_elliptic_curve_and_logic_wave():
    groebner = client.post(
        "/groebner-basis",
        json={"polynomials": ["x^2 + y^2 - 1", "x - y"], "variables": ["x", "y"], "order": "lex"},
    )
    assert groebner.status_code == 200
    assert groebner.json()["is_zero_dimensional"] is True
    assert any("x - y" in item for item in groebner.json()["basis"])

    resultant = client.post("/polynomial-resultant", json={"first": "x^2 - 1", "second": "x - 1", "variable": "x"})
    assert resultant.status_code == 200
    assert resultant.json()["resultant"] == "0"

    finite_field = client.post(
        "/finite-field-polynomial",
        json={"characteristic": 5, "first": [1, 2], "second": [1, 1], "operation": "multiply"},
    )
    assert finite_field.status_code == 200
    assert finite_field.json()["field"] == "GF(5)"
    assert finite_field.json()["result"]["coefficients"] == [1, 3, 2]

    elliptic = client.post(
        "/elliptic-curve-point",
        json={"prime": 17, "a": 2, "b": 2, "p": [5, 1], "q": [6, 3], "operation": "add"},
    )
    assert elliptic.status_code == 200
    assert elliptic.json()["result"] == [10, 6]

    smt = client.post(
        "/z3-linear-smt",
        json={
            "variables": ["x", "y"],
            "integer": True,
            "constraints": [
                {"coefficients": [1, 1], "sense": "=", "rhs": 7},
                {"coefficients": [1, 0], "sense": ">=", "rhs": 3},
                {"coefficients": [0, 1], "sense": ">=", "rhs": 2},
            ],
        },
    )
    assert smt.status_code == 200
    assert smt.json()["satisfiable"] is True
    assert int(smt.json()["model"]["x"]) + int(smt.json()["model"]["y"]) == 7

    sat = client.post("/boolean-sat", json={"variables": ["a", "b"], "clauses": [[1, 2], [-1, 2], [1, -2]]})
    assert sat.status_code == 200
    assert sat.json()["satisfiable"] is True
    assignment = sat.json()["assignment"]
    assert (assignment["a"] or assignment["b"]) and ((not assignment["a"]) or assignment["b"]) and (assignment["a"] or (not assignment["b"]))
