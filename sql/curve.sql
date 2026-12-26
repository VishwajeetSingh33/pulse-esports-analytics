CREATE TEMP TABLE audience AS
WITH deltas AS (
 SELECT fixture,arrival AS m,1 AS change FROM s
 UNION ALL SELECT fixture,departure,-1 FROM s
), grid AS (SELECT DISTINCT fixture,generate_series(0,59) AS m FROM sessions)
SELECT fixture,m,sum(coalesce(net,0)) OVER(PARTITION BY fixture ORDER BY m)::int AS ccv
FROM grid LEFT JOIN (SELECT fixture,m,sum(change) net FROM deltas GROUP BY 1,2) d USING(fixture,m);
