-- 1) Core product metrics by agent
SELECT agent_id,
       COUNT(*) AS tasks,
       ROUND(AVG(completed),4) AS completion_rate,
       ROUND(1.0*SUM(is_correct)/NULLIF(SUM(completed),0),4) AS accuracy,
       ROUND(AVG(latency_s),2) AS avg_latency_s,
       ROUND(SUM(cost_usd)/NULLIF(SUM(is_correct),0),5) AS cost_per_correct_task,
       ROUND(AVG(csat),2) AS avg_csat
FROM fact_task GROUP BY agent_id;

-- 2) Weekly accuracy with week-over-week change (CTE + window function)
WITH w AS (
  SELECT agent_id, week, 1.0*SUM(is_correct)/SUM(completed) AS accuracy
  FROM fact_task GROUP BY agent_id, week)
SELECT agent_id, week, ROUND(accuracy,4) AS accuracy,
       ROUND(accuracy - LAG(accuracy) OVER (PARTITION BY agent_id ORDER BY week),4) AS wow_change
FROM w ORDER BY agent_id, week;

-- 3) Top 10 users by tokens and their share of total spend
SELECT user_id, SUM(input_tokens+output_tokens) AS tokens,
       ROUND(SUM(cost_usd),3) AS cost_usd,
       ROUND(100.0*SUM(cost_usd)/(SELECT SUM(cost_usd) FROM fact_task),2) AS pct_of_spend
FROM fact_task GROUP BY user_id ORDER BY tokens DESC LIMIT 10;
