package com.agrometrics.domain;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import java.util.UUID;

@Entity
@Table(name = "farm_plots")
public class FarmPlot {
    @Id @GeneratedValue(strategy = GenerationType.UUID) private UUID id;
    @NotBlank @Column(nullable = false) private String name;
    @NotBlank @Column(nullable = false) private String cropType;
    @NotNull @DecimalMin("-90") @DecimalMax("90") @Column(nullable = false) private Double latitude;
    @NotNull @DecimalMin("-180") @DecimalMax("180") @Column(nullable = false) private Double longitude;
    @NotNull @Positive @Column(nullable = false) private Double areaHectares;

    protected FarmPlot() {}
    public FarmPlot(String name, String cropType, Double latitude, Double longitude, Double areaHectares) { this.name=name; this.cropType=cropType; this.latitude=latitude; this.longitude=longitude; this.areaHectares=areaHectares; }
    public UUID getId(){return id;} public String getName(){return name;} public void setName(String v){name=v;} public String getCropType(){return cropType;} public void setCropType(String v){cropType=v;} public Double getLatitude(){return latitude;} public void setLatitude(Double v){latitude=v;} public Double getLongitude(){return longitude;} public void setLongitude(Double v){longitude=v;} public Double getAreaHectares(){return areaHectares;} public void setAreaHectares(Double v){areaHectares=v;}
}

