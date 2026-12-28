#!/bin/sh
# Build Synthea at the pinned commit and generate three population shards. Usage: 00_synthea.sh WORKDIR
set -e; W="$1"; mkdir -p "$W"; cd "$W"
[ -d synthea ] || git clone https://github.com/synthetichealth/synthea.git
cd synthea; git checkout -q 42693e94610b43d4e959ab3e10be95d5a28cf8c6; ./gradlew --no-daemon uberJar; J="$PWD/build/libs/synthea-with-dependencies.jar"; cd ..
for i in 1 2 3; do java -Xmx3g -jar "$J" -p 3500 -s 2026$i -cs 99$i -r 20260101 -e 20260101 --exporter.fhir.export=false --exporter.hospital.fhir.export=false --exporter.practitioner.fhir.export=false --exporter.csv.export=true --exporter.csv.included_files=patients.csv,encounters.csv,conditions.csv,observations.csv,medications.csv,procedures.csv --exporter.years_of_history=0 --exporter.baseDirectory="$W/o$i" Massachusetts & done; wait
