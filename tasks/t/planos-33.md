# Los planos de «En la práctica» de los 33

## Objetivo

Que cada uno de los 33 nudos que no son pilotos tenga escritos sus planos de «En la práctica» en `planos.PLANOS` y `planos.REEL`, cada uno sobre su lugar aprobado: qué ideas empiezan en cada plano, qué mueve el motor y a qué velocidad, por qué tomas pasa la cámara y cuánto dura. Hoy van con un solo plano y toda su voz.

Gabriel (8 dic), a «¿Abro ya la sesión de los planos de T19?»: «Sí, ábrela». T19 esperaba a los lugares («Esperar», 3 dic), y los lugares se aprobaron y entraron a `main` el 8 dic (a9bc237). Lo que se busca: que el viernes 11 dic en la noche, cuando Gabriel se va el fin de semana, se puedan dejar corriendo las previas (960 × 540) de los nudos que ya atan. Esas previas son una prueba, no la corrida de T19, que va de una sola vez («No hay tandas», 23 nov). Lanzarlas se le pregunta aparte a Gabriel.

## Estado

Abierta el 8 dic. **La tienda, aprobada** (Gabriel, 8 dic, con la hoja: «Sí, apruebo»; `docs/decisiones.md`, «Los planos de la tienda, aprobados»). El rizo y la cabeza de turco se miran otra vez cuando estén sus objetos. **Los árboles, aprobados** (Gabriel, 8 dic, con la hoja: «Sí, apruebo»; `docs/decisiones.md`, «Los planos de los árboles, aprobados»). **El asta, aprobada** (Gabriel, 8 dic, con la hoja: «Sí, apruebo»; `docs/decisiones.md`, «Los planos del asta, aprobados»): la driza floja de las tomas de lejos queda como está, y el ocho no se toca hasta que Gabriel conteste lo de la voz y la roldana. Contestó cambiar el asta (9 dic, «Sí, cambia el asta»; `docs/decisiones.md`, «El asta, con la driza de punta suelta»): **el asta, cambiada** en `nudos/lugares.py` (la driza con dos puntas: la cola corta del destorcedor de abajo y el ocho que cuelga de la cornamusa), con su imagen de cuatro tomas: **aprobada** (Gabriel, 9 dic, «Sí, apruebo»; `docs/decisiones.md`, 5f2e576). Desde el 8 dic la gestora deja escribir el lugar siguiente mientras Gabriel mira uno; las hojas se le muestran de a una, y si pide cambios en el orden común de los planos, van a todos los lugares escritos. **El comedor, aprobado** (9 dic): Gabriel pidió abrir las tomas de lejos del refuerzo de cabo hasta el toldo entero y que el refuerzo termine en el paso 6; hecho (334c340), con su hoja nueva, aprobada («Sí, apruebo», 9 dic; decisiones 951e8fe). El reel del refuerzo sigue terminando de cerca. **La leña, el fogón, la cocina, el almacén y el arroyo, aprobados** (Gabriel, 9 dic, «Sí, apruebo»). **La leña, escrita** (8 dic), con su hoja. **El fogón, escrito** (8 dic), con su hoja. **La cocina, escrita** (8 dic), con su hoja (al verla, las tomas del saco pasaron a −x: desde +y el balde quedaba delante y el bidón llenaba medio cuadro). **El almacén y el arroyo, escritos** (8 dic), sin hoja. **Con esto, los 33 tienen sus planos** (la gestora, 8 dic: «Después sigue con el fogón… y luego la cocina, el almacén y el arroyo»). La tienda va primero: de sus 8 nudos atan 5 (el tensor ajustable, el ballestrinque, la media llave y dos cotes, la presilla de alondra y el de liberación rápida; la gestora, 8 dic). De los árboles ata solo la margarita: se escribieron antes de saberlo. Los demás lugares, sin empezar.

**Lo que ata hoy, por lugar** (la gestora, 8 dic, con la rama del atado): la tienda 5, el asta 2 (el ocho y el amarre redondo), el comedor 1 y medio (el simple; el ocho doble, hasta el paso 3), los árboles 1 (la margarita), el fogón 1 (el trípode), la leña medio (el fugitivo, hasta el paso 3), y la cocina, el arroyo y el almacén, ninguno.

**Cómo van los 33** (`nudos/planos.py`): cada escena de los 33 tiene sus `PLANOS` y su `REEL` como los pilotos, y `LUGAR` dice su lugar (los pilotos siguen en `utileria.LUGAR_DE`). `planos.lugar_de` da el lugar de un nudo para las tomas. Sus tomas van en `TOMAS["<lugar>"]`, con `pos` y `mira` sacadas del lugar aprobado (`nudos/lugares.py`), del lado del sol. Hoy el motor no tiene la escena de ninguno de los 33: el montaje deja el hueco con los tiempos de los planos (`horario` con `ap` None), y los mínimos de cada plano son los que se esperan del motor.

**Las fases que cada escena le pide al motor (T21e).** Una fase que falta no se mueve y el plano dura lo mismo:
- `tendedero-de-argollas` (mariposa): «paso 1» a «paso 6», «apretar» (los dos firmes tiran), «las otras argollas», «tensar el tendedero», «colgar» (la bolsa, la taza y el farol, a velocidad real) y «viento», que mueve la cuerda: unos 15 s en el video y unos 25 en el reel con «por-que» alargado.
- `tendedero-largo` (margarita): «paso 1» a «paso 6», «apretar», «tensar el tendedero» y «ropa» (prenda por prenda, a velocidad real; el plano espera unos 8 s con el tendedero). Sin viento.
- `rama-alta` (puño de mono): «paso 1» a «paso 5», «apretar» (vuelta por vuelta, a 3 veces) y «lanzar» (pasa por encima de la rama, baja del otro lado y queda colgado). Sin viento.
- `perimetro-de-estacas` (ballestrinque): «paso 1» a «paso 5», «apretar», «las otras estacas» y «tensar» (la cuerda hacia la estaca siguiente). Sin viento.
- `viento-a-la-estaca` (tensor ajustable): «paso 1» a «paso 4», «correr» (por la cuerda floja), «tensar» (la tienda tira y se traba) y «viento».
- `viento-a-la-anilla` (liberación rápida): «paso 1» a «paso 4», «apretar», «viento» (una sola ráfaga, que termina quieta) y «soltar» (el tirón del chicote, justo después del viento: el plano muestra el último cuadro del viento y tira con «un tirón»).
- `viento-roto` (pescador): «paso 1» a «paso 5» (los dos nudos, separados), «paso 6» (se corren hasta toparse, a velocidad real) y «viento».
- `viento-al-arbol` (media llave y dos cotes): «paso 1» a «paso 5», «apretar» y «viento» (que cambia de dirección).
- `linterna-en-la-entrada` (presilla de alondra): «paso 1» a «paso 5», «apretar» (tiran los dos extremos) y «colgar» (la linterna). Sin viento.
- `colchoneta-enrollada` (rizo): «paso 1» a «paso 5», «apretar» y «empujar» (la colchoneta, sin tirones). Sin viento.
- `anillo-de-panoleta` (cabeza de turco): solo «subir» (el anillo por las dos puntas): ya está hecha y no se ata. Espera a T8. Sin viento.

- `driza-en-la-roldana` (ocho): «paso 1» a «paso 3», «apretar», «correr» (la driza corre hacia arriba hasta que el ocho topa en la roldana) y «tiron» (el segundo tirón). Sin viento.
- `destorcedor-de-la-bandera` (nudo aguja): «paso 1» a «paso 5», «apretar», «izar» (la bandera se engancha y sube, a velocidad real) y «viento» (la bandera y el destorcedor giran).
- `driza-en-la-cornamusa` (vuelta de cornamusa): «izar» (a 4 veces), «paso 1» a «paso 6», «tirar» (la driza tira), «viento» (que termina quieto), «soltar» (con «sacas el cote») y «bajar» (la bandera baja).
- `asta-de-dos-palos` (amarre redondo): «paso 1» a «paso 3» (las vueltas), «paso 4» a «paso 7» (los ahorcados, con «y los ahorcados», y el cierre, a 3 veces), «el otro amarre», «parar el asta», «izar» (a 2 veces) y «viento» (que mueve el asta).

- `ojal-del-toldo` (simple): «paso 1» a «paso 3», «apretar», «correr» (la cuerda corre por el ojal hasta que el nudo topa) y «viento».
- `farol-del-comedor` (ocho doble): «paso 1» a «paso 4», «enganchar» (el mosquetón en la gaza), «apretar» y «colgar» (el farol, que se mece de haberlo colgado). Sin viento.
- `cuerda-del-toldo` (vuelta de escota): «paso 1» a «paso 4», «apretar» y «viento» (que nunca deja la cuerda floja).
- `anillo-del-prusik` (pescador doble): «paso 1» a «paso 6», «apretar» (los dos nudos se juntan) y «viento».
- `esquina-en-la-cumbrera` (prusik): «paso 1» a «paso 4», «correr» (sin carga, a 2 veces), «tensar» y «viento».
- `cumbrera-tensa` (tensor): «paso 1» a «paso 4», «paso 5» (a 3 veces; la cumbrera sigue floja), «paso 6» (con «Tiras del chicote», a velocidad real) y «viento» (con «Sopla el viento»).
- `punta-por-el-ojal` (refuerzo de cabo): «paso 1» a «paso 5», «paso 6» (a velocidad real) y «pasar»; el video termina en el paso 6, y el 7 (cortar las puntas) va solo en la ficha (Gabriel, 9 dic: «Sí, en el 6») (la punta por el ojal, unas cuantas veces: el plano espera unos 6 s). Sin viento.

- `tronco-levantado` (as de guía español): «paso 1» a «paso 7», «poner las gazas» (una en cada punta del tronco acostado), «apretar» (los firmes tiran) y «levantar» (el tronco sube horizontal desde la rama, unos 5 s). Sin viento.
- `atado-de-lena` (vuelta de braza): «paso 1» a «paso 5», «apretar», «subir» (el atado sube y queda quieto en el aire), «bajar» (con «Cuando el atado vuelve al suelo») y «deshacer» (la cuerda se afloja y la vuelta se deshace sola). Sin viento.
- `tronco-entre-varios` (arnés de hombre): «paso 1» a «paso 5» (una gaza), «apretar» (la gaza tira hacia su costado) y «arrastrar» (las tres gazas tiran y el tronco avanza, unos 5 s). Las otras dos gazas ya están hechas: no hay idea «arma».
- `tronco-disparejo` (silla de bombero): «paso 1» a «paso 5», «ajustar» (cada gaza a su punta, la grande en la gruesa), «paso 6» y «paso 7» (los cotes, a velocidad real, con el porqué) y «arrastrar» (unos 5 s). Sin viento.
- `tripode-del-fogon` (amarre trípode): «paso 1» a «paso 3» (las vueltas), «paso 4» y «paso 5» (los ahorcados, a 3 veces, con «Lo que aprieta son los ahorcados»), «paso 6» (el ballestrinque de cierre), «paso 7» (las patas se abren y el trípode se para, a 2 veces, al abrir la prueba) y «llenar» (la olla se llena, unos 5 s). Sin viento.
- `diagonales-de-la-mesa` (amarre diagonal): «paso 1» a «paso 4» (la vuelta de braza y las vueltas), «paso 5» y «paso 6» (los ahorcados, a 3 veces, con «y los ahorcados aprietan todo»), «paso 7» (el ballestrinque de cierre) y «ollas» (bajan a la mesa una tras otra, unos 6 s). Sin viento.
- `balde-en-el-poste` (ballestrinque doble): «paso 1» a «paso 6», «apretar» (el firme tira hacia abajo, a velocidad real) y «llenar» (el balde se llena y tira a lo largo del poste, unos 5 s). Sin viento.
- `saco-de-arroz` (constrictor): «paso 1» a «paso 5», «apretar» (tiran los dos extremos, a velocidad real) y «levantar» (el saco sube tomado de la tela, por encima del nudo, unos 4 s). Sin viento.
- `cuerda-en-el-gancho` (adujado): «paso 1» y «paso 2» (los senos, en la cuerda extendida en la tierra), «colgar» (su último cuadro es la aduja colgada del gancho, donde empieza la prueba), «sacar el seno» (con «Sacas el seno»), «deshacer» (con «deshaces las vueltas») y «caer» (con «y la cuerda cae»: se desenrolla en la tierra sin enredarse). Los pasos 3 a 7 no se ven: quedan en el corte. Sin viento.
- `balde-del-arroyo` (eslinga de barril): «paso 1» a «paso 4» (el medio nudo se abre y baja por el borde), «tensar» (la cuerda se tensa desde el puente y el extremo que sube engancha el anillo, a velocidad real), «despegar» (el balde se despega y queda quieto en el aire, unos 4 s) y «subir» (hasta el puente, en el plano de lejos, unos 6 s). Sin viento.
- `lona-de-la-lena` (fugitivo): «paso 1» a «paso 4», «apretar», «viento» (una sola ráfaga que solo crece y termina quieta: con tirones que van y vienen se afloja) y «soltar» (con «un tirón del chicote», justo después del viento; la lona sigue tirando).

El viento de cada escena dura lo que el video necesita, hasta unos 25 s en el reel con «por-que» alargado.

**Los árboles, plano por plano** (con la voz estimada: la mariposa 45 s, la margarita 40 y el puño 35):
- **Mariposa:** atar (para y hace; «mariposa», a 4 veces) · por qué («mariposa-cerca», a 1) · argollas (arma; «argollas», a 4 y a 2) · carga (uso; «carga», las cargas a 1 y el viento) · la argolla en el viento (sin voz; «farol-viento» → «mariposa-viento») · de lejos (cierre; «tendedero-a» → «tendedero-b»). El reel: la carga y de lejos; con «por-que», la mariposa en el viento en medio.
- **Margarita:** atar («margarita», a 4) · por qué («margarita-punta», a 1) · ropa (uso; «ropa», a 1) · la margarita tensa (sin voz) · de lejos («ropa» → «largo-lejos»). Sin construcción.
- **Puño de mono:** atar («puno», a 4) · por qué («puno-cerca», a 3) · lanzar (uso; «lanzar» → «rama», a 1) · colgada (sin voz; «puno-colgado») · de lejos («rama» → «rama-lejos»). Sin construcción.

**La tienda, plano por plano.** Todas van en el mismo orden: atar (para y hace, de cerca, a 4 veces) · por qué (más cerca, a 1) · la prueba de medio plano, con la voz del uso (3 s o más) · la prueba de cerca, sin voz al final (4 s, y 2,5 callados) · de lejos, con el cierre. El sol viene de −x, y las tomas de cerca van de ese lado salvo las de la entrada (la puerta mira a +x y queda a la sombra de la tienda: son las de la página aprobada) y la del árbol (con el sol de lado, porque el nudo mira a la tienda).
- **Ballestrinque:** estaca · estaca-cerca · estacas (arma; «perimetro», a 4) · tensar («perimetro-tenso») · estaca-tensa («estaca-cerca») · de lejos («perimetro» → «perimetro-lejos»).
- **Tensor ajustable** (el ejemplo 1): tensor (se ata y se corre, a 2) · tensor-cerca · ráfaga («viento-tela») · tensor en el viento («tensor-cerca») · de lejos («tensor» → «anilla-tensa» → «tienda-costado»).
- **Liberación rápida:** anilla · anilla-cerca · ráfaga («anilla-tensa», con la cuerda hasta la estaca y su tensor) · anilla en el viento («anilla-cerca») · soltar, con el cierre («anilla», y abre a «anilla-tensa» después del tirón).
- **Pescador:** pescador · pescador-cerca · ráfaga («viento-roto») · pescador en el viento · de lejos («viento-roto» → «tienda-costado»).
- **Media llave y dos cotes:** árbol · árbol-cerca · ráfaga («arbol-viento») · árbol en el viento · de lejos, callado (no lleva cierre).
- **Presilla de alondra:** palo · palo-cerca · colgar («linterna») · presilla cargada («palo-cerca») · de lejos («entrada» → «tienda-lejos»).
- **Rizo:** colchoneta · colchoneta-arriba (desde arriba, las dos U) · empujar · rizo plano · de lejos, callado (no lleva cierre).
- **Cabeza de turco:** pañoleta (sin atar) · por qué (la cámara le da la vuelta al anillo: «anillo-a», «anillo-b», «anillo-c»; no se mueve nada) · subir · anillo quieto · de lejos («panoleta» → «entrada»). La pañoleta, el gancho y la colchoneta todavía no están en el lugar (`tasks/historial/escenas.md`, «Lo que falta en la tienda»): sus tomas salen vacías en la hoja.

**El asta, plano por plano** (el sol viene de +y; las tomas de lejos, del mismo lado, y ninguna mira tan alto que se vea la pared del tazón sobre la foto, como pide `tests/test_lugares.py`):
- **Ocho:** atar («ocho», en la punta de la driza, junto a la cornamusa) · por qué («ocho-cerca») · correr (uso; «ocho» → «roldana», la cámara sube con el nudo) · trabado (sin voz, con el segundo tirón; «roldana-cerca») · de lejos («roldana» → «asta-entera»; Gabriel, 21 dic: «A»). **El asta cambió** (Gabriel, 9 dic: «Sí, cambia el asta»): la driza ya no es sin fin. Una cola corta cuelga del destorcedor de abajo, tras su ocho; la driza sube junto a la bandera al nudo aguja, pasa por la roldana, baja a la cornamusa y su punta cuelga unos 30 cm con el ocho (`OCHO_PUNTA`, `lugares.ocho_de_la_punta`), que se traba en la roldana cuando la bandera baja. Las tomas «ocho» y «ocho-cerca» pasaron a ese ocho; los planos no cambian.
- **Nudo aguja:** atar («aguja») · por qué («aguja-cerca») · la bandera (uso; sube y gira; «bandera-medio») · el nudo en el viento («aguja-cerca») · de lejos, callado (no lleva cierre; «aguja» → «bandera»).
- **Vuelta de cornamusa** (el ejemplo 2): atar (la bandera sube a 4 veces y la vuelta se hace; «cornamusa») · por qué («cornamusa-cerca») · ráfaga («bandera-medio») · la cornamusa en el viento · soltar, con el cierre (se suelta con «sacas el cote» y la bandera baja; «cornamusa» → «asta-baja»).
- **Amarre redondo:** atar (las vueltas; «amarre») · por qué (los ahorcados a 3 veces con «y los ahorcados», y con «Con la cuerda tensa» el otro amarre; «amarre-cerca» → «amarres», 8 s) · parar, sin voz (el asta se para con los vientos atados arriba y llegan a sus tres estacas, a 2 veces; «asta-se-para», de lejos, 4 s; Gabriel, 21 dic) · viento (la bandera sube a 2 veces y el viento mueve el asta; «asta-medio») · los amarres en el viento · de lejos («amarres» → «bandera»). El diseño ata los palos acostados; en el lugar el asta ya está parada, así que «amarre» y «amarre-cerca» miran el amarre de abajo parado. Si el motor los ata acostados, esas dos tomas siguen a la junta, como las de la mesa (`_mira_junta`).

**El comedor, plano por plano** (el sol viene de +y; las tomas nuevas van en `TOMAS["comedor"]` junto a las del as de guía, que no cambian):
- **Simple:** atar («ojal», con el sol de lado) · por qué («ojal-cerca») · correr (uso; «esquina-poste») · topado (sin voz; «ojal-cerca») · de lejos («esquina-alta» → «poste-lejos», más altas; Gabriel, 21 dic).
- **Ocho doble:** atar y enganchar («farol») · por qué («farol-cerca») · colgar («mesa-farol») · la gaza quieta · de lejos («farol» → «comedor-mesa»).
- **Vuelta de escota:** atar («escota») · por qué («escota-cerca») · ráfaga («esquina-c») · en el viento · de lejos («esquina-c» → «arbol-c»).
- **Pescador doble:** atar («anillo») · por qué («anillo-cerca») · ráfaga («esquina-a») · en el viento · de lejos («esquina-a» → «toldo-a»).
- **Prusik:** atar y correr («prusik») · por qué («prusik-cerca») · ráfaga («esquina-a») · en el viento · de lejos («esquina-a» → «toldo-a»).
- **Tensor:** atar («tensor-b») · por qué («tensor-b-cerca») · tensar, con la voz del uso («cumbrera-b») · en el viento · de lejos («cumbrera-b» → «toldo-b»). El cierre se dice y no se muestra.
- **Refuerzo de cabo:** atar («algodon») · por qué («algodon-cerca») · pasar («ojal-algodon») · la punta entera · de lejos, callado, abriéndose de «algodon» a «toldo-a», el toldo entero, como los otros nudos del comedor (no lleva cierre; Gabriel, 9 dic, «Pide cambios» a la hoja del comedor). El reel sigue terminando en «algodon».
- «toldo-a» y «toldo-b» son el toldo de lejos desde cada lado de la cumbrera, más cerca que «toldo»: desde una esquina, la cámara se alejaba de golpe.

**La leña, plano por plano** (el sol viene de −x, y las tomas de cerca van de ese lado):
- **As de guía español:** atar y poner las gazas («espanol») · por qué («espanol-cerca») · levantar (uso; «tronco-sube») · el tronco en el aire (sin voz; «espanol-arriba») · de lejos, callado («tronco-sube» → «rama-lejos»).
- **Vuelta de braza:** atar («braza») · por qué («braza-cerca») · subir (la primera frase del uso; «atado-sube») · arriba, callado (4 s; «braza-arriba») · soltar (la segunda frase: baja y se deshace; «atado-sube») · de lejos, callado («atado-sube» → «lena-oeste»).
- **Arnés de hombre:** atar una gaza («arnes») · por qué («arnes-cerca», y abre a «arneses» con las otras dos ya hechas) · arrastrar (uso; «arneses-tiran») · la gaza que tira (sin voz; «arnes-cerca») · de lejos, con el cierre («arneses-tiran» → «lena-sur»).
- **Silla de bombero:** atar y ajustar («silla») · por qué, con los cotes a velocidad real («silla-cerca») · arrastrar («silla-tira») · las gazas que tiran («silla-cerca») · de lejos, con el cierre («silla-tira» → «lena-norte»).
- **Fugitivo:** atar («poste») · por qué («poste-cerca») · viento (la primera frase del uso; «lona-viento») · aguanta (sin voz; «poste-cerca») · soltar (la segunda frase, con «un tirón del chicote»; «poste») · de lejos, callado («lona-viento» → «pila-lona»).

Al ver la hoja de la leña se corrigieron cuatro tomas: el poste del fugitivo, desde −x +y (detrás quedaba el árbol); el lejos del español, de lado (la rama se veía de punta), y los arneses que tiran y su lejos, por encima del tocón, que tapaba la cuerda.

**El fogón, plano por plano** (el sol viene de −x +y; las tomas van con el sol detrás, como las de cerca del lugar, con `dist`, `elev` y `giro`):
- **Amarre trípode:** atar, las vueltas («amarre», la del lugar aprobado) · por qué, los ahorcados y el ballestrinque de cierre («amarre-cerca») · llenar (uso: las patas se abren, el trípode se para y la olla se llena; «tripode», de medio plano) · el amarre cargado (sin voz; «amarre») · de lejos, con el cierre («tripode» → «fogon-lejos», en la misma dirección: la cámara se aleja sin girar). El diseño ata los palos juntos y acostados; en el lugar el trípode ya está parado, así que «amarre» mira el amarre arriba, como el amarre redondo en el asta. Si el motor lo ata acostado, esas tomas siguen a la junta.

Al ver la hoja del fogón se alejó «tripode» (el amarre salía cortado arriba).

**La cocina, plano por plano** (la de los pilotos con lo de T19; el sol viene de −x +y). Sus tomas van en `TOMAS["cocina"]` junto a las de los pilotos, que no cambian; `TOMAS` no entra en la huella de los pilotos.
- **Amarre diagonal:** atar («diagonal», la del lugar aprobado) · por qué, los ahorcados y el cierre («diagonal-cerca») · ollas (uso; «mesa-diagonal») · el cruce quieto (sin voz; «diagonal-cerca») · de lejos, con el cierre («mesa-diagonal» → «mesa-lejos»).
- **Ballestrinque doble:** atar («poste-balde») · por qué («poste-balde-cerca») · llenar («balde-colgado») · el nudo quieto · de lejos, con el cierre («balde-colgado» → «balde-lejos»). El nudo no está en el lugar (el balde está parado junto al poste, y colgarlo es del motor): sus tomas lo suponen en el poste 1 de la repisa, a 1 m. Si el motor lo ata a otra altura, se corren.
- **Constrictor:** atar («saco», la del lugar aprobado) · por qué («saco-cerca») · levantar («saco-sube») · la boca cerrada («saco-cerca») · de lejos, con el cierre («saco-sube» → «saco-lejos»).

**El almacén, plano por plano** (el sol viene de −x −y y da en el frente del perchero; las tomas van con el sol detrás):
- **Adujado:** atar, los senos en cámara rápida en la cuerda extendida («aduja-suelo») · por qué, desde arriba en dos senos seguidos, sin moverse nada («aduja-arriba») · soltar (uso: la aduja ya cuelga y se suelta, cada cosa con su palabra; «aduja-cae», de medio plano) · la cuerda en el suelo (sin voz; «cuerda-suelo») · de lejos, con el cierre («aduja-cae» → «almacen-lejos»). **Cómo leí el diseño:** «1, nudo: los senos en cámara rápida» son los pasos 1 y 2; «2, por qué: dos senos seguidos» es lo que se mira, no algo que se mueve; y «al abrir el plano, la aduja cuelga» deja los pasos 3 a 7 en el corte. La cuerda extendida no está en el lugar: sus tomas la suponen en la tierra, debajo del gancho, donde después cae.

**El arroyo, plano por plano** (el sol viene de −x; las tomas, desde la orilla, del lado del sol):
- **Eslinga de barril:** atar («balde», la del lugar aprobado) · por qué, la cuerda se tensa («balde-cerca», la eslinga de cerca del lugar) · despegar (uso; «balde-sube») · el balde quieto en el aire (sin voz; «balde-aire») · de lejos, con el cierre, la cámara sube con el balde hasta el puente («balde-sube» → «puente-lejos»).

**La previa de prueba del amarre redondo** (8 dic, con la ventana de la gestora, sola y dentro del candado; `python -m nudos video amarre-redondo --previa`, con voces): código 0, 0 fallas, 33 min en total. El atado, unos 2 min (19:03 a 19:05, guardado en `D:/nudos/cuadros/amarre-redondo/`, con la huella de main); las voces, unos 10 (22 locuciones nuevas, 7 vueltas a generar porque salieron mal); el video, 13 min (235,4 s), y el reel, 7,5 min (54,6 s). Quedan en `build/videos/amarre-redondo/` del worktree. «En la práctica» va de 165,0 a 203,7 s, sobre un cuadro quieto con el aviso, porque el motor no tiene la escena: con la voz real, el porqué dura 9,7 s en su plano de 12, el uso 4,2 s y quedan 2,8 s callados antes del cierre. Los tiempos de los planos calzan con la voz real; las tomas no se ven hasta que el motor tenga la escena.

**La prueba del suelo** (`tests/test_suelo.py`) recorría las claves de `PL.TOMAS` con los lugares de la utilería, que son solo el comedor y la cocina. Ahora toma los lugares de T19 de `nudos/lugares.py`, con las tablas de `escenas.py` que traen en el lote, como hace `render/blender/lugares.py`. Así las tomas de los 33 también pasan por «no salta en ninguna toma». Tarda unos 6 minutos.

**El reel de los 33** lo arma `_reel_33`: la prueba con la frase del reel y de lejos, callado; con «por-que», el nudo de cerca en medio.

## Para la próxima sesión

**Hoy (9 dic): los planos de los 33 están aprobados enteros.** La suite entera pasó, sola, con la ventana de la gestora: 2866 pasan y 61 se saltan, en 19 min. Solo falta integrar la rama `claude/planos-33-1282df` en `main`. Lo de abajo era el arranque de la tarea y ya está hecho.

1. Lee el diseño de los 33 en `tasks/t/practica.md`: «La regla para los 36» y las tres tandas («La primera tanda de los 33», «La segunda…», «La tercera…»). Cada tanda dice qué se ve en cada idea. En `tasks/t/t22c.md` («Diseño») y en `tasks/historial/escenas.md` («Los lugares de T19» y lo que sigue) están los lugares y sus tomas. Mira cómo están hechos los planos de los pilotos en `nudos/planos.py`.
2. Agrupa los 33 por lugar y empieza por el lugar con más nudos que ya atan. Hoy atan sin fallas con `main` el amarre redondo y el trípode; en la rama del atado de los 33 (`claude/atado-33-b2f9cc`, sin integrar), también el tensor ajustable, el ocho, el simple, la ballestrinque, la media llave y dos cotes, la presilla de alondra, la liberación rápida y la margarita, y los pasos 2 y 3 del fugitivo y del ocho doble (8 dic). La mariposa y el puño de mono no atan. Pregúntale a la gestora cuáles van al día.
3. Escribe los planos de un lugar, con sus pruebas. Dibuja una hoja con un cuadro quieto de cada toma, en baja resolución y con la ventana de la tarjeta, y pídele a la gestora que se la muestre a Gabriel. Sigue con el lugar siguiente solo cuando Gabriel lo apruebe.

## Qué falta

- [x] Los planos y el reel de cada uno de los 33, escritos y con sus pruebas, aprobados por Gabriel lugar por lugar (el último, el refuerzo de cabo corregido, 9 dic).
- [x] Una previa de prueba de un nudo que ya ate, para ver que el montaje toma sus planos (el amarre redondo, df5c136).
- [x] La suite entera, sola, con la ventana de la gestora (9 dic): 2866 pasan, 61 se saltan, 19 min.

## Qué espera a Gabriel

- Nada: los nueve lugares están aprobados (tienda, árboles y asta el 8 dic; comedor, leña, fogón, cocina, almacén, arroyo, el asta nueva y el refuerzo corregido el 9 dic).

## Archivos y órdenes

- `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`, `cuadros`), `nudos/lugares.py` y `render/blender/lugares.py` (los lugares aprobados).
- **No toques** `nudos/animar.py`: es del atado de los 33, que está en curso, y cambia la huella del atado. Tampoco `nudos/utileria.py`, que entra en la huella de «En la práctica»: cambiar una toma ahí vuelve a atar los pilotos. Los planos de los tres pilotos no cambian. Las especificaciones (`specs/<slug>.yaml`) no se tocan sin avisarle a la gestora.
- Si cambia una toma de la mesa, su cámara también va en `nudos/pasto.py` (`tests/test_pasto.py` lo dice).
- La máquina: una corrida pesada en el procesador y otra en la tarjeta a la vez. El atado de los 33 tiene hoy la ventana del procesador. Las ventanas las da la gestora. Todo lo que use la tarjeta corre dentro del candado de videos-scout: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con la carpeta de Videos Scout en `PYTHONPATH`, después del worktree.
- D1: nada que sostenga, suba o baje a una persona; en YouTube, ni «rescate» ni «escalada».
