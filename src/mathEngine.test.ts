import { fireEvent, render, screen } from "@testing-library/react";
import { createElement } from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App, describeLibraryTopic } from "./App";
import { buildScienceMethodTracks, getScienceCapabilityGuide, getSciencePackageGuide, LEARNING_LESSONS, LEARNING_STAGES, LEARNING_STATS } from "./learningMode";
import { auditModernMathCoverage } from "./mathCoverage";
import { MATH_TOPIC_GROUPS } from "./mathLibrary";
import { DEFAULT_VIEWPORT, parseMathInput } from "./mathEngine";

afterEach(() => {
  vi.unstubAllGlobals();
});

function createStorageMock(): Storage {
  const store = new Map<string, string>();

  return {
    get length() {
      return store.size;
    },
    clear: () => store.clear(),
    getItem: (key: string) => store.get(key) ?? null,
    key: (index: number) => Array.from(store.keys())[index] ?? null,
    removeItem: (key: string) => {
      store.delete(key);
    },
    setItem: (key: string, value: string) => {
      store.set(key, value);
    },
  };
}

describe("mathEngine", () => {
  it("creates an explicit plot for a function of x", () => {
    const scene = parseMathInput("y = x^2 - 3", DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots).toHaveLength(1);
    expect(scene.explicitPlots[0].paths.length).toBeGreaterThan(0);
    expect(scene.explicitPlots[0].paths[0].some((point) => Math.abs(point.x) < 0.02 && Math.abs(point.y + 3) < 0.1)).toBe(true);
  });

  it("creates implicit contour segments for a circle equation", () => {
    const scene = parseMathInput("x^2 + y^2 = 9", DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.implicitPlots).toHaveLength(1);
    expect(scene.implicitPlots[0].segments.length).toBeGreaterThan(20);
  });

  it("creates geometry primitives from point commands", () => {
    const scene = parseMathInput(`A = (0, 0)
B = (4, 0)
C = (0, 3)
triangle A B C
circle A 2`);

    expect(scene.points.map((point) => point.id)).toEqual(["A", "B", "C"]);
    expect(scene.segments).toHaveLength(3);
    expect(scene.circles).toEqual([{ id: "circle-4", center: "A", radius: 2 }]);
    expect(scene.warnings).toEqual([]);
  });

  it("creates a polar plot", () => {
    const scene = parseMathInput("polar r = 3 sin(4 theta)", DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots).toHaveLength(1);
    expect(scene.explicitPlots[0].id).toBe("polar-0");
    expect(scene.explicitPlots[0].paths[0].length).toBeGreaterThan(100);
  });

  it("creates a parametric plot", () => {
    const scene = parseMathInput("param x = 5 sin(3t), y = 3 sin(4t), t = 0..2*pi", DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots).toHaveLength(1);
    expect(scene.explicitPlots[0].id).toBe("parametric-0");
    expect(scene.explicitPlots[0].paths[0].length).toBeGreaterThan(100);
  });

  it("creates probability and calculus helper plots", () => {
    const scene = parseMathInput(`normal 0 1
tangent y = x^2 - 3 at 2`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots.map((plot) => plot.label)).toEqual(["normal 0 1", "tangent y = x^2 - 3 at 2"]);
    expect(scene.explicitPlots.every((plot) => plot.paths.length > 0)).toBe(true);
  });

  it("creates polygon segments", () => {
    const scene = parseMathInput(`A = (0, 0)
B = (2, 0)
C = (2, 2)
D = (0, 2)
polygon A B C D`);

    expect(scene.points.map((point) => point.id)).toEqual(["A", "B", "C", "D"]);
    expect(scene.segments).toHaveLength(4);
    expect(scene.warnings).toEqual([]);
  });

  it("reports unresolved geometry references", () => {
    const scene = parseMathInput("segment A B");

    expect(scene.segments).toHaveLength(1);
    expect(scene.warnings).toContain("Segment A B references an unknown point");
  });

  it("creates inequality regions for two-dimensional constraints", () => {
    const scene = parseMathInput(`x >= 0
y >= 0
x + y <= 4`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.regions.length).toBeGreaterThan(100);
    expect(scene.implicitPlots).toHaveLength(3);
  });

  it("creates vector and scalar field visual layers", () => {
    const scene = parseMathInput(`field u = -y, v = x
gradient x^2 + y^2
heat z = sin(x) * cos(y)`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.vectors.length).toBeGreaterThan(60);
    expect(scene.regions.length).toBeGreaterThan(500);
  });

  it("creates discrete probability distributions and plain bar charts", () => {
    const scene = parseMathInput(`binomial 10 0.5
poisson 4
bars 2, 4, 8`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.bars.length).toBeGreaterThan(20);
  });

  it("creates matrix and complex-plane constructions", () => {
    const scene = parseMathInput(`matrix [1, -0.5; 0.5, 1]
complex z = 3 + 2i
complex roots 6 3`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.vectors.length).toBeGreaterThanOrEqual(5);
    expect(scene.points.length).toBeGreaterThanOrEqual(8);
    expect(scene.circles.length).toBe(1);
  });

  it("creates modern AI and statistics helper primitives", () => {
    const scene = parseMathInput(`softmax 0.4, 1.2, 2.6
beta 3 7
covariance [4, 1.2; 1.2, 1.4]
markov [0.85, 0.15; 0.25, 0.75]`);

    expect(scene.warnings).toEqual([]);
    expect(scene.bars.length).toBeGreaterThanOrEqual(5);
    expect(scene.explicitPlots.length).toBeGreaterThanOrEqual(1);
    expect(scene.implicitPlots.length).toBeGreaterThanOrEqual(2);
    expect(scene.vectors.length).toBeGreaterThanOrEqual(4);
    expect(scene.points.length).toBeGreaterThanOrEqual(2);
  });

  it("creates simulation, orbit, automata, and rotation helper primitives", () => {
    const scene = parseMathInput(`descent x^2 + 2y^2 start (5, 4) rate = 0.12 steps = 12
montecarlo 0.73 n = 64
orbit 4.8 0.52
rotation 35
automaton q0->q1, q1->q2, q2->q0`);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots.length).toBeGreaterThanOrEqual(2);
    expect(scene.vectors.length).toBeGreaterThanOrEqual(10);
    expect(scene.points.length).toBeGreaterThanOrEqual(12);
    expect(scene.segments.length).toBeGreaterThanOrEqual(4);
  });

  it("creates graph algorithms, linear solves, and dataset regression primitives", () => {
    const scene = parseMathInput(`shortest A D | A-B:2, B-C:1, A-C:6, C-D:2, B-D:7
linearSystem [2, 1; 1, -1] b = [5, 1]
dataset (-4,-2); (-2,-1); (0,0); (2,1); (4,2) model = linear`);

    expect(scene.warnings).toEqual([]);
    expect(scene.points.length).toBeGreaterThanOrEqual(9);
    expect(scene.segments.length).toBeGreaterThanOrEqual(5);
    expect(scene.vectors.length).toBeGreaterThanOrEqual(4);
    expect(scene.bars.length).toBeGreaterThanOrEqual(9);
    expect(scene.explicitPlots).toHaveLength(1);
    expect(scene.bars.some((bar) => bar.id.startsWith("shortest-distance") && Math.abs(bar.y - 5) < 0.01)).toBe(true);
    expect(scene.bars.some((bar) => bar.id === "linsolve-1-0" && Math.abs(bar.y - 2) < 0.01)).toBe(true);
    expect(scene.bars.some((bar) => bar.id === "linsolve-1-1" && Math.abs(bar.y - 1) < 0.01)).toBe(true);
  });

  it("creates v5 scientific dynamics, PDE, HMM, and RL primitives", () => {
    const scene = parseMathInput(`ode dx = y, dy = -x start (4, 0) dt = 0.08 steps = 80
pde heat u = sin(x) * sin(y) alpha = 0.2 t = 0.4 grid = 16
hmm trans [0.7,0.3;0.2,0.8] emit [0.9,0.1;0.25,0.75] obs 0,1,1
rl grid 4x3 goal (3,2) gamma = 0.9 steps = 12`);

    expect(scene.warnings).toEqual([]);
    const trajectory = scene.explicitPlots.find((plot) => plot.id === "ode-0");
    expect(trajectory).toBeDefined();
    expect(trajectory?.paths[0].length).toBeGreaterThan(70);
    expect(scene.regions.length).toBeGreaterThan(500);
    expect(scene.regions.filter((region) => region.id.startsWith("heatstep-1-")).length).toBeGreaterThan(500);
    expect(scene.points.length).toBeGreaterThanOrEqual(16);
    expect(scene.vectors.filter((vector) => vector.id.startsWith("hmm-transition-2-")).length).toBeGreaterThanOrEqual(2);
    const hmmBeliefs = scene.bars.filter((bar) => bar.id.startsWith("hmm-forward-2-2-"));
    expect(hmmBeliefs).toHaveLength(2);
    expect(hmmBeliefs.reduce((sum, bar) => sum + bar.y, 0)).toBeCloseTo(1, 5);
    expect(scene.vectors.filter((vector) => vector.id.startsWith("rl-policy-3-")).length).toBe(11);
    expect(scene.bars.some((bar) => bar.id === "heatstep-energy-1")).toBe(true);
    expect(scene.bars.some((bar) => bar.id === "rl-value-3-3-2" && bar.y === 1)).toBe(true);
    expect(scene.regions.some((region) => region.id === "rl-region-3-3-2")).toBe(true);
  });

  it("creates calculus helpers for derivatives and integral bars", () => {
    const scene = parseMathInput(`derivative y = sin(x)
integral y = sin(x) + 2 from 0 to pi n = 20`, DEFAULT_VIEWPORT);

    expect(scene.warnings).toEqual([]);
    expect(scene.explicitPlots).toHaveLength(2);
    expect(scene.bars).toHaveLength(20);
  });

  it("parses every topic template in the modern math library", () => {
    for (const group of MATH_TOPIC_GROUPS) {
      for (const topic of group.items) {
        const scene = parseMathInput(topic.input, DEFAULT_VIEWPORT);
        expect(scene.warnings, `${group.title} / ${topic.title}`).toEqual([]);
      }
    }
  });

  it("keeps topic ids unique across the modern math library", () => {
    const ids = MATH_TOPIC_GROUPS.flatMap((group) => group.items.map((topic) => topic.id));

    expect(new Set(ids).size).toBe(ids.length);
  });

  it("keeps the modern math coverage registry explicit and honest", () => {
    const audit = auditModernMathCoverage();

    expect(audit.groupCount).toBeGreaterThanOrEqual(298);
    expect(audit.topicCount).toBeGreaterThanOrEqual(1192);
    expect(audit.missingRequirements).toEqual([]);
    expect(audit.coveredRequirementCount).toBe(audit.requirementCount);
    expect(audit.completionClaimAllowed).toBe(false);
  });

  it("builds the curriculum lessons over the full visible math library", () => {
    const topicCount = MATH_TOPIC_GROUPS.reduce((sum, group) => sum + group.items.length, 0);
    const practiceIds = LEARNING_LESSONS.flatMap((lesson) => lesson.practice.map((topic) => topic.id));
    const experiments = LEARNING_LESSONS.flatMap((lesson) => lesson.experiments);
    const lessonLevels = new Set(LEARNING_LESSONS.map((lesson) => lesson.rpgLevel));

    expect(LEARNING_STATS.lessonCount).toBe(MATH_TOPIC_GROUPS.length);
    expect(LEARNING_STATS.practiceCount).toBe(topicCount);
    expect(LEARNING_STATS.experimentCount).toBe(topicCount);
    expect(LEARNING_STATS.glossaryTermCount).toBeGreaterThanOrEqual(LEARNING_LESSONS.length * 4);
    expect(LEARNING_STATS.stageCount).toBe(12);
    expect(LEARNING_STAGES).toHaveLength(12);
    expect(LEARNING_LESSONS.length).toBeGreaterThanOrEqual(298);
    expect(practiceIds.length).toBeGreaterThanOrEqual(1192);
    expect(new Set(practiceIds).size).toBe(practiceIds.length);
    expect(Array.from({ length: 12 }, (_, index) => index + 1).every((level) => lessonLevels.has(level))).toBe(true);
    expect(LEARNING_LESSONS.every((lesson) => lesson.rpgLevel >= 1 && lesson.rpgLevel <= 12 && lesson.rpgLevelTitle && lesson.rpgLevelSummary)).toBe(true);
    expect(LEARNING_LESSONS.find((lesson) => lesson.title === "PDEs and Modeling")?.rpgLevel).toBe(9);
    expect(LEARNING_LESSONS.find((lesson) => lesson.title === "ML and Deep Learning")?.rpgLevel).toBe(11);
    expect(new Set(experiments.map((experiment) => experiment.id)).size).toBe(experiments.length);
    expect(LEARNING_LESSONS.every((lesson) => lesson.experiments.length >= 3)).toBe(true);
    expect(experiments.every((experiment) => experiment.input && experiment.action && experiment.expected && experiment.hint)).toBe(true);
    expect(LEARNING_LESSONS.every((lesson) => lesson.theory.length >= 5)).toBe(true);
    expect(LEARNING_LESSONS.every((lesson) => lesson.glossary.length >= 4)).toBe(true);
    expect(LEARNING_LESSONS.every((lesson) => lesson.glossary.every((entry) => entry.term && entry.meaning.length > 20 && entry.example.length > 10))).toBe(true);
    expect(LEARNING_LESSONS.every((lesson) => lesson.misconception && lesson.checkpoint)).toBe(true);
    expect(LEARNING_STATS.packageGuideCount).toBe(27);
    expect(getScienceCapabilityGuide("finite_field_polynomial").plainName).toContain("Finite field");
    expect(getScienceCapabilityGuide("elliptic_curve_point").domain).toContain("Cryptography");
    expect(getSciencePackageGuide("torch").domain).toContain("neural");
    expect(getSciencePackageGuide("z3").what).toContain("SMT");
    expect(getScienceCapabilityGuide("unknown_future_method").what.length).toBeGreaterThan(20);
  });

  it("groups science capabilities into readable method tracks", () => {
    const capabilities = [
      "linear_solve",
      "groebner_basis",
      "fft_spectrum",
      "convex_qp",
      "control_lqr",
      "fem_poisson_2d",
      "graph_shortest_path",
      "kepler_propagate",
      "classifier_calibration",
      "unknown_future_method",
    ];
    const tracks = buildScienceMethodTracks(capabilities);
    const groupedCapabilities = tracks.flatMap((track) => track.capabilities.map((guide) => guide.capability));

    expect(groupedCapabilities.sort()).toEqual([...capabilities].sort());
    expect(tracks.every((track) => track.title && track.plainSummary && track.lessonHint)).toBe(true);
    expect(tracks.some((track) => track.title.includes("Matrices"))).toBe(true);
    expect(tracks.some((track) => track.title.includes("Mixed"))).toBe(true);
    expect(tracks.every((track) => track.capabilities.every((guide) => guide.what.length > 20 && guide.tryThis.length > 10))).toBe(true);
  });

  it("shows only Math Notes with the library moved into the editor menu", async () => {
    const storage = createStorageMock();
    storage.setItem("math-notes.active-page", "science");
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      value: storage,
    });

    const { container } = render(createElement(App));

    expect(screen.queryByRole("button", { name: "Science" })).not.toBeInTheDocument();
    expect(screen.queryByLabelText("Science")).not.toBeInTheDocument();
    expect(screen.getByLabelText("Math Notes")).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Math Notes" })).toBeInTheDocument();
    expect(screen.getByLabelText("Mathematical expression editor")).toBeInTheDocument();
    expect(screen.getByLabelText("Plot canvas")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Open library" }));
    expect(screen.getByLabelText("Library")).toBeInTheDocument();
    expect(screen.getByLabelText("Search math topics")).toBeInTheDocument();
    expect(container.querySelectorAll("[data-example-id]")).toHaveLength(80);
    expect(screen.getByRole("button", { name: /Show 80 more/ })).toBeInTheDocument();

    const laterExample = MATH_TOPIC_GROUPS.flatMap((group) => group.items)[200];
    fireEvent.change(screen.getByLabelText("Search math topics"), { target: { value: laterExample.title } });
    expect(await screen.findByRole("button", { name: `Open example ${laterExample.title}` })).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Search math topics"), { target: { value: "" } });

    const firstExample = MATH_TOPIC_GROUPS[0].items[0];
    const firstExampleButton = await screen.findByRole("button", { name: `Open example ${firstExample.title}` });
    expect(firstExampleButton).not.toBeNull();
    fireEvent.click(firstExampleButton);
    expect(screen.getByLabelText("Mathematical expressions")).toHaveValue(firstExample.input);
    expect(screen.queryByLabelText("Library")).not.toBeInTheDocument();
    const topicHelp = screen.getByLabelText("Selected topic guide");
    expect(topicHelp).toHaveTextContent(firstExample.title);
    expect(topicHelp).not.toHaveTextContent(/Level \d/i);
    expect(topicHelp).not.toHaveTextContent("arithmetic");
    expect(topicHelp).not.toHaveTextContent(/rpg-level/i);
    expect(container.querySelector(".plot-content")).not.toBeNull();
    expect(container.querySelector(".axis-labels")).not.toBeNull();
  });

  it("keeps every library topic description informational instead of service-like", () => {
    const descriptions = MATH_TOPIC_GROUPS.flatMap((group) =>
      group.items.map((topic, index) => ({
        topic,
        description: describeLibraryTopic({ topic, group, index }),
      })),
    );

    expect(descriptions.length).toBe(1192);
    for (const { topic, description } of descriptions) {
      expect(description, topic.title).not.toMatch(/Level \d|rpg-level|arithmetic/i);
      expect(description.trim().length, topic.title).toBeGreaterThan(60);
    }
  });
});
