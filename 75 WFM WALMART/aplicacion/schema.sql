CREATE TABLE IF NOT EXISTS wfm_cortes (
 id CHAR(64) PRIMARY KEY,
 mes CHAR(7) NOT NULL,
 archivo VARCHAR(180) NOT NULL,
 operaciones JSON NOT NULL,
 cambios JSON NOT NULL,
 agentes SMALLINT UNSIGNED NULL,
 creado TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 INDEX por_mes (mes, creado)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS wfm_intervalos (
 corte CHAR(64) NOT NULL,
 operacion VARCHAR(100) NOT NULL,
 fecha DATE NOT NULL,
 hora CHAR(5) NOT NULL,
 contactos DOUBLE NOT NULL,
 programados DOUBLE NOT NULL,
 netos DOUBLE NOT NULL,
 necesarios DOUBLE NOT NULL,
 en_meta DOUBLE NULL,
 abandono DOUBLE NULL,
 prueba_h DOUBLE NOT NULL,
 solicitados DOUBLE NULL,
 conectados DOUBLE NULL,
 PRIMARY KEY(corte,operacion,fecha,hora),
 FOREIGN KEY(corte) REFERENCES wfm_cortes(id),
 CHECK (netos>=0 AND netos<=programados+0.000001 AND necesarios>=0 AND contactos>=0),
 CHECK (solicitados>=0 AND conectados>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS wfm_detalle (
 corte CHAR(64) NOT NULL,
 operacion VARCHAR(100) NOT NULL,
 fecha DATE NOT NULL,
 hora CHAR(5) NOT NULL,
 lunch_min DOUBLE NOT NULL,
 break_min DOUBLE NOT NULL,
 completo DOUBLE NOT NULL,
 PRIMARY KEY(corte,operacion,fecha,hora),
 FOREIGN KEY(corte,operacion,fecha,hora) REFERENCES wfm_intervalos(corte,operacion,fecha,hora)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;

CREATE TABLE IF NOT EXISTS wfm_capturas (
 id BIGINT AUTO_INCREMENT PRIMARY KEY,
 corte CHAR(64) NOT NULL,
 archivo VARCHAR(180) NOT NULL,
 cantidad INT NOT NULL,
 creado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(corte) REFERENCES wfm_cortes(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
