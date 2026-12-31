// Overpass QL Query: Kerala Airport & Aerodrome Infrastructure
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["aeroway"="aerodrome"]{{FILTER}};
  nwr["aeroway"="terminal"]{{FILTER}};
);
out body center meta;
