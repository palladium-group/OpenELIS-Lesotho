package org.openelisglobal.unitofmeasure.service;

import static org.junit.Assert.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.MockitoJUnitRunner;
import org.openelisglobal.unitofmeasure.valueholder.UnitOfMeasure;

@RunWith(MockitoJUnitRunner.class)
public class UnitOfMeasureConfigurationHandlerTest {

    @Mock
    private UnitOfMeasureService unitOfMeasureService;

    @InjectMocks
    private UnitOfMeasureConfigurationHandler handler;

    @Test
    public void createsUnitFromCatalogRow() throws Exception {
        when(unitOfMeasureService.getUnitOfMeasureByName(any(UnitOfMeasure.class))).thenReturn(null);
        when(unitOfMeasureService.insert(any(UnitOfMeasure.class))).thenReturn("900");

        load("name,description,code,ucumCode\nDEMO_UNIT,Non-clinical demonstration unit,DEMO,\n");

        ArgumentCaptor<UnitOfMeasure> saved = ArgumentCaptor.forClass(UnitOfMeasure.class);
        verify(unitOfMeasureService).insert(saved.capture());
        assertEquals("DEMO_UNIT", saved.getValue().getUnitOfMeasureName());
        assertEquals("Non-clinical demonstration unit", saved.getValue().getDescription());
        assertEquals("DEMO", saved.getValue().getCode());
        assertEquals("SUMMARY file=units.csv domain=units-of-measure created=1 updated=0 skipped=0",
                handler.getLastSummary().toLine());
    }

    @Test
    public void reloadUpdatesOnlyNonBlankOptionalValues() throws Exception {
        UnitOfMeasure existing = new UnitOfMeasure();
        existing.setId("900");
        existing.setUnitOfMeasureName("DEMO_UNIT");
        existing.setDescription("Keep this description");
        when(unitOfMeasureService.getUnitOfMeasureByName(any(UnitOfMeasure.class))).thenReturn(existing);

        load("name,description,code,ucumCode\nDEMO_UNIT,,DEMO,\n");

        verify(unitOfMeasureService).update(existing);
        assertEquals("Keep this description", existing.getDescription());
        assertEquals("DEMO", existing.getCode());
        assertEquals("SUMMARY file=units.csv domain=units-of-measure created=0 updated=1 skipped=0",
                handler.getLastSummary().toLine());
    }

    @Test
    public void rejectsNamesThatCannotFitTheDatabaseColumn() throws Exception {
        load("name,description,code,ucumCode\nTHIS_NAME_IS_OVER_TWENTY_CHARS,Demo,,\n");

        verify(unitOfMeasureService, never()).insert(any(UnitOfMeasure.class));
        verify(unitOfMeasureService, never()).update(any(UnitOfMeasure.class));
        assertEquals("SUMMARY file=units.csv domain=units-of-measure created=0 updated=0 skipped=1",
                handler.getLastSummary().toLine());
    }

    private void load(String csv) throws Exception {
        handler.processConfiguration(new ByteArrayInputStream(csv.getBytes(StandardCharsets.UTF_8)), "units.csv");
    }
}
