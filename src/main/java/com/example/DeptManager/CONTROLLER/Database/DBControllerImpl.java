package com.example.DeptManager.CONTROLLER.Database;

import com.example.DeptManager.ENTITY.Server.ServerReponse;
import com.example.DeptManager.SERVICE.DatabaseResetService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DBControllerImpl implements DBControllerInt{
    @Autowired private DatabaseResetService databaseResetService;

    @Override
    public ResponseEntity<ServerReponse> resetDatabase() {
        this.databaseResetService.resetDatabase();
        return ResponseEntity.ok(
                new ServerReponse(
                        "Base de donnee reintislisee avec succes",
                        true
                )
        );
    }
}
