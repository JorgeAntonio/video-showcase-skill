# Problemas que ya aparecieron y su solución

| Síntoma | Causa y solución |
|---|---|
| `Failed to launch the browser process` con `ENOENT` en `chrome-headless-shell.exe` | En Windows, la ruta dentro de `node_modules/.remotion` supera los 260 caracteres. Pon el proyecto Remotion en una ruta corta (por ejemplo `<temporal>/rm`) |
| Python no encuentra Playwright | `python -I` oculta los paquetes del usuario. Usa `python -P` para correr los scripts propios |
| La carga nunca termina con `networkidle` | Usa `wait_until="load"` y espera elementos concretos |
| La captura sale antes de que responda la IA | Espera con `expect_response` o hasta que aparezca el texto |
| Una API externa es muy lenta | Se puede bloquear para que la web muestre su propio respaldo, y hay que decirlo al entregar |
| La web deja de funcionar al bloquear WhatsApp | El filtro por texto también bloqueó un módulo propio (`whatsapp.service`). Filtra por host exacto |
| `curl` falla pero la web existe | Compruébala en el navegador antes de darla por caída |
| El frontend local no llega a su API | Pide `localhost` y el servidor escucha en `127.0.0.1`. Redirige solo en el script de captura y decláralo |
| `npm` falla con ECONNRESET | `npm ci --maxsockets=4 --fetch-retries=8` |
| Comillas rotas al crear archivos desde la terminal | Crea los archivos con la herramienta de escritura, no con heredocs |
| Tarjetas recortadas o botón no encontrado | Ajusta el selector y captura cada tarjeta como elemento (`locator.screenshot`) |
| Botón flotante tapa el contenido | Ocúltalo solo en esas capturas y menciónalo. Si tapa algo en la web real, repórtalo como fallo |
| El zoom corta diálogos pegados a un borde | Ancla el escalado a ese borde, por ejemplo `transformOrigin: "0 100%"` |
| Fuente pixel dibuja mal las mayúsculas con tilde | Dibuja la tilde aparte o usa otra fuente en esas palabras |
| Marcar el móvil como correcto sin mirar bien | Revisa las capturas móviles a tamaño completo: busca títulos cortados y textos sobre imágenes |
