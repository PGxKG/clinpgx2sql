# clinpgx2sql

Python scripts to transform [ClinPGx](https://www.clinpgx.org/) (formerly PharmGKB) TSV files into a SQLite database.
This is the first step in the construction of the [PGxKG](https://github.com/PGxKG) knowledge graph.

## ClinPGx version

These scripts are tailored for the 2026-03 version of ClinPGx.

These scripts do not import the following files:

* guidelineAnnotations
* pathways-biopax
* pathways-tsv
* pathways.json

## Dependencies

* Python 3.13
* sqlite3 (included in Python)

No other package is needed. If you do not have Python 3.13, you can create an environment with conda:

```bash
conda env create -f environment.yml
conda activate clinpgx2sql
```

## Data

The TSV files can be downloaded from the [ClinPGx website](https://www.clinpgx.org/downloads). With the example 
configuration file, each archive must be unzipped in its own folder in ``data/clinpgx-data/`` 
(e.g., ``chemicals.zip`` in ``data/clinpgx-data/chemicals/``).

ClinPGx data are available under the [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) license, which also 
applies to the output database if you share it. See the [ClinPGx data usage policy](https://www.clinpgx.org/page/dataUsagePolicy) 
and [how to cite ClinPGx](https://www.clinpgx.org/page/citingClinpgx).

## Execution (without Docker)

These scripts can be executed from the root of the repository with:

```bash
python src/main.py --basedir data --configuration data/conf.json.example --database data/clinpgx.db --logfile data/clinpgx2sql.log
```

where:
* ``--basedir`` is the base directory for the paths in the JSON configuration file
* ``--configuration`` is an input file containing the paths to all the TSV files from ClinPGx 
(see [data/conf.json.example](data/conf.json.example) for an example)
* ``--database`` is the output SQLite database built from the TSV files
* ``--logfile`` is the output logfile where errors occurring during the parsing of the TSV files will be written

## Execution (in Docker)

The Docker image is available in the [GitHub container registry](https://github.com/PGxKG/clinpgx2sql/pkgs/container/clinpgx2sql). 
It can be run with the provided Makefile, which downloads it if needed:

```bash
make run    # Runs the image on data/conf.json.example, and outputs data/clinpgx.db and data/clinpgx2sql.log
```

To use your own version of the code, build the image first with ``make build``.

The ``data`` subdirectory of the current directory is shared with the Docker container as ``/data``. It is expected that 
the JSON configuration file is in this directory. ``/data`` is the base directory for all paths in the JSON 
configuration file. The output database and the logfile will be stored in this directory.

## Tests

The tests can be executed from the root of the repository with ``make test`` (without Docker).

## Import procedure -- summary

The import procedure takes as input the TSV files from ClinPGx and builds a SQLite database whose schema is depicted in 
[documentation/db-schema.png](documentation/db-schema.png).
Some fields of the TSV files are purposely not imported in the database as their content can be retrieved from other fields.
See [documentation/import.md](documentation/import.md) for more details.

## Contributors

* [Pierre Monnin](https://pmonnin.github.io/) (Inria Researcher within the [Wimmics](https://team.inria.fr/wimmics/) team)
* [Adrien Coulet](https://heka.gitlabpages.inria.fr/team/members/coulet.html) (Inria Researcher within the [HeKA](https://heka.gitlabpages.inria.fr/) team)

## Previous contributors

* Patrice Ringot
* Graziella Husson
* Melvin Moreau

## Acknowledgments

PGxKG was originally supported by the *PractiKPharma* project (http://practikpharma.loria.fr/),
funded by the French National Research Agency (ANR) under grant ANR-15-CE23-0028.
It is now maintained by permanent members of the Inria [WIMMICS](https://team.inria.fr/wimmics/)
and [HeKA](https://team.inria.fr/heka/) teams.

[Pierre Monnin](https://pmonnin.github.io) is supported by the French government through the France 2030
investment plan managed by the National Research Agency (ANR), as part of the Initiative of Excellence
Université Côte d'Azur under reference number ANR-15-IDEX-01.
