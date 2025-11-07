WITH
    HistoricoMandante AS
        (SELECT
            *,
            CASE
                WHEN matches.ano < 2023 THEN NULL
                WHEN matches.mandante = empilhada.mandante AND empilhada.mandante_half <> empilhada.mandante_full THEN 1
                WHEN matches.mandante = empilhada.visitante AND empilhada.visitante_half <> empilhada.visitante_full THEN 1
                ELSE 0
            END AS atividade_segundo_tempo,
            CASE
                WHEN matches.mandante = empilhada.mandante AND empilhada.y = 3 THEN 1
                WHEN matches.mandante = empilhada.visitante AND empilhada.y = 1 THEN 1
                ELSE 0
            END AS vitoria,
            CASE
                WHEN empilhada.y = 2 THEN 1
                ELSE 0
            END AS empate,
            CASE
                WHEN matches.mandante = empilhada.mandante AND empilhada.y = 1 THEN 1
                WHEN matches.mandante = empilhada.visitante AND empilhada.y = 3 THEN 1
                ELSE 0
            END AS derrota,
            ROW_NUMBER() OVER
                (PARTITION BY
                    matches.ID
                ORDER BY
                    empilhada.ID DESC) AS ordem_registro
        FROM matches
        LEFT OUTER JOIN empilhada
        ON
            matches.ID > empilhada.ID
            AND
            matches.mandante = empilhada.time
            AND
            matches.ano = empilhada.ano
        ),

    Elegiveis3Mandante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoMandante
        WHERE
            ordem_registro <= 3
        GROUP BY
            ID
        ),

    Elegiveis6Mandante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoMandante
        WHERE
            ordem_registro <= 6
        GROUP BY
            ID
        ),

    Elegiveis9Mandante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoMandante
        WHERE
            ordem_registro <= 9
        GROUP BY
            ID
        ),

    VariaveisMandante AS
        (SELECT
            matches.*,
            CASE
                WHEN Elegiveis3Mandante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Mandante.vitorias / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta3_mandante,
            CASE
                WHEN Elegiveis3Mandante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Mandante.empates / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta3_mandante,
            CASE
                WHEN Elegiveis3Mandante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Mandante.derrotas / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta3_mandante,
            CASE
                WHEN Elegiveis6Mandante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Mandante.vitorias / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta6_mandante,
            CASE
                WHEN Elegiveis6Mandante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Mandante.empates / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta6_mandante,
            CASE
                WHEN Elegiveis6Mandante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Mandante.derrotas / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta6_mandante,
            CASE
                WHEN Elegiveis9Mandante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Mandante.vitorias / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta9_mandante,
            CASE
                WHEN Elegiveis9Mandante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Mandante.empates / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta9_mandante,
            CASE
                WHEN Elegiveis9Mandante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Mandante.derrotas / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta9_mandante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis3Mandante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Mandante.atividade_segundo_tempo / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta3_mandante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis6Mandante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Mandante.atividade_segundo_tempo / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta6_mandante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis9Mandante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Mandante.atividade_segundo_tempo / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta9_mandante
        FROM matches
        LEFT OUTER JOIN Elegiveis3Mandante
        ON
            matches.ID = Elegiveis3Mandante.ID
        LEFT OUTER JOIN Elegiveis6Mandante
        ON
            matches.ID = Elegiveis6Mandante.ID
        LEFT OUTER JOIN Elegiveis9Mandante
        ON
            matches.ID = Elegiveis9Mandante.ID
        ),

    HistoricoVisitante AS
        (SELECT
            *,
            CASE
                WHEN matches.ano < 2023 THEN NULL
                WHEN matches.visitante = empilhada.mandante AND empilhada.mandante_half <> empilhada.mandante_full THEN 1
                WHEN matches.visitante = empilhada.visitante AND empilhada.visitante_half <> empilhada.visitante_full THEN 1
                ELSE 0
            END AS atividade_segundo_tempo,
            CASE
                WHEN matches.visitante = empilhada.mandante AND empilhada.y = 3 THEN 1
                WHEN matches.visitante = empilhada.visitante AND empilhada.y = 1 THEN 1
                ELSE 0
            END AS vitoria,
            CASE
                WHEN empilhada.y = 2 THEN 1
                ELSE 0
            END AS empate,
            CASE
                WHEN matches.visitante = empilhada.mandante AND empilhada.y = 1 THEN 1
                WHEN matches.visitante = empilhada.visitante AND empilhada.y = 3 THEN 1
                ELSE 0
            END AS derrota,
            ROW_NUMBER() OVER
                (PARTITION BY
                    matches.ID
                ORDER BY
                    empilhada.ID DESC) AS ordem_registro
        FROM matches
        LEFT OUTER JOIN empilhada
        ON
            matches.ID > empilhada.ID
            AND
            matches.visitante = empilhada.time
            AND
            matches.ano = empilhada.ano
        ),

    Elegiveis3Visitante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoVisitante
        WHERE
            ordem_registro <= 3
        GROUP BY
            ID
        ),

    Elegiveis6Visitante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoVisitante
        WHERE
            ordem_registro <= 6
        GROUP BY
            ID
        ),

    Elegiveis9Visitante AS
        (SELECT
            ID,
            COUNT(ID) AS lag_max,
            SUM(vitoria) AS vitorias,
            SUM(empate) AS empates,
            SUM(derrota) AS derrotas,
            SUM(atividade_segundo_tempo) AS atividade_segundo_tempo
        FROM HistoricoVisitante
        WHERE
            ordem_registro <= 9
        GROUP BY
            ID
        ),

    VariaveisVisitante AS
        (SELECT
            matches.*,
            CASE
                WHEN Elegiveis3Visitante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Visitante.vitorias / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta3_visitante,
            CASE
                WHEN Elegiveis3Visitante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Visitante.empates / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta3_visitante,
            CASE
                WHEN Elegiveis3Visitante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Visitante.derrotas / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta3_visitante,
            CASE
                WHEN Elegiveis6Visitante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Visitante.vitorias / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta6_visitante,
            CASE
                WHEN Elegiveis6Visitante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Visitante.empates / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta6_visitante,
            CASE
                WHEN Elegiveis6Visitante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Visitante.derrotas / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta6_visitante,
            CASE
                WHEN Elegiveis9Visitante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Visitante.vitorias / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_win_delta9_visitante,
            CASE
                WHEN Elegiveis9Visitante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Visitante.empates / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_draw_delta9_visitante,
            CASE
                WHEN Elegiveis9Visitante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Visitante.derrotas / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_loss_delta9_visitante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis3Visitante.lag_max = 3 THEN ROUND(CAST(Elegiveis3Visitante.atividade_segundo_tempo / 3.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta3_visitante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis6Visitante.lag_max = 6 THEN ROUND(CAST(Elegiveis6Visitante.atividade_segundo_tempo / 6.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta6_visitante,
            CASE
                WHEN matches.ano >= 2023 AND Elegiveis9Visitante.lag_max = 9 THEN ROUND(CAST(Elegiveis9Visitante.atividade_segundo_tempo / 9.0 AS DECIMAL(13,2)), 2)
                ELSE NULL
            END AS prop_ativ_seg_tempo_delta9_visitante
        FROM matches
        LEFT OUTER JOIN Elegiveis3Visitante
        ON
            matches.ID = Elegiveis3Visitante.ID
        LEFT OUTER JOIN Elegiveis6Visitante
        ON
            matches.ID = Elegiveis6Visitante.ID
        LEFT OUTER JOIN Elegiveis9Visitante
        ON
            matches.ID = Elegiveis9Visitante.ID
        ),

    ConfrontosDiretos AS
        (SELECT
            M1.*,
            CASE
                WHEN M2.mandante_full > M2.visitante_full AND M2.mandante = M1.mandante THEN 1
                WHEN M2.mandante_full < M2.visitante_full AND M2.visitante = M1.mandante THEN 1
                ELSE 0
            END AS vitoria_mandante,
            CASE
                WHEN M2.mandante_full > M2.visitante_full AND M2.mandante = M1.visitante THEN 1
                WHEN M2.mandante_full < M2.visitante_full AND M2.visitante = M1.visitante THEN 1
                ELSE 0
            END AS vitoria_visitante,
            CASE
                WHEN M2.mandante_full = M2.visitante_full THEN 1
                ELSE 0
            END AS empate,
            ROW_NUMBER() OVER
                (PARTITION BY
                    M1.ID
                ORDER BY
                    M2.ID DESC) AS ordem_conf_direto
        FROM matches M1
        INNER JOIN matches M2
        ON
            M1.ID > M2.ID
            AND
            (
                (M1.mandante = M2.mandante
                AND
                M1.visitante = M2.visitante)
                OR
                (M1.mandante = M2.visitante
                AND
                M1.visitante = M2.mandante)
            )
        ),

    ConfrontosDiretosHistoricos AS
        (SELECT
            ID,
            SUM(vitoria_mandante) AS vitorias_mandante,
            SUM(vitoria_visitante) AS vitorias_visitante,
            SUM(empate) AS empates,
            COUNT(1) AS confrontos_historicos
        FROM ConfrontosDiretos
        WHERE
            ordem_conf_direto > 1
        GROUP BY
            ID
        ),

    ConfrontosDiretosImediatos AS
        (SELECT
            ID,
            vitoria_mandante,
            vitoria_visitante,
            empate
        FROM ConfrontosDiretos
        WHERE
            ordem_conf_direto = 1
        ),

    Train AS
        (SELECT
            matches.*,
            VariaveisMandante.prop_win_delta3_mandante,
            VariaveisMandante.prop_draw_delta3_mandante,
            VariaveisMandante.prop_loss_delta3_mandante,
            VariaveisMandante.prop_win_delta6_mandante,
            VariaveisMandante.prop_draw_delta6_mandante,
            VariaveisMandante.prop_loss_delta6_mandante,
            VariaveisMandante.prop_win_delta9_mandante,
            VariaveisMandante.prop_draw_delta9_mandante,
            VariaveisMandante.prop_loss_delta9_mandante,
            VariaveisMandante.prop_ativ_seg_tempo_delta3_mandante,
            VariaveisMandante.prop_ativ_seg_tempo_delta6_mandante,
            VariaveisMandante.prop_ativ_seg_tempo_delta9_mandante,
            VariaveisVisitante.prop_win_delta3_visitante,
            VariaveisVisitante.prop_draw_delta3_visitante,
            VariaveisVisitante.prop_loss_delta3_visitante,
            VariaveisVisitante.prop_win_delta6_visitante,
            VariaveisVisitante.prop_draw_delta6_visitante,
            VariaveisVisitante.prop_loss_delta6_visitante,
            VariaveisVisitante.prop_win_delta9_visitante,
            VariaveisVisitante.prop_draw_delta9_visitante,
            VariaveisVisitante.prop_loss_delta9_visitante,
            VariaveisVisitante.prop_ativ_seg_tempo_delta3_visitante,
            VariaveisVisitante.prop_ativ_seg_tempo_delta6_visitante,
            VariaveisVisitante.prop_ativ_seg_tempo_delta9_visitante,
            CASE
                WHEN ConfrontosDiretosHistoricos.ID IS NOT NULL THEN ROUND(CAST(ConfrontosDiretosHistoricos.vitorias_mandante AS DOUBLE) / CAST(ConfrontosDiretosHistoricos.confrontos_historicos AS DOUBLE), 3)
                ELSE NULL
            END AS prop_win_mandante_conf_hist_ever,
            CASE
                WHEN ConfrontosDiretosHistoricos.ID IS NOT NULL THEN ROUND(CAST(ConfrontosDiretosHistoricos.empates AS DOUBLE) / CAST(ConfrontosDiretosHistoricos.confrontos_historicos AS DOUBLE), 3)
                ELSE NULL
            END AS prop_empate_conf_hist_ever,
            CASE
                WHEN ConfrontosDiretosHistoricos.ID IS NOT NULL THEN ROUND(CAST(ConfrontosDiretosHistoricos.vitorias_visitante AS DOUBLE) / CAST(ConfrontosDiretosHistoricos.confrontos_historicos AS DOUBLE), 3)
                ELSE NULL
            END AS prop_win_visitante_conf_hist_ever,
            ConfrontosDiretosImediatos.vitoria_mandante AS mandante_win_last_conf,
            ConfrontosDiretosImediatos.empate AS draw_last_conf,
            ConfrontosDiretosImediatos.vitoria_visitante AS visitante_win_last_conf
        FROM matches
        LEFT OUTER JOIN VariaveisMandante
        ON
            matches.ID = VariaveisMandante.ID
        LEFT OUTER JOIN VariaveisVisitante
        ON
            matches.ID = VariaveisVisitante.ID
        LEFT OUTER JOIN ConfrontosDiretosHistoricos
        ON
            matches.ID = ConfrontosDiretosHistoricos.ID
        LEFT OUTER JOIN ConfrontosDiretosImediatos
        ON
            matches.ID = ConfrontosDiretosImediatos.ID
        )
        
SELECT
    *
FROM Train
ORDER BY
    ID ASC
    