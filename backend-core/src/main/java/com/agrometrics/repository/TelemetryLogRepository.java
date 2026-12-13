package com.agrometrics.repository;
import com.agrometrics.domain.TelemetryLog;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface TelemetryLogRepository extends JpaRepository<TelemetryLog, UUID> {}

