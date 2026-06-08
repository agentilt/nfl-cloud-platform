# Queries

SQL templates for the analytical use cases referenced in the proposal. Athena
queries run over the `gold` zone via the workgroup provisioned by the
`AnalyticsStack`; Redshift Serverless handles heavier joins.

| File | Engine | Use case |
| --- | --- | --- |
| `play_summary.sql` | Athena | Per-play aggregates feeding broadcaster heatmap dashboards |
| `injury_by_surface.sql` | Athena | Surface (natural vs synthetic) injury rate, control for play type |
