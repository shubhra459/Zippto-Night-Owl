-- Q1 Clean delivered orders, all weeks
SELECT COUNT(*) AS delivered FROM orders;
-- Q2 Net GMV in INR
SELECT city, ROUND(SUM(net_gmv),2) AS net_gmv_inr FROM post GROUP BY city ORDER BY SUM(net_gmv) DESC;
-- Q3 Night share
SELECT ROUND(100.0*AVG(band='Night'),4) AS night_pct FROM post;
-- Q4 AOV
SELECT band, ROUND(AVG(gmv),2) AS aov_inr FROM post GROUP BY band;
-- Q5 On time
SELECT band, ROUND(100.0*AVG(delivered_minutes<=promised_minutes),4) AS on_time_pct FROM post GROUP BY band;
-- Q6 Full contribution per order
SELECT band, ROUND((SUM(variable)-CASE WHEN band='Night' THEN (SELECT SUM(fixed) FROM grid) ELSE 0 END)/COUNT(*),4) AS cm_inr FROM post GROUP BY band;
-- Q7 Lowest city night margin
WITH cost AS (SELECT city,SUM(fixed) AS bill FROM grid GROUP BY city)
SELECT city, ROUND((SUM(variable)-MAX(bill))/COUNT(*),4) AS cm_inr FROM post JOIN cost USING(city) WHERE band='Night' GROUP BY city ORDER BY cm_inr LIMIT 1;
-- Q8 Night repeat
WITH buyers AS (SELECT customer_id, COUNT(*) AS n FROM post WHERE band='Night' GROUP BY customer_id)
SELECT COUNT(*) AS buyers, SUM(n>=2) AS repeaters, ROUND(100.0*AVG(n>=2),4) AS repeat_pct FROM buyers;
-- Q9 Refunded share of GMV
SELECT band, ROUND(100.0*SUM(refund)/SUM(gmv),4) AS refund_pct FROM post GROUP BY band;
-- Q10 Duplicate rows removed
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates FROM raw;
-- Q11 Raw UTC timestamps
SELECT COUNT(*) AS utc_rows FROM raw WHERE source_system='legacy_pos';
-- Q12 Night orders per assigned customer and relative lift
WITH by_arm AS (
 SELECT experiment_group, COUNT(p.order_id)*1.0/COUNT(DISTINCT u.customer_id) AS freq
 FROM users u LEFT JOIN post p ON p.customer_id=u.customer_id AND p.band='Night' GROUP BY experiment_group
), rates AS (SELECT MAX(CASE WHEN experiment_group='free_delivery' THEN freq END) AS f, MAX(CASE WHEN experiment_group='control' THEN freq END) AS c FROM by_arm)
SELECT ROUND(f,6) AS free, ROUND(c,6) AS control, ROUND(100*(f/c-1),4) AS lift_pct FROM rates;
