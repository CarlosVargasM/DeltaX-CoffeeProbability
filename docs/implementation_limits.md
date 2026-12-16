# Registro de limitaciones y condiciones de implementación (2026-12-16)
Estado: abierto hasta finalizar la implementación funcional. Revisar el sábado 19/12/2026 antes de calibración local.

| Componente | Condición o límite | Origen | Efecto / decisión |
|---|---|---|---|
| Logístico | Asintota y dominio de inversa | Matemático | No hay solución finita para dimensiones iguales o superiores a la asíntota de cada tratamiento. |
| Logístico | 24–218 semanas desde establecimiento, Esperanza L4A5 | Ventana observada de estudio, no límite biológico | El adaptador actualmente devuelve nulo fuera de la ventana. Es una decisión de implementación revisable, no una prohibición científica de extrapolar; separar escenarios extrapolados de evidencia observada si se autoriza. |
| Logístico | PS1 bajo influencia de sombra vecina | Diseño experimental | PS2 se usa como referencia de pleno sol; PS1 se mantiene como escenario de sombra parcial. |
| Logístico | Poda, variedad y manejo no confirmados | Identificabilidad / datos | Se conserva escenario de tamaño equivalente con advertencia; no se confirma edad cronológica. |
| Logístico | Envolvente de tratamientos | Decisión de implementación | No es un intervalo estadístico de confianza; faltan incertidumbre paramétrica y calibración independiente. |
| CAF2021 | Tres especies de sombra en versión original, dos estratos | Modelo científico | No es un límite del inventario arbóreo ni del render 3D. No agrupar/eliminar especies reales sin aprobación. |
| CAF2021 | Insumos diarios meteorológicos, suelo, manejo, CO2 | Modelo científico | Ejecutar con datos auténticos; no sustituir por valores ficticios. Acceso y ejecución del código original aún pendientes. |
| Embrapa | Cuatro etapas PL/PR/SK/ST y características HLS | Metodología original | El adaptador local solo reproduce un esquema de ensamble RF/XGB; no es aún el flujo jerárquico ni pesos originales. |
| Embrapa | Fracciones .4/.5/.6/.7, separación por grupo, cuatro clases en particiones | Implementación inicial | Parámetros de ensayo revisables; separación evita fuga de datos; si faltan clases no se acredita entrenamiento de cuatro etapas. |
| DynACof | R y paquete original; insumos de sitio, clima, suelo, café y árboles si hay sombra | Dependencias y datos | Adaptador escrito según documentación; ejecución original y licencia/versión aún por verificar. No sustituir archivos faltantes. |
| DynACof | Orden diario árbol, café, suelo | Modelo científico | Estado de suelo de un día se usa al día siguiente para plantas; no cambiar sin revisión científica. |
| TreeIntelligence | Identificación de especie ligada a individuo y clase no cafeto explícita | Validez del resultado | Se preservan individuos no resueltos, sin deducir especie ni confundir candidatos con árboles confirmados. |
| Todos | Calibración local aplazada hasta 19/12/2026 | Instrucción del usuario | Escenarios preliminares no equivalen a resultados calibrados. |
| Todos | Fuentes satelitales solo archivos centrales; descargas pausadas no se reactivan | Instrucción del usuario | No modifica MRV, EarthEngine ni otros proyectos. |

No se establecen topes artificiales de superficie, número de individuos, duración de simulación, resolución, memoria o fotogramas. Los límites efectivos de dependencias, datos y plataforma deben medirse y anotarse tras las pruebas. Este registro debe completarse con restricciones realmente presentes en código, su procedencia, efecto y opción de corrección antes de declarar terminada la implementación.

## Restricciones originales confirmadas en el código CAF2021 v1.1
- Fortran y R: matriz meteorológica de 10.000 días por 8 columnas (aprox. 27,4 años), 200 parámetros y calendarios de 100 entradas por tipo de manejo; poda y raleo de árboles: 3 especies × 100 entradas × 3 campos. Son dimensiones fijas de la versión original, no límites solicitados por DeltaX. El adaptador comprueba esas dimensiones para evitar acceso fuera de memoria o truncamiento. Ampliarlas exige modificar y probar conjuntamente R y Fortran; no se ha cambiado el núcleo científico.
- Las tres ejecuciones originales Turrialba se realizan en procesos R separados con los datos y parámetros publicados, sin calibración local ni sustitución de observaciones. No representan resultados de las cooperativas de El Salvador.
