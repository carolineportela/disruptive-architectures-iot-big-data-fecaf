-- =============================================================
-- views.sql
-- Três views SQL para análise dos dados de temperatura IoT
-- Execute após a inserção dos dados via ingest.py
-- =============================================================

-- ─────────────────────────────────────────────────────────────
-- VIEW 1: Média de temperatura por dispositivo e localização
-- Propósito: Comparar o comportamento térmico de cada sensor,
-- separando leituras internas (In) e externas (Out). Permite
-- identificar quais dispositivos registram temperaturas mais
-- elevadas ou discrepantes.
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW avg_temp_por_dispositivo AS
SELECT
    device_id,
    out_in,
    ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp,
    COUNT(*)                             AS total_leituras
FROM temperature_readings
GROUP BY device_id, out_in
ORDER BY avg_temp DESC;


-- ─────────────────────────────────────────────────────────────
-- VIEW 2: Leituras e temperatura média por hora do dia
-- Propósito: Detectar padrões circadianos — horários de pico
-- de atividade dos sensores e variação de temperatura ao longo
-- das 24 horas. Útil para otimizar coletas e alertas.
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW leituras_por_hora AS
SELECT
    EXTRACT(HOUR FROM noted_date)::INT  AS hora,
    COUNT(*)                            AS contagem,
    ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp
FROM temperature_readings
WHERE noted_date IS NOT NULL
GROUP BY hora
ORDER BY hora;


-- ─────────────────────────────────────────────────────────────
-- VIEW 3: Temperaturas máximas, mínimas e médias por dia
-- Propósito: Série temporal diária para identificar tendências,
-- sazonalidade e anomalias (dias com variação extrema entre
-- máxima e mínima podem indicar falhas de sensor ou eventos
-- climáticos relevantes).
-- ─────────────────────────────────────────────────────────────
CREATE OR REPLACE VIEW temp_max_min_por_dia AS
SELECT
    noted_date::DATE                    AS data,
    ROUND(MAX(temperature)::NUMERIC, 2) AS temp_max,
    ROUND(MIN(temperature)::NUMERIC, 2) AS temp_min,
    ROUND(AVG(temperature)::NUMERIC, 2) AS temp_media
FROM temperature_readings
WHERE noted_date IS NOT NULL
GROUP BY noted_date::DATE
ORDER BY data;
