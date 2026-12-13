package com.agrometrics.service;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

class PrescriptiveServiceTest {
    @Test void criticalRiskRequestsContainment() {
        var advisory = new PrescriptiveService().advise(3, 85.0, 2.0);
        assertEquals("CRITICAL", advisory.level());
        assertEquals(4, advisory.actions().size());
    }
}

