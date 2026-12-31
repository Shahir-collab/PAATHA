// Overpass QL Query: Kerala Railway Infrastructure
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["railway"="station"]{{FILTER}};
  nwr["railway"="halt"]{{FILTER}};
  nwr["railway"="tram_stop"]{{FILTER}};
  nwr["railway"="platform"]{{FILTER}};
  nwr["public_transport"="station"]["train"="yes"]{{FILTER}};
);
out body center meta;
