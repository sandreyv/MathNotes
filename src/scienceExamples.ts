// Sample JSON payloads for each Science method, derived from server-science/test_api.py.
// Each example matches a server test request expected to succeed with HTTP 200.
export const SCIENCE_EXAMPLES: Record<string, unknown> = {
  "linear_solve": {
    "matrix": [
      [
        2,
        1
      ],
      [
        1,
        -1
      ]
    ],
    "vector": [
      5,
      1
    ]
  },
  "regression": {
    "points": [
      [
        -4,
        -2
      ],
      [
        -2,
        -1
      ],
      [
        0,
        0
      ],
      [
        2,
        1
      ],
      [
        4,
        2
      ]
    ]
  },
  "ode": {
    "system": "harmonic",
    "initial": [
      1,
      0
    ],
    "steps": 32
  },
  "hmm_forward": {
    "transition": [
      [
        0.7,
        0.3
      ],
      [
        0.2,
        0.8
      ]
    ],
    "emission": [
      [
        0.9,
        0.1
      ],
      [
        0.25,
        0.75
      ]
    ],
    "observations": [
      0,
      1,
      1
    ]
  },
  "rl_grid": {
    "width": 4,
    "height": 3,
    "goal": [
      3,
      2
    ],
    "gamma": 0.9,
    "iterations": 12
  },
  "symbolic_calculus": {
    "expression": "sin(x)^2 + x^3",
    "variable": "x"
  },
  "fft_spectrum": {
    "samples": [
      0.0,
      0.43078869042912704,
      0.7984182385163624,
      1.0531625963557005,
      1.169046547442191,
      1.148666254384368,
      1.021424693519351,
      0.8356429417759994,
      0.6464466094067263,
      0.502315112537126,
      0.4334868923096715,
      0.4449643856211769,
      0.5157650650040024,
      0.6045788031843822,
      0.6604685488748908,
      0.636050954190306,
      0.5000000000000001,
      0.24587031015804922,
      -0.10489831585528853,
      -0.5065616628548216,
      -0.8984484973690924,
      -1.2179748389839138,
      -1.4142721727129017,
      -1.4592554482693347,
      -1.3535533905932742,
      -1.1259276190304621,
      -0.8263343715032231,
      -0.5142729702207232,
      -0.24516701493090448,
      -0.05797786968350371,
      0.03305137378618245,
      0.040608046396870406,
      6.123233995736767e-17,
      -0.040608046396869574,
      -0.03305137378618256,
      0.05797786968350349,
      0.24516701493090393,
      0.5142729702207218,
      0.8263343715032223,
      1.1259276190304606,
      1.353553390593274,
      1.4592554482693347,
      1.414272172712902,
      1.2179748389839145,
      0.8984484973690932,
      0.5065616628548226,
      0.10489831585528908,
      -0.24587031015804933,
      -0.4999999999999996,
      -0.636050954190305,
      -0.660468548874892,
      -0.6045788031843824,
      -0.5157650650040041,
      -0.4449643856211768,
      -0.4334868923096714,
      -0.5023151125371261,
      -0.6464466094067256,
      -0.8356429417759994,
      -1.02142469351935,
      -1.1486662543843684,
      -1.1690465474421916,
      -1.0531625963557008,
      -0.7984182385163636,
      -0.4307886904291267
    ],
    "sample_rate": 64,
    "top_n": 3
  },
  "optimize_quadratic": {
    "start": [
      0,
      0
    ],
    "center": [
      2,
      -1
    ]
  },
  "convex_portfolio": {
    "expected_returns": [
      0.08,
      0.12,
      0.18
    ],
    "covariance": [
      [
        0.05,
        0.01,
        0.0
      ],
      [
        0.01,
        0.08,
        0.02
      ],
      [
        0.0,
        0.02,
        0.12
      ]
    ],
    "target_return": 0.11
  },
  "convex_qp": {
    "p": [
      [
        4,
        1
      ],
      [
        1,
        2
      ]
    ],
    "q": [
      -1,
      -1
    ],
    "g": [
      [
        -1,
        0
      ],
      [
        0,
        -1
      ],
      [
        1,
        1
      ]
    ],
    "h": [
      0,
      0,
      1
    ]
  },
  "autodiff_local": {
    "function": "rosenbrock",
    "point": [
      1.2,
      1.2
    ],
    "order": 2
  },
  "control_lqr": {
    "a": [
      [
        0,
        1
      ],
      [
        0,
        0
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "q": [
      [
        10,
        0
      ],
      [
        0,
        1
      ]
    ],
    "r": [
      [
        0.1
      ]
    ],
    "x0": [
      1,
      0
    ],
    "t1": 5,
    "steps": 24
  },
  "stat_model": {
    "y": [
      1.1,
      2.0,
      2.9,
      4.2,
      5.1
    ],
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ]
    ],
    "add_intercept": true
  },
  "linear_program": {
    "objective": [
      3,
      4
    ],
    "constraints": [
      {
        "coefficients": [
          1,
          2
        ],
        "sense": "<=",
        "rhs": 14
      },
      {
        "coefficients": [
          3,
          -1
        ],
        "sense": ">=",
        "rhs": 0
      },
      {
        "coefficients": [
          1,
          -1
        ],
        "sense": "<=",
        "rhs": 2
      }
    ],
    "maximize": true
  },
  "integer_program": {
    "objective": [
      3,
      5
    ],
    "constraints": [
      {
        "coefficients": [
          2,
          1
        ],
        "sense": "<=",
        "rhs": 14
      },
      {
        "coefficients": [
          1,
          3
        ],
        "sense": "<=",
        "rhs": 18
      }
    ],
    "upper_bounds": [
      10,
      10
    ],
    "maximize": true
  },
  "milp_knapsack": {
    "capacity": 5,
    "items": [
      {
        "id": "a",
        "weight": 2,
        "value": 4
      },
      {
        "id": "b",
        "weight": 3,
        "value": 5
      },
      {
        "id": "c",
        "weight": 4,
        "value": 6
      }
    ]
  },
  "pyomo_energy_dispatch": {
    "demand": 7,
    "generators": [
      {
        "id": "g1",
        "cost": 1,
        "min": 0,
        "max": 5
      },
      {
        "id": "g2",
        "cost": 3,
        "min": 0,
        "max": 10
      }
    ]
  },
  "casadi_nlp": {
    "function": "rosenbrock",
    "start": [
      -1.2,
      1
    ],
    "x_plus_y_max": 1.5
  },
  "wetgrass_bayes": {
    "wet_grass": "wet"
  },
  "gaussian_hmm_fit": {
    "observations": [
      -2.0,
      -1.8,
      -2.2,
      2.0,
      2.2,
      1.8,
      -2.1,
      -1.9
    ],
    "components": 2,
    "iterations": 25
  },
  "geometry_overlay": {
    "polygon": [
      [
        0,
        0
      ],
      [
        4,
        0
      ],
      [
        4,
        3
      ],
      [
        0,
        3
      ]
    ],
    "clip": [
      [
        2,
        -1
      ],
      [
        5,
        -1
      ],
      [
        5,
        2
      ],
      [
        2,
        2
      ]
    ]
  },
  "dataframe_stats": {
    "engine": "polars",
    "rows": [
      {
        "group": "a",
        "value": 1
      },
      {
        "group": "a",
        "value": 3
      },
      {
        "group": "b",
        "value": 10
      }
    ]
  },
  "numba_logistic": {
    "r": 3.7,
    "x0": 0.2,
    "steps": 8
  },
  "graph_shortest_path": {
    "edges": [
      {
        "source": "A",
        "target": "B",
        "weight": 2
      },
      {
        "source": "B",
        "target": "C",
        "weight": 1
      },
      {
        "source": "A",
        "target": "C",
        "weight": 6
      },
      {
        "source": "C",
        "target": "D",
        "weight": 2
      },
      {
        "source": "B",
        "target": "D",
        "weight": 7
      }
    ],
    "source": "A",
    "target": "D"
  },
  "graph_analysis": {
    "directed": false,
    "edges": [
      {
        "source": "S",
        "target": "A",
        "weight": 3
      },
      {
        "source": "S",
        "target": "B",
        "weight": 2
      },
      {
        "source": "A",
        "target": "C",
        "weight": 2
      },
      {
        "source": "B",
        "target": "C",
        "weight": 1
      },
      {
        "source": "C",
        "target": "T",
        "weight": 4
      },
      {
        "source": "B",
        "target": "T",
        "weight": 9
      }
    ],
    "source": "S",
    "target": "T",
    "metrics": [
      "shortest_path",
      "pagerank",
      "betweenness"
    ]
  },
  "kalman_1d": {
    "measurements": [
      1,
      2,
      3,
      4
    ],
    "initial_position": 0,
    "initial_velocity": 1
  },
  "circular_orbit": {
    "body": "earth",
    "altitude_km": 400
  },
  "fem_poisson_1d": {
    "elements": 8,
    "load": 1
  },
  "linalg_decompose": {
    "matrix": [
      [
        3,
        1
      ],
      [
        1,
        3
      ]
    ],
    "symmetric": true
  },
  "sparse_solve": {
    "size": 3,
    "entries": [
      {
        "row": 0,
        "col": 0,
        "value": 2
      },
      {
        "row": 0,
        "col": 1,
        "value": -1
      },
      {
        "row": 1,
        "col": 0,
        "value": -1
      },
      {
        "row": 1,
        "col": 1,
        "value": 2
      },
      {
        "row": 1,
        "col": 2,
        "value": -1
      },
      {
        "row": 2,
        "col": 1,
        "value": -1
      },
      {
        "row": 2,
        "col": 2,
        "value": 2
      }
    ],
    "vector": [
      1,
      1,
      1
    ]
  },
  "quad_integral": {
    "expression": "sin(x)",
    "variable": "x",
    "lower": 0,
    "upper": 3.141592653589793
  },
  "low_rank_svd": {
    "matrix": [
      [
        -2,
        -2
      ],
      [
        -1,
        -1
      ],
      [
        1,
        1
      ],
      [
        2,
        2
      ]
    ],
    "rank": 1
  },
  "entropy_divergence": {
    "p": [
      0.5,
      0.25,
      0.25
    ],
    "q": [
      0.25,
      0.5,
      0.25
    ],
    "joint": [
      [
        0.4,
        0.1
      ],
      [
        0.1,
        0.4
      ]
    ],
    "base": "bits"
  },
  "ctmc_transition": {
    "generator": [
      [
        -0.5,
        0.5
      ],
      [
        0.25,
        -0.25
      ]
    ],
    "t": 2
  },
  "markov_absorption": {
    "transition": [
      [
        0.5,
        0.5,
        0
      ],
      [
        0,
        0.5,
        0.5
      ],
      [
        0,
        0,
        1
      ]
    ],
    "absorbing": [
      2
    ],
    "start": 0
  },
  "sparse_poisson_2d_cg": {
    "nx": 4,
    "ny": 4,
    "rhs": "ones",
    "tolerance": 1e-10
  },
  "sparse_eigenmodes_2d": {
    "nx": 4,
    "ny": 4,
    "k": 3
  },
  "fem_poisson_2d": {
    "refinement": 2,
    "load": 1
  },
  "nonlinear_least_squares": {
    "model": "exp",
    "x": [
      0,
      1,
      2
    ],
    "y": [
      2,
      4,
      8
    ],
    "initial": [
      1,
      0.5
    ]
  },
  "root_system": {
    "system": "circle_line",
    "start": [
      0.7,
      0.7
    ]
  },
  "interpolation": {
    "x": [
      0,
      1,
      2,
      3
    ],
    "y": [
      0,
      1,
      4,
      9
    ],
    "query": [
      1.5
    ],
    "method": "cubic"
  },
  "distribution_eval": {
    "distribution": "normal",
    "parameters": {
      "mean": 0,
      "std": 1
    },
    "points": [
      0
    ],
    "quantiles": [
      0.5
    ]
  },
  "quasi_monte_carlo": {
    "function": "sum_squares",
    "dimensions": 2,
    "samples_power": 8
  },
  "signal_filter": {
    "samples": [
      0.0,
      0.6008614917118811,
      -0.04520273898138155,
      0.0742319265384409,
      0.9572819322492919,
      0.5877852522924734,
      0.20901884778111146,
      1.0644058689220248,
      1.1382205516482526,
      0.42929879431844287,
      0.9510565162951532,
      1.457815508876266,
      0.7041341022820368,
      0.7041341022820347,
      1.4578155088762648,
      0.9510565162951542,
      0.429298794318442,
      1.1382205516482495,
      1.0644058689220264,
      0.2090188477811128,
      0.5877852522924725,
      0.9572819322492928,
      0.07423192653844513,
      -0.04520273898138344,
      0.60086149171188,
      2.8173066186755004e-15,
      -0.6008614917118814,
      0.045202738981379775,
      -0.07423192653843763,
      -0.9572819322492903,
      -0.5877852522924738,
      -0.20901884778111068,
      -1.0644058689220222,
      -1.1382205516482542,
      -0.4292987943184445,
      -0.951056516295154,
      -1.4578155088762659,
      -0.7041341022820375,
      -0.704134102282031,
      -1.4578155088762634,
      -0.9510565162951551,
      -0.4292987943184421,
      -1.1382205516482475,
      -1.0644058689220317,
      -0.20901884778111485,
      -0.5877852522924699,
      -0.9572819322492945,
      -0.07423192653844701,
      0.04520273898138838,
      -0.6008614917118803,
      -5.634613237351001e-15,
      0.600861491711881,
      -0.045202738981380136,
      0.07423192653843863,
      0.95728193224929,
      0.5877852522924802,
      0.20901884778110902,
      1.0644058689220164,
      1.1382205516482622,
      0.4292987943184427,
      0.951056516295151,
      1.4578155088762665,
      0.7041341022820398,
      0.7041341022820289,
      1.4578155088762625,
      0.951056516295165,
      0.4292987943184406,
      1.1382205516482453,
      1.0644058689220328,
      0.20901884778111735,
      0.5877852522924744,
      0.9572819322492939,
      0.07423192653844357,
      -0.045202738981390406,
      0.6008614917118787,
      1.5557347213627503e-14,
      -0.600861491711883,
      0.04520273898137808,
      -0.07423192653842975,
      -0.9572819322492898,
      -0.5877852522924757,
      -0.2090188477811074,
      -1.0644058689220193,
      -1.1382205516482533,
      -0.42929879431844603,
      -0.9510565162951485,
      -1.4578155088762697,
      -0.7041341022820418,
      -0.7041341022820209,
      -1.457815508876266,
      -0.9510565162951606,
      -0.42929879431844276,
      -1.1382205516482442,
      -1.0644058689220306,
      -0.20901884778111607,
      -0.5877852522924647,
      -0.9572819322492986,
      -0.07423192653845156,
      0.04520273898138674,
      -0.6008614917118759,
      -1.1269226474702002e-14,
      0.600861491711886,
      -0.045202738981381746,
      0.0742319265384217,
      0.957281932249291,
      0.5877852522924855,
      0.20901884778110996,
      1.064405868922024,
      1.1382205516482602,
      0.4292987943184438,
      0.9510565162951388,
      1.4578155088762685,
      0.7041341022820498,
      0.7041341022820246,
      1.457815508876259,
      0.9510565162951699,
      0.42929879431843465,
      1.1382205516482469,
      1.064405868922027,
      0.20901884778111607,
      0.5877852522924706,
      0.9572819322492958,
      0.07423192653844812,
      -0.04520273898139457,
      0.6008614917118791,
      2.2968317290378755e-14,
      -0.6008614917118862,
      0.045202738981362456,
      -0.0742319265384268,
      -0.9572819322492924,
      -0.5877852522924951,
      -0.20901884778111002,
      -1.064405868922017,
      -1.1382205516482575,
      -0.4292987943184476,
      -0.9510565162951431,
      -1.4578155088762719,
      -0.7041341022820349,
      -0.704134102282005,
      -1.45781550887626,
      -0.9510565162951518,
      -0.4292987943184412,
      -1.138220551648238,
      -1.0644058689220455,
      -0.20901884778111357,
      -0.5877852522924595,
      -0.9572819322493005,
      -0.074231926538466,
      0.045202738981392626,
      -0.6008614917118744,
      -3.1114694427255005e-14,
      0.600861491711883,
      -0.04520273898136784,
      0.0742319265384418,
      0.9572819322492891,
      0.5877852522924906,
      0.20901884778110247,
      1.0644058689220182,
      1.1382205516482653,
      0.4292987943184505,
      0.9510565162951474,
      1.4578155088762697,
      0.7041341022820541,
      0.7041341022820088,
      1.457815508876262,
      0.9510565162951771,
      0.4292987943184411,
      1.1382205516482418,
      1.064405868922042,
      0.209018847781121,
      0.587785252292464,
      0.9572819322492992,
      0.07423192653846589,
      -0.04520273898138544,
      0.6008614917118794,
      3.037928736713001e-14,
      -0.6008614917118903,
      0.045202738981345136,
      -0.07423192653844524,
      -0.9572819322492905,
      -0.5877852522924862,
      -0.20901884778109492,
      -1.0644058689220217,
      -1.1382205516482597,
      -0.4292987943184476,
      -0.9510565162951519,
      -1.4578155088762683,
      -0.7041341022820506,
      -0.7041341022820122,
      -1.4578155088762628,
      -0.9510565162951715,
      -0.42929879431843526,
      -1.1382205516482242,
      -1.0644058689220408,
      -0.20901884778111973,
      -0.58778525229244,
      -0.957281932249298,
      -0.07423192653846244,
      0.0452027389814082,
      -0.6008614917118686
    ],
    "sample_rate": 100,
    "cutoff": 5,
    "order": 4
  },
  "state_space_discretize": {
    "a": [
      [
        0
      ]
    ],
    "b": [
      [
        1
      ]
    ],
    "c": [
      [
        1
      ]
    ],
    "d": [
      [
        0
      ]
    ],
    "dt": 0.5,
    "method": "zoh"
  },
  "ml_classifier": {
    "points": [
      [
        -2,
        -1
      ],
      [
        -1,
        -2
      ],
      [
        1,
        2
      ],
      [
        2,
        1
      ]
    ],
    "labels": [
      0,
      0,
      1,
      1
    ],
    "query": [
      [
        0.5,
        1.0
      ],
      [
        -1.0,
        -0.5
      ]
    ]
  },
  "time_series_forecast": {
    "series": [
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8,
      9,
      10
    ],
    "lags": 1,
    "steps": 2,
    "trend": "ct"
  },
  "spatial_triangulation": {
    "points": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        0,
        1
      ],
      [
        0.5,
        0.5
      ]
    ]
  },
  "tensor_contract": {
    "equation": "ij,jk->ik",
    "operands": [
      [
        [
          1,
          0
        ],
        [
          0,
          1
        ]
      ],
      [
        [
          1,
          2
        ],
        [
          3,
          4
        ]
      ]
    ]
  },
  "special_functions": {
    "functions": [
      "gamma",
      "erf",
      "j0"
    ],
    "x": [
      0,
      5
    ]
  },
  "cluster_kmeans": {
    "points": [
      [
        -1,
        0
      ],
      [
        -1,
        0.2
      ],
      [
        1,
        0
      ],
      [
        1,
        -0.2
      ]
    ],
    "k": 2,
    "init_centers": [
      [
        -1,
        0
      ],
      [
        1,
        0
      ]
    ]
  },
  "svm_margin_classifier": {
    "x": [
      [
        -2,
        0
      ],
      [
        -1,
        0
      ],
      [
        1,
        0
      ],
      [
        2,
        0
      ]
    ],
    "y": [
      -1,
      -1,
      1,
      1
    ],
    "query": [
      [
        -0.5,
        0
      ],
      [
        0.5,
        0
      ],
      [
        0,
        0
      ]
    ]
  },
  "gaussian_process_surrogate": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "y": [
      0,
      1,
      0
    ],
    "query": [
      [
        1
      ],
      [
        3
      ]
    ],
    "length_scale": 1,
    "alpha": 1e-10
  },
  "torch_conv2d": {
    "image": [
      [
        [
          [
            1,
            2,
            3
          ],
          [
            4,
            5,
            6
          ],
          [
            7,
            8,
            9
          ]
        ]
      ]
    ],
    "kernel": [
      [
        [
          [
            1,
            0
          ],
          [
            0,
            -1
          ]
        ]
      ]
    ]
  },
  "bayesian_linear_update": {
    "prior_mean": [
      0,
      0
    ],
    "prior_cov": [
      [
        10,
        0
      ],
      [
        0,
        10
      ]
    ],
    "x": [
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        1,
        2
      ]
    ],
    "y": [
      1,
      3,
      5
    ],
    "noise_variance": 1
  },
  "optimal_transport_sinkhorn": {
    "a": [
      0.5,
      0.5
    ],
    "b": [
      0.25,
      0.75
    ],
    "cost": [
      [
        0,
        1
      ],
      [
        1,
        0
      ]
    ],
    "epsilon": 0.1,
    "tolerance": 1e-12
  },
  "kepler_propagate": {
    "mu": 398600.4418,
    "a_km": 7000,
    "e": 0.01,
    "i_deg": 28.5,
    "raan_deg": 40,
    "argp_deg": 20,
    "nu_deg": 0,
    "dt_s": 600
  },
  "rigid_body_attitude": {
    "euler_deg": [
      30,
      20,
      10
    ],
    "sequence": "zyx",
    "dt_s": 10,
    "body_rate": [
      0.01,
      -0.02,
      0.03
    ]
  },
  "heat_equation_1d": {
    "nx": 33,
    "alpha": 0.1,
    "length": 1,
    "dt": 0.01,
    "steps": 50,
    "initial": "sin_pi"
  },
  "beam_deflection_euler": {
    "beam": "simply_supported",
    "load": "uniform",
    "L": 2,
    "w": 1000,
    "E": 200000000000,
    "I": 8e-06
  },
  "latin_hypercube_design": {
    "dimensions": 2,
    "samples": 4,
    "scramble": false,
    "seed": 7
  },
  "nearest_neighbors": {
    "points": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        2
      ]
    ],
    "query": [
      [
        0.9,
        0.1
      ]
    ],
    "k": 2
  },
  "classification_metrics": {
    "y_true": [
      0,
      0,
      1,
      1
    ],
    "y_score": [
      0.1,
      0.4,
      0.35,
      0.8
    ],
    "threshold": 0.5
  },
  "covariance_shrinkage": {
    "samples": [
      [
        1,
        2
      ],
      [
        2,
        1
      ],
      [
        3,
        4
      ],
      [
        4,
        3
      ]
    ],
    "method": "ledoit_wolf"
  },
  "bvp_solve": {
    "problem": "sin_dirichlet",
    "x0": 0,
    "x1": 1.5707963267948966,
    "ya": 0,
    "yb": 1,
    "nodes": 8
  },
  "matrix_exponential_action": {
    "matrix": [
      [
        0,
        -1
      ],
      [
        1,
        0
      ]
    ],
    "vector": [
      1,
      0
    ],
    "t": 1.5707963267948966
  },
  "modal_analysis": {
    "mass": [
      [
        2,
        0
      ],
      [
        0,
        1
      ]
    ],
    "stiffness": [
      [
        6,
        -2
      ],
      [
        -2,
        4
      ]
    ]
  },
  "controllability_observability": {
    "a": [
      [
        0,
        1
      ],
      [
        -2,
        -3
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "c": [
      [
        1,
        0
      ]
    ]
  },
  "geodetic_ecef": {
    "lat_deg": 0,
    "lon_deg": 0,
    "height_m": 0
  },
  "procrustes_align": {
    "source": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "target": [
      [
        1,
        1
      ],
      [
        1,
        2
      ],
      [
        0,
        1
      ]
    ],
    "allow_reflection": false
  },
  "linear_assignment": {
    "cost": [
      [
        4,
        1,
        3
      ],
      [
        2,
        0,
        5
      ],
      [
        3,
        2,
        2
      ]
    ]
  },
  "nnls_fit": {
    "a": [
      [
        1,
        0
      ],
      [
        0,
        1
      ],
      [
        1,
        1
      ]
    ],
    "b": [
      1,
      2,
      3
    ]
  },
  "unscented_transform": {
    "mean": [
      2
    ],
    "covariance": [
      [
        0.25
      ]
    ],
    "function": "square"
  },
  "frequency_response_bode": {
    "a": [
      [
        0,
        1
      ],
      [
        -2,
        -3
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "c": [
      [
        1,
        0
      ]
    ],
    "d": [
      [
        0
      ]
    ],
    "w": [
      0.1,
      1,
      10
    ]
  },
  "mpc_quadratic": {
    "a": [
      [
        1,
        1
      ],
      [
        0,
        1
      ]
    ],
    "b": [
      [
        0.5
      ],
      [
        1
      ]
    ],
    "x0": [
      2,
      0
    ],
    "horizon": 8,
    "u_max": 1,
    "q_weight": 1,
    "r_weight": 0.1,
    "terminal_weight": 10
  },
  "system_identification_arx": {
    "y": [
      0,
      2,
      5,
      8.5,
      12.25
    ],
    "u": [
      1,
      2,
      3,
      4,
      5
    ],
    "na": 1,
    "nb": 1,
    "include_intercept": true
  },
  "particle_filter_1d": {
    "measurements": [
      1,
      1,
      1,
      1
    ],
    "particles": 512,
    "seed": 7,
    "process_std": 0.05,
    "measurement_std": 0.25
  },
  "nbody_propagate": {
    "masses": [
      1,
      0.001
    ],
    "positions": [
      [
        0,
        0
      ],
      [
        1,
        0
      ]
    ],
    "velocities": [
      [
        0,
        0
      ],
      [
        0,
        1
      ]
    ],
    "t1": 1,
    "steps": 64
  },
  "hohmann_transfer": {
    "r1_km": 6678,
    "r2_km": 42164,
    "mu": 398600.4418
  },
  "site_altaz": {
    "lat_deg": 51.5,
    "lon_deg": 0,
    "height_m": 0,
    "ra_deg": 37.95,
    "dec_deg": 89.26,
    "time": "2026-01-01T00:00:00"
  },
  "dbscan_cluster": {
    "points": [
      [
        0,
        0
      ],
      [
        0.1,
        0
      ],
      [
        5,
        5
      ]
    ],
    "eps": 0.2,
    "min_samples": 2
  },
  "gaussian_mixture_fit": {
    "points": [
      [
        -2
      ],
      [
        -1.8
      ],
      [
        2
      ],
      [
        2.2
      ]
    ],
    "components": 2,
    "seed": 7
  },
  "isolation_forest_anomaly": {
    "points": [
      [
        0
      ],
      [
        0.1
      ],
      [
        -0.1
      ],
      [
        10
      ]
    ],
    "contamination": 0.25,
    "seed": 7
  },
  "kernel_pca_embed": {
    "points": [
      [
        1,
        0
      ],
      [
        0,
        1
      ],
      [
        -1,
        0
      ],
      [
        0,
        -1
      ]
    ],
    "kernel": "rbf",
    "components": 2,
    "gamma": 1
  },
  "spectral_coherence": {
    "x": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1
    ],
    "y": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1
    ],
    "fs": 8,
    "nperseg": 8
  },
  "hilbert_envelope": {
    "samples": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1
    ],
    "fs": 8
  },
  "lambert_transfer": {
    "mu": 398600.4418,
    "r1_km": [
      7000,
      0,
      0
    ],
    "r2_km": [
      0,
      7000,
      0
    ],
    "tof_s": 1200
  },
  "ground_track_geodetic": {
    "a_km": 6778,
    "e": 0,
    "i_deg": 51.6,
    "epochs_s": [
      0,
      600
    ]
  },
  "eclipse_geometry": {
    "sat_eci_km": [
      -7000,
      0,
      0
    ],
    "sun_eci_km": [
      149597870,
      0,
      0
    ]
  },
  "pid_step_response": {
    "num": [
      1
    ],
    "den": [
      1,
      2,
      1
    ],
    "kp": 2,
    "ki": 1,
    "kd": 0
  },
  "lyapunov_solve": {
    "a": [
      [
        -1,
        0
      ],
      [
        0,
        -2
      ]
    ],
    "q": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ]
  },
  "wave_equation_1d": {
    "nx": 33,
    "c": 1,
    "dt": 0.002,
    "steps": 100,
    "initial": "sin_pi"
  },
  "max_flow_min_cut": {
    "edges": [
      {
        "source": "s",
        "target": "a",
        "capacity": 3
      },
      {
        "source": "s",
        "target": "b",
        "capacity": 2
      },
      {
        "source": "a",
        "target": "t",
        "capacity": 2
      },
      {
        "source": "b",
        "target": "t",
        "capacity": 4
      }
    ],
    "source": "s",
    "sink": "t"
  },
  "graph_community_louvain": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 3
      },
      {
        "source": "c",
        "target": "d",
        "weight": 3
      },
      {
        "source": "b",
        "target": "c",
        "weight": 0.1
      }
    ]
  },
  "persistent_homology_h0": {
    "points": [
      [
        0,
        0
      ],
      [
        0,
        1
      ],
      [
        5,
        5
      ]
    ]
  },
  "lasso_regression": {
    "x": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        2,
        0
      ],
      [
        3,
        0
      ]
    ],
    "y": [
      0,
      1,
      2,
      3
    ],
    "alpha": 0.01
  },
  "permutation_importance": {
    "x": [
      [
        0,
        0
      ],
      [
        0,
        1
      ],
      [
        2,
        0
      ],
      [
        2,
        1
      ]
    ],
    "y": [
      0,
      0,
      1,
      1
    ]
  },
  "tsne_embed": {
    "points": [
      [
        0,
        0
      ],
      [
        0,
        1
      ],
      [
        8,
        8
      ],
      [
        8,
        9
      ]
    ],
    "perplexity": 2
  },
  "bayesian_network_inference": {
    "edges": [
      [
        "v0",
        "v1"
      ],
      [
        "v1",
        "v2"
      ],
      [
        "v2",
        "v3"
      ],
      [
        "v3",
        "v4"
      ],
      [
        "v4",
        "v5"
      ],
      [
        "v5",
        "v6"
      ],
      [
        "v6",
        "v7"
      ],
      [
        "v7",
        "v8"
      ],
      [
        "v8",
        "v9"
      ],
      [
        "v9",
        "v10"
      ],
      [
        "v10",
        "v11"
      ],
      [
        "v11",
        "v12"
      ],
      [
        "v12",
        "v13"
      ],
      [
        "v13",
        "v14"
      ],
      [
        "v14",
        "v15"
      ],
      [
        "v15",
        "v16"
      ],
      [
        "v16",
        "v17"
      ],
      [
        "v17",
        "v18"
      ],
      [
        "v18",
        "v19"
      ],
      [
        "v19",
        "v20"
      ],
      [
        "v20",
        "v21"
      ],
      [
        "v21",
        "v22"
      ],
      [
        "v22",
        "v23"
      ],
      [
        "v23",
        "v24"
      ],
      [
        "v24",
        "v25"
      ],
      [
        "v25",
        "v26"
      ],
      [
        "v26",
        "v27"
      ],
      [
        "v27",
        "v28"
      ],
      [
        "v28",
        "v29"
      ],
      [
        "v29",
        "v30"
      ],
      [
        "v30",
        "v31"
      ]
    ],
    "query": "v31",
    "evidence": {
      "v0": 1,
      "v1": 1,
      "v2": 1,
      "v3": 1,
      "v4": 1,
      "v5": 1,
      "v6": 1,
      "v7": 1,
      "v8": 1,
      "v9": 1,
      "v10": 1,
      "v11": 1,
      "v12": 1,
      "v13": 1,
      "v14": 1,
      "v15": 1,
      "v16": 1,
      "v17": 1,
      "v18": 1,
      "v19": 1,
      "v20": 1,
      "v21": 1,
      "v22": 1,
      "v23": 1,
      "v24": 1,
      "v25": 1,
      "v26": 1,
      "v27": 1,
      "v28": 1,
      "v29": 1,
      "v30": 1
    }
  },
  "mcmc_metropolis": {
    "target": "normal",
    "mean": 2,
    "std": 1,
    "steps": 2000,
    "seed": 7
  },
  "welch_psd": {
    "samples": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1
    ],
    "sample_rate": 8
  },
  "pca_decompose": {
    "x": [
      [
        -1,
        0
      ],
      [
        0,
        0
      ],
      [
        1,
        0
      ]
    ],
    "components": 1
  },
  "nmf_factorization": {
    "matrix": [
      [
        1,
        1
      ],
      [
        1,
        1
      ]
    ],
    "rank": 1,
    "iterations": 1000,
    "seed": 7
  },
  "cca_analysis": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "y": [
      [
        0
      ],
      [
        2
      ],
      [
        4
      ],
      [
        6
      ]
    ],
    "components": 1
  },
  "logistic_regression_fit": {
    "x": [
      [
        -2
      ],
      [
        -1
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "y": [
      0,
      0,
      1,
      1
    ],
    "query": [
      [
        -1.5
      ],
      [
        1.5
      ]
    ],
    "c": 10
  },
  "random_forest_classifier": {
    "x": [
      [
        -2
      ],
      [
        -1
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "y": [
      0,
      0,
      1,
      1
    ],
    "query": [
      [
        -1.5
      ],
      [
        1.5
      ]
    ],
    "trees": 20,
    "seed": 7
  },
  "gaussian_kde_density": {
    "samples": [
      [
        -1
      ],
      [
        0
      ],
      [
        1
      ]
    ],
    "points": [
      [
        0
      ]
    ]
  },
  "hypothesis_test": {
    "test": "ttest_1samp",
    "sample": [
      1,
      2,
      3
    ],
    "popmean": 2
  },
  "bootstrap_ci": {
    "sample": [
      1,
      2,
      3,
      4
    ],
    "statistic": "mean",
    "resamples": 500,
    "seed": 7
  },
  "anova_oneway": {
    "groups": [
      [
        1,
        2,
        3
      ],
      [
        2,
        3,
        4
      ],
      [
        8,
        9,
        10
      ]
    ]
  },
  "stft_spectrogram": {
    "samples": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1
    ],
    "sample_rate": 8,
    "nperseg": 8
  },
  "cross_correlation": {
    "x": [
      0,
      1,
      0
    ],
    "y": [
      0,
      1,
      0
    ]
  },
  "peak_detection": {
    "samples": [
      0,
      1,
      0,
      2,
      0
    ],
    "height": 0.5
  },
  "convex_hull": {
    "points": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        0,
        1
      ],
      [
        0.5,
        0.5
      ]
    ]
  },
  "voronoi_diagram": {
    "points": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        0,
        1
      ]
    ]
  },
  "pole_placement": {
    "a": [
      [
        0,
        1
      ],
      [
        -2,
        -3
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "poles": [
      -2,
      -3
    ]
  },
  "riccati_solve": {
    "a": [
      [
        0,
        1
      ],
      [
        -2,
        -3
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "q": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "r": [
      [
        1
      ]
    ]
  },
  "quantile_regression": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "y": [
      1,
      3,
      5,
      7
    ],
    "quantile": 0.5
  },
  "stl_decompose": {
    "series": [
      10,
      12,
      10,
      12,
      11,
      13,
      11,
      13
    ],
    "period": 2
  },
  "kaplan_meier_survival": {
    "durations": [
      1,
      2,
      3
    ],
    "events": [
      1,
      0,
      1
    ]
  },
  "gaussian_copula_fit": {
    "samples": [
      [
        0.1,
        0.2
      ],
      [
        0.4,
        0.5
      ],
      [
        0.9,
        0.8
      ],
      [
        0.7,
        0.6
      ]
    ]
  },
  "ica_unmix": {
    "samples": [
      [
        0,
        0
      ],
      [
        1,
        2
      ],
      [
        2,
        1
      ],
      [
        -1,
        -2
      ],
      [
        -2,
        -1
      ]
    ],
    "components": 2
  },
  "nearest_correlation_sdp": {
    "matrix": [
      [
        1,
        1.2
      ],
      [
        1.2,
        1
      ]
    ]
  },
  "tsp_route_ortools": {
    "distance": [
      [
        0,
        1,
        2,
        1
      ],
      [
        1,
        0,
        1,
        2
      ],
      [
        2,
        1,
        0,
        1
      ],
      [
        1,
        2,
        1,
        0
      ]
    ],
    "start": 0
  },
  "job_shop_schedule": {
    "jobs": [
      [
        [
          0,
          3
        ],
        [
          1,
          2
        ]
      ],
      [
        [
          1,
          2
        ],
        [
          0,
          1
        ]
      ]
    ]
  },
  "min_cost_flow": {
    "supplies": {
      "s": 2,
      "a": 0,
      "t": -2
    },
    "edges": [
      {
        "source": "s",
        "target": "a",
        "capacity": 2,
        "cost": 1
      },
      {
        "source": "a",
        "target": "t",
        "capacity": 2,
        "cost": 2
      },
      {
        "source": "s",
        "target": "t",
        "capacity": 2,
        "cost": 5
      }
    ]
  },
  "voronoi_cell_areas": {
    "points": [
      [
        0.25,
        0.25
      ],
      [
        0.75,
        0.25
      ],
      [
        0.25,
        0.75
      ],
      [
        0.75,
        0.75
      ]
    ],
    "bbox": [
      0,
      0,
      1,
      1
    ]
  },
  "black_scholes_greeks": {
    "spot": 100,
    "strike": 100,
    "rate": 0.05,
    "vol": 0.2,
    "time": 1
  },
  "cvar_risk": {
    "losses": [
      0,
      1,
      2,
      10
    ],
    "alpha": 0.75
  },
  "reaction_diffusion_1d": {
    "nx": 21,
    "diffusion": 0.01,
    "reaction": 1,
    "t1": 0.1,
    "initial": "pulse"
  },
  "sobol_sensitivity": {
    "function": "linear_1_2",
    "bounds": [
      [
        0,
        1
      ],
      [
        0,
        1
      ]
    ],
    "samples_power": 8
  },
  "global_optimization": {
    "function": "rastrigin",
    "bounds": [
      [
        -5.12,
        5.12
      ],
      [
        -5.12,
        5.12
      ]
    ],
    "seed": 7
  },
  "viterbi_decode": {
    "transition": [
      [
        0.9,
        0.1
      ],
      [
        0.2,
        0.8
      ]
    ],
    "emission": [
      [
        0.8,
        0.2
      ],
      [
        0.1,
        0.9
      ]
    ],
    "observations": [
      0,
      0,
      1,
      1
    ],
    "start": [
      0.7,
      0.3
    ]
  },
  "kalman_rts_smoother_1d": {
    "measurements": [
      0,
      1,
      2,
      3
    ],
    "initial_velocity": 1,
    "process_variance": 0.001
  },
  "dynamic_time_warping": {
    "x": [
      0,
      1,
      2,
      3
    ],
    "y": [
      0,
      1,
      1,
      2,
      3
    ]
  },
  "chebyshev_approximation": {
    "function": "sin",
    "degree": 9,
    "domain": [
      -1,
      1
    ],
    "samples": 129
  },
  "spectral_differentiation": {
    "function": "exp",
    "nodes": 17
  },
  "fourier_series": {
    "function": "sin_plus_cos",
    "harmonics": 3,
    "samples": 1024
  },
  "robust_regression_huber": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ],
      [
        5
      ]
    ],
    "y": [
      1,
      3,
      5,
      7,
      9,
      100
    ]
  },
  "theil_sen_regression": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ],
      [
        5
      ]
    ],
    "y": [
      1,
      3,
      5,
      7,
      9,
      100
    ],
    "seed": 7
  },
  "propensity_score_matching": {
    "treatment": [
      0,
      0,
      0,
      0,
      1,
      1,
      1,
      1
    ],
    "outcome": [
      0,
      1,
      2,
      3,
      2,
      3,
      4,
      5
    ],
    "covariates": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        0.2
      ],
      [
        1.2
      ],
      [
        2.2
      ],
      [
        3.2
      ]
    ]
  },
  "difference_in_differences": {
    "treated_pre": [
      1,
      2
    ],
    "treated_post": [
      5,
      6
    ],
    "control_pre": [
      1,
      1
    ],
    "control_post": [
      2,
      2
    ]
  },
  "two_stage_least_squares": {
    "y": [
      1,
      3,
      5,
      7,
      9
    ],
    "x_endog": [
      0,
      1,
      2,
      3,
      4
    ],
    "instruments": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ]
    ]
  },
  "spectral_graph_partition": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 3
      },
      {
        "source": "c",
        "target": "d",
        "weight": 3
      },
      {
        "source": "b",
        "target": "c",
        "weight": 0.1
      }
    ]
  },
  "matrix_completion_low_rank": {
    "rows": 2,
    "cols": 2,
    "rank": 1,
    "iterations": 20,
    "observations": [
      {
        "row": 0,
        "col": 0,
        "value": 1
      },
      {
        "row": 0,
        "col": 1,
        "value": 2
      },
      {
        "row": 1,
        "col": 0,
        "value": 2
      },
      {
        "row": 1,
        "col": 1,
        "value": 4
      }
    ]
  },
  "lie_bracket_2d": {
    "f": "rotation",
    "g": "constant_x",
    "point": [
      1,
      2
    ]
  },
  "discrete_riccati_solve": {
    "a": [
      [
        1,
        1
      ],
      [
        0,
        1
      ]
    ],
    "b": [
      [
        0
      ],
      [
        1
      ]
    ],
    "q": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "r": [
      [
        1
      ]
    ]
  },
  "autodiff_jvp_vjp": {
    "function": "square_sum",
    "point": [
      2,
      3
    ],
    "direction": [
      1,
      1
    ]
  },
  "neural_tangent_kernel": {
    "samples": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "hidden_units": 8,
    "seed": 3
  },
  "ode_parameter_sensitivity": {
    "model": "exponential",
    "parameter": 0.5,
    "initial": 1,
    "t1": 2,
    "steps": 32
  },
  "extended_kalman_filter": {
    "measurements": [
      1,
      4,
      9
    ],
    "initial_state": 0.9,
    "measurement_variance": 0.001
  },
  "relative_orbit_cw": {
    "state0": [
      0,
      0,
      0,
      0,
      0,
      0
    ],
    "t1": 7200,
    "steps": 8
  },
  "wahba_attitude_determination": {
    "reference_vectors": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "body_vectors": [
      [
        0,
        -1,
        0
      ],
      [
        1,
        0,
        0
      ],
      [
        0,
        0,
        1
      ]
    ]
  },
  "dmd_modes": {
    "snapshots": [
      [
        1
      ],
      [
        2
      ],
      [
        4
      ],
      [
        8
      ],
      [
        16
      ]
    ],
    "rank": 1
  },
  "second_order_cone_program": {
    "objective": [
      -1,
      0
    ],
    "norm_bound": 2
  },
  "gmres_solve": {
    "matrix": [
      [
        4,
        0
      ],
      [
        0,
        2
      ]
    ],
    "vector": [
      8,
      6
    ],
    "rtol": 1e-10
  },
  "matrix_functions": {
    "matrix": [
      [
        4,
        0
      ],
      [
        0,
        9
      ]
    ],
    "function": "sqrt"
  },
  "multitaper_psd": {
    "samples": [
      0.0,
      0.3826834323650898,
      0.7071067811865475,
      0.9238795325112867,
      1.0,
      0.9238795325112867,
      0.7071067811865476,
      0.3826834323650899,
      1.2246467991473532e-16,
      -0.38268343236508967,
      -0.7071067811865475,
      -0.9238795325112865,
      -1.0,
      -0.9238795325112866,
      -0.7071067811865477,
      -0.3826834323650904,
      -2.4492935982947064e-16,
      0.38268343236508995,
      0.7071067811865474,
      0.9238795325112865,
      1.0,
      0.9238795325112867,
      0.7071067811865485,
      0.3826834323650905,
      3.6739403974420594e-16,
      -0.38268343236508984,
      -0.7071067811865479,
      -0.9238795325112864,
      -1.0,
      -0.9238795325112867,
      -0.7071067811865485,
      -0.3826834323650906,
      -4.898587196589413e-16,
      0.3826834323650897,
      0.7071067811865478,
      0.9238795325112864,
      1.0,
      0.9238795325112868,
      0.7071067811865486,
      0.3826834323650907,
      6.123233995736766e-16,
      -0.38268343236508795,
      -0.7071067811865477,
      -0.9238795325112863,
      -1.0,
      -0.9238795325112868,
      -0.7071067811865487,
      -0.3826834323650892,
      -7.347880794884119e-16,
      0.38268343236508784,
      0.7071067811865477,
      0.9238795325112863,
      1.0,
      0.9238795325112868,
      0.7071067811865488,
      0.38268343236508934,
      8.572527594031472e-16,
      -0.38268343236508773,
      -0.7071067811865476,
      -0.9238795325112863,
      -1.0,
      -0.923879532511287,
      -0.7071067811865488,
      -0.38268343236508945,
      -9.797174393178826e-16,
      0.3826834323650876,
      0.7071067811865475,
      0.9238795325112862,
      1.0,
      0.923879532511287,
      0.7071067811865489,
      0.38268343236508956,
      1.102182119232618e-15,
      -0.3826834323650875,
      -0.7071067811865474,
      -0.9238795325112862,
      -1.0,
      -0.9238795325112871,
      -0.707106781186549,
      -0.38268343236508967,
      -1.2246467991473533e-15,
      0.3826834323650874,
      0.7071067811865448,
      0.9238795325112874,
      1.0,
      0.9238795325112871,
      0.7071067811865491,
      0.38268343236509306,
      4.899825157862589e-15,
      -0.38268343236509056,
      -0.7071067811865472,
      -0.9238795325112861,
      -1.0,
      -0.9238795325112885,
      -0.7071067811865467,
      -0.3826834323650899,
      -1.4695761589768238e-15,
      0.3826834323650872,
      0.7071067811865446,
      0.9238795325112874,
      1.0,
      0.9238795325112872,
      0.7071067811865492,
      0.3826834323650933,
      -1.9606728399089416e-15,
      -0.38268343236509034,
      -0.707106781186547,
      -0.923879532511286,
      -1.0,
      -0.9238795325112886,
      -0.7071067811865468,
      -0.3826834323650901,
      -1.7145055188062944e-15,
      0.38268343236508695,
      0.7071067811865444,
      0.9238795325112873,
      1.0,
      0.9238795325112873,
      0.7071067811865495,
      0.3826834323650935,
      5.3896838775215305e-15,
      -0.3826834323650901,
      -0.7071067811865468,
      -0.9238795325112859,
      -1.0,
      -0.9238795325112887,
      -0.707106781186547,
      -0.38268343236509034
    ],
    "sample_rate": 128,
    "time_bandwidth": 3,
    "tapers": 4
  },
  "change_point_cusum": {
    "series": [
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      0,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1
    ],
    "min_segment": 5
  },
  "multiple_testing_fdr": {
    "p_values": [
      0.001,
      0.01,
      0.2,
      0.9
    ],
    "alpha": 0.05
  },
  "causal_ate_aipw": {
    "treatment": [
      0,
      0,
      0,
      1,
      1,
      1
    ],
    "outcome": [
      0,
      1,
      2,
      2,
      3,
      4
    ],
    "covariates": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ]
  },
  "hankel_singular_values": {
    "a": [
      [
        -1
      ]
    ],
    "b": [
      [
        1
      ]
    ],
    "c": [
      [
        1
      ]
    ]
  },
  "graphical_lasso_precision": {
    "samples": [
      [
        -3,
        0
      ],
      [
        -2,
        1
      ],
      [
        -1,
        -1
      ],
      [
        0,
        0
      ],
      [
        1,
        1
      ],
      [
        2,
        -1
      ],
      [
        3,
        0
      ],
      [
        4,
        1
      ]
    ],
    "alpha": 0.1
  },
  "sparse_lsmr_least_squares": {
    "matrix": [
      [
        1,
        0
      ],
      [
        0,
        1
      ],
      [
        1,
        1
      ]
    ],
    "vector": [
      1,
      2,
      3
    ]
  },
  "bayesian_optimization_acquisition": {
    "observed_x": [
      [
        -1
      ],
      [
        0
      ],
      [
        1
      ]
    ],
    "observed_y": [
      0,
      1,
      0
    ],
    "candidates": [
      [
        0
      ],
      [
        0.5
      ],
      [
        2
      ]
    ],
    "kind": "upper_confidence_bound",
    "kappa": 0
  },
  "basis_pursuit_l1": {
    "dictionary": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "observation": [
      3,
      0
    ],
    "tolerance": 1e-07
  },
  "orthogonal_matching_pursuit": {
    "dictionary": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "observation": [
      0,
      4
    ],
    "nonzero_count": 1
  },
  "randomized_svd": {
    "matrix": [
      [
        1,
        0
      ],
      [
        0,
        2
      ],
      [
        0,
        0
      ]
    ],
    "components": 2,
    "seed": 3
  },
  "isomap_embedding": {
    "points": [
      [
        1.0,
        0.0
      ],
      [
        0.8775825618903728,
        0.479425538604203
      ],
      [
        0.5403023058681398,
        0.8414709848078965
      ],
      [
        0.0707372016677029,
        0.9974949866040544
      ],
      [
        -0.4161468365471424,
        0.9092974268256817
      ],
      [
        -0.8011436155469337,
        0.5984721441039564
      ]
    ],
    "neighbors": 2,
    "components": 1
  },
  "bayesian_gaussian_mixture": {
    "samples": [
      [
        -2
      ],
      [
        -2.1
      ],
      [
        -1.9
      ],
      [
        2
      ],
      [
        2.1
      ],
      [
        1.9
      ]
    ],
    "components": 4,
    "seed": 4
  },
  "gaussian_quadrature": {
    "rule": "legendre",
    "order": 4
  },
  "stochastic_differential_equation": {
    "model": "geometric_brownian",
    "x0": 1,
    "drift": 0,
    "volatility": 0,
    "steps": 8,
    "paths": 4,
    "seed": 1
  },
  "gaussian_process_classifier": {
    "x": [
      [
        -2
      ],
      [
        -1
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "y": [
      0,
      0,
      1,
      1
    ],
    "predict": [
      [
        -2
      ],
      [
        2
      ]
    ]
  },
  "nonlinear_mpc_casadi": {
    "x0": 1,
    "target": 0,
    "horizon": 4,
    "dt": 0.1,
    "u_bound": 2
  },
  "j2_orbit_precession": {
    "j2": 0
  },
  "unscented_kalman_filter": {
    "measurements": [
      1,
      4,
      9
    ],
    "initial_state": 0.9,
    "measurement_variance": 0.001
  },
  "truss_static_analysis": {
    "nodes": [
      [
        0,
        0
      ],
      [
        1,
        0
      ]
    ],
    "elements": [
      {
        "node_i": 0,
        "node_j": 1,
        "area": 1,
        "young_modulus": 1000
      }
    ],
    "fixed_dofs": [
      0,
      1,
      3
    ],
    "loads": [
      0,
      0,
      1000,
      0
    ]
  },
  "extreme_value_fit": {
    "samples": [
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8
    ],
    "distribution": "genextreme",
    "probability": 0.9
  },
  "trust_constr_nlp": {
    "problem": "sphere_linear",
    "start": [
      0.2,
      0.2
    ],
    "maxiter": 100
  },
  "wasserstein_barycenter_sinkhorn": {
    "histograms": [
      [
        1,
        0,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "support": [
      0,
      1,
      2
    ],
    "regularization": 0.05,
    "iterations": 200
  },
  "hamiltonian_monte_carlo": {
    "target": "standard_normal",
    "initial": [
      0,
      0
    ],
    "samples": 120,
    "burn_in": 20,
    "step_size": 0.15,
    "leapfrog_steps": 4,
    "seed": 2
  },
  "fisher_information_metric": {
    "model": "bernoulli_probability",
    "observations": [
      0,
      1,
      1,
      0
    ],
    "parameter": [
      0.5
    ]
  },
  "se3_exp_log": {
    "twist": [
      1,
      2,
      3,
      0.01,
      -0.02,
      0.03
    ]
  },
  "savitzky_golay_smooth": {
    "samples": [
      0,
      1,
      2,
      3,
      4,
      5,
      6
    ],
    "window_length": 5,
    "polyorder": 1
  },
  "spline_smoothing_regression": {
    "x": [
      0,
      1,
      2,
      3
    ],
    "y": [
      0,
      1,
      4,
      9
    ],
    "query": [
      1.5
    ],
    "smoothing": 0,
    "derivative": 1
  },
  "kalman_em_1d": {
    "measurements": [
      0,
      0.1,
      0.2,
      0.3
    ],
    "iterations": 3
  },
  "fractional_derivative": {
    "samples": [
      0,
      1,
      2,
      3
    ],
    "order": 1,
    "dt": 1,
    "terms": 4
  },
  "polynomial_chaos_expansion": {
    "samples": [
      [
        -1
      ],
      [
        0
      ],
      [
        1
      ]
    ],
    "values": [
      -1,
      1,
      3
    ],
    "basis": "legendre",
    "order": 1
  },
  "morlet_scalogram": {
    "samples": [
      0.0,
      0.3826834323650898,
      0.7071067811865475,
      0.9238795325112867,
      1.0,
      0.9238795325112867,
      0.7071067811865476,
      0.3826834323650899,
      1.2246467991473532e-16,
      -0.38268343236508967,
      -0.7071067811865475,
      -0.9238795325112865,
      -1.0,
      -0.9238795325112866,
      -0.7071067811865477,
      -0.3826834323650904,
      -2.4492935982947064e-16,
      0.38268343236508995,
      0.7071067811865474,
      0.9238795325112865,
      1.0,
      0.9238795325112867,
      0.7071067811865485,
      0.3826834323650905,
      3.6739403974420594e-16,
      -0.38268343236508984,
      -0.7071067811865479,
      -0.9238795325112864,
      -1.0,
      -0.9238795325112867,
      -0.7071067811865485,
      -0.3826834323650906,
      -4.898587196589413e-16,
      0.3826834323650897,
      0.7071067811865478,
      0.9238795325112864,
      1.0,
      0.9238795325112868,
      0.7071067811865486,
      0.3826834323650907,
      6.123233995736766e-16,
      -0.38268343236508795,
      -0.7071067811865477,
      -0.9238795325112863,
      -1.0,
      -0.9238795325112868,
      -0.7071067811865487,
      -0.3826834323650892,
      -7.347880794884119e-16,
      0.38268343236508784,
      0.7071067811865477,
      0.9238795325112863,
      1.0,
      0.9238795325112868,
      0.7071067811865488,
      0.38268343236508934,
      8.572527594031472e-16,
      -0.38268343236508773,
      -0.7071067811865476,
      -0.9238795325112863,
      -1.0,
      -0.923879532511287,
      -0.7071067811865488,
      -0.38268343236508945
    ],
    "sample_rate": 16,
    "scales": [
      2,
      4
    ]
  },
  "koopman_edmd": {
    "states": [
      [
        1
      ],
      [
        2
      ],
      [
        4
      ],
      [
        8
      ]
    ],
    "degree": 1,
    "regularization": 0
  },
  "spherical_harmonics": {
    "degree": 0,
    "order": 0,
    "theta": [
      0
    ],
    "phi": [
      0
    ]
  },
  "sphere_geodesic": {
    "point": [
      1,
      0,
      0
    ],
    "target": [
      0,
      1,
      0
    ]
  },
  "quaternion_slerp": {
    "start_xyzw": [
      0,
      0,
      0,
      1
    ],
    "end_xyzw": [
      0,
      0,
      1,
      0
    ],
    "times": [
      0,
      0.5,
      1
    ]
  },
  "finite_volume_advection_1d": {
    "initial": [
      1,
      0,
      0,
      0
    ],
    "velocity": 1,
    "dx": 1,
    "dt": 1,
    "steps": 1,
    "boundary": "periodic"
  },
  "radial_basis_interpolation": {
    "points": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "values": [
      0,
      1,
      4
    ],
    "query": [
      [
        1
      ]
    ],
    "kernel": "linear"
  },
  "granger_causality": {
    "cause": [
      0.3,
      1.267983108653334,
      -0.04652908922268162,
      -0.8171073559847304,
      0.4853534944482215,
      0.6736430616593475,
      -0.921092802255916,
      -0.9008038144376307,
      0.5596733821180699,
      0.1277130482303696,
      -1.1574905781386404,
      -0.2411988868077246,
      1.0260425951745034,
      0.0319184059660369,
      -0.7391286821907883,
      0.6471094400172781,
      1.177228537278182,
      -0.32481809286935015,
      -0.5458553734719195,
      0.8487058423408971,
      0.4854326759774398,
      -1.065453268068531,
      -0.5379995057187544,
      0.6931472123693838,
      -0.25471309938837317,
      -1.2478079618425297,
      0.047691988960048504,
      0.8821299910104056,
      -0.39742399534614026,
      -0.6518366512030987,
      0.9233853634631224,
      0.9454705523698602,
      -0.545777487437797,
      -0.19200035368354906,
      1.1029150584226453,
      0.2301357858132416,
      -1.07608182279683,
      -0.1165115502019181,
      0.7184683968722096,
      -0.6190345965982896,
      -1.1852255247863066,
      0.32118299674525946,
      0.6174366495160124,
      -0.7704910088369284,
      -0.46845240180534387,
      1.0901066951725946,
      0.6035059916703419,
      -0.6782713077934851
    ],
    "effect": [
      0.0,
      0.3,
      1.267983108653334,
      -0.04652908922268162,
      -0.8171073559847304,
      0.4853534944482215,
      0.6736430616593475,
      -0.921092802255916,
      -0.9008038144376307,
      0.5596733821180699,
      0.1277130482303696,
      -1.1574905781386404,
      -0.2411988868077246,
      1.0260425951745034,
      0.0319184059660369,
      -0.7391286821907883,
      0.6471094400172781,
      1.177228537278182,
      -0.32481809286935015,
      -0.5458553734719195,
      0.8487058423408971,
      0.4854326759774398,
      -1.065453268068531,
      -0.5379995057187544,
      0.6931472123693838,
      -0.25471309938837317,
      -1.2478079618425297,
      0.047691988960048504,
      0.8821299910104056,
      -0.39742399534614026,
      -0.6518366512030987,
      0.9233853634631224,
      0.9454705523698602,
      -0.545777487437797,
      -0.19200035368354906,
      1.1029150584226453,
      0.2301357858132416,
      -1.07608182279683,
      -0.1165115502019181,
      0.7184683968722096,
      -0.6190345965982896,
      -1.1852255247863066,
      0.32118299674525946,
      0.6174366495160124,
      -0.7704910088369284,
      -0.46845240180534387,
      1.0901066951725946,
      0.6035059916703419
    ],
    "max_lag": 1
  },
  "var_impulse_response": {
    "series": [
      [
        0.0,
        1.0
      ],
      [
        0.3271946967961522,
        0.9689124217106447
      ],
      [
        0.618369803069737,
        0.8775825618903728
      ],
      [
        0.8414709848078965,
        0.7316888688738209
      ],
      [
        0.9719379013633127,
        0.5403023058681398
      ],
      [
        0.9954079577517649,
        0.3153223623952687
      ],
      [
        0.9092974268256817,
        0.0707372016677029
      ],
      [
        0.7230858817383246,
        -0.17824605564949209
      ],
      [
        0.457272626635812,
        -0.4161468365471424
      ],
      [
        0.1411200080598672,
        -0.6281736227227391
      ],
      [
        -0.19056796287548539,
        -0.8011436155469337
      ],
      [
        -0.5012770485883448,
        -0.9243023786324636
      ],
      [
        -0.7568024953079283,
        -0.9899924966004454
      ],
      [
        -0.9290145012707619,
        -0.9941296760805463
      ],
      [
        -0.9989549170979283,
        -0.9364566872907963
      ],
      [
        -0.9589242746631385,
        -0.8205593573395608
      ],
      [
        -0.81332939156758,
        -0.6536436208636119
      ],
      [
        -0.5781982417443089,
        -0.4460874899137928
      ],
      [
        -0.27941549819892586,
        -0.2107957994307797
      ],
      [
        0.050127009882172724,
        0.03760215288797655
      ],
      [
        0.37415123057121996,
        0.28366218546322625
      ],
      [
        0.6569865987187891,
        0.5120854772418407
      ],
      [
        0.867496869618806,
        0.70866977429126
      ],
      [
        0.9825077869863732,
        0.8611924171615208
      ],
      [
        0.9893582466233818,
        0.960170286650366
      ],
      [
        0.8872941080946944,
        0.9994494182244994
      ],
      [
        0.6875512151130617,
        0.9765876257280235
      ],
      [
        0.4121184852417566,
        0.8930063446890767
      ],
      [
        0.0913172355547493,
        0.7539022543433046
      ],
      [
        -0.2395367731303159,
        0.5679241732886948
      ],
      [
        -0.5440211108893698,
        0.3466353178350258
      ],
      [
        -0.7886162822232242,
        0.10379435721925297
      ],
      [
        -0.946395756838108,
        -0.14550003380861354
      ],
      [
        -0.9999902065507035,
        -0.3857479374522218
      ],
      [
        -0.9434996270154847,
        -0.6020119026848236
      ],
      [
        -0.78314284623659,
        -0.7808456836057491
      ],
      [
        -0.5365729180004349,
        -0.9111302618846769
      ],
      [
        -0.23093376590116807,
        -0.9847651734673236
      ],
      [
        0.10012798554657276,
        -0.9971721561963784
      ],
      [
        0.4201670368266409,
        -0.9475798039779932
      ]
    ],
    "lags": 1,
    "steps": 2
  },
  "robust_pca_decompose": {
    "matrix": [
      [
        1,
        1,
        1
      ],
      [
        1,
        6,
        1
      ],
      [
        1,
        1,
        1
      ]
    ],
    "iterations": 500,
    "tolerance": 1e-08
  },
  "symplectic_verlet": {
    "position": [
      1
    ],
    "momentum": [
      0
    ],
    "dt": 0.01,
    "steps": 100
  },
  "bessel_zeros": {
    "function": "jv",
    "order": 0,
    "count": 1
  },
  "stiff_ode_bdf": {
    "problem": "robertson",
    "t1": 1,
    "points": 20
  },
  "ensemble_kalman_filter": {
    "measurements": [
      [
        1
      ],
      [
        1.1
      ],
      [
        0.9
      ]
    ],
    "transition": [
      [
        1
      ]
    ],
    "observation": [
      [
        1
      ]
    ],
    "initial_mean": [
      0
    ],
    "initial_covariance": [
      [
        1
      ]
    ],
    "process_covariance": [
      [
        0.0
      ]
    ],
    "measurement_covariance": [
      [
        0.01
      ]
    ],
    "ensemble_size": 64,
    "seed": 3
  },
  "lmi_stability_certify": {
    "matrices": [
      [
        [
          -1,
          0
        ],
        [
          0,
          -2
        ]
      ]
    ],
    "alpha": 0.1,
    "time_limit_seconds": 10
  },
  "hinf_norm_estimate": {
    "numerator": [
      1
    ],
    "denominator": [
      1,
      1
    ],
    "w_min": 0.0001,
    "w_max": 1000.0,
    "grid": 256
  },
  "conformal_prediction_calibrate": {
    "calibration_scores": [
      0.1,
      0.2,
      0.3,
      0.4
    ],
    "test_scores": [
      0.1,
      0.5
    ],
    "alpha": 0.25
  },
  "shapley_kernel_explain": {
    "coefficients": [
      2,
      0
    ],
    "intercept": 1,
    "instance": [
      3,
      9
    ],
    "baseline": [
      1,
      9
    ]
  },
  "sparse_lu_factor": {
    "size": 3,
    "entries": [
      {
        "row": 0,
        "col": 0,
        "value": 2
      },
      {
        "row": 1,
        "col": 1,
        "value": 3
      },
      {
        "row": 2,
        "col": 2,
        "value": 4
      }
    ],
    "vector": [
      2,
      6,
      8
    ]
  },
  "trajectory_collocation": {
    "x0": 0,
    "v0": 0,
    "x1": 1,
    "v1": 0,
    "horizon": 1,
    "nodes": 8,
    "control_bound": 100,
    "time_limit_seconds": 10
  },
  "persistent_homology_h1": {
    "points": [
      [
        1.0,
        0.0
      ],
      [
        0.7071067811865476,
        0.7071067811865475
      ],
      [
        6.123233995736766e-17,
        1.0
      ],
      [
        -0.7071067811865475,
        0.7071067811865476
      ],
      [
        -1.0,
        1.2246467991473532e-16
      ],
      [
        -0.7071067811865477,
        -0.7071067811865475
      ],
      [
        -1.8369701987210297e-16,
        -1.0
      ],
      [
        0.7071067811865474,
        -0.7071067811865477
      ]
    ],
    "max_radius": 2.0
  },
  "balanced_truncation_reduce": {
    "a": [
      [
        -1,
        0
      ],
      [
        0,
        -2
      ]
    ],
    "b": [
      [
        1
      ],
      [
        0
      ]
    ],
    "c": [
      [
        1,
        0
      ]
    ],
    "d": [
      [
        0
      ]
    ],
    "order": 1
  },
  "finite_horizon_lqr": {
    "a": [
      [
        1
      ]
    ],
    "b": [
      [
        1
      ]
    ],
    "q": [
      [
        1
      ]
    ],
    "r": [
      [
        1
      ]
    ],
    "q_terminal": [
      [
        1
      ]
    ],
    "horizon": 3
  },
  "control_barrier_filter": {
    "state": 0.1,
    "nominal_control": -10,
    "lower_bound": 0,
    "alpha": 1
  },
  "adjoint_ode_gradient": {
    "theta": 0.5,
    "initial": 1,
    "target": 0,
    "t1": 2
  },
  "implicit_function_sensitivity": {
    "parameter": 0,
    "constant": 4,
    "initial": 1
  },
  "pseudospectrum_grid": {
    "matrix": [
      [
        -1,
        0
      ],
      [
        0,
        -2
      ]
    ],
    "real": [
      0
    ],
    "imag": [
      0
    ]
  },
  "reachability_zonotope_linear": {
    "a": [
      [
        0
      ]
    ],
    "center": [
      1
    ],
    "generators": [
      [
        2
      ]
    ],
    "t": 5
  },
  "chance_constrained_qp": {
    "objective_linear": [
      -1
    ],
    "constraint_normal": [
      1
    ],
    "bound": 0.8,
    "sigma": 0.1,
    "probability": 0.95,
    "time_limit_seconds": 10
  },
  "mesh_quality_2d": {
    "vertices": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0.5,
        0.8660254037844386
      ]
    ],
    "triangles": [
      [
        0,
        1,
        2
      ]
    ]
  },
  "principal_inertia_axes": {
    "points": [
      [
        -1,
        0,
        0
      ],
      [
        1,
        0,
        0
      ]
    ],
    "masses": [
      1,
      1
    ]
  },
  "monte_carlo_uncertainty_propagation": {
    "function": "linear_sum",
    "means": [
      1,
      2
    ],
    "stds": [
      0.1,
      0.2
    ],
    "samples": 5000,
    "seed": 4
  },
  "newton_krylov_system": {
    "initial": [
      1,
      1
    ],
    "target": [
      4,
      9
    ],
    "maxiter": 20
  },
  "sylvester_solve": {
    "a": [
      [
        1
      ]
    ],
    "b": [
      [
        2
      ]
    ],
    "c": [
      [
        9
      ]
    ]
  },
  "schur_decompose": {
    "matrix": [
      [
        1,
        2
      ],
      [
        0,
        3
      ]
    ],
    "output": "real"
  },
  "sparse_lobpcg_eigenpairs": {
    "size": 20,
    "entries": [
      {
        "row": 0,
        "col": 0,
        "value": 1
      },
      {
        "row": 1,
        "col": 1,
        "value": 2
      },
      {
        "row": 2,
        "col": 2,
        "value": 3
      },
      {
        "row": 3,
        "col": 3,
        "value": 4
      },
      {
        "row": 4,
        "col": 4,
        "value": 5
      },
      {
        "row": 5,
        "col": 5,
        "value": 6
      },
      {
        "row": 6,
        "col": 6,
        "value": 7
      },
      {
        "row": 7,
        "col": 7,
        "value": 8
      },
      {
        "row": 8,
        "col": 8,
        "value": 9
      },
      {
        "row": 9,
        "col": 9,
        "value": 10
      },
      {
        "row": 10,
        "col": 10,
        "value": 11
      },
      {
        "row": 11,
        "col": 11,
        "value": 12
      },
      {
        "row": 12,
        "col": 12,
        "value": 13
      },
      {
        "row": 13,
        "col": 13,
        "value": 14
      },
      {
        "row": 14,
        "col": 14,
        "value": 15
      },
      {
        "row": 15,
        "col": 15,
        "value": 16
      },
      {
        "row": 16,
        "col": 16,
        "value": 17
      },
      {
        "row": 17,
        "col": 17,
        "value": 18
      },
      {
        "row": 18,
        "col": 18,
        "value": 19
      },
      {
        "row": 19,
        "col": 19,
        "value": 20
      }
    ],
    "k": 2,
    "largest": false,
    "tolerance": 1e-08,
    "maxiter": 100,
    "seed": 3
  },
  "mesh_laplacian_smooth_2d": {
    "vertices": [
      [
        0,
        0
      ],
      [
        1,
        1
      ],
      [
        2,
        0
      ]
    ],
    "edges": [
      [
        0,
        1
      ],
      [
        1,
        2
      ]
    ],
    "fixed": [
      0,
      2
    ],
    "iterations": 1,
    "alpha": 1
  },
  "level_set_marching_squares": {
    "values": [
      [
        -1,
        1
      ],
      [
        -1,
        1
      ]
    ],
    "level": 0,
    "dx": 1,
    "dy": 1
  },
  "distance_transform_grid": {
    "mask": [
      [
        1,
        1,
        1
      ],
      [
        1,
        0,
        1
      ],
      [
        1,
        1,
        1
      ]
    ],
    "sampling": [
      1,
      1
    ]
  },
  "ordinary_kriging_predict": {
    "points": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "values": [
      0,
      1,
      4
    ],
    "query": [
      [
        1
      ]
    ],
    "range": 1.5,
    "sill": 1,
    "nugget": 0
  },
  "reliability_form_index": {
    "mean": [
      0,
      0
    ],
    "covariance": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "coefficients": [
      1,
      0
    ],
    "threshold": 2
  },
  "graph_minimum_spanning_tree": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 1
      },
      {
        "source": "b",
        "target": "c",
        "weight": 2
      },
      {
        "source": "a",
        "target": "c",
        "weight": 10
      }
    ]
  },
  "polynomial_roots_companion": {
    "coefficients": [
      1,
      -5,
      6
    ]
  },
  "distribution_shift_mmd": {
    "reference": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "candidate": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "gamma": 1
  },
  "classifier_calibration": {
    "y_true": [
      0,
      1,
      0,
      1
    ],
    "y_prob": [
      0,
      1,
      0,
      1
    ],
    "bins": 2
  },
  "nystroem_kernel_ridge_surrogate": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "y": [
      0,
      1,
      4,
      9
    ],
    "query": [
      [
        1.5
      ]
    ],
    "components": 4,
    "gamma": 1,
    "alpha": 1e-09,
    "seed": 2
  },
  "graph_message_passing": {
    "features": {
      "a": [
        1,
        0
      ],
      "b": [
        0,
        1
      ],
      "c": [
        1,
        0
      ]
    },
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 1
      },
      {
        "source": "b",
        "target": "c",
        "weight": 1
      }
    ],
    "steps": 1,
    "self_loop_weight": 0
  },
  "active_subspace_sensitivity": {
    "function": "linear",
    "points": [
      [
        0,
        0
      ],
      [
        1,
        2
      ],
      [
        2,
        3
      ]
    ],
    "coefficients": [
      3,
      4
    ]
  },
  "d_optimal_design": {
    "candidates": [
      [
        -1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "select": 2,
    "add_intercept": true
  },
  "subspace_system_identification": {
    "outputs": [
      1.0,
      0.8,
      0.64,
      0.512,
      0.4096,
      0.32768
    ],
    "order": 1
  },
  "incompressible_flow_projection_2d": {
    "u": [
      [
        0,
        1,
        0,
        -1
      ],
      [
        0,
        1,
        0,
        -1
      ],
      [
        0,
        1,
        0,
        -1
      ],
      [
        0,
        1,
        0,
        -1
      ]
    ],
    "v": [
      [
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0
      ]
    ]
  },
  "astropy_coordinate_transform": {
    "ra_deg": 0,
    "dec_deg": 0,
    "target_frame": "galactic"
  },
  "cvar_portfolio_optimize": {
    "returns": [
      [
        0.01,
        0.03
      ],
      [
        0.01,
        -0.2
      ],
      [
        0.01,
        0.04
      ],
      [
        0.01,
        0.02
      ]
    ],
    "alpha": 0.75,
    "long_only": true,
    "time_limit_seconds": 10
  },
  "fem_elasticity_2d": {
    "nodes": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "elements": [
      [
        0,
        1,
        2
      ]
    ],
    "young": 1000,
    "poisson": 0.25,
    "fixed_dofs": [
      [
        0,
        0
      ],
      [
        0,
        1
      ],
      [
        1,
        1
      ]
    ],
    "forces": [
      [
        2,
        1,
        -1
      ]
    ]
  },
  "orbit_batch_least_squares": {
    "mu": 1,
    "initial_guess": [
      1.05,
      -0.02,
      0.02,
      0.95
    ],
    "epochs": [
      0,
      0.2,
      0.4,
      0.6
    ],
    "observed_positions": [
      [
        1.0,
        0.0
      ],
      [
        0.9800665778412416,
        0.19866933079506122
      ],
      [
        0.9210609940028851,
        0.3894183423086505
      ],
      [
        0.8253356149096783,
        0.5646424733950354
      ]
    ],
    "max_evaluations": 80
  },
  "euler_buckling_load": {
    "young": 1,
    "inertia": 1,
    "length": 1,
    "effective_length_factor": 1,
    "modes": 3
  },
  "matrix_pencil_modes": {
    "samples": [
      1,
      0.5,
      0.25,
      0.125,
      0.0625
    ],
    "order": 1,
    "dt": 1
  },
  "isotonic_regression_calibrate": {
    "x": [
      0,
      1,
      2,
      3
    ],
    "y": [
      0,
      2,
      1,
      4
    ],
    "query": [
      0,
      1.5,
      3
    ]
  },
  "cross_validate_model": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ],
      [
        5
      ]
    ],
    "y": [
      0,
      2,
      4,
      6,
      8,
      10
    ],
    "folds": 3,
    "model": "linear_regression"
  },
  "graph_laplacian_eigenmaps": {
    "points": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "neighbors": 2,
    "components": 1
  },
  "empirical_mode_decomposition": {
    "samples": [
      0,
      1,
      0,
      -1,
      0,
      1,
      0,
      -1,
      0
    ],
    "siftings": 4
  },
  "hausdorff_distance": {
    "a": [
      [
        0,
        0
      ],
      [
        1,
        0
      ]
    ],
    "b": [
      [
        0,
        1
      ],
      [
        1,
        1
      ]
    ]
  },
  "bayesian_ab_test": {
    "a_successes": 20,
    "a_failures": 80,
    "b_successes": 60,
    "b_failures": 40,
    "samples": 20000,
    "seed": 4
  },
  "generalized_eigen_solve": {
    "a": [
      [
        2,
        0
      ],
      [
        0,
        3
      ]
    ],
    "b": [
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "symmetric": true
  },
  "preconditioned_cg_solve": {
    "size": 3,
    "entries": [
      {
        "row": 0,
        "col": 0,
        "value": 4
      },
      {
        "row": 1,
        "col": 1,
        "value": 5
      },
      {
        "row": 2,
        "col": 2,
        "value": 6
      }
    ],
    "vector": [
      8,
      10,
      12
    ],
    "tolerance": 1e-12
  },
  "newmark_beta_response": {
    "mass": [
      [
        1
      ]
    ],
    "damping": [
      [
        0
      ]
    ],
    "stiffness": [
      [
        1
      ]
    ],
    "force": [
      [
        0
      ],
      [
        0
      ],
      [
        0
      ]
    ],
    "dt": 0.1
  },
  "fatigue_rainflow_damage": {
    "series": [
      0,
      1,
      -1,
      1,
      -1,
      0
    ],
    "sn_intercept": 1000,
    "sn_slope": 3
  },
  "fem_heat_2d_transient": {
    "nodes": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        0,
        1
      ]
    ],
    "elements": [
      [
        0,
        1,
        2
      ],
      [
        0,
        2,
        3
      ]
    ],
    "initial_temperature": [
      2,
      2,
      2,
      2
    ],
    "diffusivity": 1,
    "dt": 0.1,
    "steps": 2
  },
  "finite_volume_burgers_1d": {
    "cells": 64,
    "dt": 0.0005,
    "steps": 20,
    "initial": "sine"
  },
  "lomb_scargle_periodogram": {
    "times": [
      0,
      0.13,
      0.41,
      0.9,
      1.22,
      1.71,
      2.05,
      2.53,
      2.91,
      3.4,
      3.83,
      4.2
    ],
    "values": [
      0.0,
      0.9408807689542255,
      -0.6613118653236517,
      0.8090169943749477,
      -0.8763066800438644,
      -0.39714789063477957,
      0.4539904997395453,
      -0.9602936856769437,
      0.7501110696304583,
      0.5877852522924693,
      -0.9995065603657316,
      0.951056516295153
    ],
    "min_frequency": 0.5,
    "max_frequency": 2.5,
    "samples": 256
  },
  "arima_sarimax_forecast": {
    "series": [
      0.0,
      0.2986693307950612,
      0.5894183423086505,
      0.8646424733950355,
      1.1173560908995228,
      1.3414709848078965,
      1.5320390859672264,
      1.6854497299884603,
      1.7995736030415053,
      1.873847630878195,
      1.9092974268256817,
      1.9084964038195902,
      1.8754631805511508,
      1.815501371821464,
      1.7349881501559048,
      1.6411200080598671,
      1.54162585657242,
      1.4444588979731685,
      1.3574795567051476,
      1.2881421090572809,
      1.2431975046920716,
      1.228424227586412,
      1.248397926110484,
      1.3063089963665357
    ],
    "order": [
      1,
      0,
      0
    ],
    "seasonal_order": [
      0,
      0,
      0,
      0
    ],
    "steps": 3
  },
  "cox_proportional_hazards": {
    "durations": [
      1,
      2,
      3,
      4,
      5,
      6,
      7,
      8
    ],
    "events": [
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      1
    ],
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ]
    ]
  },
  "mixed_effects_regression": {
    "y": [
      1,
      2,
      1.2,
      2.2,
      3,
      4,
      3.2,
      4.2
    ],
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        0
      ],
      [
        1
      ]
    ],
    "groups": [
      "a",
      "a",
      "b",
      "b",
      "c",
      "c",
      "d",
      "d"
    ]
  },
  "partial_least_squares_regression": {
    "x": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ],
      [
        1,
        1
      ]
    ],
    "y": [
      [
        0
      ],
      [
        1
      ],
      [
        1
      ],
      [
        2
      ]
    ],
    "query": [
      [
        2,
        2
      ]
    ],
    "components": 1
  },
  "partial_dependence_ice": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ]
    ],
    "y": [
      0,
      2,
      4,
      6,
      8
    ],
    "feature": 0,
    "grid": [
      0,
      2,
      4
    ],
    "model": "linear_regression"
  },
  "glm_family_fit": {
    "y": [
      1,
      2,
      3,
      4
    ],
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "family": "gaussian"
  },
  "tensor_cp_decomposition": {
    "tensor": [
      [
        [
          1.0,
          2.0
        ],
        [
          2.0,
          4.0
        ]
      ],
      [
        [
          2.0,
          4.0
        ],
        [
          4.0,
          8.0
        ]
      ]
    ],
    "rank": 1,
    "iterations": 25,
    "seed": 3
  },
  "tucker_hosvd": {
    "tensor": [
      [
        [
          1.0,
          2.0
        ],
        [
          2.0,
          4.0
        ]
      ],
      [
        [
          2.0,
          4.0
        ],
        [
          4.0,
          8.0
        ]
      ]
    ],
    "ranks": [
      1,
      1,
      1
    ]
  },
  "graph_maximum_matching": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 4
      },
      {
        "source": "a",
        "target": "c",
        "weight": 1
      },
      {
        "source": "d",
        "target": "c",
        "weight": 3
      }
    ]
  },
  "minimum_cycle_basis": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 1
      },
      {
        "source": "b",
        "target": "c",
        "weight": 1
      },
      {
        "source": "c",
        "target": "a",
        "weight": 1
      }
    ]
  },
  "pareto_front_filter": {
    "objectives": [
      [
        1,
        5
      ],
      [
        2,
        3
      ],
      [
        3,
        2
      ],
      [
        4,
        1
      ],
      [
        5,
        5
      ]
    ],
    "directions": [
      "min",
      "min"
    ]
  },
  "poisson_3d_sparse_solve": {
    "nx": 3,
    "ny": 3,
    "nz": 3,
    "rhs": "center",
    "tolerance": 1e-12
  },
  "surface_curvature_grid": {
    "z": [
      [
        1,
        1,
        1
      ],
      [
        1,
        1,
        1
      ],
      [
        1,
        1,
        1
      ]
    ],
    "dx": 1,
    "dy": 1
  },
  "homography_dlt_estimate": {
    "source": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        0,
        1
      ]
    ],
    "target": [
      [
        1,
        2
      ],
      [
        3,
        2
      ],
      [
        3,
        4
      ],
      [
        1,
        4
      ]
    ]
  },
  "icp_rigid_align": {
    "source": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "target": [
      [
        2,
        3
      ],
      [
        3,
        3
      ],
      [
        2,
        4
      ]
    ],
    "iterations": 5
  },
  "thompson_sampling_bandit": {
    "true_rates": [
      0.1,
      0.9
    ],
    "pulls": 500,
    "seed": 5
  },
  "bayesian_logistic_laplace": {
    "x": [
      [
        -2
      ],
      [
        -1
      ],
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "y": [
      0,
      0,
      0,
      1,
      1,
      1
    ],
    "prior_variance": 10,
    "max_iterations": 200
  },
  "mcmc_diagnostics_rhat_ess": {
    "chains": [
      [
        -1,
        0,
        1,
        0,
        -1,
        0,
        1,
        0
      ],
      [
        -1.1,
        0.1,
        1.1,
        0.1,
        -1.1,
        0.1,
        1.1,
        0.1
      ]
    ],
    "split_chains": false
  },
  "effective_resistance_graph": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 1
      },
      {
        "source": "b",
        "target": "c",
        "weight": 1
      },
      {
        "source": "a",
        "target": "c",
        "weight": 1
      }
    ],
    "source": "a",
    "target": "b"
  },
  "k_core_decomposition": {
    "edges": [
      {
        "source": "a",
        "target": "b",
        "weight": 1
      },
      {
        "source": "b",
        "target": "c",
        "weight": 1
      },
      {
        "source": "c",
        "target": "a",
        "weight": 1
      },
      {
        "source": "c",
        "target": "d",
        "weight": 1
      }
    ]
  },
  "simplex_projection": {
    "vector": [
      -1,
      2,
      0
    ],
    "radius": 1
  },
  "ransac_line_fit": {
    "points": [
      [
        0,
        1
      ],
      [
        1,
        3
      ],
      [
        2,
        5
      ],
      [
        3,
        7
      ],
      [
        4,
        100
      ]
    ],
    "residual_threshold": 0.1,
    "trials": 64,
    "seed": 1
  },
  "helmholtz_2d_solve": {
    "nx": 4,
    "ny": 4,
    "k": 0,
    "source": "center"
  },
  "fourier_optics_fraunhofer": {
    "aperture": [
      [
        1,
        1
      ],
      [
        1,
        1
      ]
    ],
    "normalize": true
  },
  "phase_correlation_shift": {
    "reference": [
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        1,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ]
    ],
    "shifted": [
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        1,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        0
      ]
    ]
  },
  "wasserstein_distance_1d_exact": {
    "a": [
      0
    ],
    "b": [
      2
    ]
  },
  "barycentric_coordinates": {
    "simplex": [
      [
        0,
        0
      ],
      [
        1,
        0
      ],
      [
        0,
        1
      ]
    ],
    "point": [
      0.25,
      0.25
    ]
  },
  "markov_stationary_mixing": {
    "transition": [
      [
        0.9,
        0.1
      ],
      [
        0.2,
        0.8
      ]
    ],
    "initial": [
      1,
      0
    ],
    "steps": 80,
    "tolerance": 1e-12
  },
  "dirichlet_multinomial_update": {
    "prior_alpha": [
      1,
      2,
      3
    ],
    "counts": [
      4,
      0,
      2
    ]
  },
  "power_analysis_test": {
    "test": "one_sample_t",
    "effect_size": 0.5,
    "n": 20,
    "alpha": 0.05
  },
  "mutual_information_knn": {
    "x": [
      [
        0,
        0
      ],
      [
        0,
        1
      ],
      [
        0,
        2
      ],
      [
        1,
        0
      ],
      [
        1,
        1
      ],
      [
        1,
        2
      ],
      [
        1,
        3
      ],
      [
        0,
        3
      ]
    ],
    "y": [
      0,
      0,
      0,
      1,
      1,
      1,
      1,
      0
    ],
    "task": "classification",
    "neighbors": 2,
    "seed": 3
  },
  "variogram_fit": {
    "points": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "values": [
      0,
      1,
      2,
      3
    ],
    "bins": 3,
    "model": "exponential"
  },
  "moran_i_spatial_autocorrelation": {
    "values": [
      0,
      0,
      1,
      1
    ],
    "weights": [
      [
        0,
        1,
        0,
        0
      ],
      [
        1,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        1
      ],
      [
        0,
        0,
        1,
        0
      ]
    ],
    "permutations": 0
  },
  "geary_c_spatial_autocorrelation": {
    "values": [
      0,
      0,
      1,
      1
    ],
    "weights": [
      [
        0,
        1,
        0,
        0
      ],
      [
        1,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        1
      ],
      [
        0,
        0,
        1,
        0
      ]
    ],
    "permutations": 0
  },
  "idw_interpolation": {
    "points": [
      [
        0,
        0
      ],
      [
        1,
        0
      ]
    ],
    "values": [
      0,
      10
    ],
    "query": [
      [
        0,
        0
      ],
      [
        0.5,
        0
      ]
    ],
    "power": 2
  },
  "total_least_squares": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ]
    ],
    "y": [
      1,
      3,
      5,
      7
    ]
  },
  "bounded_linear_least_squares": {
    "a": [
      [
        1
      ],
      [
        1
      ],
      [
        1
      ]
    ],
    "b": [
      5,
      5,
      5
    ],
    "lower": [
      0
    ],
    "upper": [
      3
    ]
  },
  "total_variation_denoise_1d": {
    "samples": [
      0,
      1,
      0,
      1,
      0
    ],
    "regularization": 1.0,
    "iterations": 500,
    "tolerance": 1e-08
  },
  "fft_convolution_nd": {
    "signal": [
      1,
      2,
      3
    ],
    "kernel": [
      0,
      1,
      0
    ],
    "mode": "same"
  },
  "fft_poisson_periodic_2d": {
    "rhs": [
      [
        1,
        -1
      ],
      [
        -1,
        1
      ]
    ],
    "dx": 1,
    "dy": 1
  },
  "advection_diffusion_2d": {
    "initial": [
      [
        0,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        0
      ]
    ],
    "velocity": [
      0,
      0
    ],
    "diffusivity": 0.01,
    "dt": 0.01,
    "steps": 10
  },
  "schrodinger_1d_eigenstates": {
    "potential": [
      0,
      0,
      0,
      0,
      0
    ],
    "dx": 0.16666666666666666,
    "states": 2
  },
  "cepstrum_analysis": {
    "samples": [
      1,
      0,
      0,
      0.5,
      0,
      0,
      0,
      0
    ],
    "sample_rate": 1
  },
  "sobol_sequence_integral": {
    "function": "constant",
    "bounds": [
      [
        0,
        2
      ],
      [
        0,
        3
      ]
    ],
    "samples_power": 5
  },
  "hsic_kernel_dependence": {
    "x": [
      [
        0
      ],
      [
        1
      ],
      [
        2
      ],
      [
        3
      ],
      [
        4
      ]
    ],
    "y": [
      [
        0
      ],
      [
        1
      ],
      [
        4
      ],
      [
        9
      ],
      [
        16
      ]
    ]
  },
  "brier_score_decomposition": {
    "y_true": [
      0,
      1,
      0,
      1
    ],
    "y_prob": [
      0,
      1,
      0,
      1
    ],
    "bins": 2
  },
  "roc_pr_curve": {
    "y_true": [
      0,
      0,
      1,
      1
    ],
    "scores": [
      0.1,
      0.2,
      0.8,
      0.9
    ]
  },
  "groebner_basis": {
    "polynomials": [
      "x^2 + y^2 - 1",
      "x - y"
    ],
    "variables": [
      "x",
      "y"
    ],
    "order": "lex"
  },
  "polynomial_resultant": {
    "first": "x^2 - 1",
    "second": "x - 1",
    "variable": "x"
  },
  "finite_field_polynomial": {
    "characteristic": 5,
    "first": [
      1,
      2
    ],
    "second": [
      1,
      1
    ],
    "operation": "multiply"
  },
  "elliptic_curve_point": {
    "prime": 17,
    "a": 2,
    "b": 2,
    "p": [
      5,
      1
    ],
    "q": [
      6,
      3
    ],
    "operation": "add"
  },
  "z3_linear_smt": {
    "variables": [
      "x",
      "y"
    ],
    "integer": true,
    "constraints": [
      {
        "coefficients": [
          1,
          1
        ],
        "sense": "=",
        "rhs": 7
      },
      {
        "coefficients": [
          1,
          0
        ],
        "sense": ">=",
        "rhs": 3
      },
      {
        "coefficients": [
          0,
          1
        ],
        "sense": ">=",
        "rhs": 2
      }
    ]
  },
  "boolean_sat": {
    "variables": [
      "a",
      "b"
    ],
    "clauses": [
      [
        1,
        2
      ],
      [
        -1,
        2
      ],
      [
        1,
        -2
      ]
    ]
  }
};
