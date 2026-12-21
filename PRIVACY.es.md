
## 4. Política de Privacidad

Rendifly Manager B2, versión 2.0.0


### 4.1 Responsable

Ariel Arce, persona natural. Contacto: rendiflypcmanager@gmail.com. Esta política se elabora conforme a la Ley Orgánica de Protección de Datos Personales del Ecuador y su normativa.


### 4.2 Resumen

Rendifly Manager funciona principalmente en el equipo del Usuario. La aplicación no tiene cuentas de usuario, no incluye publicidad ni analítica del producto y, según la revisión del código de la versión 2.0.0, no envía telemetría, diagnósticos, búsquedas ni informes a servidores del Titular. Los datos que la aplicación genera se guardan en el equipo del Usuario.


### 4.3 Datos que la aplicación lee y guarda en el equipo

Para mostrar paneles y diagnósticos, la aplicación puede leer, según la función y lo que Windows exponga:


- Hardware y sensores: CPU, RAM, GPU, discos, batería, temperatura, controladores y pantallas.
- Sistema: versión y configuración de Windows, energía, red, Wi-Fi, arranque e información de hardware, incluidos números de serie en algunos diagnósticos.
- Procesos: nombres, PID, consumo, ejecutables y archivos usados por procesos.
- Archivos: rutas elegidas por el Usuario, inventario de archivos temporales y rutas y tamaños en la búsqueda de archivos grandes.

La aplicación guarda localmente lo que el Usuario escribe o configura: nombre y preferencias opcionales, perfiles, aplicaciones asociadas, reglas, horarios, automatizaciones, ajustes, historial de notificaciones (hasta 50 entradas), resumen de hardware, preferencias y diseños del Panel Gaming, fondos personalizados y registros locales. Los fondos que el Usuario selecciona se copian al almacenamiento de Rendifly. El conversor local genera una copia junto al archivo original con el sufijo «_convertido».

Funciones opcionales. Las siguientes funciones solo funcionan si el Usuario las habilita y sus datos permanecen en el equipo: aprendizaje local (patrones de uso para sugerir reglas), historial de salud (CPU, RAM, temperatura máxima y espacio de discos, con hora; puede consultarse, exportarse o borrarse) y aprendizaje de búsqueda (consultas e interacciones para ajustar resultados). El historial de salud está desactivado de forma inicial.

Efectos visuales. Liquid Glass captura fotogramas de la propia ventana de Rendifly para el efecto visual y los procesa en la GPU. No se guardan ni se transmiten.


### 4.4 Dónde se guardan los datos

Normalmente en %APPDATA%\Rendifly V2 (ajustes y datos de la aplicación) y en %LOCALAPPDATA%\Rendifly V2\process-icons (caché de iconos de procesos). Si esas variables de Windows no están disponibles, la aplicación usa ubicaciones alternativas. Los registros locales rotan con un archivo de hasta 5 MB y hasta tres copias; pueden contener errores, rutas e información operativa. Los informes exportados se guardan donde el Usuario los elija.


### 4.5 Conexiones a internet

Las funciones locales principales (monitoreo, perfiles, ajustes, búsqueda interna y diagnósticos) no necesitan internet. La conexión para comprobar versiones solo se realiza si el Usuario pulsa «Buscar actualizaciones» en Configuración > Acerca de Rendifly. En ese momento, Rendifly consulta la API pública de GitHub para obtener las versiones publicadas y los datos del instalador. No envía datos personales, hardware, configuración ni informes; GitHub recibe la dirección IP y los datos técnicos habituales de la conexión. Si el Usuario pulsa «Actualizar ahora», la aplicación descarga el instalador oficial de GitHub, comprueba su SHA-256 con el valor publicado por GitHub y abre el asistente de instalación. El instalador solo continúa cuando el Usuario lo confirma; no se actualiza en segundo plano. Otras conexiones ocurren cuando el Usuario elige abrir destinos externos:


- Búsqueda web: abre Google con los términos elegidos. Google recibe esa consulta y los datos habituales de la conexión del navegador.
- Comentarios, errores y soporte: los botones abren formularios de Google Forms. Lo que el Usuario escriba o adjunte se entrega a Google y es accesible al Titular.
- Enlaces: Configuración de Windows, Microsoft, NVIDIA, AMD, Intel y YouTube. La aplicación no prepara ninguna carga de datos del equipo en esas aperturas.
- Sitio web oficial: está alojado en GitHub Pages. No carga analítica, píxeles, anuncios ni recursos externos de forma automática. La elección del tema se guarda únicamente en el almacenamiento de sesión del navegador y no se envía al Titular. GitHub, como proveedor de alojamiento, puede procesar direcciones IP, solicitudes y datos técnicos de acceso conforme a su política de privacidad.

Esos terceros tratan los datos conforme a sus propias políticas de privacidad. El Titular no controla ese tratamiento.


### 4.6 Datos que recibe el Titular y finalidad

El Titular solo recibe los datos que el Usuario le envíe voluntariamente por los formularios de comentarios o soporte o por correo (por ejemplo, su mensaje, su correo y lo que adjunte). Se usan para atender la consulta, corregir errores y mejorar la aplicación, y se conservan el tiempo necesario para esas finalidades. No se venden ni se ceden a terceros, salvo obligación legal. La base de legitimación es el consentimiento del Usuario al enviar su mensaje. Se recomienda no incluir datos sensibles ni informes con identificadores de hardware, salvo que sean necesarios, y revisarlos antes de enviarlos.


### 4.7 Eliminación de datos

La aplicación ofrece la función «Eliminar todos mis datos personales». Esa función borra el nombre y las preferencias personales, los perfiles, los historiales locales, los datos de las funciones locales opcionales, los fondos personalizados y la caché de iconos, y desactiva los consentimientos de funciones opcionales. Conserva el idioma, el tema y otras preferencias generales, y no elimina los registros locales, los informes que el Usuario ya haya exportado, ni archivos creados por herramientas de Windows. Si una etapa del borrado falla, el proceso puede quedar incompleto.

Desinstalar la aplicación no elimina automáticamente la carpeta de datos del usuario. Para eliminar todo lo que Rendifly guarda, el Usuario puede borrar manualmente las carpetas %APPDATA%\Rendifly V2 y %LOCALAPPDATA%\Rendifly V2, y los informes o copias que haya exportado o generado.


### 4.8 Derechos del titular de los datos

Conforme a la Ley Orgánica de Protección de Datos Personales, quien haya enviado datos al Titular puede ejercer sus derechos de acceso, rectificación y actualización, eliminación, oposición, portabilidad, suspensión del tratamiento y a no ser objeto de decisiones basadas únicamente en tratamientos automatizados, escribiendo a rendiflypcmanager@gmail.com. El Titular responderá en los plazos legales. Quien considere vulnerados sus derechos puede acudir a la Superintendencia de Protección de Datos Personales del Ecuador. Respecto de los datos guardados únicamente en el equipo del Usuario, el Usuario puede acceder a ellos, modificarlos o eliminarlos directamente.


### 4.9 Seguridad

Los datos de la aplicación se almacenan en carpetas del perfil de usuario de Windows y dependen de las medidas de seguridad del equipo (cuentas, cifrado de disco, actualizaciones). El Usuario es responsable de proteger su equipo. Ningún sistema es completamente seguro.


### 4.10 Menores de edad

La aplicación está dirigida a personas interesadas en la tecnología y en aprender a utilizar su PC. Los menores de 18 años deben usarla con autorización de su representante legal. El Titular no recopila de forma intencionada datos de menores; si recibe datos de un menor sin la debida autorización, los eliminará previa solicitud.


### 4.11 Cambios y contacto

El Titular puede actualizar esta política cuando cambie el funcionamiento de la aplicación o la ley, y publicará la versión vigente en el sitio oficial o con la aplicación. Contacto: Ariel Arce · rendiflypcmanager@gmail.com.
