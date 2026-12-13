# Capítulos 3 y 4 — IA/Sistemas Expertos/Simulación · Desarrollo de la aplicación

> Transcripción automática del documento original de la tesis (`tesis2ab.doc`, UTN, 2000), extraída con `antiword`. Texto fiel; las figuras, tablas y fórmulas con formato especial no se conservan. Para la versión oficial, consultar el documento original.

---

# CAPITULO III

## 3. INTELIGENCIA ARTIFICIAL, SISTEMAS EXPERTOS Y SIMULACIÓN

### 3.1 INTELIGENCIA ARTIFICIAL

#### 3.1.1 INTRODUCCION A LA INTELIGENCIA ARTIFICIAL

Este es un claro ejemplo de lo que podría ser una conversación de un humano
con una máquina en el futuro, aunque actualmente estamos muy lejos de
llegar a esto.

Fig. 58 - El amanecer de una nueva ciencia

#### 3.1.2 ¿QUÉ ES LA INTELIGENCIA ARTIFICIAL?

Para entender el alcance de la inteligencia artificial sería interesante
primero definir el concepto de inteligencia humana, lo cual con seguridad
nos resultará una tarea bastante difícil, por no decir imposible. ¿Es acaso
la inteligencia humana la capacidad de razonar? ¿Es talvez la habilidad
para adquirir y aplicar conocimiento? ¿Es la habilidad de manipular y
procesar información?. En realidad la inteligencia humana parece ser una
amalgama de muchas aptitudes para representar y procesar información.

Bajo este esquema propuesto, sería aún más difícil definir lo que se
entiende por inteligencia artificial, sin embargo, a manera de ensayo
consideremos para posterior análisis varias definiciones:

➢ “Los objetivos principales de la inteligencia artificial consisten en
construir computadoras más útiles y en entender los principios que
hacen posible la inteligencia”
➢ “La inteligencia artificial es la rama de las Ciencias de Computación
que se relaciona con el diseño de sistemas inteligentes, esto es,
sistemas que exhiban las características que se asocian en la conducta
humana como inteligencia: entendimiento de un lenguaje, aprendizaje,
razonamiento, resolución de problemas, etc.”
➢ “Inteligencia artificial es el estudio de las facultades mentales por
medio de modelos computacionales”

Sintetizando estas tres definiciones y tomando sus factores esenciales:

“Inteligencia artificial es la rama de las Ciencias de Computación que
estudia las aptitudes del ser humano para representar y procesar
información generando como consecuencia modelos computacionales que
permitan el diseño de sistemas de cómputo que exhiban las características
asociadas con la inteligencia humana”
Es interesante anotar que a partir de la definición dada se pueden deducir
varias etapas a aplicarse cuando se investiga problemas de la inteligencia
artificial:

➢ Estudio de las aptitudes del ser humano para representar y procesar
información. (Inteligencia Humana).
➢ Modelización de las aptitudes asociadas con la inteligencia humana
(modelos de representación y procesamiento).
➢ Implantación computacional de los modelos especificados.
➢ Experimentación computacional con los modelos propuestos e
implantados que permitan un proceso de reciclaje hacia la primera
etapa, produciéndose los ajustes consecuentes.

De lo expuesto se puede deducir que la inteligencia artificial no es solo
de interés para computólogos e ingenieros quienes pretenden usarla como
herramienta para resolver problemas de dificultad; debe ser aplicada
también por sicólogos, filósofos, educadores y lingüistas para quienes la
inteligencia artificial por medio de la experimentación les permitirá una
mayor profundización en sus teorías. Así como el conocimiento psicológico
acerca del procesamiento humano de la información permite su modelización
computacional, también las teorías de la experimentación sobre tales
modelos implantados en el computador sugieren posibilidades y técnicas que
permitan una mayor comprensión de la inteligencia humana.

#### 3.1.3 ORÍGENES DE LA INTELIGENCIA ARTIFICIAL

La inteligencia artificial tuvo sus orígenes en dos corrientes científicas
que aparecieron inclusive antes de lo que actualmente conocemos como
ciencias de Computación. La primera es la que se refiere a la lógica
matemática, la cual ha tenido un rápido desarrollo a partir de fines del
siglo XIX. La lógica Matemática permite una formalización de algunos
aspectos del razonamiento, los cuales usados por la inteligencia artificial
han permitido la implantación exitosa en computadoras de sistemas lógicos –
deductivos. La segunda se relaciona con la teoría de computación, la cual
estudia la naturaleza abstracta de la computación relacionándola con un
procesamiento simbólico.

Es interesante anotar que la teoría de computación tiene sus orígenes en
las investigaciones de Church y Turing, que se produjeron incluso antes de
que los primeros computadores numéricos sean diseñados. Turing, quien es
considerado el padre de la inteligencia artificial, propuso un modelo no-
numérico de computación simple y universal; para turing los números no son
esenciales en computación, son tan solo una máquina computacional. La
teoría de computación es el enlace entre la noción de formalización del
razonamiento y los computadores actuales.

A partir de sus orígenes, la inteligencia artificial humana, ha permitido
la investigación de diferentes tipos de computación y diferentes maneras de
describirlas, con el propósito son solo de crear máquinas “inteligentes”,
sino también de descifrar los fundamentos de la inteligencia. La mayoría de
la ramas de las Ciencias de Computación se interesan en el diseño de nuevos
algoritmos, nuevos lenguajes y nuevos computadores para realizar tareas
tales como resolver ecuaciones, ordenar alfabéticamente listas de nombres,
preparar nóminas de pagos, las mismas que se realizan mediante métodos que
nos son fácilmente explicables. Sin embargo, los humanos no podemos
explicarnos cuál es el método que usamos para decidir que movimiento
realizar en una partida de ajedrez, cómo reconocer que dos oraciones
significan lo mismo, cómo reconocer que dos imágenes corresponden a la
misma escena vista desde diferentes puntos. Tales son entre otras las
preguntas que se pretende actualmente responder mediante la inteligencia
artificial [IA-002].

#### 3.1.4 ALCANCE DE LA INTELIGENCIA ARTIFICIAL

La inteligencia artificial tiene aplicación en prácticamente todas las
actividades que requieren no sólo la computación tradicional sino cierto
tipo de computación que pueda asociarse con nuestra noción de inteligencia.
Serían innumerables las aplicaciones de la inteligencia artificial, sin
embargo, por fines metodológicos pueden agruparse en diversos dominios, que
no son entre sí totalmente independientes, dicho de otra manera, es posible
que un proyecto de inteligencia artificial se relacione con varios e
incluso todos los aspectos de inteligencia agrupados de acuerdo a nuestras
facultades mentales, los cuales detallamos ordenadamente a continuación en
un relativo orden cronológico de desarrollo:

a) Resolución de problemas y razonamiento lógico.- Los primeros éxitos
de la inteligencia artificial se dieron cuando se crearon programas
que podrían resolver rompecabezas y jugar damas, ajedrez. Las técnicas
de búsqueda y reducción de problemas permitieron que se puedan
analizar varios movimientos en avance y dividir problemas complejos en
subproblemas más simples.

Mediante tales técnicas se han producido programas que jueguen damas y
backgammon a niveles de campeonato; sin embargo los mejores programas
de ajedrez juegan a nivel de experto, pero no de maestros.
Evidentemente en el juego de ajedrez no es suficiente “ver” jugadas de
avance, hacen falta conocimientos de estrategia, táctica y elaboración
de planes que quieren una mayor profundización y abstracción.

Se han desarrollado programas que integran simbólicamente fórmulas
matemáticas, los mismos que han tenido amplia acogida entre los
científicos e ingenieros. Tales programas han dado lugar a la
aparición de una disciplina propia enmarcada en las Ciencias de
Computación denominada Computación simbólica. Algunos de tales
programas pueden incluso auto-mejorar su rendimiento por medio de una
apropiada presentación de experiencias anteriores. Tempranamente en el
desarrollo de la inteligencia artificial se crearon programas que por
medio de deducción lógica podían “presar” teoremas a partir de
conjuntos de axiomas. Tales métodos, a diferencia de otras técnicas de
inteligencia artificial, son susceptibles de demostración como
completos y consistentes, esto es, siendo los axiomas verdaderos, se
puede probar que un teorema es verdadero si y sólo si es deducible de
los axiomas.

b) Procesamiento de lenguaje natural.- Como de la investigación
correspondiente a este dominio se han escrito programas para responder
preguntas formuladas en Inglés a partir de bases de datos internas,
para traducir oraciones de lenguaje humano (natural) a otro, para
procesar un conjunto limitado de instrucciones dadas en inglés escrito
y hablado, para adquirir conocimiento por medio de la lectura de
material de texto construyendo la correspondiente base de datos. Los
sistemas desarrollados han sido útiles para ciertas aplicaciones
específicas, pero bajo ningún concepto pueden siquiera comparárselos
con las capacidades humanas correspondientes a este dominio.

c) Aprendizaje.- Uno de los aspectos más importantes de la inteligencia
humana es la aptitud para aprender. Han existido ciertos esfuerzos
interesantes, inclusive ciertos programas que se modifican en base a
ejemplos anteriores (programación automática), pero en general el
dominio de aprendizaje ha progresado muy poco en inteligencia
artificial.

d) Robótica y Visión.- Un dominio que está despertando cada vez mayor
interés por parte de los científicos que trabajan en inteligencia
artificial es la robótica. La robótica procura la construcción de
programas que manejen robots o partes de ellos. Así por ejemplo se han
analizado métodos para encontrar los movimientos óptimos de brazo de
robot, se han estudiado métodos de planificación de secuencias de
acciones para cumplir los objetivos propuestos para un robot. A pesar
de que han construido sistemas robóticos complejos, la mayoría de los
miles de robots existentes en la industria, han sido programados para
realizar tareas simples y repetitivas. Se han realizado ciertos
estudios de aprendizaje en robótica.
La mayoría de robots construidos son “ciegos”. Un dominio importante
de la inteligencia artificial es el procesamiento de información
visual; se han escrito programas que permiten reconocer objetos y
formas en escenas visuales e inclusive identificar pequeños cambios
entre una escena y la siguiente por ejemplo para reconocimiento aéreo.
Evidentemente falta aún mucho por desarrollar en el dominio de la
visión, siendo claro que está íntimamente ligado a la robótica.

e) Sistemas Expertos.- Recientemente el dominio de sistemas expertos,
conocido también como Ingeniería del Conocimiento, ha sobresalido como
un medio útil y susceptible de éxito dentro de la aplicación de las
técnicas de inteligencia artificial. El usuario interactúa con un
sistema experto en un “dialogo de consulta”. Los sistemas expertos
experimentales que actualmente funcionan como consultores en Áreas
tales como análisis de datos químicos y geodésicos, configuración de
sistemas de cómputo, ingeniería estructural, diagnósticos médicos,
etc., han tenido altos niveles de confiabilidad y rendimiento. Los
sistemas expertos interactúan con los expertos humanos en la modalidad
de “adquisición de conocimientos” y con los usuarios humanos en la
modalidad de “consulta”. La investigación desarrollada en sistemas
expertos ha procurado que los mismos tengan la habilidad de explicar
los motivos de su razonamiento al usuario, con lo cual el sistema gana
en confiabilidad por parte del usuario y permite la detección de
errores por parte del experto humano. El tema central de la
investigación en este dominio constituye el proceso de adquisición del
conocimiento.

#### 3.1.5 HERRAMIENTAS DE LA INTELIGENCIA ARTIFICIAL

La inteligencia artificial usa para la implantación y experimentación de
sus técnicas sobre los diferentes dominios los lenguajes de programación:
Prolog y Lisp, los cuales están íntimamente relacionados con dos tendencias
dentro de la teoría de programación conocidas como Programación Lógica y
Programación Funcional, respectivamente, las cuales se apartan de las
técnicas de programación tradicionales, íntimamente ligadas al hardware
convencional modelado por Ven Neumann. Tanto Lisp como Prolog trabajan bajo
un modelo no-numérico, simbólico de computación. En el presente documento
se analizarán los conceptos fundamentales de programación lógica y su
implantación computacional por medio del lenguaje Prolog [IA-004].

#### 3.1.6 LENGUAJES DE PROGRAMACIÓN

En principio, cualquier lenguaje de programación puede ser utilizado.

Siendo así de amplio el espectro del cual se puede escoger un lenguaje para
programar un sistema basado en conocimiento, se debe considerar como factor
importante de decisión, la extensión en la cual el lenguaje cubre o se
adecua a los requerimientos de diseño. Atendiendo a la forma de estructurar
sus instrucciones, se los puede dividir en:

➢ IMPERATIVOS: PASCAL, C/C++
➢ FUNCIONALES: LISP
➢ DECLARATIVOS: PROLOG, CHIP, OPS5
➢ ORIENTADOS A OBJETOS: SmallTalk, Hypercard, CLOS

Tradicionalmente LISP y PROLOG han sido los lenguajes que se han utilizado
para la programación de sistema basado en conocimiento.

Estos lenguajes ofrecen características especialmente diseñadas para
manejar problemas generalmente encontrados en inteligencia artificial. Por
este motivo se los conoce como lenguajes de Inteligencia Artificial.

Una de las principales características que comparten los lenguajes LISP y
PROLOG, como consecuencia de su respectiva estructura, es que pueden ser
utilizados para escribir programas capaces de examinar a otros programas,
incluyendo a ellos mismos. Esta capacidad se requiere, por ejemplo, para
hacer que el programa explique sus conclusiones.

Esto sólo puede hacerse si el programa tiene la capacidad de examinar su
propio modo de operación.

##### 3.1.6.1 LISP

Su nombre se deriva de LISt Processor. LISP fue el primer lenguaje para
procesamiento simbólico. John McCarthy lo desarrolló en 1958, en el
Instituto de Tecnología de Massachusetts (MIT), inicialmente como un
lenguaje de programación con el cual los investigadores pudieran
implementar eficientemente programas de computadora capaces de razonar.
Rápidamente LISP se hizo popular por su capacidad de manipular símbolos y
fue escogido para el desarrollo de muchos sistemas de inteligencia
artificial.

Existen varios dialectos de LISP en el mercado informático, sin embargo
COMMON LISP puede considerarse como el estándar de facto. Actualmente, LISP
se lo utiliza en varios dominios que incluyen la escritura de compiladores,
sistemas para diseño VLSI, sistemas para diseño mecánico asistido por
computadora (AUTOCAD), animaciones gráficas y sistemas basados en
conocimiento.

##### 3.1.6.2 PROLOG

PROgramming in LOGic (PROLOG), es otro de los lenguajes de programación
ampliamente utilizados en inteligencia artificial.

PROLOG fue desarrollado en Francia, en 1973 por Alain Colmenauer y su
equipo de investigación en la Universidad de Marseilles.

Inicialmente fue utilizado para el procesamiento de lenguaje natural, pero
posteriormente se popularizó entre los desarrolladores de aplicaciones de
inteligencia artificial por su capacidad de manipulación simbólica.
Utilizando los resultados del grupo francés, Robert Kowalski de la
Universidad de Edimburgo, en Escocia, desarrolló la teoría de la
programación lógica. La sintaxis propuesta por Edimburgo, se considera el
estándar de facto del PROLOG.

A partir de 1981 tuvo una importante difusión en todo el mundo,
especialmente porque los japoneses decidieron utilizar PROLOG para el
desarrollo de sus sistemas de computación de quinta generación.

Actualmente existen varios dialectos del PROLOG para diferentes
plataformas.

##### 3.1.6.3 OPS5

Official Production System 5 (OPS5), es un lenguaje para ingeniería
cognoscitiva que soporta el método de representación del conocimiento en
forma de reglas. Incorpora un módulo unificador, un intérprete que incluye
un mecanismo de encadenamiento progresivo, y herramientas para edición y
depuración de los programas. OPS5 es un miembro de la familia de lenguajes
de programación desarrollados en la Universidad Carnegie - Mellon. Varias
compañías han desarrollado implementaciones comerciales de OPS5, para
diferentes plataformas.
�

#### 3.1.7 SISTEMAS BASADOS EN CONOCIMIENTO

Los métodos generales desarrollados para la resolución de problemas y
técnicas de búsqueda al inicio de la era de la inteligencia artificial
demostraron no ser suficientes para resolver los problemas orientados a las
aplicaciones, ni fueron capaces de satisfacer los difíciles requerimientos
de la investigación. A este conjunto de métodos, procedimientos y técnicas,
se lo conoce como Inteligencia Artificial Débil. La principal conclusión
que se derivó de este trabajo inicial fue que los problemas difíciles sólo
podrían ser resueltos con la ayuda del conocimiento específico acerca del
dominio del problema.

La aplicación de estas ideas dio lugar al desarrollo de los denominados
Sistemas Basados en Conocimiento (Knowledge Based Systems) y al
aparecimiento de la Ingeniería Cognoscitiva, como una rama de la
Inteligencia Artificial, que estudia los sistemas basados en el
conocimiento. La definición de un sistema basado en conocimiento puede ser
simplemente la siguiente:

Es un sistema computarizado capaz de resolver problemas en el dominio en el
cual posee conocimiento específico

La solución es esencialmente la misma que hubiera dado un ser humano
confrontado con idéntico problema, aunque no necesariamente el proceso
seguido por ambos puede ser igual.

El simple concepto dado, puede causar confusión ya que muchos sistemas
basados en programas convencionales podrían ser incorrectamente
categorizados como sistemas basados en conocimiento. Esta inconsistencia
puede ser aclarada, sobre la base de tres conceptos fundamentales que
distinguen a los sistemas basados en conocimiento de los programas
algorítmicos convencionales y de los programas generales basados en
búsqueda (Inteligencia Artificial débil):

➢ La separación que existe entre el conocimiento, y la forma cómo éste
es utilizado.
➢ El uso de conocimiento específico de un determinado dominio.
➢ La naturaleza heurística, antes que algorítmica del conocimiento
utilizado.

Dicho de una manera simple, los programas convencionales utilizan
algoritmos para resolver problemas, mientras que los sistemas basados en
conocimiento resuelven problemas donde las soluciones algorítmicas no
existen o son muy costosas para ser implementadas [IA-006].

### 3.2 SISTEMAS EXPERTOS

#### 3.2.1 INTRODUCCION A LOS SISTEMAS EXPERTOS

Los programas de Inteligencia Artificial que tratan de realizar las
funciones de un experto y que poseen una base de conocimientos respecto a
tareas específicas son llamados Sistemas Expertos o Sistemas Basados en
Conocimiento. Para desarrollar un Sistema de Inteligencia Artificial es
necesario que se consideren los siguientes criterios:

➢ Definir el problema de forma específica.
➢ Analizar el problema con el propósito de identificar las
características más importantes que permitan hallar la técnica
adecuada para la resolución del problema.
➢ Representar el conocimiento necesario para la solución del problema.
➢ Escoger la técnica y buscarle una solución al problema.

#### 3.2.2 DEFINICION DE SISTEMA EXPERTO

Un Sistema Experto es un programa cuya base de conocimientos contiene el
conocimiento utilizado por expertos humanos. Por lo tanto provee respuestas
que serían las mismas que daría una persona experta en determinada área. Un
Sistema Experto difiere de un programa convencional (el cual está formado
por : Datos y el Algoritmo) en la forma en la que el conocimiento es
representado y procesado.

A menudo, los dos términos: Sistemas Expertos y Sistemas Basados en
Conocimiento son usados indistintamente, ambos representan las aplicaciones
más difundidas de Inteligencia Artificial. Los Sistemas Expertos cuyo
conocimiento es representado por reglas son llamados sistemas basados en
reglas.

El área del intelecto humano que procura ser capturado en un Sistema
Experto es llamado dominio de la tarea. Las tareas hacen referencia a
algunos objetivos orientados y soluciones a problemas. El dominio se
refiere al área en la cual la tarea está siendo llevada a cabo. Las tareas
típicas involucran : diagnósticos, planificación, configuración y diseño.

Hoy en día existen varias formas para construir un Sistema Experto.

Una alternativa sería desarrollarlo por completo o sino podrían emplearse
herramientas de desarrollo conocidas como “Shells” [SE-002].

#### 3.2.3 INGENIERIA DEL CONOCIMIENTO

La disciplina que se encarga de la construcción de un Sistema Experto se
conoce como Ingeniería del Conocimiento y quienes lo practican se denominan
ingenieros del conocimiento. El ingeniero del conocimiento entrevista y
observa a expertos humanos con el propósito de aprender el conocimiento de
los expertos. Dicho ingeniero debe asegurarse de que el computador disponga
de todo el conocimiento necesario para solucionar un problema, además debe
escoger una o varias formas para representar el conocimiento requerido (por
ejemplo, modelos de símbolos en la memoria del computador). También debe
asegurarse de que el computador pueda usar eficientemente dicho
conocimiento a través de la selección de métodos de razonamiento
apropiados.

La adquisición de conocimientos es el proceso de adquirir conocimiento de
los expertos humanos o de otras fuentes. La representación del conocimiento
es el método utilizado para codificar el conocimiento que va a ser usado
por el Sistema Experto.

Los métodos de representación del conocimiento incluyen reglas, estructuras
y casos. El proceso de representación del conocimiento consiste en colocar
el conocimiento en reglas, casos o modelos.

Los casos consisten de información acerca de una situación, la solución,
los resultados de utilizar esa solución, atributos claves que pueden ser
usados para buscar rápidamente patrones similares de atributos. Un experto
resuelve problemas por medio de la restricción del dominio, con el
propósito de incluir conocimiento relevante y significativo.

#### 3.2.4 REGLAS

Un sistema experto debe contar con el suficiente conocimiento con el
propósito de resolver problemas de la vida real, para ello es necesario que
dicho conocimiento pueda representarse de forma apropiada.

Una de las formas de representación del conocimiento declarativo son las
reglas. Una regla consiste de dos partes: IF y THEN (también llamadas
condición y acción).

IF hace referencia a un conjunto de condiciones combinadas lógicamente. La
parte de conocimiento representada por la producción de reglas es relevante
puesto que es desarrollada solamente si la parte IF de la regla es
satisfecha, consecuentemente la parte THEN debe ser concluida, es decir que
se debe ejecutar una acción. La acción podría incluir:

➢ Acciones que produzcan una salida exterior como imprimir un mensaje
en un terminal.
➢ Que se pruebe otra regla, por ejemplo la regla número x.
➢ Añadir una nueva verdad (regla) a la Base de Datos.

Las reglas pueden ser: reglas específicas, reglas prioritarias, reglas
heurísticas, reglas codificadas, o reglas que se encadenen unas con otras.

El razonamiento basado en reglas utiliza sentencias IF-THEN y el
encadenamiento de estas sentencias puede ser de dos tipos. Si el
encadenamiento empieza a partir de un conjunto de condiciones y debe llegar
a alguna conclusión, entonces este método es llamado “encadenamiento hacia
adelante”. Las reglas también pueden tener un “encadenamiento hacia atrás”
en donde se conocen las conclusiones y se trata de retornar a las
condiciones de las reglas. Tanto las reglas con encadenamiento hacia
adelante así como las reglas con encadenamiento hacia atrás son manipuladas
por el motor de inferencia.

#### 3.2.5 ESTRUCTURA DE UN SISTEMA EXPERTO

Un Sistema Experto está formado por los siguientes componentes:

➢ Interfaz.- Sirve para que se pueda realizar una consulta en un
lenguaje lo más natural posible.
➢ Motor de Inferencia.- Este puede simular la estrategia de solución de
un experto.
➢ Base de Conocimientos.- Contiene el conocimiento de los hechos de las
experiencias de los expertos de un dominio determinado.
➢ Base de Hechos.- Es el conjunto de información permanente de
cualquier resolución.
➢ Editor.- Es empleado para la adquisición de conocimientos.

#### 3.2.6 MECANISMOS DE BUSQUEDA

Dentro de los mecanismos de búsqueda un motor de inferencia puede utilizar
dos técnicas para encontrar la solución:

1) Búsqueda no ordenada: que puede ser aleatoria o heurística

➢ Aleatoria: Se sigue toda la base de conocimientos de forma exhaustiva
➢ Heurística: Se divide la base de conocimientos en partes, y sólo se
busca en aquellos módulos en los cuales se pueden encontrar las
soluciones, acercándose a la más óptima dependiendo del conocimiento
heurístico que tenga el Sistema Experto

2) Búsqueda ordenada: Se basa en el encadenamiento del conocimiento

Este encadenamiento se consigue haciendo que el consecuente de una regla se
convierta en el antecedente de la siguiente regla a considerar. El
encadenamiento genera estructuras en forma de árbol. El encadenamiento
termina cuando se encuentra la solución o el conjunto de soluciones.

El encadenamiento puede ser:

➢ Encadenamiento hacia adelante.
➢ Encadenamiento hacia atrás.
➢ Encadenamiento mixto.

##### 3.2.6.1 ENCADENAMIENTO HACIA ADELANTE

Conocido como encadenamiento deductivo, consiste en enlazar los
conocimientos a partir de los datos para encontrar la solución al problema.

Se basa en el siguiente principio:

Si A entonces B y,
A es verdad, entonces podemos deducir que,
B es también verdad.

##### 3.2.6.2 ENCADENAMIENTO HACIA ATRÁS

Conocido como encadenamiento inductivo, consiste. en probar que un objetivo
es cierto en base a unos hechos y en base a unos conocimientos.

Se basa en el siguiente principio:

Si A entonces B y, B es falso, entonces podemos inducir que,
A es también falso.

##### 3.2.6.3 ENCADENAMIENTO MIXTO

Consiste en utilizar el encadenamiento hacia adelante para encontrar un
conjunto de soluciones y luego utilizar el encadenamiento hacia atrás para
verificar las soluciones.

#### 3.2.7 LIMITACIONES DE UN SISTEMA EXPERTO

Los principales problemas que limitan un Sistema Experto son:

➢ Representación temporal del conocimiento.
➢ Representación espacial del conocimiento.
➢ Reconocimiento limitado de sus habilidades.
➢ Manejo inconsistente del conocimiento.
➢ Incapacidad para ejecutar una adquisición del conocimiento.

#### 3.2.8 VENTAJAS DE UN SISTEMA EXPERTO

A pesar de las limitaciones que poseen los Sistemas Expertos, también
podemos mencionar algunas ventajas que presentan:

➢ PERMANENCIA:
Los sistemas expertos no olvidan, mientras que los humanos podrían
hacerlo.

➢ REPRODUCIBILIDAD:
Se puede obtener muchas copias de un Sistema Experto, cosa que no
sería factible con un experto humano.

➢ EFICIENCIA:
Un sistema experto podría incrementar la eficiencia y a la vez
reducir costos.

➢ DOCUMENTACION:
Un sistema experto puede proveer documentación permanente de los
procesos de decisión.
➢ AMPLITUD:
El conocimiento de múltiples expertos humanos puede ser combinado
en un único sistema experto.

#### 3.2.9 DESVENTAJAS DE LOS SISTEMAS EXPERTOS

Las desventajas que pueden encontrarse en los Sistemas Expertos son:

➢ SENTIDO COMUN:
Una gran ventaja de las personas es que poseen sentido común, y aún
no se conoce como transmitirlo a los sistemas expertos.

➢ CREATIVIDAD:
Los expertos humanos podrían responder creativamente a una
situación inusual, mientras que un sistema experto no.

➢ APRENDIZAJE:
Los humanos se adaptan automáticamente a situaciones cambiantes
mientras que los sistemas expertos deberían ser explícitamente
modificados. Cabe anotar que el razonamiento basado en casos y las
redes neuronales son métodos que pueden incorporar aprendizaje.

➢ EXPERIENCIA SENSORIAL:
Las personas tienen oportunidad de percibir experiencias
sensoriales en contraposición con los sistemas expertos que
necesariamente dependen de una entrada simbólica.

➢ DEGRADACION:
Los sistemas expertos no pueden resolver problemas cuando éstos
rebasan su área de conocimiento experto [SE - 004].

#### 3.2.10 NUCLEO DE SISTEMAS EXPERTOS

##### 3.2.10.1 ¿QUÉ ES UN SHELL?

El concepto de Shell se aplica aquí en un sentido muy amplio; contiene
entornos de programación y otros métodos auxiliares. Esta ampliación del
concepto sirve para diferenciarse de las herramientas software generalmente
conocidas bajo el nombre de Tools.

El nombre shell viene de este ser del intérprete del orden una envoltura, o
'shell,' alrededor del grano del sistema operativo. Los requisitos
principales de un shell son una facilidad por hacer entrada de en alguna
parte y la habilidad actuar en esa entrada.

##### 3.2.10.2 ESTRUCTURA DE UN SHELL

Un Shell consta de los siguientes componentes:

➢ Interfaz
➢ Motor de Inferencia (o Kernell)
❖ Motor de Desarrollo

Trazador

❖ Módulo de Aprendizaje
➢ Base de Conocimientos
➢ Base de Hechos
➢ Editor

##### 3.2.10.3 INTERFAZ�

Constituye la forma directa de interacción y comunicación ya sea con el
usuario, el experto o archivos externos de información con las diferentes
partes de un Sistema Experto o del un Shell. Está compuesta por pantallas
que contienen: ventanas (para desplegar mensajes de error, de ayuda),
menús, iconos; con el propósito de que se convierta en una interfaz
amigable e inteligente.

##### 3.2.10.4 MOTOR DE INFERENCIA

Conocido también como intérprete de reglas, es un software que selecciona,
decide, interpreta, analiza y procesa el conocimiento (las reglas, casos,
objetos y experiencia basada en hechos de una situación dada) sobre la base
de hechos a fin de encontrar la solución buscada.

Además establece cual será la próxima regla a ejecutarse. El mecanismo de
inferencia debe ser independiente de los hechos y el conocimiento.

El motor de inferencia está compuesto por: el motor de desarrollo, el
trazador y el módulo de aprendizaje.

###### 3.2.10.4.1 MOTOR DE DESARROLLO

El motor de inferencia posee dos modos de funcionamiento que son: de
desarrollo y de producción. El modo de desarrollo o Motor de Desarrollo, es
utilizado en la fase anterior a la de producción. Se encarga de probar las
reglas, verificar que exista coherencia y descubrir reglas que conducen a
caminos sin solución.

###### 3.2.10.4.2 TRAZADOR

Realiza un seguimiento de los razonamientos del motor de inferencia tanto
en el modo de desarrollo como en el de producción. Puesto que en el modo de
desarrollo se debe evitar aquellas reglas que conduzcan a caminos sin
salida, el trazador debe ser capaz de: eliminar, agregar o modificar
reglas.

A menudo, en el modo de producción existen hechos inciertos que el motor
de inferencia no puede resolverlos por si solo y que son necesarios para
efectuar su razonamiento, es así que el trazador realizará al usuario
ciertas preguntas que permitan aclarar aquellos hechos desconocidos o
dudosos y decidirá si son verdaderos o no.

###### 3.2.10.4.3 MODULO DE APRENDIZAJE

El motor de desarrollo generalmente se encuentra enlazado al módulo de
aprendizaje, el cual obtiene metareglas asociadas a ciertos estados de la
Base de datos. Si se produce repetición de algunos de éstos estados
entonces se aplica la metaregla para llegar directamente a la solución.

El Motor de Inferencia de un shell puede variar desde uno personalizado
(para el caso de un Sistema Experto) hasta algunos shells con un motor de
inferencia más inteligente que puede incluir funciones de aprendizaje que
permiten a partir de ejemplos resueltos obtener reglas más eficientes que
conducen a la solución de un problema específico.

##### 3.2.10.5 BASE DE CONOCIMIENTOS (O BASE DE REGLAS)

Almacena mucho del conocimiento “experto” para solucionar problemas. La
representación de dicho conocimiento, experiencia, sabiduría es a menudo
representada por reglas del tipo IF-THEN, por tanto si la condición
(verdad) se encuentra en la Base de Datos entonces se ejecutará la acción.
Además cabe mencionar la BASE DE DATOS GLOBAL que sirve como un
almacenamiento temporal para guardar cada una de las aserciones
realizadas por el sistema y que podrían ser de interés, es decir que nos
muestra un estatus del sistema. Se encuentra directamente relacionada con
el Motor de Inferencia, el cual puede extraer y almacenar información en
ella.

##### 3.2.10.6 BASE DE HECHOS�

Es el conjunto de información permanente de cualquier resolución. La
diferencia entre hechos y datos radica en que los primeros forman parte del
Sistema Experto mientras que los segundos pueden ser agrupados en archivos
externos al sistema ya que pueden variar de una solución a otra.

##### 3.2.10.7 EDITOR

Es empleado para la adquisición de conocimientos, puesto que permite el
ingreso de reglas, hechos y marcos a la Base de Conocimientos.

Fig. 59 – Interfaz para adquisición de conocimiento

##### 3.2.10.8 ESTUDIO DE LOS SHELLS BASADOS EN REGLAS

Tanto los sistemas expertos así como los Shells tienen una estructura
similar con la gran diferencia de que la Base de Reglas y la Base de Hechos
de éstos últimos se encuentran vacías. Por ésta razón, los Shells son
conocidos también como Sistemas Vacíos. Entre los shells más difundidos en
el mercado podemos mencionar: crystal, leonardo, vpexpert, intelligence
compiler, EMYCIN, XiPlus.

Existe un shell para sistemas expertos basados en reglas conocido como
First Class, el cual fue desarrollado por la IBM [SE-005].

### 3.3 SIMULACION DE SISTEMAS

#### 3.3.1 SISTEMAS Y MODELOS

El término sistema se utiliza habitualmente con múltiples sentidos, tantos
que resulta difícil dar una definición única que los abarque todos y al
mismo tiempo sea lo suficientemente precisa para servir a propósitos
específicos. Podemos partir de la definición de sistema como conjunto de
cosas que ordenadamente relacionadas entre si contribuyen a determinado
objeto. Se trata de una definición sencilla pero que pone de manifiesto los
caracteres relevantes de lo que constituye el denominado enfoque sistémico:
contemplación del todo y no de las partes aisladamente, acento en las
relaciones entre las partes y consideración teleológica al tener en cuenta
los propósitos u objetivos del sistema, especialmente válida para los
sistemas creados por el hombre.

La visión o enfoque sistémico es una consecuencia del paso de una filosofía
reduccionista a una filosofía holística, según la cual los factores
determinantes en la naturaleza son totalidades, como los organismos, que
son irreducibles a la suma de sus partes, y la evolución del universo es el
resultado de las actividades de estas totalidades.

En otras palabras, considera que un todo no puede reducirse a elementos
discretos y enfatiza las relaciones funcionales u orgánicas entre las
partes y el todo. En la referencia mencionada se señala el papel del
biólogo Ludwig von Bertalanffy en la generalización de las aplicaciones de
estas ideas a conjuntos organizados de cualquier naturaleza, lo que
denominamos sistemas.

La orientación sistémica a la resolución de problemas reconoce que el
comportamiento de cualquier parte tiene algún efecto sobre el
comportamiento del sistema como un todo, en su desarrollo a partir de los
años veinte ha ido solapando e interaccionando múltiples disciplinas dando
lugar a lo que hoy en día se conoce como Ingeniería de Sistemas, técnica
para utilizar conocimientos procedentes de diferentes ramas de la ciencia y
la ingeniería para introducir innovaciones tecnológicas en las etapas de
concepción, planificación, desarrollo y operación de un sistema, o lo que
es lo mismo, el ciclo de vida de un sistema. Una de las características
principales de las técnicas de la Ingeniería de Sistemas es su aplicación
en situaciones en las que los sistemas son:

➢ Grandes y complejos
➢ En ellos interviene el hombre
➢ El cambio en una parte puede afectar a muchas otras y al todo

Investigación Operativa es la aplicación del método científico mediante
equipos interprofesionales a los problemas de gobierno de sistemas
organizados (hombre-máquina) para proporcionar soluciones que sirvan lo
mejor posible a la organización considerada como un todo».

El análisis de estas definiciones nos permite destacar como características
que identifican lo que denominamos Investigación :

1. Aplicación del método científico a los problemas que se presentan en
el gobierno de sistemas complejos en los que intervienen hombres y
máquinas.
2. Enfoque global (coincidente con lo que hemos denominado planteamiento
sistémico).
3. Construcción de modelos de los sistemas (representación de los
sistemas por medio de modelos).
4. Optimización: búsqueda de las mejores soluciones.
5. Ayuda a los responsables de la gestión del sistema a la toma de
decisiones.

Es decir, enfoque global, metodología científica, representación de los
sistemas por medio de modelos, etc., precisamente lo que hemos utilizado
para caracterizar el enfoque sistémico. Realmente en muchos casos las
fronteras entre lo que podemos considerar propiamente [SS-001].

#### 3.3.2 MODELOS FISICOS

Es posible formar un modelo físico cuyo comportamiento representa el
sistema que se estudia. Los atributos de las entidades del sistema se
representan mediante medidas físicas tales como un voltaje o la posición
de un eje o flecha. Las actividades del sistema se reflejan en las leyes
físicas que subyacen al modelo.

Los ejemplos mejor conocidos de los modelos físicos son modelos a escala
que se utilizan en los túneles de viento y tanques de agua para estudiar el
diseño de aeronaves y naves acuáticas. Las leyes bien establecidas de la
similitud permiten realizar deducciones exactas relativas al comportamiento
de un sistema a escala natural a partir del modelo a escala. Se han
descrito otros tipos de modelos físicos como modelos icónicos, es decir,
modelos que "semejan" al sistema que modelan; por ejemplo, los modelos de
las estructuras moleculares formados a partir de esferas que representan a
los átomos, con varillas que representan los enlaces atómicos. Tanto los
modelos a escala como los icónicos son ejemplos de modelos físicos
estáticos.

Los modelos físicos dinámicos se apoyan en una analogía entre el sistema
que se estudia y algún otro sistema de alguna naturaleza distinta, en que
por lo general la analogía depende de una similitud subyacente en las
fuerzas que gobiernan el comportamiento de los sistemas.

#### 3.3.3 MODELOS MATEMÁTICOS

El análisis del sistema a través de un modelo implica que la representación
del sistema que constituye el modelo ha de ser una representación
manipulable numéricamente. El ejercicio de construcción del modelo del
sistema comienza por la construcción de un modelo conceptual del sistema,
representación equivalente lógica aproximada del sistema real que, como
tal, constituye una abstracción simplificada del mismo, que a continuación
se traduce en un modelo apto para su ejecución en un ordenador. El proceso
de modelización o construcción del modelo implica:

➢ Identificación de las entidades principales del sistema y de sus
atributos característicos.
➢ Identificación y representación de las reglas que gobiernan el
sistema que se quiere simular.
➢ Captación de la naturaleza de las interacciones lógicas del sistema
que se modeliza.
➢ Verificación de que las reglas incorporadas al modelo son una
representación válida de las del sistema que se modeliza.
➢ Representación del comportamiento aleatorio.

Una precaución importante a tener en cuenta cuando se construye un modelo
es que ningún modelo es mejor que las hipótesis que encierra. Traducir el
modelo a un modelo específico para ordenador consiste en representar el
modelo conceptual mediante un lenguaje apto para su ejecución en un
ordenador. Este proceso se simplifica cuando la representación se hace
utilizando un lenguaje especializado orientado a problemas específicos.

#### 3.3.4 SIMULACIÓN DE SISTEMAS CONTINUOS Y SIMULACIÓN DE SISTEMAS DISCRETOS

En general los modelos matemáticos de tipo dinámico representan sistemas
continuos, es decir sistemas en los que las actividades predominantes del
sistema causan pequeños cambios en los atributos de sus entidades, cuando
las relaciones entre ellas describen las tasas o ratios de cambio de los
atributos, por lo que, en general, tales modelos están definidos
formalmente por ecuaciones diferenciales.

En muchos casos a partir del modelo matemático del sistema es posible
obtener información sobre el mismo por medios analíticos, como en el caso
del sistema de amortiguación de un automóvil, que podemos tomar como
ejemplo de modelo dinámico.

Cuando esto no es posible se recurre a procedimientos numéricos para
resolver las ecuaciones del modelo, especialmente en el caso de los modelos
dinámicos representados por ecuaciones o sistemas de ecuaciones
diferenciales, como en los ejemplos de la dinámica de poblaciones y de
tráfico. Con el tiempo se ha ido desarrollando una amplia variedad de
métodos numéricos de cálculo para resolver las ecuaciones de los modelos,
una técnica numérica particular es la que denominamos Simulación de
Sistemas, que como veremos consiste en un seguimiento a lo largo del tiempo
de los cambios que tienen lugar en el modelo dinámico del sistema.

En los modelos dinámicos, bien por la naturaleza del sistema modelizado,
bien por las características del proceso numérico utilizado, la
introducción de la aleatoriedad nos llevará a hablar de Simulación
Estocástica, que es la que puede ser objeto de estudio en otra
investigación.

La manera de efectuar el seguimiento temporal de los cambios en el modelo,
que supondremos en correspondencia con los cambios en el sistema
representado por el modelo, nos lleva a la aparición de dos grandes
categorías dentro de la Simulación de Sistemas según que los cambios sean
continuos o discretos. En el primer caso se supone que la naturaleza del
sistema permite cambios de estado continuos, determinados por cambios
continuos en los valores de las variables que representan el estado del
sistema, mientras que en el segundo los cambios solo pueden tener lugar en
instantes discretos en el tiempo.

Para los sistemas con cambios continuos, dado que nuestro principal interés
a la hora de simular su comportamiento será reproducirlos, los sistemas de
ecuaciones diferenciales serán la forma mas adecuada de representarlos.
Denominaremos Simulación Continua a la simulación basada en este tipo de
modelos. Los simuladores analógicos han sido ampliamente utilizados en este
tipo de simulación, aunque el desarrollo de las técnicas numéricas para la
resolución de sistemas de ecuaciones diferenciales, el avance tecnológico
en los ordenadores digitales, y la evolución de los lenguajes de
programación les han hecho perder protagonismo. SIMULINK, software para la
simulación de sistemas dinámicos integrado en el entorno de computación
numérica MATLAB es un buen ejemplo de esta tendencia.

Para los sistemas discretos, el seguimiento de los cambios de estado
requiere la identificación de qué es lo que causa el cambio y cuando lo
causa, lo que denominaremos un suceso, las ecuaciones del modelo se
convierten entonces en las ecuaciones y relaciones lógicas que determinan
las condiciones en que tiene lugar la ocurrencia de un suceso. El modelo de
red de colas del taller de manufactura, en el que los cambios de estado son
producidos por sucesos discretos como las llegadas de las piezas o los
finales de las operaciones, corresponde a esta clase de sistemas. Este tipo
de simulación, conocida con el nombre de Simulación Discreta, consiste en
el seguimiento de los cambios de estado del sistema que tienen lugar como
consecuencia de la ocurrencia de una secuencia de sucesos.

La simulación de sistemas estáticos y dinámicos, especialmente los
continuos, y los lenguajes de simulación para tales simulaciones, como por
ejemplo el DYNAMO, han sido tratados con detalle en otras investigaciones
[SS-003].

#### 3.3.5 LA SIMULACIÓN COMO PROCESO EXPERIMENTAL: EXPERIMENTOS Y ORDENADORES

La práctica de la simulación es una técnica que no realiza ningún intento
específico para aislar las relaciones entre variables particulares, antes
bien adopta un punto de vista global desde el que se intenta observar como
cambian conjuntamente todas las variables del modelo con el tiempo. En todo
caso, las relaciones entre las variables deben obtenerse a partir de tales
observaciones. Esta concepción caracteriza la simulación como una técnica
experimental de resolución de problemas, lo que comporta la necesidad de
repetir múltiples ejecuciones de la simulación para poder entender las
relaciones implicadas por el sistema, en consecuencia el uso de la
simulación en un estudio debe planificarse como una serie de experimentos
cuyo diseño debe seguir las normas del diseño de experimentos para que los
resultados obtenidos puedan conducir a interpretaciones significativas de
las relaciones de interés.

La simulación con computador es por lo tanto una técnica que realiza
experimentos en un computador con un modelo de un sistema dado. El modelo
es el vehículo utilizado para la experimentación en sustitución del sistema
real. Los experimentos pueden llegar a tener un alto grado de sofisticación
que requiera la utilización de técnicas estadísticas de diseño de
experimentos. En la mayor parte de los casos los experimentos de simulación
son la manera de obtener repuestas a preguntas del tipo "¿qué pasaría sí?",
preguntas cuyo objetivo suele ser evaluar el impacto de una posible
alternativa que sirva de soporte a un proceso de toma de decisiones sobre
un sistema.

Fig. 60 – Proceso de Experimentación

Volvemos a encontrar aquí, en la utilización de la simulación, las
características de lo que hemos denominado ingeniería de sistemas, es decir
una visión globalizadora que utiliza un modelo para combinando elementos de
análisis y diseño entender, por medio de experimentos, cómo un sistema
existente funciona, o cómo puede funcionar un sistema planeado, y prever
cómo las modificaciones del sistema pueden cambiar su comportamiento.

La simulación, y los experimentos de simulación, se convierten así en una
herramienta de análisis de sistemas, para entender cómo opera un sistema
existente, o cómo puede operar uno propuesto. La situación ideal, en la
cual el investigador realizaría los experimentos sobre el sistema real es
sustituida por una en la que el investigador construye un modelo del
sistema y experimenta sobre él mediante la simulación, utilizando un
ordenador, para investigar el comportamiento del modelo e interpretar los
resultados en términos del comportamiento del sistema objeto del estudio.

La simulación, y el procedimiento experimental asociado, se convierten
también en una herramienta de diseño de sistemas, cuyo objetivo es la
producción de un sistema que satisfaga ciertas especificaciones. El
diseñador puede seleccionar o planear como deben ser las componentes del
sistema y concebir cual debe ser la combinación de componentes y relaciones
entre ellas que determinan el sistema propuesto. El diseño se traduce en un
modelo cuyo comportamiento permite inducir el del sistema previsto. El
diseño se acepta cuando las previsiones se ajustan adecuadamente a los
comportamientos deseados, en caso contrario se introducen las
modificaciones pertinentes en el modelo y se repite el proceso.

Otra posibilidad es la que se da en estudios económicos, políticos,
médicos, etc. en los que se conoce el comportamiento del sistema pero no
los procesos que producen tal comportamiento. En este caso se formulan
hipótesis sobre las entidades y actividades que pueden explicar la
conducta. El estudio de simulación por medio del modelo correspondiente
permite comparar las respuestas de un modelo basado en tales hipótesis con
el comportamiento conocido, de manera que una concordancia adecuada lleva a
suponer que la estructura del modelo se corresponde con la del sistema
real.

La aplicación de la simulación a diferentes tipos de sistemas combinada con
las diferentes clases de estudio que se pueden realizar conduce a una gran
cantidad de variantes de la manera en que se puede realizar un estudio de
simulación. Sin embargo hay determinados pasos básicos del proceso que
pueden identificarse como los constituyentes de lo que denominaremos la
metodología de un estudio de simulación, y son los siguientes:

1) Definición del problema y planificación del estudio
2) Recogida de datos
3) Formulación del modelo matemático
4) Construcción y verificación del programa para computador del modelo
5) Ejecuciones de prueba del modelo
6) Validación del modelo
7) Diseño de los experimentos de simulación
8) Ejecución de los experimentos
9) Análisis de los resultados

El proceso no es, en general, secuencial, sino iterativo, en el que algunos
de los pasos pueden tener que repetirse en función de los resultados
intermedios.

Ningún estudio de simulación puede llevarse a cabo sin establecer
claramente una definición precisa del problema que se pretende resolver y
los objetivos del estudio. Los diseños alternativos del sistema que se han
de estudiar han de quedar claramente especificados, así como los criterios
para evaluar dichos diseños. Criterios que servirán de base al proceso de
toma de decisiones para elegir uno de los diseños. Para la formulación del
modelo debe establecerse su estructura definiendo cuales son los aspectos
del funcionamiento del sistema que son significativos para la resolución
del problema que tenemos entre manos, y que datos es necesario recoger para
proporcionar al modelo la información adecuada.

Fig. 61 – Proceso de Simulación

La construcción del modelo de simulación es en muchos casos más un arte que
una ciencia, que combina aspectos matemáticos y lógicos. En general la
experiencia recomienda empezar con modelos moderadamente detallados que
paulatinamente se van haciendo más sofisticados. El modelo únicamente debe
contener el nivel de detalle requerido por los objetivos del estudio. Dado
un modelo matemático la construcción del programa para computador es el
requisito imprescindible para poder manipular numéricamente el modelo para
obtener las soluciones que respondan a las preguntas que el analista se
formula sobre el sistema.

La validación del modelo es uno de los pasos cruciales del proceso, suele
ser uno de los más difíciles, pero es un requisito indispensable.

Para establecer si el modelo representa o no adecuadamente el sistema
objeto del estudio, de manera que se puedan garantizar las inducciones y
extrapolaciones sobre el comportamiento del sistema a partir de lo
observado sobre el modelo.

Diseñar los experimentos comporta, como hemos comentado anteriormente,
aplicar rigurosamente las técnicas observaciónales de la estadística,
propias del método científico, que permitan garantizar la significación de
las respuestas producidas por la ejecución del programa que implanta el
modelo en el computador.

#### 3.3.6 LA SIMULACIÓN DE LOS SISTEMAS DISCRETOS

En los desarrollos anteriores hemos ido analizando las limitaciones que
tiene el tratamiento analítico para manipular numéricamente los modelos
matemáticos que representan los sistemas que nos interesa estudiar.
Limitaciones que se hacen más patentes cuando el modelo no es puramente
analítico sino que incluye, como parte de sus reglas de operación,
condiciones de tipo lógico. La simulación de los sistemas discretos
requiere un tratamiento diferente.

#### 3.3.7 SIMULACIÓN VISUAL INTERACTIVA

La incorporación de los conceptos básicos de la simulación visual
interactiva, especialmente a partir de las propuestas resumidas por Pidd en
las referencias citadas, representaron un cambio fundamental en la forma de
trabajo en el campo de la simulación. La construcción de un modelo de
simulación ha pasado, de ser una labor reservada a especialistas en
programación, de difícil y costosa realización, basada en procesos batch y
en una interpretación en general elaborada a partir del procesado de
tediosos listados, a ser un ejercicio estructurado alrededor de la
utilización de entornos cada vez más amables y flexibles que permiten
aprovechar la característica más destacable de la simulación: la
posibilidad de estudiar la evolución dinámica de los sistemas a lo largo
del tiempo.

Según Hurrion, la Simulación Visual Interactiva puede definirse como
aquella que «posibilita la creación gráfica de modelos de simulación,
permite mostrar por pantalla dinámicamente el sistema simulado, así como la
interacción entre el usuario y el programa en ejecución. La interacción
implica que la simulación se detiene y solicita información al usuario, o
bien que éste puede parar la simulación a su voluntad e interaccionar con
el mencionado programa».

#### 3.3.8 SIMULACIÓN E INTELIGENCIA ARTIFICIAL

Como hemos señalado la propuesta de Henriksen para los entornos del
simulación representaba un primer paso en las posibles relaciones entre la
Simulación y la Inteligencia Artificial, al menos en el aspecto que se
refiere a la manera de estructurar, almacenar y relacionar la información
para la descripción del modelo y los datos para su ejecución. Sin embargo,
como pone de manifiesto, Paúl, «investigadores y practicantes en ambos
campos se han enfrentado a problemas bastante similares en la creación de
modelos de sistemas complejos, y a veces solo parcialmente entendidos, lo
que ha hecho que, a pesar de que el desarrollo de soluciones haya sido
independiente en cada disciplina, se haya llegado a herramientas software y
técnicas que a menudo se solapan no solo conceptual sino también
terminológicamente» [SS-004].

# CAPITULO IV

## 4. DESARROLLO DE LA APLICACIÓN

### 4.1 MODELO INFORMATICO PARA EL DISEÑO DE AEROGENERADORES MEDIANTE EL USO

DE LA SIMULACIÓN, SISTEMAS EXPERTOS E INTELIGENCIA ARTIFICIAL

Fig. 62 – Pantalla de Introducción al Sistema

#### 4.1.1 METODOLOGIA Y TÉCNICAS DE DISEÑO

Una vez seleccionado el área de estudio para la construcción del modelo
informático es necesario examinar la metodología a seguir para desarrollar
el sistema.

#### 4.1.2 IDENTIFICACION DEL PROBLEMA

En esta etapa es para descubrir los problemas, técnicas a utilizarse y los
recursos así como imaginar las necesidades y las funciones a cumplir.

La identificación del problema comprende las siguientes actividades:

➢ Definición del tipo de Investigación a utilizar
➢ Diseño de Investigación
➢ Definición de las tareas que cumplirá el modelo informático

#### 4.1.3 FLUJOGRAMA DEL PROCESO DEL MODELO INFORMATICO

#### 4.1.4 DESARROLLO DE METODOLOGÍA PARA EL MAPA EOLICO

En esta sección se desarrolla las fases de evaluación del recurso eólico
son las siguientes:

Fig. 63 – Mapa Eólico de la Provincia de Imbabura

##### 4.1.4.1 ETAPAS PARA LA EVALUACIÓN

La determinación del Potencial Eoloenergético de un país o una región,
obedece a un proceso de compilación de información que se debe incrementar
en términos cuantitativos y cualitativos.

Este proceso se desarrolla en varias etapas, que en general, las podemos
enumerar de la siguiente forma:

➢ Atlas Eólico Preliminar, basado en la información eólica recabada por
los Servicios Meteorológicos Nacionales (INAMI).
➢ Catálogos preliminares de sitios, en base a un trabajo de exploración
inicial fundamentado en topónimos, inspección visual de evidencia
ecológica, encuestas y evaluaciones preliminares en escala de
Beaufort.
➢ Catálogos de sitios con evaluación y caracterización preliminar del
potencial energético eólico, derivados de períodos cortos de medición
anemométrica con estaciones móviles.
➢ Inventario a nivel de estudios de prefactibilidad, que comprenden
estudios topográficos y anemométricos, orientados a la estimación del
potencial Eoloenergético del sitio, en términos de capacidad
instalable, energía y aportación de capacidad.
➢ Estudios de factibilidad, en que además se define equipamiento, su
número, desarrollo de la infraestructura, costos de inversión y de
energía producida, que permitan evaluar la viabilidad técnico-
económica del proyecto.

##### 4.1.4.2 PROSPECCIÓN INDIRECTA

El análisis cartográfico de la provincia de Imbabura donde se consigna la
información existente del viento, de velocidades y rumbos, con el objetivo
de discriminar inicialmente si esos vientos observados corresponden a
características muy específicas del sitio o son representativas de una
situación más general.

Una investigación de nombres de sitios que puede significar una buena
referencia de áreas con viento fuerte, por ejemplo: Salinas, Miravalle,
etc. La referencia oral, no es otra cosa que "dicen que hay mucho viento en
tal lugar" para lo cual el personal que trabaja en EMELNORTE, CORSINOR,
INDA, MAG, etc., tienen que realizar trabajo en las zonas rurales de la
provincia, y son una fuente de información de mucho valor.

##### 4.1.4.3 PROSPECCIÓN DIRECTA

Esta actividad realizada directamente en el campo, a través de encuestas
más con cuestionarios ad hoc, con inspección visual de los efectos
ecológicos del viento, como son la deformación permanente de la vegetación,
la erosión eólica y la orientación y movimiento de dunas, etc., por ejemplo
zona de Urcuquí, Pimampiro, Cuenca del río Mira, etc.

##### 4.1.4.4 ENCUESTA

La encuesta consiste en la búsqueda sistemática y en la región de Imbabura,
de la referencia oral acerca de lugares o zonas donde el viento puede ser
interesante desde el punto de vista energético.

Las encuestas se realizaron en varios lugares de la Provincia de Imbabura:

CANTON IBARRA

➢ Ibarra
➢ Lita
➢ Cachaco
➢ Parambas
➢ San Pedro
➢ La Carolina
➢ Guadual
➢ Cuajara
➢ Salinas

CANTON URCUQUI

➢ Buenos Aires
➢ Chinchiví
➢ San Francisco de Sachapamba
➢ Laguna de Yanacocha
➢ Cahuasquí
➢ Pablo Arenas
➢ Tumbabiro
➢ Irugincho
➢ San Blas
➢ Urcuquí

CANTON PIMAMPIRO

➢ Pimampiro
➢ Mariano Acosta
➢ Laguna de Puruanta

CANTON COTACACHI

➢ Laguna de Piñán
➢ Gualaví
➢ Laguna de Cuicocha
➢ Imantag

CANTON ANTONIO ANTE

➢ Chaltura
➢ Natabuela
➢ Atuntaqui
➢ San Roque
➢ Ilumán

CANTON OTAVALO

➢ Otavalo
➢ San Rafael
➢ González Suárez
➢ Eugenio Espejo

##### 4.1.4.5 EVIDENCIA ECOLÓGICA

La evidencia ecológica es básicamente el conjunto de efectos ocasionados
por el viento sobre el terreno y la vegetación en un determinado lugar.

Dentro de la investigación para la selección de sitios de la provincia de
Imbabura, considerados como probables para el aprovechamiento de la energía
eólica, la observación de la evidencia ecológica resulta útil para la
obtención de información acerca del comportamiento del viento.

La evidencia ecológica se puede clasificar como:

1) Efectos sobre el terreno
2) Efectos sobre la vegetación

Los efectos en la vegetación causados por exposición al viento son los
siguiente:

➢ Cepillado
➢ Deformado
➢ Tendido o alfombrado

##### 4.1.4.6 MEDICIONES DEL VIENTO

La fase de mediciones en los sitios de interés de la provincia de Imbabura
se la realizó en la mayoría de sitios accesibles que ha representado los
mayores costos, tanto por la inversión en instrumental y equipo, como por
los viajes y horas-hombre involucrados en instalaciones, inspección,
mantenimiento y recuperación de datos, como también por las horas-hombre.
En las mediciones también se inspeccionó con la escala de Beaufort,
utilizando los adecuados formatos de consignación de datos y procedimientos
de análisis estadísticos, como se consigna en el Manual de Meteorología
Eólica con observaciones hechas por los propios pobladores del lugar.

La utilización de estación móvil anemométrica, para la realización de estas
primeras mediciones, constituye una opción ventajosa desde varios puntos de
vista, tanto técnicas como económicas, al poder realizar mediciones
simultáneas de varios parámetros meteorológicos.

Fig. 64 - Anemómetro

Posteriormente, se realizó la instalación de estación básica, que por un
período de nueve meses efectúan mediciones anemográficas, permitirán, junto
con datos anteriormente recopilados hacer la evaluación y caracterización
energética preliminar del sitio de interés.

##### 4.1.4.7 SELECCIÓN DE SITIOS PRIORITARIOS

Tomando en cuenta los siguientes puntos para el aprovechamiento de la
energía eólica, que son los siguientes:

➢ ¿En qué lugar existe viento con la suficiente intensidad como para
ser económicamente útil?
➢ ¿Cuál es la cantidad anual de energía del viento que pueden ser
esperadas en ese determinado sitio?
➢ ¿Cómo se distribuye el viento en el tiempo, durante el día, el mes o
el año y aún en períodos más largos?
➢ ¿Cuáles son las duraciones probables de vientos de alta velocidad o
de periodos de calma y sus frecuencias durante un determinado tiempo?

En los sitios específicos, la evidencia ecológica es importante, ya que se
manifiesta como deformaciones en los árboles al estar sujetos a esfuerzos
continuos ocasionados por los vientos dominantes, siendo el grado de esta
deformación indicativa de su velocidad media.

Los sitios seleccionados para la toma de datos eólicos son MIRAVALLE, y
SALINAS.

Fig. 65 – Selección de Base de Datos del sitio

Por su cercanía y acceso a la ciudad de Ibarra se decidió tomar los datos
eólicos con la ayuda del Anemómetro en el sector de MIRAVALLE, dejado
instalado dicho dispositivo en el sector.

Fig. 66 – Datos Anemométricos del Sitio

#### 4.1.5 DESARROLLO DE METODOLOGÍA PARA EL SISTEMA EXPERTO

En esta sección se desarrolla las fases de implementación del “Sistema
Experto” en el cual se realiza la estructura del conocimiento, cuyos
módulos son los siguientes:

Fig. 67 – Sistema Experto

##### 4.1.5.1 ESTRUCTURA DEL SHELL VP-EXPERT

VP-EXPERT es una herramienta para el desarrollo de sistemas expertos,
escrita en lenguaje C. Esto significa que VP-EXPERT proporciona el motor de
inferencia, la interfaz para el usuario, los comandos, y todos los
elementos necesarios para crear un sistema experto funcional. Lo único que
se requiere es codificar el conocimiento en un aspecto particular de una
base de conocimientos.

Fig. 68 – Interfaz de Vp-Expert

El conocimiento se almacena en reglas tipo IF-THEN, puede aceptar factores
de confiabilidad y es procesado mediante un simple mecanismo de
encadenamiento hacia delante y hacia atrás. Contiene un módulo inductivo,
editor de texto, y ventanas.

Con VP-EXPERT es posible desarrollar aplicaciones científicas y
profesionales, por ejemplo: sistemas para colocación y empleo de personal,
asistentes para analizar datos y proporcionar recomendaciones, frente de
trabajo para manejar bases de datos y hojas electrónicas, etc.

###### 4.1.5.1.1 LA BASE DE CONOCIMIENTOS

La base de conocimientos es un archivo de texto (tipo ASCII), que contiene
tres elementos básicos: el bloque de acciones, las reglas, y las
sentencias. Un cuarto elemento, las cláusulas, están contenidas dentro del
bloque de acciones y en las reglas de la base de conocimientos.

###### 4.1.5.1.1.1 EL BLOQUE DE ACCIONES

Está conformado por la palabra clave ACTIONS, por una o más cláusulas, por
un punto y coma al final. Aquí se definen los problemas (metas) de la
consulta y la secuencia de su solución. En otras palabras, el bloque de
acciones le dice al motor de inferencia qué es lo que necesita encontrar,
en que orden. La cláusula FlND instruye el valor o los valores que se deben
encontrar para una o más variables meta. Adicionalmente, el bloque de
acciones puede también contener otras cláusulas para una variedad de otras
tareas.

###### 4.1.5.1.1.2 LAS REGLAS

Las reglas, construidas como sentencias lF - THEN, contienen el
conocimiento experto de la base de conocimientos. Las reglas tienen cuatro
elementos esenciales: el nombre, la premisa, la conclusión y el punto y
coma al final.

Cada regla comienza con la palabra clave RULE, seguida por un espacio y una
etiqueta única. La etiqueta puede tener entre 1 y 40 caracteres, incluyendo
letras, números y los siguientes símbolos: _ $ % ^. La premisa de la regla
empieza con la palabra clave IF, seguida por 1 o más (hasta 20)
condiciones. Una condición compara el contenido de una variable a un valor.

Los operadores relacionales utilizados son:

= igual > mayor que
< menor que >= mayor o igual
<= menor o igual <> diferente de

Cuando la premisa está formada por !a comparación de una variable con un
nombre encerrado en paréntesis, se dice que el método es de
direccionamiento indirecto. Los paréntesis alrededor del nombre indican que
no se trata de un valor sino de una variable cuyo valor debe ser utilizado
en la comparación. Las condiciones pueden ser combinadas en las reglas
utilizando los operadores AND y OR. El operador OR tiene mayor precedencia
que el AND.

###### 4.1.5.1.1.3 EL MOTOR DE INFERENCIA

El método de resolución del problema utilizado por el motor de inferencia
de VP-EXPERT, es el de encadenamiento regresivo. El motor de inferencia
empieza identificando a la variable meta y luego se mueve a través de la
secuencia de reglas hasta encontrar un dato que le permita asignar un valor
a la variable meta.

Fig. 69 – Encadenamiento regresivo

###### 4.1.5.1.1.4 LA SENTENCIA WHENEVER

La sentencia WHENEVER permite construir un tipo de regla especial en la que
el valor de la variable contenida en su premisa es chequeado cada vez que
este cambia. La regla WHENEVER proporciona lo que se denomina un “demon”.
Cuando más de una regla WHENEVER menciona a la variable que ha cambiado de
valor, el sistema revisa todas ellas, en el orden en que aparecen en la
base de reglas [SE-005].

##### 4.1.5.2 REGLA DENSIDAD (BASE DE CONOCIMIENTO)

El cálculo de la densidad del aire en un determinado lugar se hace a partir
de la temperatura del aire y la presión atmosférica con la ecuación general
de los gases que es la siguiente:

Donde p = presión absoluta en nt/m2 (1 nt/m2 = 0.01 m b = 7.5*10-4 cm Hg),
T = Temperatura absoluta en °K (°K = 273.2 + °C) y la constante del gas
para el aire seco es R = 287 m2 seg-2 K-1

De esta manera, si la presión y la temperatura se desconocen para un
período en particular, puede efectuarse la corrección de la densidad a base
de la temperatura mensual y la presión reducida a la altura del sitio sobre
el nivel del mar; por:

Donde T, es la temperatura media en °C.
H =8.435 m.
Ρ = densidad sobre el nivel del mar = 1225 kg/m3.
Z = es la altura sobre la cual se desea saber la densidad (metros).

WHENEVER densidad
IF temperatu <> UNKNOWN
THEN message = displayed
densi=({densi});

##### 4.1.5.3 REGLA VALORESCK (BASE DE CONOCIMIENTO)

Cuando sólo se conoce el valor de la velocidad media anual del viento de un
lugar dado, una manera de calcular el valor k que es un factor de forma
adimensional, aplicando el concepto de varianza (baja, media, alta)
deducido de un estudio estadístico efectuado en lugares situados en los
Estados Unidos, referido al tipo de flujo que existe en un determinado
lugar, desde un punto de vista meramente cualitativo.

Dado el carácter cíclico del viento en las fajas costeras se conviene en
considerarlo como de alta varianza; en zonas donde existen valles y
montañas será de varianza media, y en altiplanos extensos influenciados por
vientos de altura se varianza será baja.

Para la provincia de Imbabura considerando los sitios de potencial eólico
se tomará la varianza media.

Las ecuaciones para cada caso se muestran a continuación:

Varianza baja

Varianza media

Varianza alta

Par calcular el factor de escala c, es aproximando el sector útil de la
función Gamma a un polinomio, donde:

Donde V es la velocidad media en m/s, y, C’ = C0+C1X+C2X2+C3X3+C4X4 en la
que:

X = 4(1+1/k)-6
C0 = 0.886259184149
C1 = 0.00852888014766
C2 = 0.0257748943765
C3 = 0.00211760028167
C4 = 6.064358428 * 10-4

WHENEVER Valoresck
IF Valoresck = Yes THEN
K = (0.94*(@SQRT(Viento)))
X = (1+(1/K))
X = (4*X-6)

##### 4.1.5.4 REGLA WEIBULL (BASE DE CONOCIMIENTO)

De los estudios estadísticos de distribución de velocidades del viento se
puede aplicar una función matemática de densidad de probabilidad.

Esta función es el modelo de distribución de Weibull que tiene la siguiente
forma general:

Donde:

P(V) es la probabilidad de ocurrencia de una cierta velocidad
k es un factor de forma (adimensional)
c es el factor de escala (m/s)
V es la velocidad (m/s)

De esta función es posible generar la curva teórica de frecuencia de
velocidades, a partir de la cual se puede estimar el potencial energético
de un sitio de interés, en W/m2 y kWh/m2

WHENEVER Weibull
IF Weibull = Yes THEN
K1=2
W3=1
W1=(K1/C)
W2=(Viento/C)

##### 4.1.5.5 REGLA POTENCIA (BASE DE CONOCIMIENTO)

Para la evaluación de la densidad de potencia media teórica en un sitio
determinado a partir de la distribución teórica de velocidades, descrita
por los factores k y c de la distribución de densidad de probabilidad de
Weibull, emplearemos la siguiente ecuación:

Donde:

P(V) es la función de distribución de probabilidad de Weibull
ρ es la densidad del aire en kg/m
V es la velocidad del viento en m/s
P/A es la densidad de potencia media en Watts/m2

Es decir:

Para límites prácticos el límite superior de la integral puede ser 20 m/s

WHENEVER Potencia
IF Potencia = Yes THEN
K2=2
G=0
G1=1
FOR I=1 TO 3
G1=(G1*G)
END

##### 4.1.5.6 REGLA POTENCIA MÁXIMA (BASE DE CONOCIMIENTO)

Para un rotor ideal, la potencia máxima transferida a éste por un flujo
uniforme de viento, se determina bajo estas condiciones:

➢ Las aspas trabajan sin arrastre por fricción con el aire.
➢ Una envolvente bien definida separa el flujo que pasa a través del
disco del rotor, del que lo hace por fuera del mismo.
➢ Las presiones estáticas dentro y fuera de la envolvente y lejos,
antes y después del rotor, son iguales a la presión estática de la
corriente libre.
➢ El empuje está aplicado en forma uniforme sobre todo el disco del
rotor.
➢ El disco no imparte rotación alguna al flujo.

Fig. 70 – Rotor Ideal

Dado que la potencia se expresa como el producto del flujo de la masa por
unidad de tiempo por el cambio de energía cinética, la potencia P, es:

La máxima potencia se obtiene cuando

[pic]

o sea a = 1 y a = 1/3

P máxima se obtiene para a = 1/3

Luego:

Este coeficiente 16/27 = 0.593 se conoce como coeficiente de potencia y
representa la eficiencia del rotor de una turbina eólica ideal, para
condiciones de flujo ideal.

WHENEVER potmax
IF potmax = Yes THEN
auxvi=1
FOR I=1 TO 3

##### 4.1.5.7 REGLA RANGO# (BASE DE CONOCIMIENTO)

Sección que evalúa de acuerdo a la potencia nominal resultado del experto
el aerogenerador correspondiente.

WHENEVER Rango1
IF Rango1 = Yes AND POTKW < 1.10 THEN

##### 4.1.5.8 DENSID.DBF (BASE DE REGLAS EXTERNAS)

Es una base de datos que proporciona la altura, temperatura y densidad
medidas estándar para el cálculo de la densidad; necesarias para la
búsqueda de información en ese sitio.

##### 4.1.5.9 DATOSAER.DBF (BASE DE REGLAS EXTERNAS)

Es una base de datos que proporciona tipo y marca, kilovatios de salida,
número de palas, diámetro del rotor y altura de la torre del Aerogenerador;
información necesaria para la selección del aerogenerador a partir de la
potencia nominal de resultado del experto.

##### 4.1.5.10 VALPOT.DBF (BASE DE REGLAS EXTERNAS)

Es una base de datos que almacena el valor de la potencia nominal generada
por el experto para la utilización en la Simulación en (kW).

##### 4.1.5.11 SALIDAAE.DBF (BASE DE REGLAS EXTERNAS)

Es una base de datos que almacena los valores de tipo y marca, kilovatios
de salida, número de palas, diámetro del rotor y altura de la torre del
Aerogenerador; generados por el experto, para luego desplegarlos en la
forma del programa principal.

#### 4.1.6 DESARROLLO DE METODOLOGÍA PARA EL SISTEMA DE SIMULACION

En esta sección se desarrolla las fase de implementación del “Sistema de
Simulación”, cuyos módulos son los siguientes:

##### 4.1.6.1 DEFINICION DEL PROBLEMA Y PLAN DE ESTUDIO

En el desarrollo del presente sistema lo que nos interesa del viento es su
aprovechamiento como fuente de energía.

En su ejecución y durante el tiempo queremos saber su desempeño, evaluación
y caracterización para poder establecer las condiciones óptimas de
operación del sistema conversor de energía eólica (SCEE).

##### 4.1.6.2 FORMULACION DEL MODELO MATEMATICO

La energía que el viento proporciona es una forma de energía cinética, en
función de la masa y de la velocidad de un determinado volumen de aire. Si
se considera que la masa por unidad de volumen o densidad del aire es
constante se puede afirmar que la energía proporcionada por el viento está
en función de su velocidad.

La potencia es proporcional a la energía la cual se la puede medir, la
energía esta medida en (kWh) y en función al tiempo en horas E=f(t).

Donde:

T es el número de horas hábiles al año (mes)
P es la Potencia Nominal (kW)

##### 4.1.6.3 CONSTRUCCION DEL PROGRAMA PARA EL MODELO

Fig. 71 – Sistema de Simulación

Partiendo de una base de datos que son anemométricos e interpolados la
simulación calcula la energía mensual con la potencia nominal que genera el
experto, asimismo la velocidad mensual en horas hábiles del funcionamiento
del Sistema Conversor de Energía (Aerogenerador).

Al final genera la velocidad media anual del sitio, el número horas hábiles
de funcionamiento del aerogenerador y la energía total anual.

###### 4.1.6.3.1 DIAGRAMA DE FLUJO

##### 4.1.6.4 VALIDACION DEL MODELO

Generando las corridas del sistema de simulación obtenemos las dos curvas
de:

V=f(t)

Fig. 72 - Curva de Velocidad Anual

En donde podemos observar el comportamiento del viento anualmente de
acuerdo al sitio seleccionado.

E=f(t)

Fig. 73 – Curva de Energía Anual

La curva de energía anual que representa la potencia seleccionada del sitio
en función del tiempo.

#### 4.1.7 DESARROLLO DE METODOLOGÍA DE DATOS DEL SITIO

Parte de la toma de datos anemométricos durante un periodo mínimo de 1 año,
además podemos realizar una interpolación de los datos generando una base
de datos en la que consta la fecha, velocidad del viento, dirección,
temperatura; datos tomados instrumentalmente.

Esta base de datos está tomada en el sector de Miravalle, cantón Ibarra a
2300 m de altura sobre el nivel del mar, con una temperatura media de 15°
C, y una velocidad media anual de 4.78 (m/s) => 17.20 (kph).

La interfaz con el usuario para el ingreso de los datos anemométricos
requiere la selección de la base de datos del sitio y el mes de edición.

Fig. 74 – Selección de la Base de Datos

En la introducción de los datos le representa en forma de tabla e
interactúa con la base de datos desarrollada en la base de datos Access.

Fig. 75 – Base de Datos Anemométricos

Podemos también visualizar el comportamiento del viento diario en un
gráfico V=f(t), generando la apreciación del viento mensualmente

Fig. 76 – Diagrama de velocidad del viento diaria

#### 4.1.8 DESARROLLO DE METODOLOGÍA DE DATOS DEL AEROGENERADOR

Base de datos que contiene información técnica y general acerca de los
aerogeneradores distribuidos en varias potencias, base de datos estándar
para generar una referencia al técnico – constructor.

Base de datos realizada en Access para almacenamiento y distribución de
datos.

En la presentación de los datos en el sistema nos muestra tipo y marca,
velocidad de inicio del aerogenerador (velocidad de generación de
potencia), velocidad de corte (velocidad del viento en la que no funciona
el aerogenerador), costo, altura de la torre, diámetro del rotor, número de
palas, costo, duración útil.

Fig. 77 – Forma de Datos del Aerogenerador

Fotografía del aerogenerador, Diagrama de potencia (obtenido en estudios
del modelo físico en el túnel de viento en un laboratorio).

Fig. 78 – Fotografía y Curva de Potencia del Aerogenerador

Datos de información como: país de fabricación, dirección, e-mail,
teléfono; para cualquier contacto o adquisición de equipo; datos que al
técnico le servirá de referencia en investigación.

Fig. 79 – Datos generales de la Empresa Proveedora del Aerogenerador

VERIFICACION DE HIPÓTESIS

La creación de un modelo Computacional mediante sistemas expertos y
utilizando técnicas de simulación, permitirá diseñar Aerogeneradores
óptimos, con el mínimo riesgo y probar su funcionamiento en condiciones
simuladas, que representen prolongados periodos de tiempo

En el sistema “Modelo Informático para el diseño de Aerogeneradores”, se
han utilizado los siguientes recursos:

|SISTEMA |RECURSO |OBTENCIÓN DEL |
| | |RESULTADO |
|Mapa Eólico de la |Datos del Sitio |Mapa Eólico |
|Provincia de Imbabura|Datos anemométricos |Sitios de Potencial |
| | |Eólico |
|Sistema Experto |Shell Vp-expert |La potencia nominal |
| |Datos básicos |Datos generador |
| | |estándar |
|Sistema de Simulación|Visual Basic 5.0 |Velocidad media anual|
| |Datos del Experto |y mensual |
| | |Energía media anual y|
| | |mensual |

Realizando toda la estructuración y desarrollo de los diferentes partes del
sistemas, conjuntamente con la comprobación respectiva a sus resultados
estando acordes con la realidad.

Podemos manifestar, que el sistema para el diseño de aerogeneradores,
genera resultados de un diseño de aerogenerador estándar en el sitio que se
desee utilizar la energía eólica en pocos minutos de proceso, con lo cual
se verifica la hipótesis planteada.

CONCLUSIONES

1. Su valor máximo de velocidad del viento en la provincia de Imbabura de
acuerdo a estudios del sitio es en el sector de “Salinas”, alcanzando
los 38 (kph) equivalente a 10.55 (m/s).

2. Su valor mínimo de velocidad del viento en la provincia es en varios
sectores por ejemplo: Sector de Otavalo, Cahuasquí, etc., alcanzando
los 7 (kph) equivalente a 1.9 (m/s).

3. Dado la diversidad de temperatura y altura sobre el nivel del mar en
la provincia de Imbabura, son escasos los sitios para generar un
potencial energético alto, capas de solventar la demanda de una
población pequeña.

4. Una vez realizado los estudios del viento se concluye que durante los
meses de Enero, Febrero, Marzo, Abril, Mayo la velocidad del viento es
menor; en los meses Junio, Julio aumenta proporcionalmente la
velocidad; en el mes de Agosto llega a su velocidad máxima; comenzando
a decrecer hasta el mes de Diciembre.
5. El comportamiento del viento durante un día (24 horas), la velocidad
del viento en las horas de la madrugada llega a su mínimo valor 2
(kph) equivalente 0.55 (m/s), desde las 10H30 hasta las 16H00 sube la
velocidad del viento llegando a su tope máximo a las 12H00 o las
13H00; a partir de las 17H00 a las 23H00 su velocidad vuelve a tomar
su mínimo valor.

6. La velocidad del viento produce una curva anemométrica irregular
porque el viento es tendiente en cualquier momento a producir ráfagas
de viento alterando la medición siendo necesario extrapolar los datos.

7. Durante la toma de datos anuales se puede obtener el número de horas
hábiles de velocidad del viento, periodo en el que el Aerogenerador
esta en funcionamiento, desechando el periodo no hábil.

8. En la aplicación del sistema experto de acuerdo a los datos de
potencia nominal en la provincia de Imbabura, se llega a la conclusión
que alcanza una potencia máxima de 60 (kW) a 80 (kW).

9. En la provincia de Imbabura existen muchos sitios que generan
potencias nominales de 1 (W) a 9 (W), energía suficiente para
abastecer una casa habitacional.

10. En la provincia de Imbabura no se podrá instalar un parque eólico
para abastecer la demanda de una población pequeña porque no existe
las suficientes condiciones geográficas necesarias para la utilización
de los aerogeneradores.

11. La combinación de varios factores de calculo para la potencia nominal
rige el comportamiento del sistema experto.

12. El sistema experto genera datos de un aerogenerador estándar de
acuerdo a la potencia obtenida.

13. El sistema experto calcula valores adimensionales necesarios para el
diseño del aerogenerador.

14. El sistema experto realiza un cálculo de la distribución de Weibull
que sirve ver la distribución del viento en ese sitio.

15. El sistema experto calcula la potencia máxima teórica en base a la
potencia del sitio y datos del modelo estándar.

16. El sistema de simulación realiza el cálculo de la velocidad media
anual en base de los datos anemométricos adquiridos.

17. El sistema de simulación realiza los cálculos de la velocidad media
mensual en base a datos anemométricos adquiridos.

18. El sistema de simulación calcula la energía mensual y anual en base a
la potencia nominal que genera el experto del sitio que se realiza la
estimación.

19. El sistema de simulación genera una curva simulando el comportamiento
del viento durante un año en ese sitio de experimentación.

20. El sistema de simulación genera una curva anual de energía simulando
el comportamiento de ese aerogenerador deacuerdo a la potencia nominal
que genero el experto.

21. Los datos de la simulación son con una aproximación del 90 % que
servirá para que el técnico tenga una eficiente exactitud en sus
cálculos.

22. La información técnica de un aerogenerador la proporciona las casas
comerciales distribuidoras de estos aparatos, cuyos estudios del
aerogenerador los realizaron en laboratorios especializados.

23. El costo del cada aerogenerador es muy elevado, por lo que su
instalación se ve bastante restringida en nuestra provincia.

24. Los accesorios de Aerogeneradores en nuestro país no existen por lo
que se hace muy difícil la importación de los mismos.

25. La energía eólica en nuestra provincia se la debe considerar como una
fuente de energía para pequeñas aplicaciones como casas habitación,
bombeo de agua; elementos que no demanden alto consumo de energía
eléctrica.

26. La energía eólica se la debería proporcionar en lugares que no son
accesibles para colocar el tendido eléctrico; en especial para las
comunidades indígenas de nuestra provincia.

27. La energía eólica en nuestro país se mantiene en desventaja frente a
otras fuentes de energía como la hidráulica o térmica que son mas
baratas y funcionan las 24 horas del día.

RECOMENDACIONES

1. Para la utilización del “Sistema de diseño de aerogeneradores” se
recomienda que los cálculos generales se los realicen de acuerdo a las
unidades de medida necesarias.

2. Es necesario que se realice los estudios de datos anemométricos por
menos en un año en el sitio en donde se desea colocar un
aerogenerador.

3. Se recomienda considerar al tipo y marca del aerogenerador
seleccionado por el experto como un tipo estándar de aerogenerador.

4. Para el sistema de simulación es necesario seleccionar la base de
datos eólica del sitio en que se desea realizar la simulación, caso
contrario los datos no serán lo suficientemente verídicos.

5. El sistema de simulación genera la energía anual y mensual, se
recomienda tomar en cuenta sus valores para ver si satisfacen la
demanda durante el periodo de tiempo.

6. Los datos de información de aerogeneradores se recomienda obtener de
lugares que sean distribuidores de aerogeneradores.

7. Si se utiliza un dispositivo para la generación de energía es
necesario tener otros dispositivos para almacenamiento de dicha
energía en las horas de no funcionamiento del aerogenerador.

8. El presente proyecto de investigación tiene una continuidad en la
elaboración, diseño y construcción de aerogeneradores producidos en la
UTN dado que el “Modelo Informático” le presenta la información y
estudios para su desarrollo, sugiriendo se realicé proyectos de
investigación o tesis de grado entre varias facultades internas de la
universidad o fuera de ella.

9. Este proyecto de investigación se recomienda adaptarlo a plataformas
para la utilización y difusión en Internet, para instituciones
publicas o privadas que estén interesadas en la aplicación de la
Energía Eólica.

10. Se recomienda la utilización de Sistemas Expertos, Inteligencia
Artificial, Simulación para investigaciones futuras en campos de
desarrollo para la ciencia y la técnica a favor de la comunidad.

11. El Software necesario para el desarrollo de los Sistemas Expertos y
Redes Neuronales como: Visual Prolog, Clips, etc.; shell como:
Inteligence Compiler, Emycin, etc. Estos paquetes que generaran la
investigación y desarrollo de nuevos sistemas en la búsqueda de
conocimientos y soluciones de procesos complejos que demanden mucho
tiempo y costo.

12. Los paquetes de Software necesarios para la simulación como: Mathlab,
Simulik, etc. Indispensables para aplicaciones de nuevas tecnologías
es necesario adquirirlos para su estudio y aplicación en el campo
comercial, empresarial, etc.

13. El adquirir Hardware y Software necesario para la elaboración de
mapas, todo lo referente para la elaboración de un Sistema de
Información Geográfico necesarios e indispensable para mejores
proyectos de desarrollo.

14. Para la ampliación del presente proyecto de investigación se sugiere
realizar convenios con instituciones afines o interesadas por su
elevado costo de investigación y ejecución.

-----------------------
[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

[pic]

potencia

Valor de la Potencia

Sistema Experto

No

Si

Selección de la Base de datos Anemométrica

Construcción BDD

No

Datos viento, tiempo

Proceso de velocidad media mensual

Proceso de Energía mensual

MESES

Si

MESES

Proceso número horas hábiles, energía total anual, velocidad media anual

Diagrama V=f(t)

Diagrama E=f(t)

FINALIZAR

[pic]

[pic]

HOLA ORDENADOR, ME GUSTARIA QUE ME AYUDARAS
¿DE QUE SE TRATA ?
NECESITO QUE ME DIGAS DONDE ENCONTRAR UN DIALOGO ENTRE MAQUINA Y HUMANO
¿PARA QUE ?
PARA UNA PAGINA WEB
NO LO NECESITAS
¿CÓMO QUE NO ?, ¡ LO NECESITO PARA MAÑANA !
YA TE HE DADO UNO

MODELO DE SIMULACION

Inputs

Outputs

Experimentación

(Alternativas, políticas)

Respuestas

Formular el problema

Recogida de datos

Construir y verificar el programa del modelo para el computador

Valido

Ejecuciones de prueba

Validación del modelo

Diseño de los experimentos de simulación

Ejecución de los experimentos de simulación

Análisis de resultados

Valido

No

Si

Si

No

[pic]

DIAS

-----------------------
[pic]

