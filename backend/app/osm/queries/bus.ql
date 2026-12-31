// Overpass QL Query: Kerala Bus Infrastructure
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["highway"="bus_stop"]{{FILTER}};
  nwr["amenity"="bus_station"]{{FILTER}};
  nwr["public_transport"="platform"]["bus"="yes"]{{FILTER}};
  nwr["public_transport"="platform"][!"train"][!"subway"][!"tram"][!"ferry"]{{FILTER}};
  nwr["public_transport"="stop_position"]["bus"="yes"]{{FILTER}};
  nwr["public_transport"="station"]["bus"="yes"]{{FILTER}};
);
out body center meta;
