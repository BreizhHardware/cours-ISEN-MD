# Quel est le nom du cinéma New Yorkais qui se trouve à moins de 40 mètres d'une station de métro ?

```JSON
{
  "version": 0.6,
  "generator": "Overpass API 0.7.62.4 2390de5a",
  "osm3s": {
    "timestamp_osm_base": "2026-12-14T08:28:05Z",
    "copyright": "The data included in this document is from www.openstreetmap.org. The data is made available under ODbL."
  },
  "elements": [

{
  "type": "node",
  "id": 6912090035,
  "lat": 40.7182171,
  "lon": -73.9879129,
  "tags": {
    "addr:city": "New York",
    "addr:housenumber": "129",
    "addr:postcode": "10002",
    "addr:state": "NY",
    "addr:street": "Delancey Street",
    "alt_name": "Essex 14",
    "amenity": "cinema",
    "brand": "Regal Cinemas",
    "brand:short": "Regal",
    "brand:wikidata": "Q835638",
    "name": "Regal Essex 14 & RPX",
    "phone": "+1-212-475-5768",
    "screen": "14",
    "short_name": "Regal",
    "wikidata": "Q78915206"
  }
}

  ]
}
```

Request:

```Overpass
[out:json][timeout:180][bbox:40.49,-74.27,40.92,-73.68];
nwr["amenity"="cinema"]->.c;
(
  nwr["railway"="station"]["station"="subway"];
  nwr["railway"="station"]["subway"="yes"];
)->.m;
nwr.c(around.m:40);
out center tags;
```
# Quels sont les noms des restaurants Japonais à San Francisco qui se trouvent à moins de 500 mètres d'un parc national ?

```JSON
{
  "version": 0.6,
  "generator": "Overpass API 0.7.62.4 2390de5a",
  "osm3s": {
    "timestamp_osm_base": "2026-12-14T08:29:05Z",
    "copyright": "The data included in this document is from www.openstreetmap.org. The data is made available under ODbL."
  },
  "elements": [

{
  "type": "node",
  "id": 416683850,
  "lat": 37.7999380,
  "lon": -122.4422747,
  "tags": {
    "addr:city": "San Francisco",
    "addr:housenumber": "2365",
    "addr:state": "CA",
    "addr:street": "Chestnut Street",
    "amenity": "restaurant",
    "cuisine": "sushi",
    "name": "Asa Sushi",
    "opening_hours": "Mo-Th 11:30-14:30,17:30-22:00;Fr 11:30-14:30,17:30-23:00;Sa 14:30-15:00,17:30-23:00",
    "phone": "+1 415-345-8263",
    "website": "http://www.asasushisf.com/"
  }
},
{
  "type": "node",
  "id": 4613888434,
  "lat": 37.8013811,
  "lon": -122.4251735,
  "tags": {
    "addr:housenumber": "1424",
    "addr:street": "Lombard Street",
    "amenity": "restaurant",
    "check_date": "2026-01-06",
    "check_date:opening_hours": "2026-01-06",
    "cuisine": "japanese",
    "name": "Kui Shin Bo 2",
    "opening_hours": "Mo-Fr 11:30-14:00"
  }
},
{
  "type": "node",
  "id": 4755628606,
  "lat": 37.7851035,
  "lon": -122.4648670,
  "tags": {
    "amenity": "restaurant",
    "check_date": "2022-09-18",
    "cuisine": "japanese",
    "diet:vegan": "yes",
    "diet:vegetarian": "yes",
    "name": "Mizutani",
    "opening_hours": "16:30-21:30",
    "payment:mastercard": "yes",
    "payment:visa": "yes",
    "wheelchair": "yes"
  }
},
{
  "type": "node",
  "id": 6983779170,
  "lat": 37.7838735,
  "lon": -122.4827392,
  "tags": {
    "addr:housenumber": "200",
    "addr:street": "23rd Avenue",
    "amenity": "restaurant",
    "cuisine": "japanese",
    "name": "Little Sushi Bar",
    "phone": "+1 415 682 4418"
  }
},
{
  "type": "node",
  "id": 9852445285,
  "lat": 37.8009712,
  "lon": -122.4254695,
  "tags": {
    "addr:city": "San Francisco",
    "addr:housenumber": "1449",
    "addr:postcode": "94123",
    "addr:state": "CA",
    "addr:street": "Lombard Street",
    "amenity": "restaurant",
    "capacity": "49",
    "check_date": "2023-03-24",
    "contact:facebook": "torrakuramen",
    "contact:instagram": "torrakuramen",
    "cuisine": "ramen;japanese",
    "diet:vegan": "yes",
    "diet:vegetarian": "yes",
    "drink:beer": "yes",
    "drink:sake": "yes",
    "email": "torrakuramen2@gmail.com",
    "indoor_seating": "yes",
    "name": "Torraku Ramen",
    "opening_hours": "Tu-Th,Su 11:00-15:00,17:00-20:00; Fr,Sa 11:00-15:00,17:00-21:00",
    "opening_hours:url": "https://torrakuramen.com/",
    "outdoor_seating": "yes",
    "payment:credit_cards": "yes",
    "phone": "+1 415 9363641",
    "website": "https://torrakuramen.com/",
    "website:menu": "https://torrakuramen2.square.site/",
    "wheelchair": "yes"
  }
},
{
  "type": "node",
  "id": 9877596415,
  "lat": 37.8074974,
  "lon": -122.4197651,
  "tags": {
    "addr:city": "San Francisco",
    "addr:housenumber": "461",
    "addr:postcode": "94109",
    "addr:state": "CA",
    "addr:street": "Jefferson Street",
    "amenity": "restaurant",
    "check_date": "2023-12-16",
    "cuisine": "sushi",
    "indoor_seating": "yes",
    "name": "Flying Ninja",
    "opening_hours": "Mo-Th,Su 11:00-21:00; Fr-Sa 11:00-22:00",
    "outdoor_seating": "yes",
    "phone": "+1 415 2926255",
    "website": "https://www.flyingninjasf.com/"
  }
},
{
  "type": "node",
  "id": 9957755619,
  "lat": 37.8003815,
  "lon": -122.4330658,
  "tags": {
    "addr:housenumber": "1910",
    "addr:postcode": "94123",
    "addr:street": "Lombard Street",
    "amenity": "restaurant",
    "cuisine": "japanese",
    "name": "Zushi Puzzle",
    "phone": "+1 415-931-9319",
    "website": "https://www.zushipuzzle.com/"
  }
},
{
  "type": "node",
  "id": 11254215583,
  "lat": 37.8061543,
  "lon": -122.4206293,
  "tags": {
    "addr:housenumber": "2721",
    "addr:street": "Hyde Street",
    "amenity": "restaurant",
    "check_date": "2023-10-10",
    "cuisine": "sushi",
    "name": "Grandeho’s Kamekyo"
  }
}

  ]
}
```

```Overpass
[out:json][timeout:180][bbox:37.69,-122.52,37.84,-122.35];
(
  nwr["boundary"="national_park"];
  nwr["boundary"="protected_area"]["operator"~"National Park Service",i];
  nwr["boundary"="protected_area"]["protection_title"~"National (Park|Recreation|Historical)",i];
  nwr["leisure"="park"]["operator"~"National Park Service",i];
  nwr["name"~"National (Park|Recreation Area|Historical Park)|Presidio",i]["boundary"];
)->.parks;
nwr["amenity"="restaurant"]["cuisine"~"japanese|sushi|ramen|izakaya|udon|yakitori|tempura",i](around.parks:500);
out center tags;
```

# Quelle est l'adresse de la banque la plus proche d'un café appelé "Yo Home Oriental Lifestyle" dans le centre de Londres ?

```JSON
{
  "version": 0.6,
  "generator": "Overpass API 0.7.62.4 2390de5a",
  "osm3s": {
    "timestamp_osm_base": "2026-12-14T08:40:20Z",
    "copyright": "The data included in this document is from www.openstreetmap.org. The data is made available under ODbL."
  },
  "elements": [

{
  "type": "way",
  "id": 750447448,
  "center": {
    "lat": 51.5229360,
    "lon": -0.1362653
  },
  "tags": {
    "addr:city": "London",
    "addr:housenumber": "164-167",
    "addr:street": "Tottenham Court Road",
    "amenity": "bank",
    "atm": "yes",
    "brand": "Santander",
    "brand:wikidata": "Q7420065",
    "check_date": "2026-07-09",
    "drive_through": "no",
    "level": "0",
    "name": "Santander",
    "payment:american_express": "yes",
    "payment:contactless": "yes",
    "payment:credit_cards": "yes",
    "payment:debit_cards": "yes",
    "wheelchair": "yes"
  }
}

  ]
}
```

```Overpass
[out:json][timeout:120][bbox:51.28,-0.51,51.70,0.33];
nwr["name"~"Yo Home",i]["amenity"="cafe"]->.cafe;

nwr["amenity"="bank"](around.cafe:100)->.r100;
nwr["amenity"="bank"](around.cafe:200)->.r200;
nwr["amenity"="bank"](around.cafe:300)->.r300;
nwr["amenity"="bank"](around.cafe:500)->.r500;
nwr["amenity"="bank"](around.cafe:1000)->.r1000;

if (r100.count(nwr) > 0) {
  .r100 out center tags;
} else {
  if (r200.count(nwr) > 0) {
    .r200 out center tags;
  } else {
    if (r300.count(nwr) > 0) {
      .r300 out center tags;
    } else {
      if (r500.count(nwr) > 0) {
        .r500 out center tags;
      } else {
        .r1000 out center tags;
      }
    }
  }
}
```
