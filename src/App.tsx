import { type CSSProperties, type KeyboardEvent as ReactKeyboardEvent, type PointerEvent as ReactPointerEvent, lazy, Suspense, useCallback, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";
import { BookOpen, Braces, CircleDot, Eraser, FlaskConical, Moon, RotateCcw, Sun, Waypoints, ZoomIn, ZoomOut } from "lucide-react";
import { useSuperHoverRef, type SuperHoverEnterEvent, type SuperHoverLeaveEvent } from "super-hover/react";
import { DEFAULT_MATH_INPUT, DEFAULT_VIEWPORT, LEGACY_DEMO_MATH_INPUT, parseMathInput, type MathScene, type Point2D, type Viewport } from "./mathEngine";
import { MATH_TOPIC_GROUPS, type MathTopic, type MathTopicGroup, type MathTopicIcon } from "./mathLibrary";
import { usePrefersReducedMotion } from "./usePrefersReducedMotion";

const ScienceWorkbench = lazy(() => import("./ScienceWorkbench"));

type ThemeMode = "light" | "dark";

const INPUT_STORAGE_KEY = "math-notes.input";
const THEME_STORAGE_KEY = "math-notes.theme";
const VIEWPORT_STORAGE_KEY = "math-notes.viewport";
const EDITOR_WIDTH_STORAGE_KEY = "math-notes.editor-width";
const SVG_WIDTH = 1000;
const SVG_HEIGHT = 640;
const PLOT_INSET_X = 44;
const PLOT_INSET_Y = 12;
const PLOT_LEFT = PLOT_INSET_X;
const PLOT_TOP = PLOT_INSET_Y;
const PLOT_RIGHT = SVG_WIDTH - PLOT_INSET_X;
const PLOT_BOTTOM = SVG_HEIGHT - PLOT_INSET_Y;
const PLOT_WIDTH = PLOT_RIGHT - PLOT_LEFT;
const PLOT_HEIGHT = PLOT_BOTTOM - PLOT_TOP;
const DEFAULT_EDITOR_WIDTH = 360;
const MIN_EDITOR_WIDTH = 300;
const MAX_EDITOR_WIDTH = 640;
const MIN_GRAPH_WIDTH = 520;
const GRID_GAP = 10;
const RESIZER_WIDTH = 10;
const KEYBOARD_RESIZE_STEP = 24;
const LIBRARY_PAGE_SIZE = 80;

interface LibraryTopicSelection {
  topic: MathTopic;
  group: MathTopicGroup;
  index: number;
}

const TOPIC_ICON_BY_KEY: Record<MathTopicIcon, typeof Braces> = {
  braces: Braces,
  circle: CircleDot,
  network: Waypoints,
  sigma: Braces,
  wave: Waypoints,
  matrix: Braces,
  probability: Waypoints,
  field: Waypoints,
};

function normalizeSavedInput(value: string) {
  return value.replace(/\r\n/g, "\n").trim();
}

function readStoredInput() {
  if (typeof window === "undefined") return DEFAULT_MATH_INPUT;

  try {
    const stored = window.localStorage.getItem(INPUT_STORAGE_KEY);
    if (stored !== null && normalizeSavedInput(stored) === normalizeSavedInput(LEGACY_DEMO_MATH_INPUT)) {
      window.localStorage.setItem(INPUT_STORAGE_KEY, DEFAULT_MATH_INPUT);
      return DEFAULT_MATH_INPUT;
    }

    return stored ?? DEFAULT_MATH_INPUT;
  } catch {
    return DEFAULT_MATH_INPUT;
  }
}

function readStoredTheme(): ThemeMode {
  if (typeof window === "undefined") return "dark";

  try {
    const stored = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (stored === "light" || stored === "dark") return stored;
  } catch {
    // Local storage can be disabled in privacy-restricted contexts.
  }

  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

function readStoredViewport(): Viewport {
  if (typeof window === "undefined") return DEFAULT_VIEWPORT;

  try {
    const stored = window.localStorage.getItem(VIEWPORT_STORAGE_KEY);
    if (!stored) return DEFAULT_VIEWPORT;
    const parsed = JSON.parse(stored) as Viewport;
    const values = [parsed.xMin, parsed.xMax, parsed.yMin, parsed.yMax];
    if (values.every(Number.isFinite) && parsed.xMax > parsed.xMin && parsed.yMax > parsed.yMin) return parsed;
  } catch {
    // Ignore stale viewport state.
  }

  return DEFAULT_VIEWPORT;
}

function readStoredEditorWidth() {
  if (typeof window === "undefined") return DEFAULT_EDITOR_WIDTH;

  try {
    const stored = window.localStorage.getItem(EDITOR_WIDTH_STORAGE_KEY);
    if (!stored) return DEFAULT_EDITOR_WIDTH;

    const parsed = Number(stored);
    if (Number.isFinite(parsed)) return clampEditorWidth(parsed);
  } catch {
    // Local storage can be disabled in privacy-restricted contexts.
  }

  return DEFAULT_EDITOR_WIDTH;
}

function maxEditorWidth(containerWidth?: number) {
  if (!containerWidth) return MAX_EDITOR_WIDTH;
  const availableWidth = containerWidth - MIN_GRAPH_WIDTH - RESIZER_WIDTH - GRID_GAP * 2;
  return Math.min(MAX_EDITOR_WIDTH, Math.max(MIN_EDITOR_WIDTH, availableWidth));
}

function clampEditorWidth(value: number, containerWidth?: number) {
  return clamp(value, MIN_EDITOR_WIDTH, maxEditorWidth(containerWidth));
}

function pathFromPoints(points: Point2D[], viewport: Viewport) {
  return points
    .map((point, index) => {
      const screen = worldToScreen(point, viewport);
      return `${index === 0 ? "M" : "L"} ${screen.x.toFixed(2)} ${screen.y.toFixed(2)}`;
    })
    .join(" ");
}

function worldToScreen(point: Point2D, viewport: Viewport) {
  return {
    x: PLOT_LEFT + ((point.x - viewport.xMin) / (viewport.xMax - viewport.xMin)) * PLOT_WIDTH,
    y: PLOT_TOP + (1 - (point.y - viewport.yMin) / (viewport.yMax - viewport.yMin)) * PLOT_HEIGHT,
  };
}

function screenLengthX(value: number, viewport: Viewport) {
  return (value / (viewport.xMax - viewport.xMin)) * PLOT_WIDTH;
}

function screenLengthY(value: number, viewport: Viewport) {
  return (value / (viewport.yMax - viewport.yMin)) * PLOT_HEIGHT;
}

function arrowHeadPath(from: Point2D, to: Point2D) {
  const angle = Math.atan2(to.y - from.y, to.x - from.x);
  const size = 12;
  const spread = Math.PI / 7;
  const left = {
    x: to.x - Math.cos(angle - spread) * size,
    y: to.y - Math.sin(angle - spread) * size,
  };
  const right = {
    x: to.x - Math.cos(angle + spread) * size,
    y: to.y - Math.sin(angle + spread) * size,
  };

  return `M ${to.x.toFixed(2)} ${to.y.toFixed(2)} L ${left.x.toFixed(2)} ${left.y.toFixed(2)} L ${right.x.toFixed(2)} ${right.y.toFixed(2)} Z`;
}

function tickRange(min: number, max: number) {
  const span = Math.abs(max - min);
  const roughStep = span / 10;
  const power = 10 ** Math.floor(Math.log10(roughStep || 1));
  const normalized = roughStep / power;
  const step = (normalized < 1.8 ? 1 : normalized < 3.8 ? 2 : normalized < 7.5 ? 5 : 10) * power;
  const first = Math.ceil(min / step) * step;
  const ticks: number[] = [];

  for (let value = first; value <= max + step * 0.25; value += step) {
    ticks.push(Number(value.toFixed(8)));
  }

  return ticks;
}

function uniqueNumbers(values: number[]) {
  const seen = new Set<string>();
  return values.filter((value) => {
    const key = value.toFixed(8);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function clamp(value: number, min: number, max: number) {
  return Math.min(Math.max(value, min), max);
}

function zoomViewport(viewport: Viewport, factor: number): Viewport {
  const centerX = (viewport.xMin + viewport.xMax) / 2;
  const centerY = (viewport.yMin + viewport.yMax) / 2;
  const halfWidth = ((viewport.xMax - viewport.xMin) * factor) / 2;
  const halfHeight = ((viewport.yMax - viewport.yMin) * factor) / 2;
  return {
    xMin: centerX - halfWidth,
    xMax: centerX + halfWidth,
    yMin: centerY - halfHeight,
    yMax: centerY + halfHeight,
  };
}

function describeTopicByInput(input: string, icon: MathTopicIcon) {
  const text = input.toLowerCase();
  const lines = text.split("\n").map((line) => line.trim()).filter(Boolean);

  if (/^bars\b/m.test(text)) return "The canvas shows bars so you can compare several quantities, spot differences, and see overall growth or drops.";
  if (/^sequence\b/m.test(text)) return "The canvas shows a sequence of values: each step becomes a point or bar, making rhythm, growth, repetition, or remainders clear.";
  if (/^normal\b|^beta\b|^poisson\b|^binomial\b|^uniform\b|^exponential\b|^montecarlo\b|^cauchy\b|^logistic\b/m.test(text)) return "The canvas shows a distribution: the curve or bars reveal the center, spread, tails, and probability of outcomes.";
  if (/^matrix\b|^covariance\b|^rotation\b|^linearSystem\b/im.test(input)) return "The canvas shows a linear transformation: the matrix stretches, rotates, or compresses space while arrows and lines show the result.";
  if (/^field\b|^gradient\b|^slope\b/m.test(text)) return "The canvas shows a direction field: arrows at sample points show where the system moves and where the flow shifts fastest.";
  if (/^heat\b|^contour\b|^pde\b/m.test(text)) return "The canvas shows a value field: color, contours, or level curves reveal surfaces, gradients, and regions of equal value.";
  if (/^param\b|^polar\b|^orbit\b/m.test(text)) return "The canvas shows a trajectory: as the parameter advances, the curve traces the path, orbit, spiral, or closed loop.";
  if (/^complex\b|roots\b/m.test(text)) return "The canvas shows the complex plane: points or symmetric roots highlight magnitude, angle, and rotational structure around the origin.";
  if (/^graph\b|^shortest\b|^automaton\b|^markov\b|^hmm\b|^rl grid\b/m.test(text) || /\b(vector|segment|polygon|triangle|circle)\b/.test(text)) return "The canvas shows a relational diagram: nodes, arrows, and segments highlight structure, paths, dependencies, or geometric shapes.";
  if (/^integral\b/m.test(text)) return "The canvas shows area under a curve: shaded regions or bars approximate the accumulated quantity built from small parts.";
  if (/^derivative\b|^tangent\b/m.test(text)) return "The canvas shows local rate of change: the tangent or derivative displays the slope and how fast the value changes near a point.";
  if (/<=|>=|=\s*0|x\s*=|y\s*=/.test(text) && lines.length > 1) return "The canvas compares multiple conditions or curves: intersections, boundaries, and shaded regions show where rules hold together.";
  if (/^y\s*=/.test(text)) return "The canvas shows a function plot: the curve shows how the output changes as you move along the X axis.";

  switch (icon) {
    case "network":
      return "The canvas shows nodes and connections so you can see relationships, transition directions, and problem structure.";
    case "matrix":
      return "The canvas shows a space transformation so you can observe changes in direction, scale, and relative position.";
    case "probability":
      return "The canvas shows a probabilistic view so you can compare frequencies, spread, and the most likely outcomes.";
    case "field":
      return "The canvas shows a field or surface: arrows, contours, or color reveal flow direction and process shape.";
    case "circle":
      return "The canvas shows geometric shapes: circles, curves, or regions highlight symmetry, distance, and placement.";
    case "wave":
      return "The canvas shows a wave or trajectory: the curve reveals period, amplitude, rotation, or motion.";
    case "sigma":
      return "The canvas shows step-by-step values so you can see order, growth, repetition, and comparisons between numbers.";
    case "braces":
      return "The canvas shows a rule or condition so you can see where an expression grows, crosses axes, or bounds a region.";
  }
}

export function describeLibraryTopic(selection: LibraryTopicSelection) {
  const { topic, group } = selection;
  const coverage = topic.coverage?.filter(Boolean) ?? [];
  const topicTitle = topic.title.toLowerCase();
  const groupTitle = group.title.toLowerCase();
  const text = `${topicTitle} ${groupTitle} ${coverage.join(" ")}`.toLowerCase();

  if (/half|halves|whole/.test(text)) return "Halves and wholes show how a part relates to the total: the plot separates one share from the whole and tracks what remains.";
  if (/estimat|round/.test(text)) return "Estimation and rounding replace an exact value with a convenient approximation so you can gauge scale and sanity-check answers.";
  if (/count|arithmet|addition|subtraction|multiplication|division|number|measurement|fractions/.test(text)) return "This covers basic counting and number operations: values are compared, grown, reduced, or split into steps so simple rules of change stand out.";
  if (/geometr|shape|circle|triangle|polygon|area|perimeter/.test(text)) return "This is geometry: shapes, position, distances, and regions turn symbolic statements into visible objects on the plane.";
  if (/trigonom|sin|cos|tangent|wave|fourier|signals/.test(text)) return "This is trigonometry and waves: repeating motion, oscillations, cycles, and signals displayed as curves or parametric paths.";
  if (/algebr|equation|polynomial|linear|quadratic|function/.test(text)) return "This is algebra: expressions define rules or constraints while the plot shows how quantities change and where solutions appear.";
  if (/probab|statist|distribution|regression|data|random/.test(text)) return "This is probability and statistics: spread, randomness, data, and patterns that a single number cannot capture alone.";
  if (/matrix|matrices|vector|linear algebra|space|basis/.test(text)) return "This is linear algebra: vectors and matrices describe direction, transformation, and how multiple variables change together.";
  if (/derivative|integral|limit|series|approx|calculus/.test(text)) return "This is calculus: change, accumulation, and approximation, focusing on both exact values and nearby behavior.";
  if (/graph|discrete|logic|combinator|tree|network/.test(text)) return "This is discrete mathematics: distinct objects, links, states, and counting rules represented as diagrams or sequences.";
  if (/optim|constraint|program|gradient|best/.test(text)) return "This is optimization: selecting the best option under constraints, with the canvas highlighting feasible regions or descent paths.";
  if (/pde|ode|dynam|field|simulat|physic|orbit|control|research/.test(text)) return "This is scientific computing and dynamical systems: formulas model motion, fields, heat, orbits, or processes evolving over time or space.";
  if (/ml|ai|neural|loss|train|model/.test(text)) return "This is the mathematics of ML and AI: loss, parameters, training dynamics, and data structure rendered as concrete math objects.";

  return describeTopicByInput(topic.input, topic.icon);
}

function MathCanvas({ scene, viewport }: { scene: MathScene; viewport: Viewport }) {
  const xTicks = tickRange(viewport.xMin, viewport.xMax);
  const yTicks = tickRange(viewport.yMin, viewport.yMax);
  const xGridLines = uniqueNumbers([viewport.xMin, ...xTicks, viewport.xMax]);
  const yGridLines = uniqueNumbers([viewport.yMin, ...yTicks, viewport.yMax]);
  const hasXAxis = viewport.yMin <= 0 && viewport.yMax >= 0;
  const hasYAxis = viewport.xMin <= 0 && viewport.xMax >= 0;
  const originScreen = worldToScreen({ x: 0, y: 0 }, viewport);
  const xLabelY = hasXAxis ? clamp(originScreen.y - 10, PLOT_TOP + 20, PLOT_BOTTOM - 14) : PLOT_BOTTOM - 18;
  const yLabelX = hasYAxis ? clamp(originScreen.x + 12, PLOT_LEFT + 16, PLOT_RIGHT - 28) : PLOT_LEFT + 18;
  const pointsById = new Map(scene.points.map((point) => [point.id, point]));

  return (
    <svg className="math-canvas" viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`} preserveAspectRatio="none" role="img" aria-label="Mathematical expression visualization">
      <defs>
        <clipPath id="plot-clip">
          <rect x={PLOT_LEFT} y={PLOT_TOP} width={PLOT_WIDTH} height={PLOT_HEIGHT} />
        </clipPath>
      </defs>
      <rect className="canvas-background" x="0" y="0" width={SVG_WIDTH} height={SVG_HEIGHT} />

      <g className="grid-lines">
        {xGridLines.map((tick) => {
          const x = worldToScreen({ x: tick, y: 0 }, viewport).x;
          return <line key={`x-${tick}`} x1={x} x2={x} y1={PLOT_TOP} y2={PLOT_BOTTOM} />;
        })}
        {yGridLines.map((tick) => {
          const y = worldToScreen({ x: 0, y: tick }, viewport).y;
          return <line key={`y-${tick}`} x1={PLOT_LEFT} x2={PLOT_RIGHT} y1={y} y2={y} />;
        })}
      </g>

      <g className="axis-lines">
        {viewport.yMin <= 0 && viewport.yMax >= 0 && (
          <line x1={PLOT_LEFT} x2={PLOT_RIGHT} y1={worldToScreen({ x: 0, y: 0 }, viewport).y} y2={worldToScreen({ x: 0, y: 0 }, viewport).y} />
        )}
        {viewport.xMin <= 0 && viewport.xMax >= 0 && (
          <line x1={worldToScreen({ x: 0, y: 0 }, viewport).x} x2={worldToScreen({ x: 0, y: 0 }, viewport).x} y1={PLOT_TOP} y2={PLOT_BOTTOM} />
        )}
      </g>

      <g className="plot-content" clipPath="url(#plot-clip)">
        <g className="region-cells">
          {scene.regions.map((region) => {
            const topLeft = worldToScreen({ x: region.x, y: region.y + region.height }, viewport);
            const width = Math.abs(screenLengthX(region.width, viewport));
            const height = Math.abs(screenLengthY(region.height, viewport));
            return (
              <rect
                key={region.id}
                x={topLeft.x}
                y={topLeft.y}
                width={width + 0.8}
                height={height + 0.8}
                style={{ "--plot-color": region.color, "--region-opacity": region.opacity } as CSSProperties}
              />
            );
          })}
        </g>

        <g className="implicit-plots">
          {scene.implicitPlots.map((plot) =>
            plot.segments.map(([start, end], index) => {
              const startScreen = worldToScreen(start, viewport);
              const endScreen = worldToScreen(end, viewport);
              return (
                <line
                  key={`${plot.id}-${index}`}
                  x1={startScreen.x}
                  y1={startScreen.y}
                  x2={endScreen.x}
                  y2={endScreen.y}
                  style={{ "--plot-color": plot.color } as CSSProperties}
                />
              );
            }),
          )}
        </g>

        <g className="explicit-plots">
          {scene.explicitPlots.map((plot) =>
            plot.paths.map((path, index) => (
              <path key={`${plot.id}-${index}`} d={pathFromPoints(path, viewport)} style={{ "--plot-color": plot.color } as CSSProperties} />
            )),
          )}
        </g>

        <g className="bar-plots">
          {scene.bars.map((bar) => {
            const left = worldToScreen({ x: bar.x - bar.width / 2, y: 0 }, viewport).x;
            const baseline = worldToScreen({ x: bar.x, y: 0 }, viewport).y;
            const top = worldToScreen({ x: bar.x, y: bar.y }, viewport).y;
            const width = Math.max(2, Math.abs(screenLengthX(bar.width, viewport)));
            const height = Math.max(1, Math.abs(baseline - top));
            return (
              <rect
                key={bar.id}
                x={left}
                y={Math.min(baseline, top)}
                width={width}
                height={height}
                style={{ "--plot-color": bar.color } as CSSProperties}
              />
            );
          })}
        </g>

        <g className="geometry-shapes">
          {scene.circles.map((circle) => {
            const center = pointsById.get(circle.center);
            if (!center) return null;
            const screen = worldToScreen(center, viewport);
            return (
              <ellipse
                key={circle.id}
                cx={screen.x}
                cy={screen.y}
                rx={Math.abs(screenLengthX(circle.radius, viewport))}
                ry={Math.abs(screenLengthY(circle.radius, viewport))}
              />
            );
          })}
          {scene.segments.map((segment) => {
            const from = pointsById.get(segment.from);
            const to = pointsById.get(segment.to);
            if (!from || !to) return null;
            const fromScreen = worldToScreen(from, viewport);
            const toScreen = worldToScreen(to, viewport);
            return (
              <g key={segment.id}>
                <line x1={fromScreen.x} y1={fromScreen.y} x2={toScreen.x} y2={toScreen.y} />
                {segment.kind === "vector" && <path className="vector-head" d={arrowHeadPath(fromScreen, toScreen)} />}
              </g>
            );
          })}
        </g>

        <g className="scene-vectors">
          {scene.vectors.map((vector) => {
            const fromScreen = worldToScreen(vector.from, viewport);
            const toScreen = worldToScreen(vector.to, viewport);
            return (
              <g key={vector.id} style={{ "--plot-color": vector.color } as CSSProperties}>
                <line x1={fromScreen.x} y1={fromScreen.y} x2={toScreen.x} y2={toScreen.y} />
                <path d={arrowHeadPath(fromScreen, toScreen)} />
              </g>
            );
          })}
        </g>

        <g className="geometry-points">
          {scene.points.map((point) => {
            const screen = worldToScreen(point, viewport);
            return (
              <g key={point.id}>
                <circle cx={screen.x} cy={screen.y} r="5" />
                <text x={screen.x + 11} y={screen.y - 10}>
                  {point.id}
                </text>
              </g>
            );
          })}
        </g>
      </g>

      <g className="axis-labels" aria-hidden="true">
        <text x={PLOT_RIGHT - 18} y={xLabelY} textAnchor="end">
          X
        </text>
        <text x={yLabelX} y={PLOT_TOP + 22}>
          Y
        </text>
      </g>
    </svg>
  );
}

function SceneLegend({ scene }: { scene: MathScene }) {
  const items = [
    ...scene.explicitPlots.map((plot) => ({ id: plot.id, label: plot.label, color: plot.color })),
    ...scene.implicitPlots.map((plot) => ({ id: plot.id, label: plot.label, color: plot.color })),
  ];

  if (items.length === 0 && scene.points.length === 0 && scene.vectors.length === 0 && scene.bars.length === 0 && scene.regions.length === 0) {
    return <p className="scene-empty">Enter an expression in x or define points.</p>;
  }

  return (
    <div className="scene-legend" aria-label="Parsed expressions">
      {scene.points.length > 0 && (
        <span>
          <i className="geometry-dot" />
          {scene.points.length} {scene.points.length === 1 ? "point" : "points"}
        </span>
      )}
      {scene.vectors.length > 0 && (
        <span>
          <i className="geometry-dot" />
          {scene.vectors.length} {scene.vectors.length === 1 ? "vector" : "vectors"}
        </span>
      )}
      {scene.bars.length > 0 && (
        <span>
          <i className="geometry-dot" />
          {scene.bars.length} {scene.bars.length === 1 ? "bar" : "bars"}
        </span>
      )}
      {scene.regions.length > 0 && (
        <span>
          <i className="geometry-dot" />
          region
        </span>
      )}
      {items.map((item) => (
        <span className="formula-legend-item" key={item.id} title={item.label}>
          <i style={{ background: item.color }} />
          {item.label}
        </span>
      ))}
    </div>
  );
}

function LibraryMenu({ open, onClose, onSelect }: { open: boolean; onClose: () => void; onSelect: (selection: LibraryTopicSelection) => void }) {
  const prefersReducedMotion = usePrefersReducedMotion();
  const [activeId, setActiveId] = useState<string | undefined>();
  const [query, setQuery] = useState("");
  const [visibleCount, setVisibleCount] = useState(LIBRARY_PAGE_SIZE);
  const deferredQuery = useDeferredValue(query);
  const normalizedQuery = deferredQuery.trim().toLowerCase();
  const examples = useMemo(() => {
    const matches: Array<{ topic: MathTopic; group: MathTopicGroup; index: number }> = [];

    for (const group of MATH_TOPIC_GROUPS) {
      for (const topic of group.items) {
        if (!normalizedQuery || `${group.title} ${topic.title}`.toLowerCase().includes(normalizedQuery)) {
          matches.push({ topic, group, index: matches.length });
        }
      }
    }

    return matches;
  }, [normalizedQuery]);
  const visibleExamples = examples.slice(0, visibleCount);
  const visibleGroups = useMemo(() => {
    const grouped = new Map<MathTopicGroup, Array<{ topic: MathTopic; index: number }>>();

    for (const example of visibleExamples) {
      const items = grouped.get(example.group) ?? [];
      items.push({ topic: example.topic, index: example.index });
      grouped.set(example.group, items);
    }

    return Array.from(grouped, ([group, items]) => ({ group, items }));
  }, [visibleExamples]);
  const totalCount = MATH_TOPIC_GROUPS.reduce((sum, group) => sum + group.items.length, 0);
  const remainingCount = examples.length - visibleExamples.length;

  useEffect(() => {
    setVisibleCount(LIBRARY_PAGE_SIZE);
  }, [normalizedQuery, open]);
  const superHoverRef = useSuperHoverRef({
    enabled: !prefersReducedMotion,
    onEnter: useCallback((event: SuperHoverEnterEvent) => {
      const item = event.detail.current as HTMLElement | null;
      setActiveId(item?.dataset.exampleId || undefined);
    }, []),
    onLeave: useCallback((event: SuperHoverLeaveEvent) => {
      const item = event.detail.previous as HTMLElement | null;
      setActiveId((current) => (current && item?.dataset.exampleId === current ? undefined : current));
    }, []),
    moveEventType: false,
  });

  if (!open) return null;

  return (
    <div
      className="library-menu-popover"
      ref={superHoverRef}
      role="dialog"
      aria-label="Library"
      onKeyDown={(event) => {
        if (event.key === "Escape") onClose();
      }}
    >
      <div className="rail-header">
        <p>Library</p>
        <span>{totalCount} topics</span>
      </div>
      <div className="rail-search">
        <input value={query} onChange={(event) => setQuery(event.currentTarget.value)} placeholder="Search" aria-label="Search math topics" />
      </div>
      {visibleGroups.map(({ group, items }, groupIndex) => (
        <section className="example-group" key={`${group.title}-${groupIndex}`} aria-label={group.title}>
          <h2>{group.title}</h2>
          {items.map(({ topic, index }) => {
            const Icon = TOPIC_ICON_BY_KEY[topic.icon];
            const active = activeId === topic.id;
            return (
              <button
                key={topic.id}
                className={`example-row ${active ? "active" : ""}`}
                type="button"
                data-super-hover
                data-example-id={topic.id}
                onClick={() => {
                  onSelect({ topic, group, index });
                  onClose();
                }}
                aria-label={`Open example ${topic.title}`}
              >
                <span className="example-index">{String(index + 1).padStart(2, "0")}</span>
                <Icon size={17} aria-hidden="true" />
                <span>{topic.title}</span>
              </button>
            );
          })}
        </section>
      ))}
      {remainingCount > 0 && (
        <button className="library-load-more" type="button" onClick={() => setVisibleCount((current) => current + LIBRARY_PAGE_SIZE)}>
          Show {Math.min(LIBRARY_PAGE_SIZE, remainingCount)} more
          <span>{remainingCount} remaining</span>
        </button>
      )}
      {examples.length === 0 && <p className="library-empty">No topics found for this query.</p>}
    </div>
  );
}

interface FormulaEditorProps {
  input: string;
  scene: MathScene;
  theme: ThemeMode;
  selectedTopic?: LibraryTopicSelection;
  onInputChange: (value: string) => void;
  onSelectExample: (selection: LibraryTopicSelection) => void;
  onOpenScience: () => void;
  onClear: () => void;
  onZoomIn: () => void;
  onZoomOut: () => void;
  onResetViewport: () => void;
  onToggleTheme: () => void;
}

function FormulaEditor({
  input,
  scene,
  theme,
  selectedTopic,
  onInputChange,
  onSelectExample,
  onOpenScience,
  onClear,
  onZoomIn,
  onZoomOut,
  onResetViewport,
  onToggleTheme,
}: FormulaEditorProps) {
  const [libraryOpen, setLibraryOpen] = useState(false);

  const plotCount = scene.explicitPlots.length + scene.implicitPlots.length;

  return (
    <section className={selectedTopic ? "formula-panel has-topic-help" : "formula-panel"} aria-label="Mathematical expression editor">
      <div className="panel-header">
        <div>
          <span>
            {plotCount} {plotCount === 1 ? "plot" : "plots"}, {scene.points.length} {scene.points.length === 1 ? "point" : "points"}
          </span>
        </div>
        <div className="header-actions">
          <div className="library-menu-anchor">
            <button
              type="button"
              className={libraryOpen ? "icon-button active" : "icon-button"}
              onClick={() => setLibraryOpen((current) => !current)}
              aria-label={libraryOpen ? "Close library" : "Open library"}
              aria-expanded={libraryOpen}
            >
              <BookOpen size={17} />
            </button>
            <LibraryMenu open={libraryOpen} onClose={() => setLibraryOpen(false)} onSelect={onSelectExample} />
          </div>
          <button type="button" className="icon-button" onClick={onOpenScience} aria-label="Open Science" title="Science: server-side scientific methods">
            <FlaskConical size={17} />
          </button>
          <button type="button" className="icon-button" onClick={onClear} aria-label="Clear">
            <Eraser size={17} />
          </button>
          <button type="button" className="icon-button" onClick={onZoomIn} aria-label="Zoom in">
            <ZoomIn size={17} />
          </button>
          <button type="button" className="icon-button" onClick={onZoomOut} aria-label="Zoom out">
            <ZoomOut size={17} />
          </button>
          <button type="button" className="icon-button" onClick={onResetViewport} aria-label="Reset zoom">
            <RotateCcw size={17} />
          </button>
          <button type="button" className="icon-button" onClick={onToggleTheme} aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}>
            {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
          </button>
        </div>
      </div>

      {selectedTopic && (
        <aside className="topic-help" aria-label="Selected topic guide">
          <div>
            <span>Selected from library</span>
            <strong>{selectedTopic.topic.title}</strong>
          </div>
          <p>{describeLibraryTopic(selectedTopic)}</p>
        </aside>
      )}

      <textarea className="formula-input" value={input} onChange={(event) => onInputChange(event.currentTarget.value)} spellCheck={false} aria-label="Mathematical expressions" />
    </section>
  );
}

function VisualizationPanel({ scene, viewport }: { scene: MathScene; viewport: Viewport }) {
  return (
    <section className="visual-panel" aria-label="Plot canvas">
      <div className="canvas-stage">
        <div className="canvas-plot">
          <MathCanvas scene={scene} viewport={viewport} />
        </div>
        <SceneLegend scene={scene} />
      </div>
      {scene.warnings.length > 0 && (
        <div className="warning-strip" role="status">
          {scene.warnings.slice(0, 3).map((warning) => (
            <span key={warning}>{warning}</span>
          ))}
        </div>
      )}
    </section>
  );
}

export function App() {
  const [input, setInput] = useState(readStoredInput);
  const [theme, setTheme] = useState<ThemeMode>(readStoredTheme);
  const [viewport, setViewport] = useState(readStoredViewport);
  const [editorWidth, setEditorWidth] = useState(readStoredEditorWidth);
  const [isResizing, setIsResizing] = useState(false);
  const [selectedTopic, setSelectedTopic] = useState<LibraryTopicSelection | undefined>();
  const [scienceOpen, setScienceOpen] = useState(false);
  const labGridRef = useRef<HTMLDivElement | null>(null);
  const scene = useMemo(() => parseMathInput(input, viewport), [input, viewport]);
  const labGridStyle = { "--editor-width": `${editorWidth}px` } as CSSProperties;

  const loadInputFromLibrary = useCallback((selection: LibraryTopicSelection) => {
    setInput(selection.topic.input);
    setSelectedTopic(selection);
    setViewport(DEFAULT_VIEWPORT);
  }, []);

  const resizeEditorToClientX = useCallback((clientX: number) => {
    const grid = labGridRef.current;
    if (!grid) return;

    const rect = grid.getBoundingClientRect();
    const desiredWidth = clientX - rect.left - GRID_GAP - RESIZER_WIDTH / 2;
    setEditorWidth(clampEditorWidth(desiredWidth, rect.width));
  }, []);

  const beginResize = useCallback(
    (event: ReactPointerEvent<HTMLDivElement>) => {
      event.preventDefault();
      resizeEditorToClientX(event.clientX);
      setIsResizing(true);
    },
    [resizeEditorToClientX],
  );

  const resizeFromKeyboard = useCallback((event: ReactKeyboardEvent<HTMLDivElement>) => {
    const gridWidth = labGridRef.current?.getBoundingClientRect().width;

    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      setEditorWidth((current) => clampEditorWidth(current + (event.key === "ArrowLeft" ? -KEYBOARD_RESIZE_STEP : KEYBOARD_RESIZE_STEP), gridWidth));
    }

    if (event.key === "Home") {
      event.preventDefault();
      setEditorWidth(MIN_EDITOR_WIDTH);
    }

    if (event.key === "End") {
      event.preventDefault();
      setEditorWidth(maxEditorWidth(gridWidth));
    }
  }, []);

  useEffect(() => {
    try {
      window.localStorage.setItem(INPUT_STORAGE_KEY, input);
    } catch {
      // Local storage can be disabled in privacy-restricted contexts.
    }
  }, [input]);

  useEffect(() => {
    try {
      window.localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch {
      // Local storage can be disabled in privacy-restricted contexts.
    }
  }, [theme]);

  useEffect(() => {
    try {
      window.localStorage.setItem(VIEWPORT_STORAGE_KEY, JSON.stringify(viewport));
    } catch {
      // Local storage can be disabled in privacy-restricted contexts.
    }
  }, [viewport]);

  useEffect(() => {
    try {
      window.localStorage.setItem(EDITOR_WIDTH_STORAGE_KEY, String(editorWidth));
    } catch {
      // Local storage can be disabled in privacy-restricted contexts.
    }
  }, [editorWidth]);

  useEffect(() => {
    const clampToGridWidth = () => {
      const gridWidth = labGridRef.current?.getBoundingClientRect().width;
      setEditorWidth((current) => clampEditorWidth(current, gridWidth));
    };

    clampToGridWidth();
    window.addEventListener("resize", clampToGridWidth);
    return () => window.removeEventListener("resize", clampToGridWidth);
  }, []);

  useEffect(() => {
    if (!isResizing) return undefined;

    const handlePointerMove = (event: PointerEvent) => {
      event.preventDefault();
      resizeEditorToClientX(event.clientX);
    };
    const stopResize = () => setIsResizing(false);

    document.body.classList.add("lab-grid-resize-active");
    window.addEventListener("pointermove", handlePointerMove);
    window.addEventListener("pointerup", stopResize);
    window.addEventListener("pointercancel", stopResize);

    return () => {
      document.body.classList.remove("lab-grid-resize-active");
      window.removeEventListener("pointermove", handlePointerMove);
      window.removeEventListener("pointerup", stopResize);
      window.removeEventListener("pointercancel", stopResize);
    };
  }, [isResizing, resizeEditorToClientX]);

  return (
    <main className={`math-shell theme-${theme}`} data-theme={theme}>
      <h1 className="sr-only">Math Notes</h1>
      <section className="app-page graph-lab" aria-label="Math Notes">
        {scienceOpen ? (
          <Suspense
            fallback={
              <p className="science-loading" role="status">
                Opening Science…
              </p>
            }
          >
            <ScienceWorkbench onClose={() => setScienceOpen(false)} />
          </Suspense>
        ) : (
        <div className={isResizing ? "lab-grid is-resizing" : "lab-grid"} ref={labGridRef} style={labGridStyle}>
          <FormulaEditor
            input={input}
            scene={scene}
            theme={theme}
            selectedTopic={selectedTopic}
            onInputChange={setInput}
            onSelectExample={loadInputFromLibrary}
            onOpenScience={() => setScienceOpen(true)}
            onClear={() => setInput("")}
            onZoomIn={() => setViewport((current) => zoomViewport(current, 0.72))}
            onZoomOut={() => setViewport((current) => zoomViewport(current, 1.38))}
            onResetViewport={() => setViewport(DEFAULT_VIEWPORT)}
            onToggleTheme={() => setTheme((current) => (current === "dark" ? "light" : "dark"))}
          />
          <div
            className="split-resizer"
            role="separator"
            aria-label="Resize editor and plot panels"
            aria-orientation="vertical"
            aria-valuemin={MIN_EDITOR_WIDTH}
            aria-valuemax={MAX_EDITOR_WIDTH}
            aria-valuenow={Math.round(editorWidth)}
            tabIndex={0}
            onPointerDown={beginResize}
            onKeyDown={resizeFromKeyboard}
            onDoubleClick={() => setEditorWidth(DEFAULT_EDITOR_WIDTH)}
          />
          <VisualizationPanel scene={scene} viewport={viewport} />
        </div>
        )}
      </section>
    </main>
  );
}
