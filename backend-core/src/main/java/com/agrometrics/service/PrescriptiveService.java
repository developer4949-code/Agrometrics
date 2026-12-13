package com.agrometrics.service;

import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class PrescriptiveService {
    public Advisory advise(Integer riskClass, Double severityPct, Double velocity) {
        if (riskClass == null || severityPct == null || velocity == null) {
            throw new IllegalArgumentException("riskClass, severityPct, and velocity are required");
        }
        if (riskClass < 0 || riskClass > 3 || severityPct < 0 || severityPct > 100) {
            throw new IllegalArgumentException("riskClass must be 0-3 and severityPct must be 0-100");
        }
        return switch (riskClass) {
            case 0 -> new Advisory("LOW", "Routine monitoring", List.of("Maintain field sanitation", "Inspect representative plants twice weekly"));
            case 1 -> new Advisory("MODERATE", "Increase scouting and reduce leaf wetness", List.of("Improve drainage and canopy airflow", "Apply Bacillus subtilis bio-control where approved", "Reassess in 48 hours"));
            case 2 -> new Advisory("HIGH", "Initiate targeted treatment", List.of("Isolate affected rows", "Apply a locally approved triazole or azoxystrobin product", "Avoid overhead irrigation", "Reassess within 24 hours"));
            default -> new Advisory("CRITICAL", "Emergency containment", List.of("Isolate the plot immediately", "Contact the agronomist or extension officer", "Use only locally registered emergency fungicide measures", "Log a follow-up inspection within 12 hours"));
        };
    }

    public record Advisory(String level, String summary, List<String> actions) {}
}

