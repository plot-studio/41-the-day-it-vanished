"""Города для ночной Земли: широта, долгота, жители агломерации (млн), группа (по ней тянутся дороги).
Координаты по памяти с точностью ~0,1°; для кадра-пробы этого хватает, для ролика заменить снимком NASA Black Marble.
Свет на жителя разный: в США и Заливе ярче, в Африке и Индии тусклее (как на снимках NASA)."""

SVET = {'us': 1.0, 'ca': 1.0, 'mx': .65, 'kar': .5, 'sa': .55, 'br': .6, 'eu': .8, 'ru': .7, 'ua': .45, 'tr': .7, 'af': .55, 'nil': .7,
        'bv': .6, 'zal': 1.3, 'ir': .6, 'za': .22, 'kav': .55, 'atl': .7}

G = {
'us': """New York 40.71 -74.01 19.5; Chicago 41.88 -87.63 9.5; Dallas 32.78 -96.80 7.6; Houston 29.76 -95.37 7.1; Washington 38.90 -77.04 6.3;
Philadelphia 39.95 -75.17 6.2; Miami 25.76 -80.19 6.1; Atlanta 33.75 -84.39 6.1; Boston 42.36 -71.06 4.9; Phoenix 33.45 -112.07 4.9; Detroit 42.33 -83.05 4.4;
Minneapolis 44.98 -93.27 3.7; Tampa 27.95 -82.46 3.2; Denver 39.74 -104.99 3.0; St Louis 38.63 -90.20 2.8; Baltimore 39.29 -76.61 2.8; Charlotte 35.23 -80.84 2.7;
Orlando 28.54 -81.38 2.7; San Antonio 29.42 -98.49 2.6; Pittsburgh 40.44 -79.99 2.4; Austin 30.27 -97.74 2.4; Cincinnati 39.10 -84.51 2.3; Kansas City 39.10 -94.58 2.2;
Columbus 39.96 -83.00 2.1; Indianapolis 39.77 -86.16 2.1; Cleveland 41.50 -81.69 2.1; Nashville 36.16 -86.78 2.0; Virginia Beach 36.85 -75.98 1.8; Providence 41.82 -71.41 1.7;
Jacksonville 30.33 -81.66 1.6; Milwaukee 43.04 -87.91 1.6; Raleigh 35.78 -78.64 1.4; Oklahoma City 35.47 -97.52 1.4; Memphis 35.15 -90.05 1.3; Louisville 38.25 -85.76 1.3;
Richmond 37.54 -77.44 1.3; New Orleans 29.95 -90.07 1.3; Salt Lake City 40.76 -111.89 1.3; Hartford 41.77 -72.67 1.2; Buffalo 42.89 -78.88 1.1; Birmingham 33.52 -86.80 1.1;
Rochester 43.16 -77.61 1.1; Grand Rapids 42.96 -85.67 1.1; Tulsa 36.15 -95.99 1.0; Omaha 41.26 -95.94 .97; Greenville 34.85 -82.40 .93; Albuquerque 35.08 -106.65 .92;
Knoxville 35.96 -83.92 .9; El Paso 31.76 -106.49 .87; Albany 42.65 -73.75 .9; Charleston 32.78 -79.93 .8; Columbia 34.00 -81.03 .8; Dayton 39.76 -84.19 .8;
Des Moines 41.59 -93.62 .7; Little Rock 34.75 -92.29 .75; Wichita 37.69 -97.34 .65; Harrisburg 40.27 -76.88 .6; Syracuse 43.05 -76.15 .65; Toledo 41.65 -83.54 .6;
Akron 41.08 -81.52 .7; Baton Rouge 30.45 -91.19 .85; Jackson 32.30 -90.18 .6; Mobile 30.69 -88.04 .4; Pensacola 30.42 -87.22 .5; Savannah 32.08 -81.09 .4;
Chattanooga 35.05 -85.31 .55; Lexington 38.04 -84.50 .5; Madison 43.07 -89.40 .65; Springfield 37.21 -93.29 .45; Fargo 46.88 -96.79 .25; Sioux Falls 43.55 -96.73 .27;
Lincoln 40.81 -96.70 .34; Corpus Christi 27.80 -97.40 .45; Shreveport 32.52 -93.75 .4; Augusta 33.47 -81.97 .6; Allentown 40.60 -75.49 .85; Scranton 41.41 -75.66 .55;
Portland ME 43.66 -70.26 .55; Burlington 44.48 -73.21 .2; Bangor 44.80 -68.78 .15; Billings 45.78 -108.50 .18; Cheyenne 41.14 -104.82 .1; Rapid City 44.08 -103.23 .15;
Bismarck 46.81 -100.78 .13; Duluth 46.79 -92.10 .28; Green Bay 44.51 -88.01 .32; Peoria 40.69 -89.59 .4; Champaign 40.12 -88.24 .23; Evansville 37.97 -87.57 .3;
Fort Wayne 41.08 -85.14 .42; Lansing 42.73 -84.56 .55; Flint 43.01 -83.69 .4; Tallahassee 30.44 -84.28 .38; Gainesville 29.65 -82.32 .33; Fort Myers 26.64 -81.87 .8;
Montgomery 32.37 -86.30 .38; Huntsville 34.73 -86.59 .5; Asheville 35.60 -82.55 .45; Roanoke 37.27 -79.94 .3; Charleston WV 38.35 -81.63 .25; Amarillo 35.22 -101.83 .27;
Lubbock 33.58 -101.86 .32; Midland 31.99 -102.08 .3; Topeka 39.05 -95.68 .23; Tucson 32.22 -110.97 1.0; Las Vegas 36.17 -115.14 2.3; Boise 43.62 -116.20 .75;
Los Angeles 34.05 -118.24 13; San Diego 32.72 -117.16 3.3; San Francisco 37.77 -122.42 4.7; Sacramento 38.58 -121.49 2.4; Portland 45.52 -122.68 2.5; Seattle 47.61 -122.33 4.0;
Fresno 36.74 -119.79 1.0; Spokane 47.66 -117.43 .55; Reno 39.53 -119.81 .5""",
'ca': """Toronto 43.65 -79.38 6.4; Montreal 45.50 -73.57 4.3; Ottawa 45.42 -75.70 1.4; Quebec 46.81 -71.21 .84; Hamilton 43.26 -79.87 .78; Halifax 44.65 -63.58 .45;
London ON 42.98 -81.25 .55; Windsor 42.31 -83.04 .4; Kitchener 43.45 -80.49 .58; Sudbury 46.49 -80.99 .17; Thunder Bay 48.38 -89.25 .12; Moncton 46.09 -64.78 .16;
Saint John 45.27 -66.06 .13; St Johns 47.56 -52.71 .21; Winnipeg 49.90 -97.14 .85; Regina 50.45 -104.61 .25; Saskatoon 52.13 -106.67 .33; Calgary 51.05 -114.07 1.5;
Edmonton 53.55 -113.49 1.4; Vancouver 49.28 -123.12 2.6""",
'mx': """Mexico City 19.43 -99.13 21.8; Guadalajara 20.67 -103.35 5.3; Monterrey 25.69 -100.32 5.3; Puebla 19.04 -98.21 3.2; Toluca 19.29 -99.66 2.3; Leon 21.12 -101.68 1.9;
Juarez 31.69 -106.42 1.5; Queretaro 20.59 -100.39 1.4; Merida 20.97 -89.62 1.3; San Luis Potosi 22.15 -100.98 1.2; Aguascalientes 21.88 -102.29 1.1; Chihuahua 28.63 -106.07 .95;
Cancun 21.16 -86.85 .9; Hermosillo 29.07 -110.96 .9; Veracruz 19.17 -96.13 .85; Culiacan 24.81 -107.39 .9; Acapulco 16.85 -99.82 .85; Tampico 22.25 -97.86 .9;
Saltillo 25.42 -101.00 .9; Morelia 19.70 -101.19 .99; Oaxaca 17.07 -96.73 .65; Villahermosa 17.99 -92.93 .85; Torreon 25.54 -103.41 1.3; Reynosa 26.09 -98.28 .85;
Tuxtla 16.75 -93.12 .8; Durango 24.02 -104.65 .65; Zacatecas 22.77 -102.58 .35; Mazatlan 23.25 -106.41 .5; Tijuana 32.51 -117.04 2.2; Mexicali 32.62 -115.45 1.0""",
'kar': """Havana 23.11 -82.37 1.2; Santiago de Cuba 20.02 -75.82 .3; Santo Domingo 18.49 -69.93 3.3; Santiago 19.45 -70.70 1.0; Port-au-Prince 18.54 -72.34 .8;
San Juan 18.47 -66.11 2.0; Kingston 18.02 -76.80 1.2; Nassau 25.05 -77.35 .27; Port of Spain 10.65 -61.51 .5; Guatemala 14.63 -90.51 3.0; San Salvador 13.69 -89.22 1.1;
Tegucigalpa 14.07 -87.19 1.4; Managua 12.11 -86.24 1.1; San Jose 9.93 -84.08 1.4; Panama 8.98 -79.52 1.9""",
'sa': """Caracas 10.48 -66.90 3.0; Valencia VE 10.16 -68.00 1.8; Barquisimeto 10.07 -69.32 1.2; Maracaibo 10.65 -71.64 2.2; Barranquilla 10.97 -74.78 2.3;
Cartagena 10.39 -75.48 1.1; Medellin 6.25 -75.56 4.0; Bogota 4.71 -74.07 11; Cali 3.45 -76.53 2.8; Quito -0.18 -78.47 2.0; Guayaquil -2.19 -79.89 3.0; Lima -12.05 -77.04 11;
Paramaribo 5.85 -55.20 .3; Georgetown 6.80 -58.16 .2; Cayenne 4.92 -52.31 .15""",
'br': """Belem -1.46 -48.49 2.3; Sao Luis -2.53 -44.30 1.4; Teresina -5.09 -42.80 1.2; Fortaleza -3.73 -38.53 4.0; Natal -5.79 -35.21 1.5; Joao Pessoa -7.12 -34.86 1.2;
Recife -8.05 -34.88 4.0; Maceio -9.67 -35.74 1.2; Salvador -12.97 -38.50 3.9; Brasilia -15.79 -47.88 4.7; Belo Horizonte -19.92 -43.94 6.0; Rio -22.91 -43.17 13.5;
Sao Paulo -23.55 -46.63 22; Manaus -3.12 -60.02 2.3""",
'eu': """London 51.51 -0.13 14; Paris 48.86 2.35 12.5; Madrid 40.42 -3.70 6.7; Barcelona 41.39 2.17 5.6; Berlin 52.52 13.40 6.1; Rome 41.90 12.50 4.3; Milan 45.46 9.19 4.3;
Essen 51.46 7.01 5.1; Cologne 50.94 6.96 2.0; Dusseldorf 51.23 6.78 1.5; Dortmund 51.51 7.47 1.2; Frankfurt 50.11 8.68 2.7; Hamburg 53.55 9.99 3.2; Munich 48.14 11.58 2.9;
Stuttgart 48.78 9.18 2.7; Vienna 48.21 16.37 2.9; Budapest 47.50 19.04 3.0; Warsaw 52.23 21.01 3.1; Prague 50.08 14.44 2.2; Brussels 50.85 4.35 2.5; Antwerp 51.22 4.40 1.2;
Amsterdam 52.37 4.90 2.5; Rotterdam 51.92 4.48 1.9; The Hague 52.07 4.30 .9; Utrecht 52.09 5.12 .7; Lisbon 38.72 -9.14 2.9; Porto 41.15 -8.61 1.7; Athens 37.98 23.73 3.6;
Thessaloniki 40.64 22.94 1.0; Bucharest 44.43 26.10 2.3; Cluj 46.77 23.59 .4; Iasi 47.16 27.59 .4; Timisoara 45.75 21.23 .35; Constanta 44.18 28.65 .3; Sofia 42.70 23.32 1.5;
Plovdiv 42.14 24.75 .35; Varna 43.21 27.91 .34; Belgrade 44.79 20.45 1.7; Zagreb 45.81 15.98 1.1; Ljubljana 46.06 14.51 .3; Sarajevo 43.86 18.41 .4; Skopje 41.99 21.43 .55;
Tirana 41.33 19.82 .8; Bratislava 48.15 17.11 .66; Kosice 48.72 21.26 .24; Krakow 50.06 19.94 1.4; Katowice 50.26 19.02 2.2; Lodz 51.76 19.46 .9; Wroclaw 51.11 17.03 .9;
Poznan 52.41 16.93 .85; Gdansk 54.35 18.65 1.1; Szczecin 53.43 14.55 .55; Vilnius 54.69 25.28 .7; Riga 56.95 24.11 .9; Tallinn 59.44 24.75 .6; Helsinki 60.17 24.94 1.5;
Stockholm 59.33 18.07 2.4; Gothenburg 57.71 11.97 1.0; Malmo 55.60 13.00 .75; Copenhagen 55.68 12.57 2.1; Aarhus 56.16 10.20 .35; Oslo 59.91 10.75 1.6; Bergen 60.39 5.32 .42;
Trondheim 63.43 10.40 .2; Lyon 45.76 4.84 2.3; Marseille 43.30 5.37 1.9; Toulouse 43.60 1.44 1.4; Bordeaux 44.84 -0.58 1.3; Lille 50.63 3.06 1.5; Nice 43.70 7.27 1.0;
Nantes 47.22 -1.55 .97; Strasbourg 48.57 7.75 .8; Rennes 48.11 -1.68 .73; Montpellier 43.61 3.88 .8; Grenoble 45.19 5.72 .7; Rouen 49.44 1.10 .66; Valencia 39.47 -0.38 2.5;
Seville 37.39 -5.98 1.5; Malaga 36.72 -4.42 1.0; Bilbao 43.26 -2.93 1.0; Zaragoza 41.65 -0.89 .75; Alicante 38.35 -0.48 .75; Murcia 37.99 -1.13 .65; Valladolid 41.65 -4.72 .42;
A Coruna 43.36 -8.41 .42; Vigo 42.24 -8.72 .48; Naples 40.85 14.27 3.1; Turin 45.07 7.69 1.7; Florence 43.77 11.26 1.0; Bologna 44.49 11.34 1.0; Genoa 44.41 8.93 .8;
Venice 45.44 12.32 .85; Verona 45.44 10.99 .5; Bari 41.12 16.87 .75; Zurich 47.38 8.54 1.4; Geneva 46.20 6.14 .6; Basel 47.56 7.59 .55; Bern 46.95 7.45 .4;
Luxembourg 49.61 6.13 .3; Leipzig 51.34 12.37 .6; Dresden 51.05 13.74 .55; Hanover 52.38 9.73 .55; Bremen 53.08 8.80 .57; Nuremberg 49.45 11.08 .8; Mannheim 49.49 8.47 .7;
Graz 47.07 15.44 .3; Linz 48.31 14.29 .3; Salzburg 47.81 13.04 .15; Brno 49.20 16.61 .4; Ostrava 49.82 18.26 .3; Debrecen 47.53 21.63 .2; Chisinau 47.01 28.86 .6;
Minsk 53.90 27.56 2.0""",
'gb': """London 51.51 -0.13 0; Birmingham 52.49 -1.89 2.9; Manchester 53.48 -2.24 2.8; Leeds 53.80 -1.55 1.9; Liverpool 53.41 -2.98 1.4; Newcastle 54.98 -1.61 1.1;
Sheffield 53.38 -1.47 1.3; Bristol 51.45 -2.59 .9; Nottingham 52.95 -1.15 .8; Cardiff 51.48 -3.18 .5; Southampton 50.90 -1.40 .85; Glasgow 55.86 -4.25 1.8; Edinburgh 55.95 -3.19 .9""",
'ie': """Dublin 53.35 -6.26 2.0; Belfast 54.60 -5.93 .6; Cork 51.90 -8.47 .3""",
'it2': """Palermo 38.12 13.36 .85; Catania 37.50 15.09 .75""",
'ost': """Cagliari 39.22 9.12 .42; Palma 39.57 2.65 .55; Valletta 35.90 14.51 .4; Nicosia 35.17 33.36 .3; Reykjavik 64.15 -21.94 .23""",
'ru': """Moscow 55.76 37.62 17; St Petersburg 59.93 30.34 5.4; Nizhny Novgorod 56.33 44.00 1.3; Kazan 55.79 49.12 1.3; Samara 53.20 50.15 1.2; Voronezh 51.67 39.18 1.05;
Rostov 47.24 39.71 1.1; Volgograd 48.71 44.51 1.0; Krasnodar 45.04 38.98 1.1; Yekaterinburg 56.84 60.61 1.5; Ufa 54.73 55.96 1.1; Perm 58.01 56.23 1.0; Saratov 51.53 46.03 .9;
Yaroslavl 57.63 39.87 .6; Tula 54.19 37.62 .47""",
'ua': """Kyiv 50.45 30.52 3.5; Kharkiv 49.99 36.23 1.4; Odesa 46.48 30.72 1.0; Dnipro 48.46 35.05 1.0; Lviv 49.84 24.03 .72""",
'tr': """Istanbul 41.01 28.98 15.5; Ankara 39.93 32.86 5.7; Izmir 38.42 27.14 3.0; Bursa 40.19 29.06 2.0; Antalya 36.90 30.70 1.3; Adana 37.00 35.32 1.8; Konya 37.87 32.48 1.2;
Gaziantep 37.07 37.38 1.9""",
'af': """Tunis 36.81 10.18 2.4; Sfax 34.74 10.76 .6; Sousse 35.83 10.64 .3; Algiers 36.75 3.06 3.4; Oran 35.70 -0.63 1.5; Constantine 36.36 6.61 .9; Annaba 36.90 7.76 .45;
Setif 36.19 5.41 .3; Casablanca 33.57 -7.59 4.3; Rabat 34.02 -6.83 1.9; Fes 34.03 -5.00 1.2; Marrakesh 31.63 -8.01 1.0; Tangier 35.76 -5.83 1.1; Agadir 30.43 -9.60 .5;
Meknes 33.89 -5.55 .6; Oujda 34.68 -1.91 .5""",
'ly': """Tripoli 32.89 13.19 1.2; Misrata 32.38 15.09 .3; Benghazi 32.12 20.07 .8""",
'nil': """Alexandria 31.20 29.92 5.4; Damanhur 31.04 30.47 .3; Tanta 30.79 31.00 .5; Kafr el-Sheikh 31.11 30.94 .2; Mansoura 31.04 31.38 .5; Damietta 31.42 31.81 .2;
Zagazig 30.59 31.50 .35; Port Said 31.26 32.30 .7; Ismailia 30.60 32.27 .4; Suez 29.97 32.53 .7; Shibin 30.55 31.01 .2; Banha 30.46 31.18 .2; Cairo 30.04 31.24 21;
Faiyum 29.31 30.84 .4; Beni Suef 29.07 31.10 .3; Minya 28.10 30.75 .6; Asyut 27.18 31.18 .5; Sohag 26.56 31.69 .3; Qena 26.16 32.72 .25; Luxor 25.69 32.64 .5; Aswan 24.09 32.90 .3""",
'bv': """Tel Aviv 32.09 34.78 4.2; Jerusalem 31.77 35.21 1.0; Haifa 32.79 34.99 .9; Amman 31.95 35.93 4.0; Beirut 33.89 35.50 2.4; Damascus 33.51 36.28 1.2; Aleppo 36.20 37.13 .8;
Baghdad 33.31 44.36 7.5; Basra 30.51 47.78 1.4; Mosul 36.34 43.13 1.5; Erbil 36.19 44.01 .9""",
'zal': """Kuwait 29.38 47.99 3.0; Riyadh 24.71 46.68 7.5; Dammam 26.43 50.10 2.0; Manama 26.23 50.59 .6; Doha 25.29 51.53 1.4; Abu Dhabi 24.45 54.38 1.5; Dubai 25.20 55.27 3.4;
Muscat 23.59 58.38 1.4; Jeddah 21.49 39.19 4.7; Mecca 21.39 39.86 2.0; Medina 24.47 39.61 1.5""",
'ir': """Tehran 35.69 51.39 9.5; Tabriz 38.08 46.29 1.6; Mashhad 36.30 59.60 3.0; Isfahan 32.65 51.67 2.2; Shiraz 29.59 52.58 1.6; Ahvaz 31.32 48.67 1.3""",
'kav': """Baku 40.41 49.87 2.3; Tbilisi 41.72 44.79 1.2; Yerevan 40.18 44.51 1.1""",
'za': """Dakar 14.72 -17.47 3.3; Nouakchott 18.09 -15.98 1.3; Bamako 12.64 -8.00 2.8; Conakry 9.64 -13.58 2.0; Freetown 8.47 -13.23 1.2; Monrovia 6.31 -10.80 1.5;
Abidjan 5.36 -4.01 5.5; Kumasi 6.69 -1.62 3.4; Accra 5.60 -0.19 2.6; Lome 6.13 1.22 1.9; Cotonou 6.37 2.43 1.0; Lagos 6.52 3.38 15; Ibadan 7.38 3.94 3.6; Abuja 9.08 7.40 3.5;
Kano 12.00 8.52 4.0; Port Harcourt 4.82 7.03 3.0; Douala 4.05 9.77 3.0; Yaounde 3.85 11.50 3.0; Ouagadougou 12.37 -1.52 2.8; Niamey 13.51 2.13 1.3; Khartoum 15.50 32.56 3.0;
Sanaa 15.37 44.19 1.0""",
'atl': """Las Palmas 28.12 -15.43 .38; Santa Cruz 28.47 -16.25 .4; Funchal 32.65 -16.91 .1; Ponta Delgada 37.74 -25.67 .07; Praia 14.93 -23.51 .15""",
}
# свет на жителя для групп, которых нет в SVET
for k, v in (('gb', .85), ('ie', .8), ('it2', .8), ('ost', .75), ('ly', .55)): SVET[k] = v
# дороги между группами по суше (без морских перегонов)
MOSTY = [('us', 'ca'), ('us', 'mx'), ('eu', 'ru'), ('eu', 'ua'), ('ua', 'ru'), ('eu', 'tr'), ('tr', 'bv'), ('bv', 'zal'), ('bv', 'nil'), ('tr', 'kav'), ('kav', 'ru'), ('kav', 'ir'),
         ('ir', 'bv'), ('ir', 'zal'), ('af', 'ly'), ('ly', 'nil'), ('gb', 'gb'), ('sa', 'br')]


def spisok():
    out = []
    for g, txt in G.items():
        for z in txt.replace('\n', ' ').split(';'):
            p = z.split()
            if len(p) < 4: continue
            lat, lon, pop = float(p[-3]), float(p[-2]), float(p[-1])
            if pop <= 0: continue
            out.append((' '.join(p[:-3]), lat, lon, pop, g))
    return out
