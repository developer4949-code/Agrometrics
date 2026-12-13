package com.agrometrics.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.web.client.RestClient;

import static org.junit.jupiter.api.Assertions.assertEquals;

class OpenMeteoServiceTest {
    @Test void forecastResultCarriesLocationAndObservationCount() {
        var result = new OpenMeteoService.ForecastResult(24.3, 91.4, 168, java.util.Map.of("risk_class", 1));
        assertEquals(168, result.hourlyObservations());
        assertEquals(24.3, result.latitude());
    }
}

