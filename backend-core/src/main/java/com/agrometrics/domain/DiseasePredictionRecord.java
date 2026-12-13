package com.agrometrics.domain;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "disease_prediction_records")
public class DiseasePredictionRecord {
    @Id @GeneratedValue(strategy = GenerationType.UUID) private UUID id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "farm_plot_id", nullable = false) private FarmPlot farmPlot;
    @NotNull @Column(nullable = false) private Instant predictedAt;
    @NotNull @DecimalMin("0") @DecimalMax("100") private Double severityPct;
    @NotNull @Min(0) @Max(3) private Integer riskClass;
    @NotNull private Double velocity;
    @NotNull @DecimalMin("0") @DecimalMax("1") private Double confidence;
    protected DiseasePredictionRecord() {}
    public DiseasePredictionRecord(FarmPlot p, Instant t, Double severity, Integer risk, Double velocity, Double confidence){farmPlot=p;predictedAt=t;severityPct=severity;riskClass=risk;this.velocity=velocity;this.confidence=confidence;}
    public UUID getId(){return id;} public FarmPlot getFarmPlot(){return farmPlot;} public Instant getPredictedAt(){return predictedAt;} public Double getSeverityPct(){return severityPct;} public Integer getRiskClass(){return riskClass;} public Double getVelocity(){return velocity;} public Double getConfidence(){return confidence;}
}

