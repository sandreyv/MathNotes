import { compile } from "mathjs";
import { Matrix, solve as solveMatrix } from "ml-matrix";
import { linearRegression, linearRegressionLine } from "simple-statistics";

export interface Point2D {
  x: number;
  y: number;
}

export interface Viewport {
  xMin: number;
  xMax: number;
  yMin: number;
  yMax: number;
}

export interface ExplicitPlot {
  id: string;
  label: string;
  color: string;
  paths: Point2D[][];
}

export interface ImplicitPlot {
  id: string;
  label: string;
  color: string;
  segments: [Point2D, Point2D][];
}

export interface GeometryPoint extends Point2D {
  id: string;
}

export interface GeometrySegment {
  id: string;
  from: string;
  to: string;
  kind?: "segment" | "vector";
}

export interface GeometryCircle {
  id: string;
  center: string;
  radius: number;
}

export interface SceneVector {
  id: string;
  from: Point2D;
  to: Point2D;
  color: string;
  label?: string;
}

export interface SceneBar {
  id: string;
  x: number;
  y: number;
  width: number;
  color: string;
  label?: string;
}

export interface RegionCell {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  color: string;
  opacity: number;
}

export interface MathScene {
  explicitPlots: ExplicitPlot[];
  implicitPlots: ImplicitPlot[];
  points: GeometryPoint[];
  segments: GeometrySegment[];
  circles: GeometryCircle[];
  vectors: SceneVector[];
  bars: SceneBar[];
  regions: RegionCell[];
  warnings: string[];
}

const PLOT_COLORS = ["#07b9ff", "#ff5f7d", "#f7b955", "#6edc8f", "#b18cff", "#ff8f56"];
const DEFAULT_SCOPE = Object.freeze({ pi: Math.PI, e: Math.E });
const MAX_ABS_Y = 1_000_000;

export const LEGACY_DEMO_MATH_INPUT = `y = x^2 - 3
y = 2 sin(x)
x^2 + y^2 = 9
polar r = 3 sin(4 theta)
field u = -y, v = x

A = (-3, -2)
B = (3, -2)
C = (0, 3)
triangle A B C
circle A 2`;

export const DEFAULT_MATH_INPUT = "";

export const DEFAULT_VIEWPORT: Viewport = {
  xMin: -10,
  xMax: 10,
  yMin: -6,
  yMax: 6,
};

function colorAt(index: number) {
  return PLOT_COLORS[index % PLOT_COLORS.length];
}

function stripComment(line: string) {
  return line.replace(/#.*/, "").trim();
}

function normalizeExpression(expression: string) {
  return expression.replace(/\by\s*=/i, "").replace(/^f\s*\(\s*x\s*\)\s*=/i, "").trim();
}

function compileExpression(expression: string) {
  return compile(normalizeMathSyntax(expression).replace(/\^/g, "^"));
}

function normalizeMathSyntax(expression: string) {
  return expression
    .replace(/\btheta\b/gi, "theta")
    .replace(/\bln\s*\(/gi, "log(")
    .replace(/\btg\s*\(/gi, "tan(")
    .replace(/\bctg\s*\(/gi, "cot(")
    .replace(/(\d|\))\s*([A-Za-z])/g, "$1*$2")
    .replace(/(\d|\))\s*\(/g, "$1*(");
}

function evaluateExpression(expression: string, scope: Record<string, number>) {
  const value = compileExpression(normalizeMathSyntax(expression)).evaluate({ ...DEFAULT_SCOPE, ...scope });
  return typeof value === "number" && Number.isFinite(value) ? value : Number.NaN;
}

function isDrawableNumber(value: number) {
  return Number.isFinite(value) && Math.abs(value) < MAX_ABS_Y;
}

function parsePointDefinition(line: string) {
  const match = line.match(/^([A-Za-z][\w]*)\s*=\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)$/);
  if (!match) return undefined;

  return {
    id: match[1],
    xExpression: match[2],
    yExpression: match[3],
  };
}

function parseTwoPointCommand(line: string, command: string) {
  const match = line.match(new RegExp(`^(?:${command})\\s+([A-Za-z][\\w]*)\\s+([A-Za-z][\\w]*)$`, "i"));
  if (!match) return undefined;
  return { from: match[1], to: match[2] };
}

function parseTriangleCommand(line: string) {
  const match = line.match(/^triangle\s+([A-Za-z][\w]*)\s+([A-Za-z][\w]*)\s+([A-Za-z][\w]*)$/i);
  if (!match) return undefined;
  return [match[1], match[2], match[3]] as const;
}

function parseCircleCommand(line: string) {
  const match = line.match(/^circle\s+([A-Za-z][\w]*)\s+(.+)$/i);
  if (!match) return undefined;
  return {
    center: match[1],
    radiusExpression: match[2],
  };
}

function parsePolygonCommand(line: string) {
  const match = line.match(/^polygon\s+(.+)$/i);
  if (!match) return undefined;
  const ids = match[1].trim().split(/\s+/).filter(Boolean);
  return ids.length >= 3 ? ids : undefined;
}

function parseParametricCommand(line: string) {
  const match = line.match(/^(?:param|parametric)\s+x\s*=\s*(.+?)\s*,\s*y\s*=\s*(.+?)(?:\s*,\s*t\s*=\s*(.+?)\s*\.\.\s*(.+))?$/i);
  if (!match) return undefined;
  return {
    xExpression: match[1],
    yExpression: match[2],
    tMinExpression: match[3] || "0",
    tMaxExpression: match[4] || "2*pi",
  };
}

function parsePolarCommand(line: string) {
  const match = line.match(/^(?:polar\s+)?r\s*=\s*(.+?)(?:\s*,\s*(?:theta|t)\s*=\s*(.+?)\s*\.\.\s*(.+))?$/i);
  if (!match || (!/\btheta\b|\bt\b/i.test(match[1]) && !/^polar/i.test(line))) return undefined;
  return {
    rExpression: match[1],
    thetaMinExpression: match[2] || "0",
    thetaMaxExpression: match[3] || "2*pi",
  };
}

function parseNormalCommand(line: string) {
  const match = line.match(/^(?:normal|gauss)\s+(.+?)\s+(.+)$/i);
  if (!match) return undefined;
  return {
    meanExpression: match[1],
    sigmaExpression: match[2],
  };
}

function parseTangentCommand(line: string) {
  const match = line.match(/^tangent\s+(.+?)\s+at\s+(.+)$/i);
  if (!match) return undefined;
  return {
    expression: match[1],
    xExpression: match[2],
  };
}

function parseDerivativeCommand(line: string) {
  const match = line.match(/^(?:derivative|differentiate)\s+(.+)$/i);
  if (!match) return undefined;
  return { expression: match[1] };
}

function parseIntegralCommand(line: string) {
  const match = line.match(/^integral\s+(.+?)\s+from\s+(.+?)\s+to\s+(.+?)(?:\s+n\s*=\s*(\d+))?$/i);
  if (!match) return undefined;
  return {
    expression: match[1],
    fromExpression: match[2],
    toExpression: match[3],
    steps: match[4] ? Number(match[4]) : 48,
  };
}

function parseSequenceCommand(line: string) {
  const match = line.match(/^(?:sequence|seq)\s+(?:a\s*\(\s*n\s*\)\s*=|a_n\s*=)?(.+?)(?:\s*,\s*n\s*=\s*(.+?)\s*\.\.\s*(.+))?$/i);
  if (!match) return undefined;
  return {
    expression: match[1],
    nMinExpression: match[2] || "0",
    nMaxExpression: match[3] || "24",
  };
}

function parseVectorCommand(line: string) {
  const pointMatch = line.match(/^vector\s+([A-Za-z][\w]*)\s+([A-Za-z][\w]*)$/i);
  if (pointMatch) {
    return { fromId: pointMatch[1], toId: pointMatch[2] };
  }

  const coordinateMatch = line.match(
    /^vector\s+\(\s*([^,]+)\s*,\s*([^)]+)\s*\)\s+\(\s*([^,]+)\s*,\s*([^)]+)\s*\)$/i,
  );
  if (!coordinateMatch) return undefined;

  return {
    fromExpression: [coordinateMatch[1], coordinateMatch[2]] as const,
    toExpression: [coordinateMatch[3], coordinateMatch[4]] as const,
  };
}

function parseFieldCommand(line: string) {
  const vectorField = line.match(/^(?:field|vector\s+field)\s+u\s*=\s*(.+?)\s*,\s*v\s*=\s*(.+)$/i);
  if (vectorField) return { uExpression: vectorField[1], vExpression: vectorField[2], mode: "vector" as const };

  const slopeField = line.match(/^(?:slope|slopefield)\s+(?:dy|y')\s*=\s*(.+)$/i);
  if (slopeField) return { uExpression: "1", vExpression: slopeField[1], mode: "slope" as const };

  return undefined;
}

function parseOdeCommand(line: string) {
  const match = line.match(
    /^(?:ode|ode2|dynamics)\s+(?:dx|x')\s*=\s*(.+?)\s*,\s*(?:dy|y')\s*=\s*(.+?)\s+start\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)(?:\s+dt\s*=\s*([^\s]+))?(?:\s+steps\s*=\s*(\d+))?$/i,
  );
  if (!match) return undefined;
  return {
    dxExpression: match[1],
    dyExpression: match[2],
    xExpression: match[3],
    yExpression: match[4],
    dtExpression: match[5] || "0.08",
    steps: match[6] ? Number(match[6]) : 96,
  };
}

function parseGradientCommand(line: string) {
  const match = line.match(/^(?:gradient|grad)\s+(?:f\s*=\s*)?(.+)$/i);
  if (!match) return undefined;
  return { expression: match[1] };
}

function parseDescentCommand(line: string) {
  const match = line.match(
    /^(?:descent|sgd)\s+(?:f\s*=\s*)?(.+?)\s+start\s*\(\s*([^,]+)\s*,\s*([^)]+)\s*\)(?:\s+rate\s*=\s*([^\s]+))?(?:\s+steps\s*=\s*(\d+))?$/i,
  );
  if (!match) return undefined;
  return {
    expression: match[1],
    xExpression: match[2],
    yExpression: match[3],
    rateExpression: match[4] || "0.18",
    steps: match[5] ? Number(match[5]) : 16,
  };
}

function parseContourCommand(line: string) {
  const match = line.match(/^contour\s+(?:z\s*=\s*)?(.+?)\s+levels\s*=\s*(.+)$/i);
  if (!match) return undefined;
  return {
    expression: match[1],
    levels: match[2]
      .split(",")
      .map((level) => level.trim())
      .filter(Boolean),
  };
}

function parseHeatCommand(line: string) {
  const match = line.match(/^(?:heat|heatmap)\s+(?:z\s*=\s*)?(.+)$/i);
  if (!match) return undefined;
  return { expression: match[1] };
}

function parseHeatStepCommand(line: string) {
  const match = line.match(
    /^(?:heatstep|pde\s+heat)\s+(?:z|u)?\s*=?\s*(.+?)(?:\s+(?:diffusivity|diffusion|alpha|k)\s*=\s*([^\s]+))?\s+(?:t|time)\s*=\s*([^\s]+)(?:\s+(?:diffusivity|diffusion|alpha|k)\s*=\s*([^\s]+))?(?:\s+grid\s*=\s*(\d+))?$/i,
  );
  if (!match) return undefined;
  return {
    expression: match[1],
    timeExpression: match[3],
    diffusivityExpression: match[2] || match[4] || "0.25",
    grid: match[5] ? Number(match[5]) : undefined,
  };
}

function parseBarsCommand(line: string) {
  const match = line.match(/^(?:bars|bar)\s+(.+)$/i);
  if (!match) return undefined;
  const values = match[1]
    .split(/[,\s]+/)
    .map((value) => value.trim())
    .filter(Boolean);
  return values.length > 0 ? values : undefined;
}

function parseSoftmaxCommand(line: string) {
  const match = line.match(/^softmax\s+(.+)$/i);
  if (!match) return undefined;
  const values = match[1]
    .split(/[,\s]+/)
    .map((value) => value.trim())
    .filter(Boolean);
  return values.length > 0 ? values : undefined;
}

function parseDistributionCommand(line: string) {
  const match = line.match(/^(normal|gauss|uniform|exponential|cauchy|logistic|poisson|binomial|beta)\s+(.+)$/i);
  if (!match) return undefined;
  return {
    family: match[1].toLowerCase(),
    args: match[2].split(/\s+/).filter(Boolean),
  };
}

function parseCovarianceCommand(line: string) {
  const match = line.match(/^(?:covariance|pca)\s+\[\s*([^,;\]]+)\s*,\s*([^;\]]+)\s*;\s*([^,;\]]+)\s*,\s*([^\]]+)\s*\]$/i);
  if (!match) return undefined;
  return {
    a: match[1],
    b: match[2],
    c: match[3],
    d: match[4],
  };
}

function parseMatrixRows(text: string) {
  return text
    .split(";")
    .map((row) =>
      row
        .split(",")
        .map((value) => value.trim())
        .filter(Boolean),
    )
    .filter((row) => row.length > 0);
}

function parseLinearSystemCommand(line: string) {
  const match = line.match(/^(?:linearSystem|linsolve)\s+\[\s*(.+?)\s*\]\s*b\s*=\s*\[\s*(.+?)\s*\]$/i);
  if (!match) return undefined;
  return {
    matrixRows: parseMatrixRows(match[1]),
    vectorValues: match[2]
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean),
  };
}

function parseMatrixCommand(line: string) {
  const match = line.match(/^matrix\s+\[\s*([^,;\]]+)\s*,\s*([^;\]]+)\s*;\s*([^,;\]]+)\s*,\s*([^\]]+)\s*\]$/i);
  if (!match) return undefined;
  return {
    a: match[1],
    b: match[2],
    c: match[3],
    d: match[4],
  };
}

function parseDatasetCommand(line: string) {
  const match = line.match(/^(?:dataset|data)\s+(.+?)(?:\s+model\s*=\s*(linear|logistic|cluster))?$/i);
  if (!match) return undefined;
  const points = match[1]
    .split(";")
    .map((point) => point.trim())
    .filter(Boolean)
    .map((point) => point.match(/^\(\s*([^,]+)\s*,\s*([^)]+)\s*\)$/))
    .filter((point): point is RegExpMatchArray => Boolean(point));

  return points.length > 0
    ? {
        points: points.map((point) => ({ xExpression: point[1], yExpression: point[2] })),
        model: (match[2] || "linear").toLowerCase(),
      }
    : undefined;
}

function parseMarkovCommand(line: string) {
  const match = line.match(/^markov\s+\[\s*([^,;\]]+)\s*,\s*([^;\]]+)\s*;\s*([^,;\]]+)\s*,\s*([^\]]+)\s*\]$/i);
  if (!match) return undefined;
  return {
    aa: match[1],
    ab: match[2],
    ba: match[3],
    bb: match[4],
  };
}

function parseHmmCommand(line: string) {
  const match = line.match(
    /^(?:hmm|hidden\s+markov)\s+(?:trans\s*)?\[\s*(.+?)\s*\]\s+(?:emit|emission)\s+\[\s*(.+?)\s*\]\s+(?:obs|observations)\s+(.+)$/i,
  );
  if (!match) return undefined;
  const transitionRows = parseMatrixRows(match[1]);
  const emissionRows = parseMatrixRows(match[2]);
  const observations = match[3]
    .split(/[,\s]+/)
    .map((value) => value.trim())
    .filter(Boolean);
  return transitionRows.length > 0 && emissionRows.length > 0 && observations.length > 0 ? { transitionRows, emissionRows, observations } : undefined;
}

function parseRlGridCommand(line: string) {
  const match = line.match(
    /^(?:rl|value\s+iteration|reinforcement)\s+grid\s+(\d+)\s*x\s*(\d+)\s+goal\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)(?:\s+(?:gamma|discount)\s*=\s*([^\s]+))?(?:\s+(?:steps|iterations)\s*=\s*(\d+))?$/i,
  );
  if (!match) return undefined;
  return {
    width: Number(match[1]),
    height: Number(match[2]),
    goalX: Number(match[3]),
    goalY: Number(match[4]),
    gammaExpression: match[5] || "0.9",
    steps: match[6] ? Number(match[6]) : 16,
  };
}

interface ParsedGraphEdge {
  from: string;
  to: string;
  weight: number;
  directed: boolean;
}

function parseGraphEdges(text: string): ParsedGraphEdge[] {
  return text
    .split(/\s*,\s*/)
    .map((edge) => edge.trim())
    .filter(Boolean)
    .map((edge) => {
      const match = edge.match(/^([A-Za-z][\w]*)\s*(->|-)\s*([A-Za-z][\w]*)(?:\s*:\s*([^\s,]+))?$/);
      if (!match) return undefined;
      const weight = match[4] ? evaluateExpression(match[4], {}) : 1;
      if (!isDrawableNumber(weight) || weight < 0) return undefined;
      return { from: match[1], to: match[3], weight, directed: match[2] === "->" };
    })
    .filter((edge): edge is ParsedGraphEdge => Boolean(edge));
}

function parseGraphCommand(line: string) {
  const match = line.match(/^graph\s+(.+)$/i);
  if (!match) return undefined;
  const edges = parseGraphEdges(match[1]);
  return edges.length > 0 ? { edges } : undefined;
}

function parseShortestPathCommand(line: string) {
  const match = line.match(/^(?:shortest|shortestPath)\s+([A-Za-z][\w]*)\s+([A-Za-z][\w]*)\s*\|\s*(.+)$/i);
  if (!match) return undefined;
  const edges = parseGraphEdges(match[3]);
  return edges.length > 0 ? { start: match[1], goal: match[2], edges } : undefined;
}

function parseMonteCarloCommand(line: string) {
  const match = line.match(/^(?:montecarlo|monte\s+carlo|mc)\s+(.+?)(?:\s+(?:n|steps)\s*=\s*(\d+))?$/i);
  if (!match) return undefined;
  return {
    targetExpression: match[1],
    steps: match[2] ? Number(match[2]) : 80,
  };
}

function parseOrbitCommand(line: string) {
  const match = line.match(/^(?:orbit|kepler)\s+(?:a\s*=\s*)?([^\s,]+)(?:\s+(?:e\s*=\s*)?([^\s,]+))?$/i);
  if (!match) return undefined;
  return {
    semiMajorExpression: match[1],
    eccentricityExpression: match[2] || "0.35",
  };
}

function parseRotationCommand(line: string) {
  const match = line.match(/^(?:rotation|so2)\s+(.+)$/i);
  if (!match) return undefined;
  return { angleExpression: match[1] };
}

function parseAutomatonCommand(line: string) {
  const match = line.match(/^(?:automaton|dfa)\s+(.+)$/i);
  if (!match) return undefined;
  const transitions = match[1]
    .split(/\s*,\s*/)
    .map((transition) => transition.trim())
    .filter(Boolean)
    .map((transition) => transition.match(/^([A-Za-z][\w]*)\s*->\s*([A-Za-z][\w]*)$/))
    .filter((transition): transition is RegExpMatchArray => Boolean(transition));
  return transitions.length > 0 ? transitions.map((transition) => ({ from: transition[1], to: transition[2] })) : undefined;
}

function parseComplexCommand(line: string) {
  const roots = line.match(/^complex\s+roots\s+(.+?)(?:\s+(.+))?$/i);
  if (roots) {
    return { kind: "roots" as const, countExpression: roots[1], radiusExpression: roots[2] || "1" };
  }

  const point = line.match(/^complex\s+([A-Za-z][\w]*)\s*=\s*(.+?)\s*([+-])\s*(.+?)i$/i);
  if (point) {
    return {
      kind: "point" as const,
      id: point[1],
      realExpression: point[2],
      imaginaryExpression: `${point[3]}${point[4]}`,
    };
  }

  return undefined;
}

function pointScope(pointsById: Map<string, GeometryPoint>) {
  const scope: Record<string, number> = {};
  for (const point of pointsById.values()) {
    scope[`${point.id}x`] = point.x;
    scope[`${point.id}y`] = point.y;
  }
  return scope;
}

function createExplicitPlot(line: string, index: number, viewport: Viewport, expressionOverride?: string): ExplicitPlot {
  const expression = expressionOverride ?? normalizeExpression(line);
  const compiled = compileExpression(expression);
  const sampleCount = 720;
  const dx = (viewport.xMax - viewport.xMin) / sampleCount;
  const paths: Point2D[][] = [];
  let currentPath: Point2D[] = [];

  for (let sample = 0; sample <= sampleCount; sample += 1) {
    const x = viewport.xMin + dx * sample;
    let y = Number.NaN;

    try {
      const value = compiled.evaluate({ ...DEFAULT_SCOPE, x });
      if (typeof value === "number") y = value;
    } catch {
      y = Number.NaN;
    }

    if (isDrawableNumber(y)) {
      currentPath.push({ x, y });
    } else if (currentPath.length > 0) {
      paths.push(currentPath);
      currentPath = [];
    }
  }

  if (currentPath.length > 0) paths.push(currentPath);

  return {
    id: `explicit-${index}`,
    label: line,
    color: colorAt(index),
    paths: paths.filter((path) => path.length > 1),
  };
}

function createParametricPlot(line: string, index: number): ExplicitPlot | undefined {
  const command = parseParametricCommand(line);
  if (!command) return undefined;

  const xCompiled = compileExpression(command.xExpression);
  const yCompiled = compileExpression(command.yExpression);
  const tMin = evaluateExpression(command.tMinExpression, {});
  const tMax = evaluateExpression(command.tMaxExpression, {});
  if (!isDrawableNumber(tMin) || !isDrawableNumber(tMax) || tMax <= tMin) return undefined;

  const sampleCount = 900;
  const paths: Point2D[][] = [];
  let currentPath: Point2D[] = [];

  for (let sample = 0; sample <= sampleCount; sample += 1) {
    const t = tMin + ((tMax - tMin) * sample) / sampleCount;
    let point: Point2D | undefined;

    try {
      const x = xCompiled.evaluate({ ...DEFAULT_SCOPE, t });
      const y = yCompiled.evaluate({ ...DEFAULT_SCOPE, t });
      if (typeof x === "number" && typeof y === "number" && isDrawableNumber(x) && isDrawableNumber(y)) {
        point = { x, y };
      }
    } catch {
      point = undefined;
    }

    if (point) {
      currentPath.push(point);
    } else if (currentPath.length > 0) {
      paths.push(currentPath);
      currentPath = [];
    }
  }

  if (currentPath.length > 0) paths.push(currentPath);

  return {
    id: `parametric-${index}`,
    label: line,
    color: colorAt(index),
    paths: paths.filter((path) => path.length > 1),
  };
}

function createPolarPlot(line: string, index: number): ExplicitPlot | undefined {
  const command = parsePolarCommand(line);
  if (!command) return undefined;

  const rCompiled = compileExpression(command.rExpression);
  const thetaMin = evaluateExpression(command.thetaMinExpression, {});
  const thetaMax = evaluateExpression(command.thetaMaxExpression, {});
  if (!isDrawableNumber(thetaMin) || !isDrawableNumber(thetaMax) || thetaMax <= thetaMin) return undefined;

  const sampleCount = 960;
  const path: Point2D[] = [];

  for (let sample = 0; sample <= sampleCount; sample += 1) {
    const theta = thetaMin + ((thetaMax - thetaMin) * sample) / sampleCount;
    try {
      const r = rCompiled.evaluate({ ...DEFAULT_SCOPE, theta, t: theta });
      if (typeof r === "number" && isDrawableNumber(r)) {
        path.push({ x: r * Math.cos(theta), y: r * Math.sin(theta) });
      }
    } catch {
      // Skip invalid polar samples.
    }
  }

  return {
    id: `polar-${index}`,
    label: line,
    color: colorAt(index),
    paths: path.length > 1 ? [path] : [],
  };
}

function createNormalPlot(line: string, index: number, viewport: Viewport): ExplicitPlot | undefined {
  const command = parseNormalCommand(line);
  if (!command) return undefined;
  const mean = evaluateExpression(command.meanExpression, {});
  const sigma = evaluateExpression(command.sigmaExpression, {});
  if (!isDrawableNumber(mean) || !isDrawableNumber(sigma) || sigma <= 0) return undefined;

  const expression = `exp(-0.5*((x-${mean})/${sigma})^2)/(${sigma}*sqrt(2*pi))`;
  return createExplicitPlot(line, index, viewport, expression);
}

function createTangentPlot(line: string, index: number, viewport: Viewport): ExplicitPlot | undefined {
  const command = parseTangentCommand(line);
  if (!command) return undefined;
  const expression = normalizeExpression(command.expression);
  const x0 = evaluateExpression(command.xExpression, {});
  if (!isDrawableNumber(x0)) return undefined;

  const compiled = compileExpression(expression);
  const h = Math.max(1e-5, (viewport.xMax - viewport.xMin) / 100_000);
  const valueAt = (x: number) => {
    const value = compiled.evaluate({ ...DEFAULT_SCOPE, x });
    return typeof value === "number" ? value : Number.NaN;
  };
  const y0 = valueAt(x0);
  const slope = (valueAt(x0 + h) - valueAt(x0 - h)) / (2 * h);
  if (!isDrawableNumber(y0) || !isDrawableNumber(slope)) return undefined;

  return createExplicitPlot(line, index, viewport, `${slope} * (x - ${x0}) + ${y0}`);
}

function createSampledPlot(line: string, index: number, viewport: Viewport, yAt: (x: number) => number): ExplicitPlot {
  const sampleCount = 720;
  const dx = (viewport.xMax - viewport.xMin) / sampleCount;
  const paths: Point2D[][] = [];
  let currentPath: Point2D[] = [];

  for (let sample = 0; sample <= sampleCount; sample += 1) {
    const x = viewport.xMin + dx * sample;
    const y = yAt(x);

    if (isDrawableNumber(y)) {
      currentPath.push({ x, y });
    } else if (currentPath.length > 0) {
      paths.push(currentPath);
      currentPath = [];
    }
  }

  if (currentPath.length > 0) paths.push(currentPath);

  return {
    id: `sampled-${index}`,
    label: line,
    color: colorAt(index),
    paths: paths.filter((path) => path.length > 1),
  };
}

function createDerivativePlot(line: string, index: number, viewport: Viewport): ExplicitPlot | undefined {
  const command = parseDerivativeCommand(line);
  if (!command) return undefined;
  const expression = normalizeExpression(command.expression);
  const compiled = compileExpression(expression);
  const h = Math.max(1e-5, (viewport.xMax - viewport.xMin) / 100_000);
  const valueAt = (x: number) => {
    const value = compiled.evaluate({ ...DEFAULT_SCOPE, x });
    return typeof value === "number" ? value : Number.NaN;
  };

  return createSampledPlot(line, index, viewport, (x) => {
    const slope = (valueAt(x + h) - valueAt(x - h)) / (2 * h);
    return isDrawableNumber(slope) ? slope : Number.NaN;
  });
}

function createIntegralObjects(line: string, index: number, viewport: Viewport) {
  const command = parseIntegralCommand(line);
  if (!command) return undefined;
  const expression = normalizeExpression(command.expression);
  const from = evaluateExpression(command.fromExpression, {});
  const to = evaluateExpression(command.toExpression, {});
  const steps = Math.max(8, Math.min(160, Math.round(command.steps)));
  if (!isDrawableNumber(from) || !isDrawableNumber(to) || to <= from) return undefined;

  const compiled = compileExpression(expression);
  const valueAt = (x: number) => {
    try {
      const value = compiled.evaluate({ ...DEFAULT_SCOPE, x });
      return typeof value === "number" && isDrawableNumber(value) ? value : Number.NaN;
    } catch {
      return Number.NaN;
    }
  };

  const width = (to - from) / steps;
  const bars: SceneBar[] = [];

  for (let step = 0; step < steps; step += 1) {
    const x = from + width * (step + 0.5);
    const y = valueAt(x);
    if (isDrawableNumber(y)) {
      bars.push({ id: `integral-${index}-${step}`, x, y, width, color: colorAt(index), label: line });
    }
  }

  return {
    plot: createSampledPlot(line, index, viewport, valueAt),
    bars,
  };
}

function createSequencePlot(line: string, index: number): ExplicitPlot | undefined {
  const command = parseSequenceCommand(line);
  if (!command) return undefined;
  const nMin = Math.round(evaluateExpression(command.nMinExpression, {}));
  const nMax = Math.round(evaluateExpression(command.nMaxExpression, {}));
  if (!Number.isFinite(nMin) || !Number.isFinite(nMax) || nMax < nMin) return undefined;

  const compiled = compileExpression(command.expression);
  const points: Point2D[] = [];
  const cappedMax = Math.min(nMax, nMin + 240);

  for (let n = nMin; n <= cappedMax; n += 1) {
    try {
      const y = compiled.evaluate({ ...DEFAULT_SCOPE, n });
      if (typeof y === "number" && isDrawableNumber(y)) {
        points.push({ x: n, y });
      }
    } catch {
      // Skip invalid sequence samples.
    }
  }

  return {
    id: `sequence-${index}`,
    label: line,
    color: colorAt(index),
    paths: points.length > 1 ? [points] : [],
  };
}

function createVectorFromCommand(
  line: string,
  index: number,
  pointsById: Map<string, GeometryPoint>,
  warnings: string[],
): SceneVector | GeometrySegment | undefined {
  const command = parseVectorCommand(line);
  if (!command) return undefined;

  if ("fromId" in command) {
    const fromId = command.fromId;
    const toId = command.toId;
    if (!fromId || !toId) return undefined;
    if (!pointsById.has(fromId) || !pointsById.has(toId)) {
      warnings.push(`Vector ${fromId} ${toId} references an unknown point`);
    }
    return { id: `vector-${index}`, from: fromId, to: toId, kind: "vector" };
  }

  const from = {
    x: evaluateExpression(command.fromExpression[0], pointScope(pointsById)),
    y: evaluateExpression(command.fromExpression[1], pointScope(pointsById)),
  };
  const to = {
    x: evaluateExpression(command.toExpression[0], pointScope(pointsById)),
    y: evaluateExpression(command.toExpression[1], pointScope(pointsById)),
  };

  if (!isDrawableNumber(from.x) || !isDrawableNumber(from.y) || !isDrawableNumber(to.x) || !isDrawableNumber(to.y)) {
    warnings.push(`Could not evaluate vector ${line}`);
    return undefined;
  }

  return { id: `free-vector-${index}`, from, to, color: colorAt(index), label: line };
}

function createFieldVectors(line: string, index: number, viewport: Viewport): SceneVector[] | undefined {
  const command = parseFieldCommand(line);
  if (!command) return undefined;
  const uCompiled = compileExpression(command.uExpression);
  const vCompiled = compileExpression(command.vExpression);
  const vectors: SceneVector[] = [];
  const xCount = 11;
  const yCount = 8;
  const xStep = (viewport.xMax - viewport.xMin) / xCount;
  const yStep = (viewport.yMax - viewport.yMin) / yCount;
  const maxLength = Math.min(xStep, yStep) * 0.42;

  for (let xi = 1; xi < xCount; xi += 1) {
    for (let yi = 1; yi < yCount; yi += 1) {
      const x = viewport.xMin + xStep * xi;
      const y = viewport.yMin + yStep * yi;

      try {
        const u = uCompiled.evaluate({ ...DEFAULT_SCOPE, x, y });
        const v = vCompiled.evaluate({ ...DEFAULT_SCOPE, x, y });
        if (typeof u !== "number" || typeof v !== "number") continue;
        const length = Math.hypot(u, v);
        if (!isDrawableNumber(length) || length === 0) continue;
        const scale = maxLength / length;
        vectors.push({
          id: `${command.mode}-field-${index}-${xi}-${yi}`,
          from: { x: x - (u * scale) / 2, y: y - (v * scale) / 2 },
          to: { x: x + (u * scale) / 2, y: y + (v * scale) / 2 },
          color: colorAt(index),
          label: line,
        });
      } catch {
        // Skip invalid vector-field samples.
      }
    }
  }

  return vectors;
}

function createOdeObjects(line: string, index: number): { plot: ExplicitPlot; points: GeometryPoint[]; vectors: SceneVector[] } | undefined {
  const command = parseOdeCommand(line);
  if (!command) return undefined;
  const dxCompiled = compileExpression(command.dxExpression);
  const dyCompiled = compileExpression(command.dyExpression);
  const dt = evaluateExpression(command.dtExpression, {});
  const steps = Math.max(6, Math.min(360, Math.round(command.steps)));
  let x = evaluateExpression(command.xExpression, {});
  let y = evaluateExpression(command.yExpression, {});
  if (!isDrawableNumber(x) || !isDrawableNumber(y) || !isDrawableNumber(dt) || dt <= 0 || dt > 1.2) return undefined;

  const derivativeAt = (sampleX: number, sampleY: number) => {
    const scope = { ...DEFAULT_SCOPE, x: sampleX, y: sampleY };
    const dx = dxCompiled.evaluate(scope);
    const dy = dyCompiled.evaluate(scope);
    return typeof dx === "number" && typeof dy === "number" && isDrawableNumber(dx) && isDrawableNumber(dy) ? { dx, dy } : undefined;
  };

  const path: Point2D[] = [{ x, y }];
  const points: GeometryPoint[] = [{ id: `ODE${index}_0`, x, y }];
  const vectors: SceneVector[] = [];
  const stride = Math.max(4, Math.floor(steps / 12));

  for (let step = 0; step < steps; step += 1) {
    const k1 = derivativeAt(x, y);
    if (!k1) break;
    const k2 = derivativeAt(x + (dt * k1.dx) / 2, y + (dt * k1.dy) / 2);
    const k3 = k2 ? derivativeAt(x + (dt * k2.dx) / 2, y + (dt * k2.dy) / 2) : undefined;
    const k4 = k3 ? derivativeAt(x + dt * k3.dx, y + dt * k3.dy) : undefined;
    if (!k2 || !k3 || !k4) break;

    const next = {
      x: x + (dt / 6) * (k1.dx + 2 * k2.dx + 2 * k3.dx + k4.dx),
      y: y + (dt / 6) * (k1.dy + 2 * k2.dy + 2 * k3.dy + k4.dy),
    };
    if (!isDrawableNumber(next.x) || !isDrawableNumber(next.y)) break;

    if (step % stride === 0) {
      const length = Math.hypot(k1.dx, k1.dy) || 1;
      const scale = Math.min(0.75, Math.max(0.2, 0.45 / length));
      vectors.push({
        id: `ode-vector-${index}-${step}`,
        from: { x, y },
        to: { x: x + k1.dx * scale, y: y + k1.dy * scale },
        color: colorAt(index),
        label: line,
      });
      points.push({ id: `ODE${index}_${points.length}`, x: next.x, y: next.y });
    }

    x = next.x;
    y = next.y;
    path.push(next);
  }

  return {
    plot: { id: `ode-${index}`, label: line, color: colorAt(index), paths: path.length > 1 ? [path] : [] },
    points,
    vectors,
  };
}

function createGradientVectors(line: string, index: number, viewport: Viewport): SceneVector[] | undefined {
  const command = parseGradientCommand(line);
  if (!command) return undefined;
  const compiled = compileExpression(command.expression);
  const h = Math.max(1e-4, Math.min(viewport.xMax - viewport.xMin, viewport.yMax - viewport.yMin) / 10_000);
  const valueAt = (x: number, y: number) => {
    const value = compiled.evaluate({ ...DEFAULT_SCOPE, x, y });
    return typeof value === "number" ? value : Number.NaN;
  };

  return createGradientVectorsFallback(line, index, viewport, valueAt, h);
}

function createGradientVectorsFallback(
  line: string,
  index: number,
  viewport: Viewport,
  valueAt: (x: number, y: number) => number,
  h: number,
): SceneVector[] {
  const vectors: SceneVector[] = [];
  const xCount = 11;
  const yCount = 8;
  const xStep = (viewport.xMax - viewport.xMin) / xCount;
  const yStep = (viewport.yMax - viewport.yMin) / yCount;
  const maxLength = Math.min(xStep, yStep) * 0.42;

  for (let xi = 1; xi < xCount; xi += 1) {
    for (let yi = 1; yi < yCount; yi += 1) {
      const x = viewport.xMin + xStep * xi;
      const y = viewport.yMin + yStep * yi;
      const dx = (valueAt(x + h, y) - valueAt(x - h, y)) / (2 * h);
      const dy = (valueAt(x, y + h) - valueAt(x, y - h)) / (2 * h);
      const length = Math.hypot(dx, dy);
      if (!isDrawableNumber(length) || length === 0) continue;
      const scale = maxLength / length;
      vectors.push({
        id: `gradient-${index}-${xi}-${yi}`,
        from: { x: x - (dx * scale) / 2, y: y - (dy * scale) / 2 },
        to: { x: x + (dx * scale) / 2, y: y + (dy * scale) / 2 },
        color: colorAt(index),
        label: line,
      });
    }
  }

  return vectors;
}

function createDescentObjects(line: string, index: number): { vectors: SceneVector[]; points: GeometryPoint[] } | undefined {
  const command = parseDescentCommand(line);
  if (!command) return undefined;
  const compiled = compileExpression(command.expression);
  const rate = evaluateExpression(command.rateExpression, {});
  const steps = Math.max(3, Math.min(80, Math.round(command.steps)));
  let x = evaluateExpression(command.xExpression, {});
  let y = evaluateExpression(command.yExpression, {});
  if (!isDrawableNumber(x) || !isDrawableNumber(y) || !isDrawableNumber(rate) || rate <= 0) return undefined;

  const h = 1e-4;
  const valueAt = (sampleX: number, sampleY: number) => {
    const value = compiled.evaluate({ ...DEFAULT_SCOPE, x: sampleX, y: sampleY });
    return typeof value === "number" ? value : Number.NaN;
  };
  const points: GeometryPoint[] = [{ id: `D${index}_0`, x, y }];
  const vectors: SceneVector[] = [];

  for (let step = 0; step < steps; step += 1) {
    const dx = (valueAt(x + h, y) - valueAt(x - h, y)) / (2 * h);
    const dy = (valueAt(x, y + h) - valueAt(x, y - h)) / (2 * h);
    const length = Math.hypot(dx, dy);
    if (!isDrawableNumber(length) || length === 0) break;

    const next = {
      x: x - rate * dx,
      y: y - rate * dy,
    };
    if (!isDrawableNumber(next.x) || !isDrawableNumber(next.y)) break;

    vectors.push({ id: `descent-${index}-${step}`, from: { x, y }, to: next, color: colorAt(index), label: line });
    points.push({ id: `D${index}_${step + 1}`, x: next.x, y: next.y });
    x = next.x;
    y = next.y;
  }

  return { vectors, points };
}

function createInequalityRegions(line: string, index: number, viewport: Viewport): RegionCell[] | undefined {
  const match = line.match(/^(.+?)(<=|>=|<|>)(.+)$/);
  if (!match || (!lineUsesX(line) && !lineUsesY(line))) return undefined;
  const [, left, operator, right] = match;
  const compiled = compileExpression(`(${left}) - (${right})`);
  const xCount = 52;
  const yCount = 34;
  const width = (viewport.xMax - viewport.xMin) / xCount;
  const height = (viewport.yMax - viewport.yMin) / yCount;
  const regions: RegionCell[] = [];

  for (let xi = 0; xi < xCount; xi += 1) {
    for (let yi = 0; yi < yCount; yi += 1) {
      const x = viewport.xMin + width * (xi + 0.5);
      const y = viewport.yMin + height * (yi + 0.5);
      try {
        const delta = compiled.evaluate({ ...DEFAULT_SCOPE, x, y });
        if (typeof delta !== "number" || !Number.isFinite(delta)) continue;
        const passes =
          operator === "<=" ? delta <= 0 : operator === ">=" ? delta >= 0 : operator === "<" ? delta < 0 : delta > 0;
        if (passes) {
          regions.push({
            id: `inequality-${index}-${xi}-${yi}`,
            x: viewport.xMin + width * xi,
            y: viewport.yMin + height * yi,
            width,
            height,
            color: colorAt(index),
            opacity: 0.12,
          });
        }
      } catch {
        // Skip invalid inequality samples.
      }
    }
  }

  return regions;
}

function createSampledRegions(
  prefix: string,
  index: number,
  viewport: Viewport,
  xCount: number,
  yCount: number,
  valueAt: (x: number, y: number) => number,
): RegionCell[] {
  const width = (viewport.xMax - viewport.xMin) / xCount;
  const height = (viewport.yMax - viewport.yMin) / yCount;
  const samples: Array<{ x: number; y: number; value: number }> = [];

  for (let xi = 0; xi < xCount; xi += 1) {
    for (let yi = 0; yi < yCount; yi += 1) {
      const x = viewport.xMin + width * (xi + 0.5);
      const y = viewport.yMin + height * (yi + 0.5);
      const value = valueAt(x, y);
      if (Number.isFinite(value)) samples.push({ x: viewport.xMin + width * xi, y: viewport.yMin + height * yi, value });
    }
  }

  if (samples.length === 0) return [];
  const values = samples.map((sample) => sample.value).sort((a, b) => a - b);
  const low = values[Math.floor(values.length * 0.08)];
  const high = values[Math.floor(values.length * 0.92)];
  const span = high - low || 1;

  return samples.map((sample, sampleIndex) => ({
    id: `${prefix}-${index}-${sampleIndex}`,
    x: sample.x,
    y: sample.y,
    width,
    height,
    color: colorAt(index),
    opacity: 0.05 + Math.max(0, Math.min(1, (sample.value - low) / span)) * 0.34,
  }));
}

function createHeatRegions(line: string, index: number, viewport: Viewport): RegionCell[] | undefined {
  const command = parseHeatCommand(line);
  if (!command) return undefined;
  const compiled = compileExpression(command.expression);

  return createSampledRegions("heat", index, viewport, 44, 30, (x, y) => {
    try {
      const value = compiled.evaluate({ ...DEFAULT_SCOPE, x, y });
      return typeof value === "number" ? value : Number.NaN;
    } catch {
      return Number.NaN;
    }
  });
}

function createHeatStepObjects(line: string, index: number, viewport: Viewport): { regions: RegionCell[]; bars: SceneBar[] } | undefined {
  const command = parseHeatStepCommand(line);
  if (!command) return undefined;
  const compiled = compileExpression(command.expression);
  const time = evaluateExpression(command.timeExpression, {});
  const diffusivity = evaluateExpression(command.diffusivityExpression, {});
  if (!isDrawableNumber(time) || !isDrawableNumber(diffusivity) || time < 0 || diffusivity < 0) return undefined;

  const h = Math.max(1e-3, Math.min(viewport.xMax - viewport.xMin, viewport.yMax - viewport.yMin) / 180);
  const valueAt = (x: number, y: number) => {
    try {
      const value = compiled.evaluate({ ...DEFAULT_SCOPE, x, y });
      return typeof value === "number" ? value : Number.NaN;
    } catch {
      return Number.NaN;
    }
  };
  const evolvedAt = (x: number, y: number) => {
    const center = valueAt(x, y);
    const laplacian = (valueAt(x + h, y) - 2 * center + valueAt(x - h, y)) / (h * h) + (valueAt(x, y + h) - 2 * center + valueAt(x, y - h)) / (h * h);
    const evolved = center + diffusivity * time * laplacian;
    return Number.isFinite(evolved) ? evolved : Number.NaN;
  };
  const regions = createSampledRegions("heatstep", index, viewport, 44, 30, evolvedAt);
  if (regions.length === 0) return undefined;
  const averageOpacity = regions.reduce((sum, region) => sum + region.opacity, 0) / regions.length;
  const bars = [
    { id: `heatstep-time-${index}`, x: 1, y: time, width: 0.72, color: colorAt(index), label: `${line} time` },
    { id: `heatstep-diffusivity-${index}`, x: 2, y: diffusivity, width: 0.72, color: colorAt(index + 1), label: `${line} diffusivity` },
    { id: `heatstep-energy-${index}`, x: 3, y: averageOpacity, width: 0.72, color: colorAt(index + 2), label: `${line} normalized energy` },
  ] satisfies SceneBar[];

  return { regions, bars };
}

function createBars(line: string, index: number): SceneBar[] | undefined {
  const values = parseBarsCommand(line);
  if (!values) return undefined;

  return values
    .map((expression, valueIndex) => ({
      expression,
      value: evaluateExpression(expression, {}),
      valueIndex,
    }))
    .filter(({ value }) => isDrawableNumber(value))
    .map(({ value, valueIndex }) => ({
      id: `bar-${index}-${valueIndex}`,
      x: valueIndex + 1,
      y: value,
      width: 0.72,
      color: colorAt(index),
      label: line,
    }));
}

function createSoftmaxBars(line: string, index: number): SceneBar[] | undefined {
  const values = parseSoftmaxCommand(line);
  if (!values) return undefined;

  const logits = values.map((expression) => evaluateExpression(expression, {}));
  if (logits.some((value) => !isDrawableNumber(value))) return undefined;
  const maxLogit = Math.max(...logits);
  const weights = logits.map((value) => Math.exp(value - maxLogit));
  const total = weights.reduce((sum, value) => sum + value, 0);
  if (!Number.isFinite(total) || total <= 0) return undefined;

  return weights.map((weight, valueIndex) => ({
    id: `softmax-${index}-${valueIndex}`,
    x: valueIndex + 1,
    y: weight / total,
    width: 0.72,
    color: colorAt(index),
    label: line,
  }));
}

function logFactorial(value: number) {
  let total = 0;
  for (let index = 2; index <= value; index += 1) total += Math.log(index);
  return total;
}

function logGamma(value: number): number {
  const coefficients = [
    676.5203681218851,
    -1259.1392167224028,
    771.3234287776531,
    -176.6150291621406,
    12.507343278686905,
    -0.13857109526572012,
    9.984369578019572e-6,
    1.5056327351493116e-7,
  ];

  if (value < 0.5) {
    return Math.log(Math.PI) - Math.log(Math.sin(Math.PI * value)) - logGamma(1 - value);
  }

  let x = 0.9999999999998099;
  const z = value - 1;
  for (let index = 0; index < coefficients.length; index += 1) {
    x += coefficients[index] / (z + index + 1);
  }
  const t = z + coefficients.length - 0.5;
  return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
}

function createDistributionObjects(line: string, index: number, viewport: Viewport) {
  const command = parseDistributionCommand(line);
  if (!command) return undefined;
  const family = command.family;
  const args = command.args.map((arg) => evaluateExpression(arg, {}));
  if (args.some((arg) => !Number.isFinite(arg))) return undefined;

  if (family === "poisson") {
    const lambda = args[0];
    if (lambda <= 0) return undefined;
    const maxK = Math.max(10, Math.min(80, Math.ceil(lambda + 6 * Math.sqrt(lambda))));
    const bars: SceneBar[] = [];
    for (let k = 0; k <= maxK; k += 1) {
      const probability = Math.exp(k * Math.log(lambda) - lambda - logFactorial(k));
      bars.push({ id: `poisson-${index}-${k}`, x: k, y: probability, width: 0.72, color: colorAt(index), label: line });
    }
    return { bars };
  }

  if (family === "binomial") {
    const n = Math.max(0, Math.min(240, Math.round(args[0])));
    const p = args[1];
    if (p < 0 || p > 1) return undefined;
    const bars: SceneBar[] = [];
    for (let k = 0; k <= n; k += 1) {
      const probability =
        p === 0
          ? k === 0
            ? 1
            : 0
          : p === 1
            ? k === n
              ? 1
              : 0
            : Math.exp(logFactorial(n) - logFactorial(k) - logFactorial(n - k) + k * Math.log(p) + (n - k) * Math.log(1 - p));
      bars.push({ id: `binomial-${index}-${k}`, x: k, y: probability, width: 0.72, color: colorAt(index), label: line });
    }
    return { bars };
  }

  if (family === "uniform") {
    const a = args[0];
    const b = args[1];
    if (b <= a) return undefined;
    return { plot: createSampledPlot(line, index, viewport, (x) => (x >= a && x <= b ? 1 / (b - a) : Number.NaN)) };
  }

  if (family === "exponential") {
    const lambda = args[0];
    if (lambda <= 0) return undefined;
    return { plot: createSampledPlot(line, index, viewport, (x) => (x >= 0 ? lambda * Math.exp(-lambda * x) : Number.NaN)) };
  }

  if (family === "cauchy") {
    const location = args[0] ?? 0;
    const scale = args[1] ?? 1;
    if (scale <= 0) return undefined;
    return {
      plot: createSampledPlot(line, index, viewport, (x) => 1 / (Math.PI * scale * (1 + ((x - location) / scale) ** 2))),
    };
  }

  if (family === "logistic") {
    const mean = args[0] ?? 0;
    const scale = args[1] ?? 1;
    if (scale <= 0) return undefined;
    return {
      plot: createSampledPlot(line, index, viewport, (x) => {
        const z = Math.exp(-(x - mean) / scale);
        return z / (scale * (1 + z) ** 2);
      }),
    };
  }

  if (family === "normal" || family === "gauss") {
    const mean = args[0] ?? 0;
    const sigma = args[1] ?? 1;
    if (sigma <= 0) return undefined;
    return {
      plot: createSampledPlot(line, index, viewport, (x) => Math.exp(-0.5 * ((x - mean) / sigma) ** 2) / (sigma * Math.sqrt(2 * Math.PI))),
    };
  }

  if (family === "beta") {
    const alpha = args[0];
    const beta = args[1];
    if (alpha <= 0 || beta <= 0) return undefined;
    const normalizer = logGamma(alpha) + logGamma(beta) - logGamma(alpha + beta);
    return {
      plot: createSampledPlot(line, index, viewport, (x) => {
        if (x <= 0 || x >= 1) return Number.NaN;
        return Math.exp((alpha - 1) * Math.log(x) + (beta - 1) * Math.log(1 - x) - normalizer);
      }),
    };
  }

  return undefined;
}

function eigenvectorsForSymmetric2x2(a: number, b: number, d: number) {
  const trace = a + d;
  const radius = Math.sqrt(((a - d) / 2) ** 2 + b ** 2);
  const values = [trace / 2 + radius, trace / 2 - radius];

  return values.map((value) => {
    const vector = Math.abs(b) > 1e-9 ? { x: b, y: value - a } : value >= d ? { x: 1, y: 0 } : { x: 0, y: 1 };
    const length = Math.hypot(vector.x, vector.y) || 1;
    const scale = 2 * Math.sqrt(Math.max(value, 0.01));
    return { value, x: (vector.x / length) * scale, y: (vector.y / length) * scale };
  });
}

function createCovarianceObjects(line: string, index: number, viewport: Viewport) {
  const command = parseCovarianceCommand(line);
  if (!command) return undefined;
  const a = evaluateExpression(command.a, {});
  const bRaw = evaluateExpression(command.b, {});
  const cRaw = evaluateExpression(command.c, {});
  const d = evaluateExpression(command.d, {});
  if (![a, bRaw, cRaw, d].every(isDrawableNumber)) return undefined;

  const b = (bRaw + cRaw) / 2;
  const determinant = a * d - b * b;
  if (a <= 0 || d <= 0 || determinant <= 1e-9) return undefined;
  const expression = `${d}*x^2 - ${2 * b}*x*y + ${a}*y^2`;
  const levels = [determinant, determinant * 4];
  const vectors = eigenvectorsForSymmetric2x2(a, b, d).map((vector, vectorIndex) => ({
    id: `covariance-${index}-${vectorIndex}`,
    from: { x: 0, y: 0 },
    to: { x: vector.x, y: vector.y },
    color: colorAt(index + vectorIndex),
    label: `${line} lambda=${vector.value.toFixed(2)}`,
  }));

  return {
    plots: levels.map((level, levelIndex) => createImplicitPlot(`${expression} = ${level}`, index * 100 + levelIndex, viewport)),
    vectors,
  };
}

function solveLinearSystem(matrix: number[][], vector: number[]) {
  try {
    const solution = solveMatrix(new Matrix(matrix), Matrix.columnVector(vector)).to1DArray();
    if (solution.every((value) => Number.isFinite(value))) return solution;
  } catch {
    // Fall back to the local solver for edge cases or library-level singularity errors.
  }

  const size = matrix.length;
  const augmented = matrix.map((row, rowIndex) => [...row, vector[rowIndex]]);

  for (let pivotIndex = 0; pivotIndex < size; pivotIndex += 1) {
    let pivotRow = pivotIndex;
    for (let row = pivotIndex + 1; row < size; row += 1) {
      if (Math.abs(augmented[row][pivotIndex]) > Math.abs(augmented[pivotRow][pivotIndex])) pivotRow = row;
    }

    const pivot = augmented[pivotRow][pivotIndex];
    if (Math.abs(pivot) < 1e-10) return undefined;
    [augmented[pivotIndex], augmented[pivotRow]] = [augmented[pivotRow], augmented[pivotIndex]];

    for (let column = pivotIndex; column <= size; column += 1) {
      augmented[pivotIndex][column] /= pivot;
    }

    for (let row = 0; row < size; row += 1) {
      if (row === pivotIndex) continue;
      const factor = augmented[row][pivotIndex];
      for (let column = pivotIndex; column <= size; column += 1) {
        augmented[row][column] -= factor * augmented[pivotIndex][column];
      }
    }
  }

  return augmented.map((row) => row[size]);
}

function createLinearSystemObjects(line: string, index: number) {
  const command = parseLinearSystemCommand(line);
  if (!command) return undefined;
  const matrix = command.matrixRows.map((row) => row.map((entry) => evaluateExpression(entry, {})));
  const vector = command.vectorValues.map((entry) => evaluateExpression(entry, {}));
  const size = matrix.length;
  if (size < 2 || size > 6 || vector.length !== size || matrix.some((row) => row.length !== size)) return undefined;
  if (matrix.some((row) => row.some((value) => !isDrawableNumber(value))) || vector.some((value) => !isDrawableNumber(value))) return undefined;

  const solution = solveLinearSystem(matrix, vector);
  if (!solution || solution.some((value) => !isDrawableNumber(value))) return undefined;
  const bars: SceneBar[] = solution.map((value, solutionIndex) => ({
    id: `linsolve-${index}-${solutionIndex}`,
    x: solutionIndex + 1,
    y: value,
    width: 0.72,
    color: colorAt(index + solutionIndex),
    label: `${line} x${solutionIndex + 1}=${value.toFixed(3)}`,
  }));
  const vectors: SceneVector[] =
    size >= 2
      ? [
          { id: `linsolve-${index}-b`, from: { x: 0, y: 0 }, to: { x: vector[0], y: vector[1] }, color: colorAt(index), label: `${line} b` },
          { id: `linsolve-${index}-x`, from: { x: 0, y: 0 }, to: { x: solution[0], y: solution[1] }, color: colorAt(index + 1), label: `${line} solution` },
        ]
      : [];

  return { bars, vectors };
}

function createMatrixVectors(line: string, index: number): SceneVector[] | undefined {
  const command = parseMatrixCommand(line);
  if (!command) return undefined;
  const a = evaluateExpression(command.a, {});
  const b = evaluateExpression(command.b, {});
  const c = evaluateExpression(command.c, {});
  const d = evaluateExpression(command.d, {});
  if (![a, b, c, d].every(isDrawableNumber)) return undefined;

  const origin = { x: 0, y: 0 };
  const e1 = { x: a, y: c };
  const e2 = { x: b, y: d };
  const sum = { x: a + b, y: c + d };
  const color = colorAt(index);

  return [
    { id: `matrix-${index}-e1`, from: origin, to: e1, color, label: `${line} e1` },
    { id: `matrix-${index}-e2`, from: origin, to: e2, color: colorAt(index + 1), label: `${line} e2` },
    { id: `matrix-${index}-a`, from: e1, to: sum, color, label: line },
    { id: `matrix-${index}-b`, from: e2, to: sum, color: colorAt(index + 1), label: line },
  ];
}

function createDatasetObjects(line: string, index: number, viewport: Viewport) {
  const command = parseDatasetCommand(line);
  if (!command) return undefined;
  const points = command.points
    .map((point, pointIndex) => ({
      id: `data${index}_${pointIndex}`,
      x: evaluateExpression(point.xExpression, {}),
      y: evaluateExpression(point.yExpression, {}),
    }))
    .filter((point) => isDrawableNumber(point.x) && isDrawableNumber(point.y));
  if (points.length < 2) return undefined;

  const regression = linearRegression(points.map((point) => [point.x, point.y]));
  const predict = linearRegressionLine(regression);
  const residuals = points.map((point) => point.y - predict(point.x));
  const bars = residuals.map((residual, residualIndex) => ({
    id: `dataset-residual-${index}-${residualIndex}`,
    x: residualIndex + 1,
    y: residual,
    width: 0.62,
    color: colorAt(index + 1),
    label: `${line} residual ${residual.toFixed(2)}`,
  }));

  return {
    points,
    plot: createSampledPlot(line, index, viewport, predict),
    bars,
  };
}

function createMarkovObjects(line: string, index: number) {
  const command = parseMarkovCommand(line);
  if (!command) return undefined;
  const aa = evaluateExpression(command.aa, {});
  const ab = evaluateExpression(command.ab, {});
  const ba = evaluateExpression(command.ba, {});
  const bb = evaluateExpression(command.bb, {});
  if (![aa, ab, ba, bb].every(isDrawableNumber) || ab < 0 || ba < 0) return undefined;
  const totalSwitch = ab + ba;
  const stationaryA = totalSwitch > 0 ? ba / totalSwitch : 0.5;
  const stationaryB = totalSwitch > 0 ? ab / totalSwitch : 0.5;
  const points = [
    { id: `M${index}A`, x: -2.8, y: 0 },
    { id: `M${index}B`, x: 2.8, y: 0 },
  ] satisfies GeometryPoint[];
  const vectors = [
    { id: `markov-${index}-ab`, from: points[0], to: points[1], color: colorAt(index), label: `${line} A to B ${ab.toFixed(2)}` },
    { id: `markov-${index}-ba`, from: points[1], to: points[0], color: colorAt(index + 1), label: `${line} B to A ${ba.toFixed(2)}` },
  ] satisfies SceneVector[];
  const bars = [
    { id: `markov-${index}-stationary-a`, x: 1, y: stationaryA, width: 0.72, color: colorAt(index), label: `${line} stationary A` },
    { id: `markov-${index}-stationary-b`, x: 2, y: stationaryB, width: 0.72, color: colorAt(index + 1), label: `${line} stationary B` },
  ] satisfies SceneBar[];

  return { points, vectors, bars };
}

function normalizeProbabilityRow(row: number[]) {
  const cleaned = row.map((value) => (Number.isFinite(value) && value > 0 ? value : 0));
  const total = cleaned.reduce((sum, value) => sum + value, 0);
  return total > 0 ? cleaned.map((value) => value / total) : undefined;
}

function createHmmObjects(line: string, index: number) {
  const command = parseHmmCommand(line);
  if (!command) return undefined;
  const transitionRows = command.transitionRows.map((row) => row.map((entry) => evaluateExpression(entry, {})));
  const emissionRows = command.emissionRows.map((row) => row.map((entry) => evaluateExpression(entry, {})));
  const stateCount = transitionRows.length;
  if (stateCount < 2 || stateCount > 5 || emissionRows.length !== stateCount) return undefined;
  if (transitionRows.some((row) => row.length !== stateCount) || emissionRows.some((row) => row.length === 0)) return undefined;
  const transition = transitionRows.map(normalizeProbabilityRow);
  const emission = emissionRows.map(normalizeProbabilityRow);
  if (transition.some((row) => !row) || emission.some((row) => !row)) return undefined;
  const observations = command.observations.map((observation) => Math.round(evaluateExpression(observation, {}))).slice(0, 16);
  if (observations.some((observation) => observation < 0 || emission.some((row) => !row || observation >= row.length))) return undefined;

  const radius = Math.min(4.2, 2.2 + stateCount * 0.42);
  const points: GeometryPoint[] = Array.from({ length: stateCount }, (_, stateIndex) => {
    const angle = (2 * Math.PI * stateIndex) / stateCount - Math.PI / 2;
    return { id: `H${index}_${stateIndex}`, x: radius * Math.cos(angle), y: radius * Math.sin(angle) };
  });
  const vectors: SceneVector[] = [];
  for (let from = 0; from < stateCount; from += 1) {
    for (let to = 0; to < stateCount; to += 1) {
      if (from === to || !transition[from] || (transition[from]?.[to] || 0) < 0.03) continue;
      vectors.push({
        id: `hmm-transition-${index}-${from}-${to}`,
        from: points[from],
        to: points[to],
        color: colorAt(index + from),
        label: `${line} p${from}->${to}=${transition[from]?.[to].toFixed(2)}`,
      });
    }
  }

  let alpha = Array.from({ length: stateCount }, () => 1 / stateCount);
  const bars: SceneBar[] = [];
  observations.forEach((observation, stepIndex) => {
    const nextAlpha = Array.from({ length: stateCount }, (_, to) => {
      const incoming = alpha.reduce((sum, value, from) => sum + value * (transition[from]?.[to] || 0), 0);
      return incoming * (emission[to]?.[observation] || 0);
    });
    const total = nextAlpha.reduce((sum, value) => sum + value, 0) || 1;
    alpha = nextAlpha.map((value) => value / total);
    alpha.forEach((value, stateIndex) => {
      bars.push({
        id: `hmm-forward-${index}-${stepIndex}-${stateIndex}`,
        x: stepIndex * stateCount + stateIndex + 1,
        y: value,
        width: 0.58,
        color: colorAt(index + stateIndex),
        label: `${line} step ${stepIndex + 1} state ${stateIndex}`,
      });
    });
  });

  return { points, vectors, bars };
}

function createRlGridObjects(line: string, index: number) {
  const command = parseRlGridCommand(line);
  if (!command) return undefined;
  const width = Math.max(2, Math.min(10, Math.round(command.width)));
  const height = Math.max(2, Math.min(8, Math.round(command.height)));
  if (command.goalX < 0 || command.goalX >= width || command.goalY < 0 || command.goalY >= height) return undefined;
  const gamma = evaluateExpression(command.gammaExpression, {});
  const steps = Math.max(1, Math.min(80, Math.round(command.steps)));
  if (!isDrawableNumber(gamma) || gamma < 0 || gamma >= 1) return undefined;

  const actions = [
    { dx: 1, dy: 0 },
    { dx: -1, dy: 0 },
    { dx: 0, dy: 1 },
    { dx: 0, dy: -1 },
  ];
  let values = Array.from({ length: height }, () => Array.from({ length: width }, () => 0));
  values[command.goalY][command.goalX] = 1;

  for (let iteration = 0; iteration < steps; iteration += 1) {
    const nextValues = values.map((row) => [...row]);
    for (let y = 0; y < height; y += 1) {
      for (let x = 0; x < width; x += 1) {
        if (x === command.goalX && y === command.goalY) {
          nextValues[y][x] = 1;
          continue;
        }
        nextValues[y][x] = Math.max(
          ...actions.map((action) => {
            const nx = Math.max(0, Math.min(width - 1, x + action.dx));
            const ny = Math.max(0, Math.min(height - 1, y + action.dy));
            const reward = nx === command.goalX && ny === command.goalY ? 1 : -0.04;
            return reward + gamma * values[ny][nx];
          }),
        );
      }
    }
    values = nextValues;
  }

  const toPoint = (x: number, y: number) => ({
    x: x - (width - 1) / 2,
    y: y - (height - 1) / 2,
  });
  const points: GeometryPoint[] = [];
  const vectors: SceneVector[] = [];
  const bars: SceneBar[] = [];
  const regions: RegionCell[] = [];
  const flatValues = values.flat();
  const minValue = Math.min(...flatValues);
  const maxValue = Math.max(...flatValues);
  const valueSpan = maxValue - minValue || 1;

  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const point = toPoint(x, y);
      const cellOpacity = 0.08 + ((values[y][x] - minValue) / valueSpan) * 0.28;
      regions.push({
        id: `rl-region-${index}-${x}-${y}`,
        x: point.x - 0.46,
        y: point.y - 0.46,
        width: 0.92,
        height: 0.92,
        color: x === command.goalX && y === command.goalY ? colorAt(index + 1) : colorAt(index),
        opacity: cellOpacity,
      });
      if (x === command.goalX && y === command.goalY) {
        points.push({ id: `RLG${index}`, ...point });
      }
      const cellIndex = y * width + x;
      bars.push({
        id: `rl-value-${index}-${x}-${y}`,
        x: cellIndex + 1,
        y: values[y][x],
        width: 0.56,
        color: x === command.goalX && y === command.goalY ? colorAt(index + 1) : colorAt(index),
        label: `${line} V(${x},${y})=${values[y][x].toFixed(2)}`,
      });
      if (x === command.goalX && y === command.goalY) continue;

      let bestAction = actions[0];
      let bestValue = Number.NEGATIVE_INFINITY;
      for (const action of actions) {
        const nx = Math.max(0, Math.min(width - 1, x + action.dx));
        const ny = Math.max(0, Math.min(height - 1, y + action.dy));
        const reward = nx === command.goalX && ny === command.goalY ? 1 : -0.04;
        const candidate = reward + gamma * values[ny][nx];
        if (candidate > bestValue) {
          bestValue = candidate;
          bestAction = action;
        }
      }
      vectors.push({
        id: `rl-policy-${index}-${x}-${y}`,
        from: point,
        to: { x: point.x + bestAction.dx * 0.38, y: point.y + bestAction.dy * 0.38 },
        color: colorAt(index),
        label: `${line} policy ${x},${y}`,
      });
    }
  }

  return { points, vectors, bars, regions };
}

function graphNodePositions(edges: ParsedGraphEdge[], index: number) {
  const ids = Array.from(new Set(edges.flatMap((edge) => [edge.from, edge.to])));
  const radius = Math.min(4.4, Math.max(2.6, ids.length * 0.68));
  return new Map(
    ids.map((id, nodeIndex) => {
      const angle = (2 * Math.PI * nodeIndex) / ids.length - Math.PI / 2 + index * 0.017;
      return [id, { id, x: radius * Math.cos(angle), y: radius * Math.sin(angle) } satisfies GeometryPoint] as const;
    }),
  );
}

function createGraphObjects(line: string, index: number) {
  const command = parseGraphCommand(line);
  if (!command) return undefined;
  const positions = graphNodePositions(command.edges, index);
  const segments = command.edges.map((edge, edgeIndex) => ({
    id: `graph-${index}-${edgeIndex}`,
    from: edge.from,
    to: edge.to,
    kind: edge.directed ? ("vector" as const) : undefined,
  }));
  const weightedDegree = new Map<string, number>();
  for (const edge of command.edges) {
    weightedDegree.set(edge.from, (weightedDegree.get(edge.from) || 0) + edge.weight);
    weightedDegree.set(edge.to, (weightedDegree.get(edge.to) || 0) + edge.weight);
  }
  const bars = Array.from(positions.keys()).map((id, nodeIndex) => ({
    id: `graph-degree-${index}-${id}`,
    x: nodeIndex + 1,
    y: weightedDegree.get(id) || 0,
    width: 0.62,
    color: colorAt(index),
    label: `${line} degree ${id}`,
  }));

  return { points: Array.from(positions.values()), segments, bars };
}

function shortestPath(edges: ParsedGraphEdge[], start: string, goal: string) {
  const nodes = Array.from(new Set(edges.flatMap((edge) => [edge.from, edge.to])));
  if (!nodes.includes(start) || !nodes.includes(goal)) return undefined;
  const distances = new Map(nodes.map((node) => [node, node === start ? 0 : Number.POSITIVE_INFINITY]));
  const previous = new Map<string, string>();
  const unvisited = new Set(nodes);

  while (unvisited.size > 0) {
    let current: string | undefined;
    for (const node of unvisited) {
      if (!current || (distances.get(node) || Number.POSITIVE_INFINITY) < (distances.get(current) || Number.POSITIVE_INFINITY)) current = node;
    }
    if (!current || current === goal) break;
    unvisited.delete(current);

    for (const edge of edges) {
      const neighbors = edge.directed
        ? edge.from === current
          ? [edge.to]
          : []
        : edge.from === current
          ? [edge.to]
          : edge.to === current
            ? [edge.from]
            : [];
      for (const neighbor of neighbors) {
        const nextDistance = (distances.get(current) || 0) + edge.weight;
        if (nextDistance < (distances.get(neighbor) || Number.POSITIVE_INFINITY)) {
          distances.set(neighbor, nextDistance);
          previous.set(neighbor, current);
        }
      }
    }
  }

  const distance = distances.get(goal);
  if (!Number.isFinite(distance)) return undefined;
  const path = [goal];
  while (path[0] !== start) {
    const before = previous.get(path[0]);
    if (!before) return undefined;
    path.unshift(before);
  }
  return { path, distance: distance || 0 };
}

function createShortestPathObjects(line: string, index: number) {
  const command = parseShortestPathCommand(line);
  if (!command) return undefined;
  const positions = graphNodePositions(command.edges, index);
  const path = shortestPath(command.edges, command.start, command.goal);
  if (!path) return undefined;
  const baseSegments = command.edges.map((edge, edgeIndex) => ({ id: `shortest-edge-${index}-${edgeIndex}`, from: edge.from, to: edge.to }));
  const pathVectors: SceneVector[] = [];
  for (let pathIndex = 0; pathIndex + 1 < path.path.length; pathIndex += 1) {
    const from = positions.get(path.path[pathIndex]);
    const to = positions.get(path.path[pathIndex + 1]);
    if (from && to) {
      pathVectors.push({ id: `shortest-path-${index}-${pathIndex}`, from, to, color: colorAt(index), label: `${line} distance=${path.distance.toFixed(2)}` });
    }
  }
  const bars = [
    { id: `shortest-distance-${index}`, x: 1, y: path.distance, width: 0.72, color: colorAt(index), label: `${line} distance` },
    { id: `shortest-hops-${index}`, x: 2, y: path.path.length - 1, width: 0.72, color: colorAt(index + 1), label: `${line} hops` },
  ];

  return { points: Array.from(positions.values()), segments: baseSegments, vectors: pathVectors, bars };
}

function createMonteCarloPlot(line: string, index: number): ExplicitPlot | undefined {
  const command = parseMonteCarloCommand(line);
  if (!command) return undefined;
  const target = evaluateExpression(command.targetExpression, {});
  const steps = Math.max(12, Math.min(240, Math.round(command.steps)));
  if (!isDrawableNumber(target)) return undefined;

  const points: Point2D[] = [];
  let estimate = target + 0.55;
  for (let step = 1; step <= steps; step += 1) {
    const pseudoNoise = Math.sin(step * 12.9898 + target * 78.233) * Math.cos(step * 4.1414);
    estimate = target + (estimate - target) * (step - 1) / step + (pseudoNoise * 0.45) / Math.sqrt(step);
    points.push({ x: step, y: estimate });
  }

  return {
    id: `montecarlo-${index}`,
    label: line,
    color: colorAt(index),
    paths: points.length > 1 ? [points] : [],
  };
}

function createOrbitObjects(line: string, index: number): { plot: ExplicitPlot; points: GeometryPoint[]; segments: GeometrySegment[] } | undefined {
  const command = parseOrbitCommand(line);
  if (!command) return undefined;
  const a = evaluateExpression(command.semiMajorExpression, {});
  const e = evaluateExpression(command.eccentricityExpression, {});
  if (!isDrawableNumber(a) || !isDrawableNumber(e) || a <= 0 || e < 0 || e >= 0.98) return undefined;

  const b = a * Math.sqrt(1 - e * e);
  const c = a * e;
  const path: Point2D[] = [];
  for (let sample = 0; sample <= 720; sample += 1) {
    const theta = (2 * Math.PI * sample) / 720;
    path.push({ x: a * Math.cos(theta) - c, y: b * Math.sin(theta) });
  }

  return {
    plot: { id: `orbit-${index}`, label: line, color: colorAt(index), paths: [path] },
    points: [
      { id: `O${index}`, x: 0, y: 0 },
      { id: `F${index}`, x: -c, y: 0 },
      { id: `A${index}`, x: a - c, y: 0 },
    ],
    segments: [{ id: `orbit-radius-${index}`, from: `F${index}`, to: `A${index}` }],
  };
}

function createRotationVectors(line: string, index: number): SceneVector[] | undefined {
  const command = parseRotationCommand(line);
  if (!command) return undefined;
  const rawAngle = evaluateExpression(command.angleExpression, {});
  if (!isDrawableNumber(rawAngle)) return undefined;
  const angle = Math.abs(rawAngle) > 2 * Math.PI ? (rawAngle * Math.PI) / 180 : rawAngle;
  const cos = Math.cos(angle);
  const sin = Math.sin(angle);
  return createMatrixVectors(`matrix [${cos}, ${-sin}; ${sin}, ${cos}]`, index);
}

function createAutomatonObjects(line: string, index: number) {
  const transitions = parseAutomatonCommand(line);
  if (!transitions) return undefined;
  const stateIds = Array.from(new Set(transitions.flatMap((transition) => [transition.from, transition.to])));
  const radius = 3.8;
  const points: GeometryPoint[] = stateIds.map((id, stateIndex) => {
    const angle = (2 * Math.PI * stateIndex) / stateIds.length - Math.PI / 2;
    return { id, x: radius * Math.cos(angle), y: radius * Math.sin(angle) };
  });
  const vectors: GeometrySegment[] = transitions.map((transition, transitionIndex) => ({
    id: `automaton-${index}-${transitionIndex}`,
    from: transition.from,
    to: transition.to,
    kind: "vector" as const,
  }));

  return { points, vectors };
}

function createComplexObjects(line: string, index: number) {
  const command = parseComplexCommand(line);
  if (!command) return undefined;

  if (command.kind === "roots") {
    const count = Math.max(2, Math.min(96, Math.round(evaluateExpression(command.countExpression, {}))));
    const radius = evaluateExpression(command.radiusExpression, {});
    if (!Number.isFinite(count) || !isDrawableNumber(radius) || radius <= 0) return undefined;
    const points: GeometryPoint[] = [];
    for (let pointIndex = 0; pointIndex < count; pointIndex += 1) {
      const theta = (2 * Math.PI * pointIndex) / count;
      points.push({ id: `z${pointIndex}`, x: radius * Math.cos(theta), y: radius * Math.sin(theta) });
    }
    return {
      points,
      circles: [{ id: `complex-circle-${index}`, center: "O", radius }],
      origin: { id: "O", x: 0, y: 0 } satisfies GeometryPoint,
    };
  }

  const real = evaluateExpression(command.realExpression, {});
  const imaginary = evaluateExpression(command.imaginaryExpression, {});
  if (!isDrawableNumber(real) || !isDrawableNumber(imaginary)) return undefined;
  return {
    points: [{ id: command.id, x: real, y: imaginary } satisfies GeometryPoint],
    vectors: [{ id: `complex-${index}`, from: { x: 0, y: 0 }, to: { x: real, y: imaginary }, color: colorAt(index), label: line }],
  };
}

function edgePoint(edge: number, x0: number, y0: number, x1: number, y1: number, values: [number, number, number, number]) {
  const edgeEndpoints = [
    [x0, y0, x1, y0, values[0], values[1]],
    [x1, y0, x1, y1, values[1], values[2]],
    [x1, y1, x0, y1, values[2], values[3]],
    [x0, y1, x0, y0, values[3], values[0]],
  ] as const;
  const [ax, ay, bx, by, av, bv] = edgeEndpoints[edge];
  const denominator = av - bv;
  const t = Math.abs(denominator) < 1e-12 ? 0.5 : av / denominator;
  return {
    x: ax + (bx - ax) * t,
    y: ay + (by - ay) * t,
  };
}

function createImplicitPlot(line: string, index: number, viewport: Viewport): ImplicitPlot {
  const [left, ...rightParts] = line.split("=");
  const right = rightParts.join("=");
  const expression = `(${left}) - (${right})`;
  const compiled = compileExpression(expression);
  const gridSize = 86;
  const values: number[][] = [];

  for (let row = 0; row <= gridSize; row += 1) {
    const y = viewport.yMin + ((viewport.yMax - viewport.yMin) * row) / gridSize;
    values[row] = [];

    for (let column = 0; column <= gridSize; column += 1) {
      const x = viewport.xMin + ((viewport.xMax - viewport.xMin) * column) / gridSize;
      try {
        const value = compiled.evaluate({ ...DEFAULT_SCOPE, x, y });
        values[row][column] = typeof value === "number" && Number.isFinite(value) ? value : Number.NaN;
      } catch {
        values[row][column] = Number.NaN;
      }
    }
  }

  const segments: [Point2D, Point2D][] = [];

  for (let row = 0; row < gridSize; row += 1) {
    for (let column = 0; column < gridSize; column += 1) {
      const cellValues: [number, number, number, number] = [
        values[row][column],
        values[row][column + 1],
        values[row + 1][column + 1],
        values[row + 1][column],
      ];

      if (cellValues.some((value) => !Number.isFinite(value))) continue;

      const x0 = viewport.xMin + ((viewport.xMax - viewport.xMin) * column) / gridSize;
      const x1 = viewport.xMin + ((viewport.xMax - viewport.xMin) * (column + 1)) / gridSize;
      const y0 = viewport.yMin + ((viewport.yMax - viewport.yMin) * row) / gridSize;
      const y1 = viewport.yMin + ((viewport.yMax - viewport.yMin) * (row + 1)) / gridSize;
      const crossings: Point2D[] = [];

      for (let edge = 0; edge < 4; edge += 1) {
        const current = cellValues[edge];
        const next = cellValues[(edge + 1) % 4];
        if (current === 0 || current * next < 0) {
          crossings.push(edgePoint(edge, x0, y0, x1, y1, cellValues));
        }
      }

      for (let crossing = 0; crossing + 1 < crossings.length; crossing += 2) {
        segments.push([crossings[crossing], crossings[crossing + 1]]);
      }
    }
  }

  return {
    id: `implicit-${index}`,
    label: line,
    color: colorAt(index),
    segments,
  };
}

function lineUsesY(line: string) {
  return /(^|[^A-Za-z_])y(?![A-Za-z_])/.test(line.replace(/^y\s*=/i, ""));
}

function lineUsesX(line: string) {
  return /(^|[^A-Za-z_])x(?![A-Za-z_])/.test(line);
}

export function parseMathInput(input: string, viewport: Viewport = DEFAULT_VIEWPORT): MathScene {
  const pointsById = new Map<string, GeometryPoint>();
  const segments: GeometrySegment[] = [];
  const circles: GeometryCircle[] = [];
  const vectors: SceneVector[] = [];
  const bars: SceneBar[] = [];
  const regions: RegionCell[] = [];
  const explicitPlots: ExplicitPlot[] = [];
  const implicitPlots: ImplicitPlot[] = [];
  const warnings: string[] = [];

  const lines = input
    .split(/\r?\n/)
    .map(stripComment)
    .filter(Boolean);

  lines.forEach((line, lineIndex) => {
    try {
      const pointDefinition = parsePointDefinition(line);
      if (pointDefinition) {
        const scope = pointScope(pointsById);
        const point: GeometryPoint = {
          id: pointDefinition.id,
          x: evaluateExpression(pointDefinition.xExpression, scope),
          y: evaluateExpression(pointDefinition.yExpression, scope),
        };

        if (!isDrawableNumber(point.x) || !isDrawableNumber(point.y)) {
          warnings.push(`Could not evaluate point ${point.id}`);
          return;
        }

        pointsById.set(point.id, point);
        return;
      }

      const segmentCommand = parseTwoPointCommand(line, "segment");
      if (segmentCommand) {
        segments.push({ id: `segment-${lineIndex}`, ...segmentCommand });
        return;
      }

      const lineCommand = parseTwoPointCommand(line, "line");
      if (lineCommand) {
        segments.push({ id: `line-${lineIndex}`, ...lineCommand });
        return;
      }

      const triangle = parseTriangleCommand(line);
      if (triangle) {
        const [a, b, c] = triangle;
        segments.push({ id: `triangle-${lineIndex}-ab`, from: a, to: b });
        segments.push({ id: `triangle-${lineIndex}-bc`, from: b, to: c });
        segments.push({ id: `triangle-${lineIndex}-ca`, from: c, to: a });
        return;
      }

      const polygon = parsePolygonCommand(line);
      if (polygon) {
        polygon.forEach((from, index) => {
          const to = polygon[(index + 1) % polygon.length];
          segments.push({ id: `polygon-${lineIndex}-${index}`, from, to });
        });
        return;
      }

      const circle = parseCircleCommand(line);
      if (circle) {
        const radius = evaluateExpression(circle.radiusExpression, pointScope(pointsById));
        if (!isDrawableNumber(radius) || radius <= 0) {
          warnings.push(`Could not evaluate circle radius for ${circle.center}`);
          return;
        }

        circles.push({ id: `circle-${lineIndex}`, center: circle.center, radius });
        return;
      }

      const vectorObject = createVectorFromCommand(line, lineIndex, pointsById, warnings);
      if (vectorObject) {
        if ("color" in vectorObject) {
          vectors.push(vectorObject);
        } else {
          segments.push(vectorObject);
        }
        return;
      }

      const automatonObjects = createAutomatonObjects(line, lineIndex);
      if (automatonObjects) {
        for (const point of automatonObjects.points) pointsById.set(point.id, point);
        segments.push(...automatonObjects.vectors);
        return;
      }

      const orbitObjects = createOrbitObjects(line, lineIndex);
      if (orbitObjects) {
        explicitPlots.push(orbitObjects.plot);
        for (const point of orbitObjects.points) pointsById.set(point.id, point);
        segments.push(...orbitObjects.segments);
        return;
      }

      const rotationVectors = createRotationVectors(line, lineIndex);
      if (rotationVectors) {
        vectors.push(...rotationVectors);
        return;
      }

      const shortestPathObjects = createShortestPathObjects(line, lineIndex);
      if (shortestPathObjects) {
        for (const point of shortestPathObjects.points) pointsById.set(point.id, point);
        segments.push(...shortestPathObjects.segments);
        vectors.push(...shortestPathObjects.vectors);
        bars.push(...shortestPathObjects.bars);
        return;
      }

      const graphObjects = createGraphObjects(line, lineIndex);
      if (graphObjects) {
        for (const point of graphObjects.points) pointsById.set(point.id, point);
        segments.push(...graphObjects.segments);
        bars.push(...graphObjects.bars);
        return;
      }

      const rlGridObjects = createRlGridObjects(line, lineIndex);
      if (rlGridObjects) {
        for (const point of rlGridObjects.points) pointsById.set(point.id, point);
        vectors.push(...rlGridObjects.vectors);
        bars.push(...rlGridObjects.bars);
        regions.push(...rlGridObjects.regions);
        return;
      }

      const covarianceObjects = createCovarianceObjects(line, lineIndex, viewport);
      if (covarianceObjects) {
        implicitPlots.push(...covarianceObjects.plots);
        vectors.push(...covarianceObjects.vectors);
        return;
      }

      const linearSystemObjects = createLinearSystemObjects(line, lineIndex);
      if (linearSystemObjects) {
        bars.push(...linearSystemObjects.bars);
        vectors.push(...linearSystemObjects.vectors);
        return;
      }

      const matrixVectors = createMatrixVectors(line, lineIndex);
      if (matrixVectors) {
        vectors.push(...matrixVectors);
        return;
      }

      const markovObjects = createMarkovObjects(line, lineIndex);
      if (markovObjects) {
        for (const point of markovObjects.points) pointsById.set(point.id, point);
        vectors.push(...markovObjects.vectors);
        bars.push(...markovObjects.bars);
        return;
      }

      const hmmObjects = createHmmObjects(line, lineIndex);
      if (hmmObjects) {
        for (const point of hmmObjects.points) pointsById.set(point.id, point);
        vectors.push(...hmmObjects.vectors);
        bars.push(...hmmObjects.bars);
        return;
      }

      const monteCarloPlot = createMonteCarloPlot(line, lineIndex);
      if (monteCarloPlot) {
        explicitPlots.push(monteCarloPlot);
        return;
      }

      const datasetObjects = createDatasetObjects(line, lineIndex, viewport);
      if (datasetObjects) {
        for (const point of datasetObjects.points) pointsById.set(point.id, point);
        explicitPlots.push(datasetObjects.plot);
        bars.push(...datasetObjects.bars);
        return;
      }

      const complexObjects = createComplexObjects(line, lineIndex);
      if (complexObjects) {
        if ("origin" in complexObjects && complexObjects.origin) pointsById.set(complexObjects.origin.id, complexObjects.origin);
        for (const point of complexObjects.points) pointsById.set(point.id, point);
        if ("circles" in complexObjects && complexObjects.circles) circles.push(...complexObjects.circles);
        if ("vectors" in complexObjects && complexObjects.vectors) vectors.push(...complexObjects.vectors);
        return;
      }

      const softmaxBars = createSoftmaxBars(line, lineIndex);
      if (softmaxBars) {
        bars.push(...softmaxBars);
        return;
      }

      const barObjects = createBars(line, lineIndex);
      if (barObjects) {
        bars.push(...barObjects);
        return;
      }

      const distributionObjects = createDistributionObjects(line, lineIndex, viewport);
      if (distributionObjects) {
        if (distributionObjects.plot) explicitPlots.push(distributionObjects.plot);
        if (distributionObjects.bars) bars.push(...distributionObjects.bars);
        return;
      }

      const sequencePlot = createSequencePlot(line, lineIndex);
      if (sequencePlot) {
        explicitPlots.push(sequencePlot);
        return;
      }

      const derivativePlot = createDerivativePlot(line, lineIndex, viewport);
      if (derivativePlot) {
        explicitPlots.push(derivativePlot);
        return;
      }

      const integralObjects = createIntegralObjects(line, lineIndex, viewport);
      if (integralObjects) {
        explicitPlots.push(integralObjects.plot);
        bars.push(...integralObjects.bars);
        return;
      }

      const descentObjects = createDescentObjects(line, lineIndex);
      if (descentObjects) {
        for (const point of descentObjects.points) pointsById.set(point.id, point);
        vectors.push(...descentObjects.vectors);
        return;
      }

      const odeObjects = createOdeObjects(line, lineIndex);
      if (odeObjects) {
        explicitPlots.push(odeObjects.plot);
        for (const point of odeObjects.points) pointsById.set(point.id, point);
        vectors.push(...odeObjects.vectors);
        return;
      }

      const fieldVectors = createFieldVectors(line, lineIndex, viewport);
      if (fieldVectors) {
        vectors.push(...fieldVectors);
        return;
      }

      const gradientVectors = createGradientVectors(line, lineIndex, viewport);
      if (gradientVectors) {
        vectors.push(...gradientVectors);
        return;
      }

      const heatStepObjects = createHeatStepObjects(line, lineIndex, viewport);
      if (heatStepObjects) {
        regions.push(...heatStepObjects.regions);
        bars.push(...heatStepObjects.bars);
        return;
      }

      const heatRegions = createHeatRegions(line, lineIndex, viewport);
      if (heatRegions) {
        regions.push(...heatRegions);
        return;
      }

      const contour = parseContourCommand(line);
      if (contour) {
        contour.levels.forEach((level, levelIndex) => {
          implicitPlots.push(createImplicitPlot(`${contour.expression} = ${level}`, lineIndex * 100 + levelIndex, viewport));
        });
        return;
      }

      const inequalityRegions = createInequalityRegions(line, lineIndex, viewport);
      if (inequalityRegions) {
        regions.push(...inequalityRegions);
        implicitPlots.push(createImplicitPlot(line.replace(/<=|>=|<|>/, "="), lineIndex, viewport));
        return;
      }

      const parametricPlot = createParametricPlot(line, lineIndex);
      if (parametricPlot) {
        explicitPlots.push(parametricPlot);
        return;
      }

      const polarPlot = createPolarPlot(line, lineIndex);
      if (polarPlot) {
        explicitPlots.push(polarPlot);
        return;
      }

      const normalPlot = createNormalPlot(line, lineIndex, viewport);
      if (normalPlot) {
        explicitPlots.push(normalPlot);
        return;
      }

      const tangentPlot = createTangentPlot(line, lineIndex, viewport);
      if (tangentPlot) {
        explicitPlots.push(tangentPlot);
        return;
      }

      if (line.includes("=") && lineUsesY(line)) {
        implicitPlots.push(createImplicitPlot(line, lineIndex, viewport));
        return;
      }

      if (/^y\s*=/i.test(line) || /^f\s*\(\s*x\s*\)\s*=/i.test(line) || lineUsesX(line)) {
        explicitPlots.push(createExplicitPlot(line, lineIndex, viewport));
        return;
      }

      warnings.push(`Unrecognized line: ${line}`);
    } catch (error) {
      warnings.push(`Error on line: ${line}`);
    }
  });

  for (const segment of segments) {
    if (!pointsById.has(segment.from) || !pointsById.has(segment.to)) {
      warnings.push(`Segment ${segment.from} ${segment.to} references an unknown point`);
    }
  }

  for (const circle of circles) {
    if (!pointsById.has(circle.center)) {
      warnings.push(`Circle references an unknown point ${circle.center}`);
    }
  }

  return {
    explicitPlots,
    implicitPlots,
    points: Array.from(pointsById.values()),
    segments,
    circles,
    vectors,
    bars,
    regions,
    warnings,
  };
}
