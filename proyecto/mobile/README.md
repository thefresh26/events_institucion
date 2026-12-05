# App móvil de Conexión Escolar (Capacitor)

Envuelve la plataforma publicada (`https://events-institucion.onrender.com`) en una app Android. La app abre esa URL dentro de un WebView,
por lo que el inicio de sesión, los roles, los informes (PDF/Excel/correo) y el tablero de Power BI son los mismos de la web, sin duplicar código.

## ¿Por qué Capacitor? (alternativas evaluadas)
Ver la matriz de decisión en el informe técnico (Tauri Mobile, Ionic y Capacitor). Resumen: Capacitor reutiliza la web existente (SvelteKit),
no exige reescribir la interfaz ni aprender Rust (Tauri) o adoptar otro framework de UI (Ionic, que además usa Capacitor por debajo).

## Cómo obtener el APK

### Opción A: automática con GitHub (no necesita Android Studio)
1. Sube la rama al repositorio.
2. En GitHub: **Actions → Compilar APK → Run workflow**.
3. Cuando termine, descarga el archivo **conexion-escolar-apk** (contiene `app-debug.apk`).

### Opción B: en tu computador
Requisitos: Node 20+, JDK 17 y Android Studio (o solo el Android SDK con `ANDROID_HOME`).
```bash
cd mobile
npm ci
npx cap sync android
cd android
./gradlew assembleDebug        # en Windows: gradlew.bat assembleDebug
# APK: mobile/android/app/build/outputs/apk/debug/app-debug.apk
```
También: `npx cap open android` abre el proyecto en Android Studio (Run ▶ para probarlo en el celular).

## Instalar en el celular
1. Pasa `app-debug.apk` al teléfono (cable, Drive, WhatsApp).
2. Ábrelo y permite **instalar apps de origen desconocido** para esa fuente.
3. Abre **Conexión Escolar** e inicia sesión.

## Decisiones técnicas (diferencias navegador vs. WebView)
| Tema | Solución |
|---|---|
| URL de la API | La app carga la web desde `server.url` (`capacitor.config.json`): el frontend sigue usando rutas relativas `/api/v1`, sin CORS entre orígenes. |
| HTTPS | `cleartext: false` y `usesCleartextTraffic=false`: Android bloquea cualquier conexión sin cifrar. |
| Sesión / token | La sesión es una cookie **HttpOnly** (el JavaScript nunca ve el token); el WebView la guarda en el almacén privado de la app. No hay token en `localStorage`. |
| Descargas (PDF/Excel/CSV) | El WebView no descarga solo: `MainActivity` registra un `DownloadListener` que usa el `DownloadManager` de Android con la cookie de sesión; los archivos quedan en **Descargas** con notificación. |
| Iframe de Power BI | La política CSP del servidor permite `frame-src https://app.powerbi.com`; `allowNavigation` incluye ese dominio. |
| Copias de seguridad | `allowBackup=false` para que la cookie de sesión no salga del teléfono en un respaldo. |

## Cambiar la URL del servidor
Edita `server.url` en `capacitor.config.json` y ejecuta `npx cap sync android`.
