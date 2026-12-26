#!/bin/bash
# Prüft alle Module als ES-Module (node --check allein übersieht Fehler)
cd "$(dirname "$0")/../.."; r=0; for f in js/*.js; do [ $f = js/ctworker.js ] && continue; node --input-type=module --check < $f || { echo "FEHL $f"; r=1; }; done; [ $r = 0 ] && echo "Syntax ok"; exit $r
