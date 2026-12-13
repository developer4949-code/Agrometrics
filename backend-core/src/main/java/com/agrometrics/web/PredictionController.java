package com.agrometrics.web;

import com.agrometrics.domain.DiseasePredictionRecord;
import com.agrometrics.domain.FarmPlot;
import com.agrometrics.repository.DiseasePredictionRecordRepository;
import com.agrometrics.repository.FarmPlotRepository;
import com.agrometrics.service.PrescriptiveService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.time.Instant;
import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/v1")
public class PredictionController {
    private final FarmPlotRepository plots;
    private final DiseasePredictionRecordRepository predictions;
    private final PrescriptiveService prescriptiveService;

    public PredictionController(FarmPlotRepository plots, DiseasePredictionRecordRepository predictions, PrescriptiveService prescriptiveService) {
        this.plots = plots; this.predictions = predictions; this.prescriptiveService = prescriptiveService;
    }

    @PostMapping("/predict/manual")
    public PredictionResponse predictManual(@Valid @RequestBody ManualPredictionRequest request) {
        FarmPlot plot = plots.findById(request.plotId()).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Farm plot not found"));
        DiseasePredictionRecord record = predictions.save(new DiseasePredictionRecord(plot, Instant.now(), request.severityPct(), request.riskClass(), request.velocity(), request.confidence()));
        return response(record);
    }

    @GetMapping("/history")
    public List<PredictionResponse> history() {
        return predictions.findAll().stream().map(this::response).toList();
    }

    private PredictionResponse response(DiseasePredictionRecord record) {
        var advisory = prescriptiveService.advise(record.getRiskClass(), record.getSeverityPct(), record.getVelocity());
        return new PredictionResponse(record.getId(), record.getFarmPlot().getId(), record.getPredictedAt(), record.getSeverityPct(), record.getRiskClass(), record.getVelocity(), record.getConfidence(), advisory);
    }

    public record ManualPredictionRequest(@NotNull UUID plotId, @NotNull @DecimalMin("0") @DecimalMax("100") Double severityPct, @NotNull @Min(0) @Max(3) Integer riskClass, @NotNull Double velocity, @NotNull @DecimalMin("0") @DecimalMax("1") Double confidence) {}
    public record PredictionResponse(UUID id, UUID plotId, Instant predictedAt, Double severityPct, Integer riskClass, Double velocity, Double confidence, PrescriptiveService.Advisory advisory) {}
}

