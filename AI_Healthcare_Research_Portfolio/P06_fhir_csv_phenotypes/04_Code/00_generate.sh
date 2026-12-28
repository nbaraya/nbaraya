#!/bin/sh
# Usage: 00_generate.sh SYNTHEA_JAR WORKDIR. Jar built at commit 42693e94610b43d4e959ab3e10be95d5a28cf8c6.
set -e
for z in UTC America/New_York; do o="$2/$(basename $z)"; mkdir -p "$o"
( cd "$2" && nice java -Xmx3g -Duser.timezone=$z -jar "$1" -p 500 -s 60601 -cs 606 -r 20260101 -e 20260101 --generate.thread_pool_size=1 --exporter.fhir.export=true --exporter.fhir.bulk_data=true --exporter.fhir.included_resources=Patient,Encounter,Condition,Observation,MedicationRequest,Medication --exporter.hospital.fhir.export=false --exporter.practitioner.fhir.export=false --exporter.csv.export=true --exporter.csv.included_files=patients.csv,encounters.csv,conditions.csv,observations.csv,medications.csv --exporter.years_of_history=0 --exporter.baseDirectory="$o" Massachusetts > "$o/log" 2>&1 )
done
