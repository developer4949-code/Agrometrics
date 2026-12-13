package com.agrometrics.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class OpenMeteoService {
    private final RestClient weatherClient;
    private final RestClient mlClient;
    private final ObjectMapper mapper;

    public OpenMeteoService(RestClient.Builder builder, ObjectMapper mapper,
                            @Value("${agrometrics.weather-url:https://api.open-meteo.com/v1/forecast}") String weatherUrl,
                            @Value("${agrometrics.ml-url:http://localhost:5000}") String mlUrl) {
        this.weatherClient = builder.baseUrl(weatherUrl).build();
        this.mlClient = builder.baseUrl(mlUrl).build();
        this.mapper = mapper;
    }

    public ForecastResult forecast(double latitude, double longitude, String cropStage) {
        String body = weatherClient.get().uri(uri -> uri.queryParam("latitude", latitude).queryParam("longitude", longitude)
                .queryParam("hourly", "temperature_2m,relative_humidity_2m,soil_moisture_0_to_7cm,leaf_wetness_probability")
                .queryParam("forecast_days", 7).queryParam("timezone", "UTC").build()).retrieve().body(String.class);
        try {
            JsonNode hourly = mapper.readTree(body).path("hourly");
            List<Map<String, Object>> history = new ArrayList<>();
            int count = hourly.path("time").size();
            for (int i = 0; i < count; i++) {
                Map<String, Object> point = new HashMap<>();
                point.put("timestamp", hourly.path("time").get(i).asText());
                point.put("temperature_c", hourly.path("temperature_2m").get(i).asDouble());
                point.put("relative_humidity_pct", hourly.path("relative_humidity_2m").get(i).asDouble());
                point.put("soil_moisture_pct", hourly.path("soil_moisture_0_to_7cm").get(i).asDouble() * 100.0);
                point.put("leaf_wetness_hours", hourly.path("leaf_wetness_probability").get(i).asDouble() * 0.24);
                history.add(point);
            }
            if (history.isEmpty()) throw new IllegalStateException("Open-Meteo returned no hourly telemetry");
            Map<String, Object> payload = new HashMap<>(history.get(history.size() - 1));
            payload.put("crop_stage", cropStage == null ? "vegetative" : cropStage);
            payload.put("telemetry_history", history);
            Map<?, ?> prediction = mlClient.post().uri("/predict").body(payload).retrieve().body(Map.class);
            return new ForecastResult(latitude, longitude, history.size(), prediction);
        } catch (Exception exception) {
            throw new IllegalStateException("Unable to transform forecast or call ML service", exception);
        }
    }

    public record ForecastResult(double latitude, double longitude, int hourlyObservations, Map<?, ?> prediction) {}
}

