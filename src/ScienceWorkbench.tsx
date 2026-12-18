import { ArrowLeft, Play, Server } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  buildScienceMethodTracks,
  getLearningLevelLabel,
  getScienceCapabilityGuide,
  getSciencePackageGuide,
  type ScienceMethodGuides,
} from "./learningMode";

export interface SciencePreset {
  label: string;
  capability: string;
  payload: Record<string, unknown>;
}

/** Six quick-start presets for the Science workbench. */
export const SCIENCE_PRESETS: SciencePreset[] = [
  {
    label: "Groebner basis",
    capability: "groebner_basis",
    payload: { polynomials: ["x^2 + y^2 - 1", "x - y"], variables: ["x", "y"], order: "lex" },
  },
  {
    label: "Resultant",
    capability: "polynomial_resultant",
    payload: { first: "x^2 - 1", second: "x - 1", variable: "x" },
  },
  {
    label: "Finite field",
    capability: "finite_field_polynomial",
    payload: { characteristic: 5, first: [1, 2], second: [1, 1], operation: "multiply" },
  },
  {
    label: "Elliptic curve",
    capability: "elliptic_curve_point",
    payload: { prime: 17, a: 2, b: 2, p: [5, 1], q: [6, 3], operation: "add" },
  },
  {
    label: "Z3 linear SMT",
    capability: "z3_linear_smt",
    payload: {
      variables: ["x", "y"],
      integer: true,
      constraints: [
        { coefficients: [1, 1], sense: "=", rhs: 7 },
        { coefficients: [1, 0], sense: ">=", rhs: 3 },
        { coefficients: [0, 1], sense: ">=", rhs: 2 },
      ],
    },
  },
  {
    label: "Boolean SAT",
    capability: "boolean_sat",
    payload: { variables: ["a", "b"], clauses: [[1, 2], [-1, 2], [1, -2]] },
  },
];

const DEFAULT_CAPABILITY = SCIENCE_PRESETS[0].capability;

type HealthState =
  | { status: "loading" }
  | { status: "ready"; capabilities: string[]; imports: Record<string, string> }
  | { status: "error"; message: string };

type RunState = { status: "idle" } | { status: "running" } | { status: "done"; ok: boolean; text: string };

/** Resolves the Science API endpoint relative to the page base URI (e.g. /api/science/... or /math-notes/api/science/...). */
export function scienceApiUrl(path: string) {
  return new URL(`api/science/${path}`, document.baseURI).toString();
}

/** Converts a capability name from /health (groebner_basis) into its HTTP endpoint slug (groebner-basis). */
export function scienceEndpoint(capability: string) {
  return capability.replace(/_/g, "-");
}

export function pluralEn(count: number, singular: string, plural: string) {
  return count === 1 ? singular : plural;
}

function formatPayload(value: unknown) {
  return JSON.stringify(value ?? {}, null, 2);
}

function errorText(error: unknown) {
  return error instanceof Error ? error.message : String(error);
}

function methodLabel(capability: string) {
  return capability.replace(/_/g, " ");
}

function packageStatus(status: string | undefined) {
  if (!status) return "";
  return status === "available-on-demand" ? "on demand" : status;
}

export default function ScienceWorkbench({ onClose }: { onClose: () => void }) {
  const [health, setHealth] = useState<HealthState>({ status: "loading" });
  const [examples, setExamples] = useState<Record<string, unknown> | null>(null);
  const [methodGuides, setMethodGuides] = useState<ScienceMethodGuides | null>(null);
  const [capability, setCapability] = useState(DEFAULT_CAPABILITY);
  const [activePreset, setActivePreset] = useState<string | null>(SCIENCE_PRESETS[0].label);
  const [payloadText, setPayloadText] = useState(() => formatPayload(SCIENCE_PRESETS[0].payload));
  const [payloadEdited, setPayloadEdited] = useState(false);
  const [query, setQuery] = useState("");
  const [run, setRun] = useState<RunState>({ status: "idle" });
  const requestRef = useRef(0);

  useEffect(() => {
    const controller = new AbortController();
    fetch(scienceApiUrl("health"), { headers: { Accept: "application/json" }, signal: controller.signal })
      .then(async (response) => {
        if (!response.ok) throw new Error(`server responded with status ${response.status}`);
        const body = (await response.json()) as { capabilities?: unknown; imports?: unknown };
        const capabilities = Array.isArray(body.capabilities)
          ? body.capabilities.filter((item): item is string => typeof item === "string")
          : [];
        const imports = body.imports && typeof body.imports === "object" ? (body.imports as Record<string, string>) : {};
        setHealth({ status: "ready", capabilities, imports });
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) setHealth({ status: "error", message: errorText(error) });
      });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    let alive = true;
    import("./scienceExamples")
      .then((module) => {
        if (alive) setExamples(module.SCIENCE_EXAMPLES);
      })
      .catch(() => {
        if (alive) setExamples({});
      });
    return () => {
      alive = false;
    };
  }, []);

  // Plain-English method guides are lazy-loaded alongside the sample payloads.
  useEffect(() => {
    let alive = true;
    import("./scienceGuides")
      .then((module) => {
        if (alive) setMethodGuides(module.SCIENCE_METHOD_GUIDES);
      })
      .catch(() => {
        if (alive) setMethodGuides({});
      });
    return () => {
      alive = false;
    };
  }, []);

  const capabilities = useMemo(() => (health.status === "ready" ? health.capabilities : []), [health]);
  const imports = health.status === "ready" ? health.imports : {};
  const packages = useMemo(() => Object.keys(imports).sort((first, second) => first.localeCompare(second)), [imports]);
  const tracks = useMemo(() => buildScienceMethodTracks(capabilities, methodGuides), [capabilities, methodGuides]);
  const guide = getScienceCapabilityGuide(capability, methodGuides);

  const chooseCapability = useCallback(
    (name: string, preset?: SciencePreset) => {
      requestRef.current += 1;
      const ownPreset = preset ?? SCIENCE_PRESETS.find((item) => item.capability === name);
      setCapability(name);
      setActivePreset(ownPreset?.label ?? null);
      setPayloadText(formatPayload(ownPreset ? ownPreset.payload : examples?.[name]));
      setPayloadEdited(false);
      setRun({ status: "idle" });
    },
    [examples],
  );

  useEffect(() => {
    if (capabilities.length > 0 && !capabilities.includes(capability)) chooseCapability(capabilities[0]);
  }, [capabilities, capability, chooseCapability]);

  useEffect(() => {
    if (!examples || payloadEdited) return;
    if (SCIENCE_PRESETS.some((item) => item.capability === capability)) return;
    setPayloadText(formatPayload(examples[capability]));
  }, [examples, capability, payloadEdited]);

  const normalizedQuery = query.trim().toLowerCase();
  const visibleTracks = useMemo(() => {
    if (!normalizedQuery) return tracks;
    return tracks
      .map((track) => ({
        ...track,
        capabilities: track.capabilities.filter(
          (item) =>
            item.capability === capability ||
            [methodLabel(item.capability), item.plainName, item.domain, track.title].some((text) => text.toLowerCase().includes(normalizedQuery)),
        ),
      }))
      .filter((track) => track.capabilities.length > 0);
  }, [tracks, normalizedQuery, capability]);

  const runCapability = async () => {
    let payload: unknown;
    try {
      payload = JSON.parse(payloadText);
    } catch (error) {
      setRun({ status: "done", ok: false, text: `Payload is not valid JSON: ${errorText(error)}` });
      return;
    }
    const request = ++requestRef.current;
    setRun({ status: "running" });
    try {
      const response = await fetch(scienceApiUrl(scienceEndpoint(capability)), {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(payload),
      });
      const raw = await response.text();
      let body: unknown = raw;
      try {
        body = JSON.parse(raw);
      } catch {
        // Response is not JSON — display raw text as-is.
      }
      if (request !== requestRef.current) return;
      setRun({ status: "done", ok: response.ok, text: JSON.stringify({ ok: response.ok, status: response.status, body }, null, 2) });
    } catch (error) {
      if (request !== requestRef.current) return;
      setRun({ status: "done", ok: false, text: `Server did not respond: ${errorText(error)}` });
    }
  };

  const methodCount = capabilities.length;
  const statusText =
    health.status === "ready"
      ? `${packages.length} ${pluralEn(packages.length, "package connected", "packages connected")}`
      : health.status === "loading"
        ? "Connecting to Science server…"
        : `Science server did not respond: ${health.message}`;

  return (
    <section className="science-page-grid" aria-label="Science">
      <div className="science-workbench">
        <div className="rail-header">
          <div className="science-title">
            <button type="button" className="science-back" onClick={onClose} title="Return to formulas and plot">
              <ArrowLeft size={15} />
              <span>Formulas</span>
            </button>
            <p>Science</p>
          </div>
          <span>{methodCount > 0 ? `${methodCount} ${pluralEn(methodCount, "method", "methods")}` : ""}</span>
        </div>

        <div className="science-guide">
          <span>for computational work</span>
          <strong>Turn a formula into a scientific computation</strong>
          <p>
            Math Notes helps you see a curve, region, point set, or diagram. Science takes the next step when you need a dedicated scientific
            solver. It connects algebra, statistics, optimization, graphs, control, orbital mechanics, signals, ML, and engineering routines.
          </p>
        </div>

        <div className="science-status" role="status">
          <Server size={15} />
          <span>{statusText}</span>
        </div>

        <div className="science-presets" role="group" aria-label="Science presets">
          {SCIENCE_PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              className={activePreset === preset.label ? "science-preset active" : "science-preset"}
              aria-pressed={activePreset === preset.label}
              onClick={() => chooseCapability(preset.capability, preset)}
            >
              {preset.label}
            </button>
          ))}
        </div>

        <div className="science-field">
          <span>Method</span>
          <input type="search" value={query} onChange={(event) => setQuery(event.currentTarget.value)} placeholder="Search method" aria-label="Search Science method" />
          <select value={capability} onChange={(event) => chooseCapability(event.currentTarget.value)} aria-label="Science method">
            {visibleTracks.length === 0 ? (
              <option value={capability} title={methodLabel(capability)}>
                {guide.plainName}
              </option>
            ) : (
              visibleTracks.map((track) => (
                <optgroup key={track.id} label={track.title}>
                  {track.capabilities.map((item) => (
                    <option key={item.capability} value={item.capability} title={methodLabel(item.capability)}>
                      {item.plainName}
                    </option>
                  ))}
                </optgroup>
              ))
            )}
          </select>
        </div>

        <div className="science-field science-payload-field">
          <span id="science-task-label">Task: {guide.plainName}</span>
          <textarea
            aria-labelledby="science-task-label"
            value={payloadText}
            spellCheck={false}
            onChange={(event) => {
              setPayloadText(event.currentTarget.value);
              setPayloadEdited(true);
            }}
          />
        </div>

        <button type="button" className="science-run" onClick={runCapability} disabled={run.status === "running"}>
          <Play size={15} />
          <span>{run.status === "running" ? "Computing…" : "Run"}</span>
        </button>
      </div>

      <div className="science-workbench">
        <pre className="science-result" aria-live="polite">
          {run.status === "done" ? run.text : run.status === "running" ? "Server is computing…" : "Results will appear here."}
        </pre>

        <section className="science-guide" aria-label="Method description">
          <span>
            {guide.domain} · {getLearningLevelLabel(guide.level)}
          </span>
          <strong>{guide.plainName}</strong>
          <p>{guide.what}</p>
          <p>{guide.howItWorks}</p>
          <em>{guide.tryThis}</em>
        </section>

        <details className="science-packages">
          <summary>Science backend packages</summary>
          <div className="science-package-list">
            {packages.map((name) => {
              const packageGuide = getSciencePackageGuide(name);
              return (
                <article key={name} className="science-package-card">
                  <div>
                    <strong>{packageGuide.plainName}</strong>
                    <small>{packageStatus(imports[name])}</small>
                  </div>
                  <span>
                    {packageGuide.domain} · {getLearningLevelLabel(packageGuide.level)}
                  </span>
                  <p>{packageGuide.what}</p>
                </article>
              );
            })}
          </div>
        </details>
      </div>
    </section>
  );
}
