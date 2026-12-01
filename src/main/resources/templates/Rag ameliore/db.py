import mysql.connector
from mysql.connector import pooling
from config import DB_CONFIG

_pool = pooling.MySQLConnectionPool(
    pool_name="rag_pool",
    pool_size=5,
    **DB_CONFIG
)

def get_connection():
    return _pool.get_connection()

def init_db():
    """
    Crée la table `documentrag` si elle n'existe pas.
    Attributs : nom, departement_id, url, statut_vector, date_upload.
    Aucun conflit avec la table `document` gérée par Java.
    """
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documentrag (
            id               INT AUTO_INCREMENT PRIMARY KEY,
            nom              VARCHAR(255)  NOT NULL,
            url              VARCHAR(500)  NOT NULL,
            departement_id   INT           NOT NULL,
            date_upload      DATETIME      DEFAULT CURRENT_TIMESTAMP,
            statut_vector    ENUM('pending','done','error') DEFAULT 'pending',
            CONSTRAINT fk_documentrag_departement
                FOREIGN KEY (departement_id)
                REFERENCES departement(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print("[DB] Table `documentrag` vérifiée / créée.")