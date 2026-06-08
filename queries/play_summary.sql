-- Per-play aggregates: max speed, total distance, sharp directional changes.
-- Feeds broadcaster live-stat overlays and the post-game report builder.

WITH frames AS (
  SELECT
    playkey,
    time,
    s AS speed,
    dis AS dist,
    dir
  FROM nfl_dev.playertrack_silver
  WHERE date >= current_date - INTERVAL '7' DAY
),
direction_changes AS (
  SELECT
    playkey,
    COUNT_IF(ABS(dir - LAG(dir) OVER (PARTITION BY playkey ORDER BY time)) > 45) AS sharp_cuts
  FROM frames
  GROUP BY playkey
)
SELECT
  f.playkey,
  MAX(f.speed)           AS max_speed_yps,
  SUM(f.dist)            AS total_distance_yds,
  AVG(f.speed)           AS avg_speed_yps,
  COUNT(*)               AS frame_count,
  d.sharp_cuts
FROM frames f
LEFT JOIN direction_changes d USING (playkey)
GROUP BY f.playkey, d.sharp_cuts
ORDER BY max_speed_yps DESC
LIMIT 100;
