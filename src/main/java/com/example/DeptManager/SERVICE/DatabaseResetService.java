package com.example.DeptManager.SERVICE;

import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import jakarta.transaction.Transactional;
import org.springframework.stereotype.Service;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.Statement;
import java.util.List;

@Service
public class DatabaseResetService {

    @PersistenceContext
    private EntityManager entityManager;

    private final DataSource dataSource;

    public DatabaseResetService(DataSource dataSource) {
        this.dataSource = dataSource;
    }

    @Transactional
    public void resetDatabase() {
        // Désactiver les contraintes de clés étrangères
        entityManager.createNativeQuery("SET FOREIGN_KEY_CHECKS = 0").executeUpdate();

        // Récupérer toutes les tables
        List<String> tables = entityManager
                .createNativeQuery("SHOW TABLES")
                .getResultList();

        // Vider chaque table
        for (String table : tables) {
            entityManager.createNativeQuery("TRUNCATE TABLE `" + table + "`").executeUpdate();
        }

        // Réactiver les contraintes
        entityManager.createNativeQuery("SET FOREIGN_KEY_CHECKS = 1").executeUpdate();
    }
}