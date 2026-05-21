package com.example.DeptManager.CONTROLLER.Database;

import com.example.DeptManager.ENTITY.Server.ServerReponse;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

@RequestMapping("/deptmanager/api/database/")
@CrossOrigin("*")
public interface DBControllerInt {
    @GetMapping("/reset")
    ResponseEntity<ServerReponse> resetDatabase();
}
