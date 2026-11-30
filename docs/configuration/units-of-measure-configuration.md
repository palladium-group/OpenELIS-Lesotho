# Units of measure configuration

Units referenced by a `tests` catalog can be created or updated through the
`units-of-measure` configuration domain. Files load before tests.

```csv
name,description,code,ucumCode
mg/dL,Milligrams per deciliter,MGDL,mg/dL
```

`name` is required, identifies an existing unit on reload, and is limited to 20
characters. `description` is limited to 60 characters; `code` and `ucumCode`
are each limited to 50. Blank optional cells preserve existing values. A
non-standard unit should leave `ucumCode` blank rather than claim a UCUM
mapping.

Place files under:

```text
configuration/backend/units-of-measure/
```

Site catalogs may use the corresponding domain directory in their selected
startup catalog.
