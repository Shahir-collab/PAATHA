// Overpass QL Query: Kerala Parking & Multimodal Interchange Stop Areas
[out:json][timeout:{{TIMEOUT}}];
{{AREA_INIT}}
(
  nwr["amenity"="parking"]["park_ride"="yes"]{{FILTER}};
  nwr["amenity"="parking"]["access"!="private"]["capacity"]{{FILTER}};
  rel["public_transport"="stop_area"]{{FILTER}};
);
out body center meta;
