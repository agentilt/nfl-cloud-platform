-- Injury rate by playing surface, normalized by snap count.
-- Backs the "predictive injury risk" use case in the Examples section.

WITH snaps AS (
  SELECT
    p.surface,
    p.playtype,
    COUNT(*) AS total_snaps
  FROM nfl_dev.playlist p
  GROUP BY p.surface, p.playtype
),
injuries AS (
  SELECT
    p.surface,
    p.playtype,
    COUNT(DISTINCT i.playerkey) AS injured_players,
    SUM(i.dm_m7) AS week_plus_injuries,
    SUM(i.dm_m28) AS month_plus_injuries
  FROM nfl_dev.injuryrecord i
  JOIN nfl_dev.playlist p
    ON i.playerkey = p.playerkey AND i.gameid = p.gameid AND i.playkey = p.playkey
  GROUP BY p.surface, p.playtype
)
SELECT
  s.surface,
  s.playtype,
  s.total_snaps,
  COALESCE(j.injured_players, 0)        AS injured_players,
  COALESCE(j.week_plus_injuries, 0)     AS week_plus_injuries,
  COALESCE(j.month_plus_injuries, 0)    AS month_plus_injuries,
  1.0 * COALESCE(j.injured_players, 0) / NULLIF(s.total_snaps, 0) AS injury_rate_per_snap
FROM snaps s
LEFT JOIN injuries j USING (surface, playtype)
ORDER BY injury_rate_per_snap DESC;
