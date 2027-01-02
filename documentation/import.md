# Import procedure

Some fields of the TSV files are purposely not imported in the database as their content can be retrieved from other fields.

## Automated annotations

* ``automated_annotations.tsv``

| Chemical ID                                                | Chemical Name | Chemical in Text | Variation ID | Variation Name | Variation Type | Variation in Text | Gene IDs                                                | Gene Symbols                                                   | Gene in Text | Literature ID | PMID     | Literature Title | Publication Year | Journal  | Sentence | Source   |
|------------------------------------------------------------|---------------|------------------|--------------|----------------|----------------|-------------------|---------------------------------------------------------|----------------------------------------------------------------|--------------|---------------|----------|------------------|------------------|----------|----------|----------|
| ⚠️ imported but no foreign key on chemicals table as noisy | imported      | imported         | imported     | imported       | imported       | imported          | ⚠️ imported but no foreign key on genes table as noisy  | ⚠️ imported but not split as not in the same order as gene IDs | imported     | imported      | imported | imported         | imported         | imported | imported | imported |

## Chemicals

* ``chemicals.tsv``

| PharmGKB Accession Id | Name     | Generic Names | Trade Names | Brand Mixtures | Type     | Cross-references | SMILES   | InChI    | Dosing Guideline | External Vocabulary | Clinical Annotation Count | Variant Annotation Count | Pathway Count | VIP Count | Dosing Guideline Sources | Top Clinical Annotation Level | Top FDA Label Testing Level | Top Any Drug Label Testing Level | Label Has Dosing Info | RxNorm Identifiers | ATC Identifiers | PubChem Compound Identifiers | Top CPIC Pairs Level | FDA Label has Prescribing Info | In FDA PGx Association Sections |
|-----------------------|----------|---------------|-------------|----------------|----------|------------------|----------|----------|------------------|---------------------|---------------------------|--------------------------|---------------|-----------|--------------------------|-------------------------------|-----------------------------|----------------------------------|-----------------------|--------------------|-----------------|------------------------------|----------------------|--------------------------------|---------------------------------|
| imported              | imported | imported      | imported    | imported       | imported | imported         | imported | imported | imported         | imported            | imported                  | imported                 | imported      | imported  | imported                 | imported                      | imported                    | imported                         | imported              | 🛑 skipped         | 🛑 skipped      | 🛑 skipped                   | imported             | imported                       | imported                        |

Skipped fields can be retrieved from the ``cross-references`` or ``external vocabulary`` fields.
``n/a`` values of ``VIP Count``, and empty values of ``Label Has Dosing Info`` and ``FDA Label has Prescribing Info`` 
are imported as ``NULL``.

## Summary Annotations

* ``summary_annotations.tsv``

| Summary Annotation ID | Variant/Haplotypes | Gene     | Level of Evidence | Level Override | Level Modifiers | Score    | Phenotype Category | PMID Count | Evidence Count | Drug(s)  | Phenotype(s) | Latest History Date (YYYY-MM-DD) | URL      | Specialty Population |
|-----------------------|--------------------|----------|-------------------|----------------|-----------------|----------|--------------------|------------|----------------|----------|--------------|----------------------------------|----------|----------------------|
| imported              | imported           | imported | imported          | imported       | imported        | imported | imported           | imported   | imported       | imported | imported     | imported                         | imported | imported             |

* ``summary_ann_alleles.tsv``

| Summary Annotation ID | Genotype/Allele | Annotation Text | Allele Function |
|-----------------------|-----------------|-----------------|-----------------|
| imported              | imported        | imported        | imported        |

* ``summary_ann_evidence.tsv``

| Summary Annotation ID | Evidence ID | Evidence Type | Evidence URL | PMID     | Summary  | Score    |
|-----------------------|-------------|---------------|--------------|----------|----------|----------|
| imported              | imported    | imported      | imported     | imported | imported | imported |

* ``summary_ann_history.tsv``

| Summary Annotation ID | Date (YYYY-MM-DD) | Type     | Comment  |
|-----------------------|-------------------|----------|----------|
| imported              | imported          | imported | imported |

## Clinical Variants

* ``clinicalVariants.tsv``

| variant  | gene     | type     | level of evidence | chemicals | phenotypes |
|----------|----------|----------|-------------------|-----------|------------|
| imported | imported | imported | imported          | imported  | imported   |

## Drug Labels

* ``drugLabels.tsv``

| PharmGKB ID | Name     | Source   | Biomarker Flag | Testing Level | Has Prescribing Info | Has Dosing Info | Has Alternate Drug | Has Other Prescribing Guidance | Cancer Genome | Prescribing | Chemicals | Genes    | Variants/Haplotypes | Latest History Date (YYYY-MM-DD) |
|-------------|----------|----------|----------------|---------------|----------------------|-----------------|--------------------|--------------------------------|---------------|-------------|-----------|----------|---------------------|----------------------------------|
| imported    | imported | imported | imported       | imported      | imported             | imported        | imported           | imported                       | imported      | imported    | imported  | imported | imported            | imported                         |

* ``drugLabels.byGene.tsv``

| Gene ID  | Gene Symbol | Label IDs | Label Names |
|----------|-------------|-----------|-------------|
| imported | 🛑 skipped  | imported  | 🛑 skipped  |

* Gene symbol can be retrieved from the ``genes`` table
* Label names can be retrieved from the ``drug_labels`` table

## Drugs

* ``drugs.tsv``

| PharmGKB Accession Id | Name     | Generic Names | Trade Names | Brand Mixtures | Type     | Cross-references | SMILES   | InChI    | Dosing Guideline | External Vocabulary | Clinical Annotation Count | Variant Annotation Count | Pathway Count | VIP Count | Dosing Guideline Sources | Top Clinical Annotation Level | Top FDA Label Testing Level | Top Any Drug Label Testing Level | Label Has Dosing Info | RxNorm Identifiers | ATC Identifiers | PubChem Compound Identifiers | Top CPIC Pairs Level | FDA Label has Prescribing Info | In FDA PGx Association Sections |
|-----------------------|----------|---------------|-------------|----------------|----------|------------------|----------|----------|------------------|---------------------|---------------------------|--------------------------|---------------|-----------|--------------------------|-------------------------------|-----------------------------|----------------------------------|-----------------------|--------------------|-----------------|------------------------------|----------------------|--------------------------------|---------------------------------|
| imported              | imported | imported      | imported    | imported       | imported | imported         | imported | imported | imported         | imported            | imported                  | imported                 | imported      | imported  | imported                 | imported                      | imported                    | imported                         | imported              | 🛑 skipped         | 🛑 skipped      | 🛑 skipped                   | imported             | imported                       | imported                        |

Skipped fields can be retrieved from the ``cross-references`` or ``external vocabulary`` fields.
``n/a`` values of ``VIP Count``, and empty values of ``Label Has Dosing Info`` and ``FDA Label has Prescribing Info`` 
are imported as ``NULL``.

## Genes

* ``genes.tsv``

| PharmGKB Accession Id | NCBI Gene ID | HGNC ID    | Ensembl Id | Name     | Symbol   | Alternate Names | Alternate Symbols | Is VIP   | Has Variant Annotation | Cross-references | Has CPIC Dosing Guideline | Chromosome | Chromosomal Start - GRCh37 | Chromosomal Stop - GRCh37 | Chromosomal Start - GRCh38 | Chromosomal Stop - GRCh38 |
|-----------------------|--------------|------------|------------|----------|----------|-----------------|-------------------|----------|------------------------|------------------|---------------------------|------------|----------------------------|---------------------------|----------------------------|---------------------------|
| imported              | 🛑 skipped   | 🛑 skipped | 🛑 skipped | imported | imported | imported        | imported          | imported | imported               | imported         | imported                  | imported   | imported                   | imported                  | imported                   | imported                  |

Skipped fields can be retrieved from the ``cross-references`` field.

## Occurrences

* ``occurrences.tsv``

| Source Type | Source ID | Source Name | Object Type | Object ID | Object Name |
|-------------|-----------|-------------|-------------|-----------|-------------|
| imported    | imported  | imported    | imported    | imported  | imported    |

## Phenotypes

* ``phenotypes.tsv``

| PharmGKB Accession Id | Name     | Alternate Names | Cross-references | External Vocabulary |
|-----------------------|----------|-----------------|------------------|---------------------|
| imported              | imported | imported        | imported         | imported            |

## Relationships

* ``relationships.tsv``

| Entity1_id | Entity1_name | Entity1_type | Entity2_id | Entity2_name | Entity2_type | Evidence | Association | PK       | PD       | PMIDs    |
|------------|--------------|--------------|------------|--------------|--------------|----------|-------------|----------|----------|----------|
| imported   | imported     | imported     | imported   | imported     | imported     | imported | imported    | imported | imported | imported |

## Variant Annotations

* ``var_pheno_ann.tsv``

| Variant Annotation ID | Variant/Haplotypes | Gene     | Drug(s)  | PMID     | Phenotype Category | Significance | Notes    | Sentence | Alleles  | Specialty Population | Metabolizer types | isPlural | Is/Is Not associated | Direction of effect | Side effect/efficacy/other | Phenotype | Multiple phenotypes And/or | When treated with/exposed to/when assayed with | Multiple drugs And/or | Population types | Population Phenotypes or diseases | Multiple phenotypes or diseases And/or | Comparison Allele(s) or Genotype(s) | Comparison Metabolizer types |
|-----------------------|--------------------|----------|----------|----------|--------------------|--------------|----------|----------|----------|----------------------|-------------------|----------|----------------------|---------------------|----------------------------|-----------|----------------------------|------------------------------------------------|-----------------------|------------------|-----------------------------------|----------------------------------------|-------------------------------------|------------------------------|
| imported              | imported           | imported | imported | imported | imported           | imported     | imported | imported | imported | imported             | imported          | imported | imported             | imported            | imported                   | imported  | imported                   | imported                                       | imported              | imported         | imported                          | imported                               | imported                            | imported                     |

* ``var_drug_ann.tsv``

| Variant Annotation ID | Variant/Haplotypes | Gene     | Drug(s)  | PMID     | Phenotype Category | Significance | Notes    | Sentence | Alleles  | Specialty Population | Metabolizer types | isPlural | Is/Is Not associated | Direction of effect | PD/PK terms | Multiple drugs And/or | Population types | Population Phenotypes or diseases | Multiple phenotypes or diseases And/or | Comparison Allele(s) or Genotype(s) | Comparison Metabolizer types |
|-----------------------|--------------------|----------|----------|----------|--------------------|--------------|----------|----------|----------|----------------------|-------------------|----------|----------------------|---------------------|-------------|-----------------------|------------------|-----------------------------------|----------------------------------------|-------------------------------------|------------------------------|
| imported              | imported           | imported | imported | imported | imported           | imported     | imported | imported | imported | imported             | imported          | imported | imported             | imported            | imported    | imported              | imported         | imported                          | imported                               | imported                            | imported                     |

* ``var_fa_ann.tsv``

| Variant Annotation ID | Variant/Haplotypes | Gene     | Drug(s)  | PMID     | Phenotype Category | Significance | Notes    | Sentence | Alleles  | Specialty Population | Assay type | Metabolizer types | isPlural | Is/Is Not associated | Direction of effect | Functional terms | Gene/gene product | When treated with/exposed to/when assayed with | Multiple drugs And/or | Cell type | Comparison Allele(s) or Genotype(s) | Comparison Metabolizer types |
|-----------------------|--------------------|----------|----------|----------|--------------------|--------------|----------|----------|----------|----------------------|------------|-------------------|----------|----------------------|---------------------|------------------|-------------------|------------------------------------------------|-----------------------|-----------|-------------------------------------|------------------------------|
| imported              | imported           | imported | imported | imported | imported           | imported     | imported | imported | imported | imported             | imported   | imported          | imported | imported             | imported            | imported         | imported          | imported                                       | imported              | imported  | imported                            | imported                     |

* ``study_parameters.tsv``

| Study Parameters ID | Variant Annotation ID | Study Type | Study Cases | Study Controls | Characteristics | Characteristics Type | Frequency In Cases | Allele Of Frequency In Cases | Frequency In Controls | Allele Of Frequency In Controls | P Value  | Ratio Stat Type | Ratio Stat | Confidence Interval Start | Confidence Interval Stop | Biogeographical Groups |
|---------------------|-----------------------|------------|-------------|----------------|-----------------|----------------------|--------------------|------------------------------|-----------------------|---------------------------------|----------|-----------------|------------|---------------------------|--------------------------|------------------------|
| imported            | imported              | imported   | imported    | imported       | imported        | imported             | imported           | imported                     | imported              | imported                        | imported | imported        | imported   | imported                  | imported                 | imported               |

## Variants

* ``variants.tsv``

| Variant ID | Variant Name | Gene IDs | Gene Symbols | Location | Variant Annotation count | Clinical Annotation count | Level 1/2 Clinical Annotation count | Guideline Annotation count | Label Annotation count | Synonyms |
|------------|--------------|----------|--------------|----------|--------------------------|---------------------------|-------------------------------------|----------------------------|------------------------|----------|
| imported   | imported     | imported | 🛑 skipped   | imported | imported                 | imported                  | imported                            | imported                   | imported               | imported |

* Gene symbols can be retrieved from the ``genes`` table

## Database schema

The schema of the output database is depicted in [db-schema.png](db-schema.png) and below:
![db-schema.png](db-schema.png)