import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
} from "recharts";
import type { PlayerProfile } from "../types/game";

export default function PlayerTendencyChart({
  player,
}: {
  player: PlayerProfile;
}) {
  const styleTags = player.styleTags ?? (player as unknown as Record<string, unknown>).style_tags as string[] ?? [];
  const aggression = player.aggressionFactor ?? (player as unknown as Record<string, unknown>).aggression_factor as number ?? 0;
  const hands = player.handsObserved ?? (player as unknown as Record<string, unknown>).hands_observed as number ?? 0;

  const data = [
    { stat: "VPIP", value: Math.min(player.vpip ?? 0, 100), fullMark: 100 },
    { stat: "PFR", value: Math.min(player.pfr ?? 0, 100), fullMark: 100 },
    { stat: "AGG", value: Math.min(aggression * 20, 100), fullMark: 100 },
    { stat: "HND", value: Math.min(hands * 2, 100), fullMark: 100 },
  ];

  return (
    <div className="panel">
      <div className="px-3 py-2.5 flex items-center justify-between">
        <span className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
          {player.name}
        </span>
        <div className="flex gap-1">
          {styleTags.map((tag) => (
            <span
              key={tag}
              className="text-xs px-2 py-0.5 rounded-full"
              style={{
                background: 'rgba(91,156,246,0.1)',
                color: 'var(--blue)',
                fontSize: 10,
              }}
            >
              {tag}
            </span>
          ))}
        </div>
      </div>
      <ResponsiveContainer width="100%" height={130}>
        <RadarChart data={data}>
          <PolarGrid stroke="var(--noir-border)" />
          <PolarAngleAxis
            dataKey="stat"
            tick={{ fill: 'var(--text-muted)', fontSize: 10, fontFamily: 'JetBrains Mono' }}
          />
          <PolarRadiusAxis tick={false} axisLine={false} domain={[0, 100]} />
          <Radar
            dataKey="value"
            stroke="var(--gold)"
            fill="var(--gold)"
            fillOpacity={0.15}
            strokeWidth={1.5}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
