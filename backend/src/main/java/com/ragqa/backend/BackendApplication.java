package com.ragqa.backend;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

import java.util.TimeZone;

@SpringBootApplication
public class BackendApplication {
    public static void main(String[] args) {
        // Force JVM timezone to UTC *before* Spring boots, so pgjdbc never
        // sends "Asia/Calcutta" (which Postgres 16+ rejects).
        TimeZone.setDefault(TimeZone.getTimeZone("UTC"));
        SpringApplication.run(BackendApplication.class, args);
    }
}