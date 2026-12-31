// Overpass QL Query: Kerala Ferry & Water Transport Infrastructure
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["amenity"="ferry_terminal"]{{FILTER}};
  nwr["public_transport"="station"]["ferry"="yes"]{{FILTER}};
  nwr["public_transport"="platform"]["ferry"="yes"]{{FILTER}};
  rel["route"="ferry"]{{FILTER}};
);
out body center meta;
