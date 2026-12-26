-- 01 Overall reach
SELECT count(*) sessions,count(distinct viewer) reach,round(avg(mins),2) minutes,round(100*avg(finished),2) completion FROM s;
-- 02 Peak across non-overlapping matches
SELECT * FROM audience ORDER BY ccv DESC,fixture,m LIMIT 1;
-- 03 Minute curves
SELECT * FROM audience ORDER BY fixture,m;
-- 04 Tournament comparison
SELECT cup,count(distinct viewer) reach,sum(mins) minutes,round(avg(mins),2) mean_watch,round(100*avg(finished),2) completion FROM s GROUP BY cup ORDER BY minutes DESC;
-- 05 Stage comparison
SELECT stage,count(*) sessions,round(avg(mins),2) minutes,round(100*avg(finished),2) completion,round(100.0*sum(lost)/sum(eligible),2) loss FROM s GROUP BY stage ORDER BY loss DESC;
-- 06 Match scorecard
SELECT fixture,cup,game,stage,count(*) sessions,sum(mins) minutes,sum(finished) finishes,sum(eligible) eligible,sum(lost) lost,sum(stalled) stalls,sum(chats) chats,sum(impression) impressions,sum(clicked) clicks,max(peak) peak
FROM s JOIN (SELECT fixture,max(ccv) peak FROM audience GROUP BY fixture) p USING(fixture) GROUP BY 1,2,3,4 ORDER BY fixture;
-- 07 Worst three-minute losses
SELECT fixture, sum(lost) exits, round(100.0*sum(lost)/sum(eligible),2) loss FROM s GROUP BY fixture ORDER BY loss DESC LIMIT 3;
-- 08 Semifinal comparison by playback state
SELECT stalled,count(*) exposed,sum(lost) exits,round(100*avg(lost),2) loss FROM s WHERE stage='Semifinal' AND eligible=1 GROUP BY stalled ORDER BY stalled;
-- 09 Stall incidence by device
SELECT device,sum(eligible) eligible,round(100.0*sum(stalled)/sum(eligible),2) incidence FROM s GROUP BY device ORDER BY incidence DESC;
-- 10 Game chat density
SELECT game,round(60.0*sum(chats)/sum(mins),2) per_hour FROM s GROUP BY game ORDER BY per_hour DESC;
-- 11 Supported team chat density
SELECT team,round(60.0*sum(chats)/sum(mins),2) per_hour FROM s GROUP BY team ORDER BY per_hour DESC;
-- 12 Creative response
SELECT creative,sum(impression) impressions,sum(clicked) clicks,round(100.0*sum(clicked)/sum(impression),2) ctr,round(100*avg((departure=21)::int),2) next_exit FROM s WHERE impression=1 GROUP BY creative ORDER BY ctr DESC;
-- 13 Original audience retention
SELECT stage,m,round(100*avg((departure>m)::int),2) retained FROM s CROSS JOIN generate_series(0,59,5) m WHERE arrival=0 GROUP BY 1,2 ORDER BY 1,2;
-- 14 Largest single-minute net drops
WITH diff AS (SELECT *,lag(ccv) OVER(PARTITION BY fixture ORDER BY m)-ccv decline FROM audience)
SELECT * FROM diff WHERE decline>0 ORDER BY decline DESC,fixture,m LIMIT 10;
-- 15 Repeat attendance
SELECT visits,count(*) viewers FROM (SELECT viewer,count(*) visits FROM s GROUP BY viewer) t GROUP BY visits ORDER BY visits;
-- 16 Late arrivals
SELECT arrival>=15 late,round(avg(mins),2) minutes,round(100*avg(finished),2) completion FROM s GROUP BY 1 ORDER BY 1;
-- 17 Watch time distribution
SELECT stage,percentile_cont(ARRAY[0.25,0.5,0.75]) WITHIN GROUP(ORDER BY mins) quartiles FROM s GROUP BY stage ORDER BY stage;
-- 18 Ad performance by device
SELECT device,creative,sum(impression) impressions,round(100.0*sum(clicked)/sum(impression),2) ctr FROM s GROUP BY 1,2 ORDER BY 1,2;
-- 19 Dashboard breakdown
SELECT fixture,team,creative,device,sum(mins) minutes,sum(chats) chats,sum(impression) impressions,sum(clicked) clicks,sum(eligible) eligible,sum(stalled) stalls,sum(lost) lost FROM s GROUP BY 1,2,3,4 ORDER BY 1,2,3,4;
-- 20 Opening cohort by fixture
SELECT fixture,m,count(*) starters,sum((departure>m)::int) retained FROM s CROSS JOIN generate_series(0,59) m WHERE arrival=0 GROUP BY 1,2 ORDER BY 1,2;
