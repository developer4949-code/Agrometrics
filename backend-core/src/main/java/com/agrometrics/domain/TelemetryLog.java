package com.agrometrics.domain;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "telemetry_logs", indexes = @Index(name = "idx_telemetry_plot_time", columnList = "farm_plot_id,recorded_at"))
public class TelemetryLog {
    @Id @GeneratedValue(strategy = GenerationType.UUID) private UUID id;
    @ManyToOne(fetch = FetchType.LAZY, optional = false) @JoinColumn(name = "farm_plot_id", nullable = false) private FarmPlot farmPlot;
    @NotNull @Column(nullable = false) private Instant recordedAt;
    @NotNull @DecimalMin("-10") @DecimalMax("60") private Double temperatureC;
    @NotNull @DecimalMin("0") @DecimalMax("100") private Double relativeHumidityPct;
    @NotNull @DecimalMin("0") @DecimalMax("100") private Double soilMoisturePct;
    @NotNull @DecimalMin("0") @DecimalMax("24") private Double leafWetnessHours;
    protected TelemetryLog() {}
    public TelemetryLog(FarmPlot p, Instant t, Double temp, Double rh, Double soil, Double wet){farmPlot=p;recordedAt=t;temperatureC=temp;relativeHumidityPct=rh;soilMoisturePct=soil;leafWetnessHours=wet;}
    public UUID getId(){return id;} public FarmPlot getFarmPlot(){return farmPlot;} public Instant getRecordedAt(){return recordedAt;} public Double getTemperatureC(){return temperatureC;} public Double getRelativeHumidityPct(){return relativeHumidityPct;} public Double getSoilMoisturePct(){return soilMoisturePct;} public Double getLeafWetnessHours(){return leafWetnessHours;}
}

