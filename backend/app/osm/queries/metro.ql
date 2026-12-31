// Overpass QL Query: Kerala Metro & Urban Rail Infrastructure
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["railway"="subway_entrance"]{{FILTER}};
  nwr["railway"="station"]["station"="subway"]{{FILTER}};
  nwr["station"="subway"]{{FILTER}};
  nwr["public_transport"="station"]["subway"="yes"]{{FILTER}};
);
out body center meta;
