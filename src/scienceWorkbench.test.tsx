import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { App } from "./App";
import { pluralEn, SCIENCE_PRESETS, scienceApiUrl, scienceEndpoint } from "./ScienceWorkbench";
import { SCIENCE_METHOD_GUIDES } from "./scienceGuides";

const HEALTH = {
  ok: true,
  layer: "server-science",
  dependencyProbe: "deferred",
  imports: { numpy: "available-on-demand", sympy: "available-on-demand" },
  capabilities: ["groebner_basis", "polynomial_resultant", "fft_spectrum"],
};

interface FakeResponse {
  ok: boolean;
  status: number;
  json: () => Promise<unknown>;
  text: () => Promise<string>;
}

function reply(status: number, body: unknown): FakeResponse {
  const text = typeof body === "string" ? body : JSON.stringify(body);
  return { ok: status >= 200 && status < 300, status, json: async () => JSON.parse(text), text: async () => text };
}

type Handler = (url: string, init?: RequestInit) => FakeResponse | Promise<FakeResponse>;

const defaultServer: Handler = (url) => {
  if (url.endsWith("/api/science/health")) return reply(200, HEALTH);
  if (url.endsWith("/api/science/groebner-basis")) return reply(200, { basis: ["x - y", "2*y**2 - 1"] });
  return reply(404, { detail: "Not Found" });
};

function stubScienceServer(handler: Handler = defaultServer) {
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => handler(String(input), init));
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

async function openScience() {
  render(<App />);
  fireEvent.click(screen.getByRole("button", { name: "Open Science" }));
  return screen.findByRole("region", { name: "Science" });
}

function taskField() {
  return screen.getByRole("textbox", { name: /^Task:/ }) as HTMLTextAreaElement;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("Science workbench in Math Notes", () => {
  it("builds Science URLs relative to document baseURI and pluralizes counts", () => {
    expect(scienceEndpoint("groebner_basis")).toBe("groebner-basis");
    expect(scienceApiUrl("health")).toBe(new URL("api/science/health", document.baseURI).toString());
    expect(pluralEn(1, "method", "methods")).toBe("method");
    expect(pluralEn(3, "method", "methods")).toBe("methods");
    expect(pluralEn(27, "package", "packages")).toBe("packages");
    expect(pluralEn(311, "method", "methods")).toBe("methods");
  });

  it("opens from the editor toolbar, runs a preset on the server, and returns to formulas", async () => {
    const fetchMock = stubScienceServer();
    render(<App />);

    expect(screen.queryByRole("region", { name: "Science" })).not.toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole("button", { name: "Open Science" }));

    expect(await screen.findByRole("region", { name: "Science" })).toBeInTheDocument();
    expect(await screen.findByText("2 packages connected")).toBeInTheDocument();
    expect(screen.getByText("3 methods")).toBeInTheDocument();
    expect(screen.queryByRole("textbox", { name: "Mathematical expressions" })).not.toBeInTheDocument();
    expect(JSON.parse(taskField().value)).toEqual(SCIENCE_PRESETS[0].payload);

    fireEvent.click(screen.getByRole("button", { name: "Run" }));

    expect(await screen.findByText(/"basis"/)).toBeInTheDocument();
    const call = fetchMock.mock.calls.find(([url]) => String(url).endsWith("/api/science/groebner-basis"));
    expect(call?.[1]?.method).toBe("POST");
    expect(JSON.parse(String(call?.[1]?.body))).toEqual(SCIENCE_PRESETS[0].payload);

    fireEvent.click(screen.getByRole("button", { name: "Formulas" }));

    expect(screen.getByRole("textbox", { name: "Mathematical expressions" })).toBeInTheDocument();
    expect(screen.queryByRole("region", { name: "Science" })).not.toBeInTheDocument();
  });

  it("loads sample payloads per method and blocks invalid JSON before calling fetch", async () => {
    const fetchMock = stubScienceServer();
    await openScience();
    await screen.findByText("3 methods");

    fireEvent.change(screen.getByRole("combobox", { name: "Science method" }), { target: { value: "fft_spectrum" } });

    await waitFor(() => {
      const payload = JSON.parse(taskField().value) as { samples?: number[] };
      expect(payload.samples).toHaveLength(64);
    });

    const card = screen.getByRole("region", { name: "Method description" });
    expect(await within(card).findByText(SCIENCE_METHOD_GUIDES.fft_spectrum.plainName)).toBeInTheDocument();
    expect(within(card).getByText(SCIENCE_METHOD_GUIDES.fft_spectrum.what)).toBeInTheDocument();

    const list = screen.getByRole("combobox", { name: "Science method" });
    const option = within(list).getByRole("option", { name: SCIENCE_METHOD_GUIDES.fft_spectrum.plainName });
    expect(option).toHaveAttribute("title", "fft spectrum");
    expect(within(list).queryByRole("option", { name: "fft spectrum" })).not.toBeInTheDocument();

    fireEvent.change(taskField(), { target: { value: "{ invalid json" } });
    fireEvent.click(screen.getByRole("button", { name: "Run" }));

    expect(await screen.findByText(/^Payload is not valid JSON:/)).toBeInTheDocument();
    expect(fetchMock.mock.calls.some(([url]) => String(url).endsWith("/api/science/fft-spectrum"))).toBe(false);
  });

  it("reports clearly when the Science server does not respond", async () => {
    stubScienceServer(() => {
      throw new Error("network unavailable");
    });
    await openScience();

    expect(await screen.findByText("Science server did not respond: network unavailable")).toBeInTheDocument();
  });
});
