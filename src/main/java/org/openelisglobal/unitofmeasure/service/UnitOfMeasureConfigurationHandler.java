package org.openelisglobal.unitofmeasure.service;

import java.util.List;
import org.openelisglobal.configuration.service.AbstractCatalogCsvHandler;
import org.openelisglobal.configuration.service.CsvLoadSummary;
import org.openelisglobal.configuration.service.CsvRow;
import org.openelisglobal.configuration.service.LoadedRow;
import org.openelisglobal.configuration.service.RowTransactionRunner;
import org.openelisglobal.unitofmeasure.valueholder.UnitOfMeasure;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

/**
 * Loads units of measure before the tests catalog that references them.
 *
 * <p>Columns: {@code name,description,code,ucumCode}. {@code name} is the
 * stable identity and is required. Blank optional cells preserve an existing
 * unit's values, making a site catalog safe to reload after local editing.
 */
@Component
public class UnitOfMeasureConfigurationHandler extends AbstractCatalogCsvHandler {

    private static final int NAME_MAX_LENGTH = 20;
    private static final int DESCRIPTION_MAX_LENGTH = 60;
    private static final int CODE_MAX_LENGTH = 50;

    @Autowired
    private UnitOfMeasureService unitOfMeasureService;

    @Override
    public String getDomainName() {
        return "units-of-measure";
    }

    @Override
    public int getLoadOrder() {
        return 150;
    }

    @Override
    protected String[] requiredColumns() {
        return new String[] { "name" };
    }

    @Override
    protected void load(List<CsvRow> rows, RowTransactionRunner transaction, CsvLoadSummary summary,
            String fileName) {
        for (CsvRow row : rows) {
            LoadedRow<UnitOfMeasure> outcome;
            try {
                outcome = transaction.run(() -> loadRow(row));
            } catch (Exception e) {
                outcome = LoadedRow.skipped(CsvLoadSummary.reason(e));
            }
            summary.record(outcome, getClass().getSimpleName(), row.lineNumber());
        }
        unitOfMeasureService.refreshNames();
    }

    private LoadedRow<UnitOfMeasure> loadRow(CsvRow row) {
        String name = row.get("name");
        if (name.isEmpty()) {
            return LoadedRow.skipped("missing name");
        }
        requireLength("name", name, NAME_MAX_LENGTH);
        requireLength("description", row.get("description"), DESCRIPTION_MAX_LENGTH);
        requireLength("code", row.get("code"), CODE_MAX_LENGTH);
        requireLength("ucumCode", row.get("ucumCode"), CODE_MAX_LENGTH);

        UnitOfMeasure probe = new UnitOfMeasure();
        probe.setUnitOfMeasureName(name);
        UnitOfMeasure unit = unitOfMeasureService.getUnitOfMeasureByName(probe);
        boolean created = unit == null;
        if (created) {
            unit = new UnitOfMeasure();
            unit.setUnitOfMeasureName(name);
            unit.setDescription(row.isBlank("description") ? name : row.get("description"));
        } else if (!row.isBlank("description")) {
            unit.setDescription(row.get("description"));
        }
        if (!row.isBlank("code")) {
            unit.setCode(row.get("code"));
        }
        if (!row.isBlank("ucumCode")) {
            unit.setUcumCode(row.get("ucumCode"));
        }
        unit.setSysUserId(SYS_USER_ID);

        if (created) {
            unit.setId(unitOfMeasureService.insert(unit));
            return LoadedRow.created(unit);
        }
        unitOfMeasureService.update(unit);
        return LoadedRow.updated(unit);
    }

    private static void requireLength(String field, String value, int maximum) {
        if (value.length() > maximum) {
            throw new IllegalArgumentException(
                    field + " is longer than " + maximum + " characters: '" + value + "'");
        }
    }
}
