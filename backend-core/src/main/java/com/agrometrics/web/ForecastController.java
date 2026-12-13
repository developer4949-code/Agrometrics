package com.agrometrics.web;

import com.agrometrics.service.OpenMeteoService;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Validated
@RestController
@RequestMapping("/api/v1/predict")
public class ForecastController {
    private final OpenMeteoService openMeteoService;

    public ForecastController(OpenMeteoService openMeteoService) { this.openMeteoService = openMeteoService; }

    @GetMapping("/forecast")
    public OpenMeteoService.ForecastResult forecast(
            @RequestParam @DecimalMin("-90") @DecimalMax("90") double lat,
            @RequestParam @DecimalMin("-180") @DecimalMax("180") double lon,
            @RequestParam(defaultValue = "vegetative") String cropStage) {
        return openMeteoService.forecast(lat, lon, cropStage);
    }
}

