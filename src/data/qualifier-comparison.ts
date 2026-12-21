import history from "./team-ratings.json";
import schedule from "./qualifier-events.json";
import snapshot from "./qualifier-assignments.json";
import type { TeamRating } from "./team-rating";

const ratings: Record<string, TeamRating> = history.teams;
const year = history.lastSeason;
const rows = snapshot.teams.map(team => {
  const rating = ratings[team.number];
  const results = rating?.qualifiers ?? [];
  const current = results.filter(q => q.season === year);
  const past = results.filter(q => q.season === year - 1);
  const scheduled = schedule.events.find(event => team.events.includes(event.id));
  const peak = (events: typeof results) => events.filter(q => q.opr != null)
    .sort((a, b) => b.opr! - a.opr!)[0];
  return { team, first: current[0], scheduled, current: peak(current), past: peak(past),
    stage: rating?.previousStage, rookie: rating?.rookieYear === year, date: current[0]?.date ?? scheduled?.date };
});

function percentiles(key: "current" | "past") {
  const scores = rows.flatMap(row => row[key] ? [row[key].opr!] : []).sort((a,b) => a - b);
  return new Map(scores.map((score, i) => [score, Math.round(100 * (i + 1) / scores.length)]));
}

const current = percentiles("current");
const past = percentiles("past");
export const comparisons = rows.map(row => {
  const now = current.get(row.current?.opr!);
  const previous = past.get(row.past?.opr!);
  const pct = now ?? previous;
  const strength = pct == null ? "Unknown" : pct >= 85 ? "Strong" : pct >= 65 ? "Good"
    : pct >= 40 ? "Average" : "Weak";
  return { ...row, now, previous, strength };
}).sort((a, b) => (a.date ?? "9999").localeCompare(b.date ?? "9999") || a.team.number - b.team.number);
