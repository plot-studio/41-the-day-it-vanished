# Из чего собирать мир

Порядок постройки любого места — `docs/brief/rezhissyor.md`, раздел 2. Здесь — что взять. Вход и оплата нигде не нужны. Адреса проверены 2026-12-23; сами файлы команда не скачивала: открой и проверь.

Всё скачивай через `src/kino/polka.py`: команды `najti`, `vzyat`, `scena`, `chelovek`, `snimki`, `adres`. Он кладёт файлы на место, пишет автора и лицензию в `docs/research/CREDITS.md` и помнит, что взято: на другом устройстве ролик собирается заново командой `vsyo`. Скачал мимо него — не соберётся.

## 0. Настоящие снимки мест

С них начинается любое место, с ними сравнивает критик. Скачать: `python src/kino/polka.py snimki --mesto perehod` — отобрано командой, или `… snimki "Category:Elevated roads" --mesto estakada` — подборка Викисклада, лишнее выбрось сам. В ролик снимки не идут.

| Место | `--mesto` | Что искать |
|---|---|---|
| проспект и переход: K1–K3, K15, K17 | `perehod` | отобрано; ещё `Category:Manhattanhenge` — солнце точно в конце проспекта; `Category:42nd Street (Manhattan)` |
| эстакада: K4, K5 | `estakada` | `Category:Elevated roads`; слова `highway traffic aerial` |
| кабина: K7 | `kabina` | `Category:Cockpits of Airbus A320` |
| над облаками: K6, K8, K9 | `oblaka` | `Category:Clouds from above`, `Category:Views from aircraft` |
| станция ночью: K10 | `stanciya` | слова `power plant at night`; форма градирен — `Category:Cooling towers` |
| ночной город: K11 | `gorod` | `Category:Night in New York City`, `Category:Aerial photographs of Manhattan, New York City` |
| орбита: K11, K12, K16 | `orbita` | `Category:Views of the International Space Station in 2011`, `Category:Airglow from space` |
| насосная: K13 | `nasosnaya` | слова `pump room pipes`; панорамы `pump_station`, `boiler_room` из раздела 3 |
| метро под водой: K14 | `metro` | `Category:Effects of Hurricane Sandy on the New York City Subway` |
| заросший город: K18–K20 | `zarosshij` | `Category:Overgrown rail tracks`, `Category:Forests in fog` |
| волки: K20 | `volki` | `Category:Canis lupus in Canada`, `Category:Canis lupus in Denali National Park` |
| Чернобыль: K21 | `pripyat` | `Category:Buildings in Pripyat`; колесо — `Category:Ferris wheels in Ukraine` |
| долина и обрыв: K22, K23 | `obryv` | `Category:Stratigraphy`, `Category:Cliffs` |
| «Вояджер»: K25, K26 | `voyadzher` | `Category:Voyager Golden Record`, `Category:Voyager program` |

Сайт отвечает не сразу и не любит спешки: скачивай место за местом, а не все разом. Своё место в следующих роликах — слова по-английски: место, время суток, погода.

## 1. Готовые сцены целиком

Собраны профессионалами, лицензия CC0. Сначала сними сцену нашей камерой: это нижняя планка. Потом бери из неё свет, материалы, растения, расстановку.

| Сцена | Что внутри | Для чего | Вес |
|---|---|---|---|
| `hidden_alley` | переулок большого города: фасады, пожарные лестницы, кондиционеры, трубы, провода, люки, баки | улица, заброшенный город | 1,5 ГБ |
| `pine_forest` | сосновый лес: стволы, подлесок, корни, хвоя | лес, волки | 2,7 ГБ |
| `verdant_trail` | зелёная долина с тропой | долина, заросший город | 1,9 ГБ |
| `namaqualand` | скалы, валуны, сухая трава, цветы | обрыв, пустыня, дно высохшего моря | 1,1 ГБ |
| `the_shed` | старая мастерская | цех, насосная, подвал | 2,2 ГБ |
| `moon` | лунный грунт и камни | Луна, другие планеты | 3,4 ГБ |

Команда: `python src/kino/polka.py scena hidden_alley`.

Ещё одна: улица с кафе Amazon Lumberyard Bistro, 853 МБ, CC BY 4.0, `developer.nvidia.com/bistro`. Вывески и марки замени.

## 2. Настоящий город для среднего и дальнего плана

- **Все дома Манхэттена** — трёхмерная модель от города Нью-Йорк, по районам: `https://s-media.nyc.gov/agencies/dcp/assets/files/zip/data-tools/bytes/nyc-3d-model/nyc_3dmodel_mn05.zip` (Мидтаун, 80 МБ); соседние — `mn01` … `mn12`. Формат Rhino `.3dm`, читается модулем `rhino3dm`. Это точные объёмы без окон. Размер проверь по знакомому дому и переведи в метры.
- На эти объёмы надень фасады: ближние дома — сборные модели из раздела 3, средние — материалы с окнами и комнатами, дальние — силуэты в дымке.
- **Сколько всего на настоящем проспекте.** Перекрёсток каждые 79 м, то есть 25 перекрёстков на два километра. От дома до дома 30 м. Участок под дом шириной 6–7,6 м, поэтому фасад меняется каждые 6–25 м: на два километра с двух сторон — от 150 разных домов.
- Город вымышленный: узнаваемые башни убери или перестрой.

## 3. Предметы и поверхности по местам

Имена — из библиотеки Poly Haven, CC0: `python src/kino/polka.py vzyat fire_hydrant asphalt_02 --razmer 4k`. Рядом с камерой 4k, вдали 1k.

| Место | Модели | Материалы | Небо и свет |
|---|---|---|---|
| улица, переход (K1–K3, K15, K17–K20) | `modular_urban_apartments_facade` `modular_factory_facade` `modular_fire_escape` `exterior_aircon_unit` `rollershutter_door` `rollershutter_window_01` `street_lamp_01` `street_lamp_02` `modular_electricity_poles` `modular_electric_cables` `fire_hydrant` `water_manhole_cover` `metal_trash_can` `trashbag` `cardboard_box_01` `utility_box_01` `modular_street_seating` `modular_metal_gutter` `security_camera_01` | `asphalt_02` `asphalt_04` `worn_asphalt` `road_damaged_2` `concrete_pavement_03` `dirty_concrete` `red_brick_03` `factory_brick` `beige_wall_001` `plastered_wall_05` `green_metal_rust` | `urban_street_04` `qwantani_sunrise_puresky` `kloofendal_48d_partly_cloudy_puresky` |
| эстакада (K4, K5) | `concrete_road_barrier` `concrete_road_barrier_02` `street_lamp_02` | `asphalt_04` `concrete_wall_008` `cracked_concrete_wall` `rusty_metal_02` | `pedestrian_overpass` `highway_bridge_sunset` `derelict_overpass` |
| станция ночью (K10) | `modular_industrial_pipes_01` `modular_pipes` `modular_airduct_circular_01` `flood_lights` `industrial_caged_sconce` `overhead_crane` `ladder_sectioned_01` `portable_generator` `power_box_01` | `corrugated_iron` `rust_coarse_01` `concrete_wall_008` `painted_metal_shutter` | огни станции; небо почти чёрное |
| насосная (K13) | `modular_industrial_pipes_01` `modular_pipes` `power_box_01` `caged_hanging_light` `barrel_03` `modular_electric_cables` | `dirty_tiles` `dirty_concrete` `green_metal_rust` `rusty_painted_metal` | панорамы-образцы `pump_station` `industrial_pipe_and_valve_01` `boiler_room` |
| метро (K14) | `mounted_fluorescent_lights` `security_camera_01` `modular_electric_cables` `metal_trash_can` | `dirty_tiles` `anti_skid_tiles` `concrete_floor_worn_001` | панорамы-образцы `subway_entrance` `metro_noord` `metro_vijzelgracht` `moulton_station_train_tunnel_west` |
| заросший город, лес (K18–K21) | `island_tree_01` `island_tree_02` `island_tree_03` `jacaranda_tree` `tree_small_02` `pine_tree_01` `fir_tree_01` `shrub_01`–`shrub_04` `fern_02` `nettle_plant` `periwinkle_plant` `grass_medium_01` `grass_medium_02` `weed_plant_02` `dandelion_01` `moss_01` `root_cluster_01` `bark_debris_01` `dead_tree_trunk_02` `old_tyre` `covered_car` | `forest_ground_04` `brown_mud_leaves_01` `mossy_cobblestone` `bark_brown_02` `bark_willow` `cracked_concrete_wall` | `misty_pines` `forest_grove` `belfast_sunset_puresky` |
| долина, обрыв (K22, K23) | `namaqualand_cliff_01` `namaqualand_cliff_02` `coastal_cliff_01` `rock_face_01` `rock_face_02` `mountainside` `boulder_01` `rock_moss_set_01` `wine_bottles_01` | `rock_face_03` `aerial_rocks_02` `aerial_grass_rock` `rock_boulder_dry` | `kloofendal_43d_clear_puresky` `syferfontein_1d_clear_puresky` |

**Панорама Poly Haven — это настоящее место, снятое кругом.** Она нужна трижды: образец того, как место выглядит; свет для сцены; дальний фон в 16k.

**Облака (K6–K9).** Панорам над облаками там нет. Море облаков строй объёмом: дополнение Blender `easy_clouds` или своё. Небо — физическое, режим `polden`; к K9 — `zakat`.

**Одежда и люди** — `docs/brief/lyudi.md`. Сканированные ткани: `denim_fabric_03` `poly_wool_herringbone` `polar_fleece` `ribbed_corduroy` `brown_leather` `knitted_fleece`.

**Второй источник материалов** — ambientCG, CC0, скачивание без входа: `ambientcg.com`.

## 4. Всё остальное — поиском

Objaverse — 800 тысяч моделей, которые лежат отдельным архивом и скачиваются без входа.

```
python src/kino/polka.py najti "cooling tower"        лист миниатюр и список
python src/kino/polka.py vzyat <код с листа>
```

Инструмент сам отбирает лицензии CC BY и CC0 и отсеивает мультяшные и пустые модели по разметке Objaverse++. Дальше выбирай глазами: музейные сканы и модели с пометкой scan почти всегда лучше нарисованных. Добавляй к слову `scan`: так находятся вещи, снятые с настоящих.

### Уже подобрано

Скачать: `python src/kino/polka.py vzyat <код> <код>`. Команда просмотрела миниатюры и лицензии (CC BY, скрипка — CC0), сами файлы не открывала. Число — тысячи граней; «скан» — снято с настоящей вещи. Больше миллиона граней — облегчи до 100–300 тысяч, рельеф запеки в карту. Бери не всё, а то, что нужно кадру. Нашёл лучше — ставь своё.

| Что | Код | Заметка |
|---|---|---|
| **Улица: машины** | | |
| десять обычных легковых в одном файле | `20f9af9b8a404d5cb022ac6fe87f21f5` | 69; без марок, для потока |
| старый седан | `67c84e4d30ae42fda22c0a0c7526df26` | 42 |
| такси | `d4c035d5857f4b49baf2ee27f7051a16` | 85; перекрась, жёлтым не оставляй |
| пикап | `6c48c94be8974dc7a5932f697c0ba68f` | 21; средний план |
| автобус | `14fe03d792914d51b6c6250b393c44fd` | 55 |
| белый фургон с кузовом | `052ebe6d108c4c43a24adab765e32c36` | скан, 250; надпись убери |
| грузовик с кузовом | `663a0953c038434a918cb85725c88ffa` | 19; средний план |
| машина под чехлом | `5818270ead0649498ab6120604b19f7f` | скан, 36 |
| **седан с салоном**, главная машина K3 и K5 | `4db0bcbc183a452eb3ef692cce2fe36f` | 347; кресла видны сквозь стекло; марку убери |
| ещё три седана с салоном | `000b76f2b03e44e8ab44e1a1614be0f4` `8509a7f82665442592627940b7a1cfab` `5c17c582ef9549798f694b660feea42a` | 28, 19 и 20 |
| руль | `c51b8a7d88354d8db4501eb6cfb0485e` | 227 |
| передние кресла | `b9ac688d07e94f41bdb3e0de4a434c48` | 36; для салона в K3 и K5 |
| **Улица: люди и мелочи** | | |
| куртка-ветровка с капюшоном | `5250de2f67ce47a89d7147c91e029623` | скан, 2 300; образец складок для жёлтой куртки |
| плотная куртка | `730e9269cdb647f1898b2b87190d6b4e` | скан, 755 |
| рюкзаки | `b8037798633640e7bf040aac16ea8d45` `82c13f3487f84657bff6ae9a028eec49` | первый — скан, 303; второй 102 |
| скрипка | `a784af0713a643b19ffcf65194bc0fbf` | музейный скан, 460 |
| велосипед | `921712309e2d441ea8332f471ade2fcd` | скан, 132 |
| велосипед в палой листве | `52572b801b0f4dd39ca35488d9b6d04d` | скан, 30; K15 |
| тележка повара | `237ebd5ff4404cf3933b34ef43738994` `d363905ab6db442789acf06e031e2b21` | 42 и 6; у второй зонты перекрась |
| птичье гнездо | `063b4b0102214272b572be91ea464cad` | скан, 189; K15 |
| зонт | `798ffbb44f334de79b6f7185d762cce0` | 85; для K14 перекрась в жёлтый |
| связка бледных шаров | `9b7999f2443f464da71b1b73601c025a` | 68; один перекрась в жёлтый |
| шар на нитке | `4205e161189a4315996600642cdbb511` | 303; три шара, для K5 и K6 нужен один |
| газетные ящики в наклейках | `8975781045254725850af6ef43dfeca5` | скан, 209; названия замени |
| светофор целый и погнутый | `ac6a796f398e4443a7bf26bf633cb01b` | 197; K1 и K19 |
| столб светофора в наклейках | `95a52360fdb34a0f92e48b5cee29e37b` | скан, 23 |
| фонарь | `b7cebcfb4b1c4d4a97e22072800704ca` | 166 |
| крышки люков | `95558690e3274586b1c8505db0a207ef` `64a15154453241f18786885777db8795` | сканы |
| кусок мостовой: решётка слива, люк, колонка | `dfa91788ea8d40b0bc61b13b141f5ec5` | скан, 58 |
| бак с бутылками и граффити | `dbcc332d43784adebd5c766d9f8be30e` | скан, 184 |
| голуби | `4383b3f88d9646c7b2f336266eaad947` `8cdbd8890ed84c228191cbe6241b420d` | 1 и 2; только вдали, второй летит |
| **Дома** | | |
| четыре высотки | `8d96c299671c4116bde407991e2ff04c` | 260 |
| старая кирпичная высотка | `d0db0e12b3484594a1c9eb35186b7c0f` | 27; средний план |
| офисная башня с горящими окнами | `1bed6986113d4a2f86d9ded3a61c78e7` | 823; K10, K11 |
| водяной бак на крышу | `e5b70b26a4fc4c19a610497f6a925661` | 40 |
| **Самолёт** | | |
| белый лайнер без марки | `c5a0424b1ad04b0d8fe9a011ece63e82` | 118 |
| лайнер с салоном внутри | `761a094f337945e48182b3f28a3e5183` | 824; обшивка прозрачная, материал замени |
| двигатель | `e9a37859f783489997293ca4169fbc37` | 14; K8 |
| кресла пассажира и пилота | `8336f7cd7d1d438182d349e8e7bdb085` `a4b5b9692a904dee8236a1e7e79f80fc` | 23 и 58 |
| **Насосная и метро** | | |
| старый насос с мотором и толстой трубой | `7cdb44213d104c81893e30c63d1d5fc5` | скан, 1 000; главный предмет K13 |
| электромотор | `66b2ea9eb6e5468d91d814395036a537` | 36 |
| трубы, вентили, фланцы | `9d0d9bd35e1744a4a7b258299c0cffaa` `116baf2d9f3949c482737b08b8e00a75` | 51 и 24 |
| манометр | `70a87ad33b894a5eb5f49d15d534be9b` | скан, 50; имя завода убери |
| жёлтая шахтёрская каска | `5124925bf72c429caf0a62cfdf91e455` | музейный скан, 543; K13 |
| вагон снаружи | `6066dfc2c4e6414e88110a1361301a4d` `eeccd33aab144e76937c1ebdbc1faa74` | 329 и 181; знаки и номера убери |
| вагон внутри | `abc21eee368448a4884376ef1fc444fa` | 180; K14 |
| станция с плиткой | `14f5a6534607450d82583e0aa0ed345b` | 57; основа, доделай |
| **Опоры, заброшенный город, лес, обрыв** | | |
| опоры линии электропередачи | `5bc9e49be13b4803aed3c25e87bb4486` `675553d3b2004d72b68c04a5d147d0bd` | 6 и 8; только вдали |
| колесо обозрения | `8e2be4f8958246aea77c868b42bdde6b` | 181; ржавое, кабины жёлтые; K21 |
| фасад брошенной фабрики | `b3801b97dcda485c9148f361eeec0c60` | скан, 302 |
| подъезд с козырьком | `09823ece112247408295241a6d0aa4b1` | скан, 75 |
| битый кирпич и обломки | `042bc78e7d1d4275b3cd87e97f35d11c` `26a39af97df845f49b4a16e33a5fa06a` | сканы, 10 и 2 681 |
| ржавый фургон | `37552782dca6402fabaac914e62e3783` | скан, 2 500; надпись убери |
| брошенный фургон без крыши, салон внутри | `0466ae057ccb4dc09a5d10f5687cc391` | скан, 2 490; K15, K18–K20; марку убери |
| ржавые машины | `14acd80b35004d8b932cb6ee94dca468` `222688561ba74a638c51a8af36ad0255` `c2fa7507e962478696e99f8d41cdddc4` | сканы, по 2 500; K18–K20; эмблемы убери |
| корни поднимают плиты | `3af2e070b6804b6e95836311ffe723f1` | скан, 616; K19 |
| корни дерева | `4ecef3b869e64d609b386cfe2d615c94` | скан, 696 |
| бутылка | `2b116c282f054383917cceeac221993e` | 24; стекло сделай жёлтым; K23 |

**Хорошей кабины лайнера в открытых архивах нет.** Собери сам по снимкам Викисклада: кнопки и тумблеры — размножением десяти подробных деталей, экраны — светящейся картинкой, потёртости и пыль — из набора. Глубина резкости помогает: резкий только штурвал.

**Градирен хороших тоже нет.** Форма простая, поэтому всё решает фактура: рёбра, потёки, кольца опалубки, лестница с площадками, огни, пар.

## 5. Дом и вещи — для следующих роликов

| Что | Где | Лицензия |
|---|---|---|
| мебель, лампы, посуда: 7 900 моделей с материалами 4K | Amazon Berkeley Objects, `amazon-berkeley-objects.s3.amazonaws.com/index.html` | CC BY 4.0 |
| бытовые предметы, сканы: обувь, банки, игрушки, посуда | Google Scanned Objects, `fuel.gazebosim.org/1.0/GoogleResearch/models` | CC BY 4.0; этикетки с марками замени |

## 6. Земля, ночные огни, Луна, звёзды

| Что | Адрес | Размер |
|---|---|---|
| Земля днём, май, 21 600 × 10 800 | `https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/may/world.topo.bathy.200405.3x21600x10800.jpg` | 28 МБ |
| Земля ночью, огни | `https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144898/BlackMarble_2016_3km.jpg` | 8 МБ |
| облака Земли, 8192 × 4096 | `https://www.solarsystemscope.com/textures/download/8k_earth_clouds.jpg` | 12 МБ, CC BY 4.0, автор Solar System Scope |
| звёздное небо | `https://svs.gsfc.nasa.gov/vis/a000000/a004800/a004851/starmap_2020_8k.exr` | 130 МБ |
| Луна: цвет и рельеф | страница `https://svs.gsfc.nasa.gov/4720` | по выбору |

Скачать: `python src/kino/polka.py adres <адрес> --avtor NASA --licenziya "public domain"`. Земля без слоя облаков похожа на глобус: облака клади отдельной оболочкой чуть выше поверхности, с тенью под ними.

Материалы NASA свободны; эмблемы и флаги убери. Станция, зонд, волк, люди — `docs/brief/lyudi.md`.

## 7. Чего не брать

- Мультяшные наборы: Kenney, Quaternius, Synty и всё с пометкой low poly, stylized, cartoon. Один такой предмет рушит кадр. Исключение — модели из раздела 4: у нескольких low poly стоит в названии, держи их дальше десяти метров.
- Модели из игр и фильмов, марки, логотипы, настоящие номера.
- Нейросетевую дорисовку готового видео: она плывёт от кадра к кадру и выдаёт себя.
- То, где нужны вход, оплата или Unreal Engine.

## 8. Как принять модель на полку

1. Размер в метрах сверен с таблицей в `docs/brief/lyudi.md`.
2. Рядом поставлена вещь с полки, которая уже прошла критика: эта не хуже?
3. Материалы переведены на наш набор: свет, износ, воздух общие.
4. Фаски и мелкие детали на месте. Плоские фары, нарисованные окна, пустой салон — доделай или держи дальше десяти метров.
5. Марки, надписи и номера убраны.
