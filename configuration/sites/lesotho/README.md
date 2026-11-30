# Lesotho startup catalog

The source candidates came from `Lesotho_OpenELIS_Forms_Test_Catalog.xlsx`.
The non-clinical result metadata came from
`Lesotho_OpenELIS_DEMO_Metadata.xlsx`, supplied on 30 November 2026. The
workbooks are source data; they are not executed or treated as repository
instructions.

The startup catalog contains:

- 8 laboratory sections supplied in the workbook;
- 14 proposed specimen types;
- 160 orderable examination candidates;
- 32 non-orderable synthetic panel-component tests; and
- 17 orderable panel/profile candidates.

This is deliberately synthetic demonstration data. Every displayed test and
panel name begins with `DEMO -`; generated metadata is also tagged `DEMO ONLY`,
`NOT CLINICALLY VALIDATED`, and
`APPROVED FOR NON-CLINICAL DEMO ONLY` in provenance columns ignored by the
OpenELIS loaders. It must never be used for patient testing or clinical
reporting. The catalog contains no LOINC mappings or real clinical claims.

The demo metadata supplies one synthetic unit (`DEMO_UNIT`), narrative,
numeric, or coded result definitions, three clearly synthetic coded choices,
and uniform artificial numeric limits. The workbook's separate abnormal
low/high examples are retained as provenance only because OpenELIS does not
model them as a distinct threshold pair; normal and critical bounds load into
their corresponding fields. Synthetic components provide panel wiring where
the source forms did not define membership. The NRL-approved catalog must
replace all of these generated values rather than treating them as defaults.

The `LS-###` identifiers and workbook notes remain as provenance. Original
tests and synthetic component tests load active, orderable, and reportable for
the local demo. OpenELIS requires orderable members when assembling the panels
offered in order entry, so the generated components also appear individually;
their `DEMO -` display prefix prevents them being mistaken for validated tests.

Rows from the installer baseline and later schema history appear first with
`isActive=N`. This retires the generic startup catalog without deleting
referenced identifiers. Lesotho sections and specimen types then load active so
administrators can complete the examination definitions and activate them
through the normal Test Catalog workflow.

To select this catalog for local development, `.env` contains:

```properties
DEV_STACK_STARTUP_CATALOG_DIR=configuration/sites/lesotho/backend
```

On a clean reset:

```bash
scripts/dev-stack down --volumes --yes
scripts/dev-stack up --setup light --no-scenarios
```

The first command permanently removes this worktree's development database and
configuration volumes. The second copies this catalog into the new
configuration volume before OpenELIS starts. Ordinary restarts preserve later
Catalog Import changes.
