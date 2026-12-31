// Overpass QL Query: Kerala Taxi & Autorickshaw Stands
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["amenity"="taxi"]{{FILTER}};
  nwr["amenity"="rickshaw"]{{FILTER}};
);
out body center meta;
