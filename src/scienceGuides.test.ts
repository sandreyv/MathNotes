import { describe, expect, it } from "vitest";
import { buildScienceMethodTracks, getScienceCapabilityGuide } from "./learningMode";
import { SCIENCE_EXAMPLES } from "./scienceExamples";
import { SCIENCE_METHOD_GUIDES } from "./scienceGuides";

const LEVELS = ["start", "school", "undergrad", "advanced", "research"];
const CYRILLIC = /[\u0400-\u04FF]/;
const capabilities = Object.keys(SCIENCE_EXAMPLES);

describe("plain-English Science method guides", () => {
  it("covers every method with a sample payload without falling back to generic text", () => {
    expect(capabilities.length).toBeGreaterThan(300);
    const generic = capabilities.filter((capability) => {
      const guide = getScienceCapabilityGuide(capability, SCIENCE_METHOD_GUIDES);
      const technical = capability.replace(/_/g, " ");
      return guide.plainName === technical || guide.what.startsWith(`${technical} — `);
    });
    expect(generic).toEqual([]);
  });

  it("writes every field in English without empty strings, Cyrillic, or semicolons", () => {
    for (const capability of capabilities) {
      const guide = getScienceCapabilityGuide(capability, SCIENCE_METHOD_GUIDES);
      expect(LEVELS, capability).toContain(guide.level);
      for (const text of [guide.plainName, guide.domain, guide.what, guide.howItWorks, guide.tryThis]) {
        expect(text.trim().length, capability).toBeGreaterThan(0);
        expect(text, capability).not.toMatch(CYRILLIC);
        expect(text, capability).not.toContain(";");
      }
    }
  });

  it("only documents methods that have a sample payload", () => {
    expect(Object.keys(SCIENCE_METHOD_GUIDES).filter((name) => !(name in SCIENCE_EXAMPLES))).toEqual([]);
  });

  it("places plain names into tracks and search metadata", () => {
    const tracks = buildScienceMethodTracks(["fft_spectrum", "welch_psd"], SCIENCE_METHOD_GUIDES);
    const names = tracks.flatMap((track) => track.capabilities.map((item) => item.plainName));
    expect(names).toContain(SCIENCE_METHOD_GUIDES.fft_spectrum.plainName);
    expect(names).toContain(SCIENCE_METHOD_GUIDES.welch_psd.plainName);
  });

  it("sorts methods alphabetically by unique plain English names within each track", () => {
    const tracks = buildScienceMethodTracks(capabilities, SCIENCE_METHOD_GUIDES);
    const all = tracks.flatMap((track) => track.capabilities.map((item) => item.plainName));
    expect(all.length).toBe(capabilities.length);
    expect(all.filter((name, index) => all.indexOf(name) !== index)).toEqual([]);
    for (const track of tracks) {
      const names = track.capabilities.map((item) => item.plainName);
      expect(names, track.title).toEqual([...names].sort((first, second) => first.localeCompare(second, "en")));
    }
  });

  it("falls back to a category guide when the guides map is not loaded yet", () => {
    const guide = getScienceCapabilityGuide("fft_spectrum");
    expect(guide.plainName).toBe("fft spectrum");
  });
});
