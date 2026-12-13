package com.agrometrics.repository;
import com.agrometrics.domain.DiseasePredictionRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface DiseasePredictionRecordRepository extends JpaRepository<DiseasePredictionRecord, UUID> {}

