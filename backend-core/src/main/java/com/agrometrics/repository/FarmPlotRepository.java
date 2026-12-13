package com.agrometrics.repository;
import com.agrometrics.domain.FarmPlot;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.UUID;
public interface FarmPlotRepository extends JpaRepository<FarmPlot, UUID> {}

