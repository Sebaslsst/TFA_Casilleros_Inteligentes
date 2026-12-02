# SmartLock — Casilleros Inteligentes IoT

Sistema de casilleros inteligentes con **Django 5.2 LTS**, **PostgreSQL**, **MQTT (Mosquitto)** y un
frontend propio (plantillas Django + CSS/JS vanilla, sin frameworks ni CDN).

Cada casillero físico se controla por MQTT. El navegador **nunca** habla con el broker: el
backend valida permisos, publica el comando y escucha la confirmación del dispositivo.

---

## Características

- Autenticación con `login` / `register` / `logout` / recuperación de contraseña, con respuestas
  JSON para el frontend y *fallback* de formulario HTML.
- Bloqueo por fuerza bruta con **django-axes** (3 fallos → bloqueo de 10 s, por usuario + IP).
- Roles: **usuario** (`/sala/`) y **staff** (`/gestion/`).
- Reserva de casillero con **código PIN de 4 dígitos** cifrado en reposo (Fernet).
- Estados visibles **solo** `libre` / `ocupado` / `tuyo`; nunca se revela el dueño ni el código de
  otro usuario.
- Comandos `open` / `close` por MQTT con confirmación (ack), *timeout* de 8 s y expiración
  automática de comandos pendientes.
- Worker MQTT persistente con reconexión, y simulador de dispositivos para desarrollo.
- Panel de administración: casilleros, usuarios y registro de actividad.
- Diseño con animaciones (anime.js vendorizado) y respeto a `prefers-reduced-motion`.

---

## Arquitectura

```
                        ┌──────────────────────────────┐
                        │        Navegador (JS)        │
                        │  sala / gestion / auth       │
                        └──────────────┬───────────────┘
                                       │ HTTPS / JSON (fetch)
                                       ▼
   ┌───────────────────────────────────────────────────────────┐
   │                    Django (gunicorn)                      │
   │  apps/accounts  ·  apps/core  ·  apps/lockers (API)       │
   │  apps/mqtt_bridge: publisher + worker                     │
   └───────┬───────────────────────────────────────┬───────────┘
           │ ORM (psycopg)                         │ MQTT (paho 2.x)
           ▼                                       ▼
   ┌───────────────┐                     ┌──────────────────────┐
   │ PostgreSQL 16 │                     │ Mosquitto (auth+ACL) │
   └───────────────┘                     └──────────┬───────────┘
                                                    │ smartlock/<n>/{cmd,ack,state,status,event}
                                                    ▼
                                         ┌────────────────────┐
                                         │ ESP32 / simulador  │
                                         └────────────────────┘
```

El worker (`manage.py mqtt_worker`) se suscribe a `smartlock/+/ack|state|status|event` y actualiza la
base de datos. La web publica en `smartlock/<n>/cmd`.

---

## Stack

| Componente      | Versión / uso                                  |
|-----------------|------------------------------------------------|
| Python          | 3.12                                           |
| Django          | 5.2 LTS                                        |
| Base de datos   | PostgreSQL 16                                  |
| Broker MQTT     | Eclipse Mosquitto (auth + ACL + persistencia)  |
| Cliente MQTT    | paho-mqtt 2.x                                  |
| Servidor WSGI   | gunicorn + whitenoise (estáticos)              |
| Seguridad       | django-axes, Fernet (cryptography)             |
| Configuración   | django-environ (`.env`)                        |
| Tests           | pytest + pytest-django + pytest-cov            |

---

## Estructura del proyecto

```
Modulo_Login/
├── config/
│   └── settings/            # base.py · dev.py · prod.py · test.py
├── apps/
│   ├── accounts/            # auth, registro, axes, recuperación
│   ├── core/                # home, health, utilidades JSON
│   ├── lockers/             # modelos, servicios, API, admin
│   └── mqtt_bridge/         # publisher, worker, handlers, simulador
├── templates/               # base + accounts (home, login, sala, gestion…)
├── static/
│   ├── css/                 # base · auth · home · panel
│   └── js/                  # auth · home · panel · admin + vendor/anime.min.js
├── docker/mosquitto/        # Dockerfile, init.sh (passwd + ACL), mosquitto.conf
├── tests/                   # suite pytest
├── docker-compose.yml       # stack de producción
├── docker-compose.override.yml  # overrides de desarrollo
├── Dockerfile
├── Makefile
├── pytest.ini
├── requirements.txt
└── .env.example
```

---

## Puesta en marcha (Docker)

1. Copiar las variables de entorno y ajustar los valores:

   ```bash
   cp .env.example .env
   # Editar SECRET_KEY, MQTT_PASSWORD, MQTT_DEVICE_PASSWORD y LOCKER_CODE_KEY
   ```

   Generar una clave Fernet válida para `LOCKER_CODE_KEY`:

   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

2. Levantar el stack (build + migraciones + seed de 8 casilleros):

   ```bash
   docker compose up --build -d
   ```

   Servicios resultantes:

   | Servicio      | Descripción                                  | Puerto host          |
   |---------------|----------------------------------------------|----------------------|
   | `web`         | Django bajo gunicorn                         | `8000`               |
   | `db`          | PostgreSQL 16                                | `127.0.0.1:5433`     |
   | `mqtt`        | Mosquitto (auth + ACL)                       | `127.0.0.1:1884`     |
   | `mqtt_worker` | Worker que escucha a los dispositivos        | —                    |
   | `simulator`   | Simulador de ESP32 (perfil `sim`, opcional)  | —                    |

   > El `.env` de ejemplo apunta a `mqtt`/`db` por nombre de servicio dentro de la red de Docker.
   > En el host, MQTT y Postgres quedan publicados solo en *loopback* con puertos alternos
   > (`1884`/`5433`) para no chocar con instalaciones locales.

3. Crear un superusuario para el panel de administración:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

4. Acceder a:

   - Aplicación: <http://localhost:8000/>
   - Panel de gestión: <http://localhost:8000/gestion/> (solo staff)
   - Admin de Django: <http://localhost:8000/admin/>

5. (Opcional) Simular los dispositivos y probar apertura/cierre sin hardware:

   ```bash
   docker compose --profile sim up -d simulator
   ```

### Comandos útiles

```bash
make up        # docker compose up --build -d
make down      # docker compose down
make logs      # logs en vivo
make ps        # estado de servicios
make restart   # reiniciar servicios
make test      # ejecutar la suite pytest
make sim       # levantar con el simulador (perfil sim)
make shell     # shell de Django dentro de web
```

### Desarrollo sin Docker (opcional)

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export DJANGO_SETTINGS_MODULE=config.settings.dev
python manage.py migrate && python manage.py seed_lockers
python manage.py runserver
```

---

## Variables de entorno

Todas se cargan desde `.env` (ver `.env.example`). Las principales:

| Variable               | Descripción                                                        |
|------------------------|--------------------------------------------------------------------|
| `SECRET_KEY`           | Clave secreta de Django (larga y aleatoria).                       |
| `DEBUG`                | `True` en desarrollo, `False` en producción.                       |
| `ALLOWED_HOSTS`        | Hosts permitidos, separados por coma.                              |
| `CSRF_TRUSTED_ORIGINS` | Orígenes confiables para CSRF (esquema + host).                    |
| `DATABASE_URL`         | Cadena de conexión PostgreSQL.                                     |
| `POSTGRES_DB/USER/PASSWORD` | Credenciales del contenedor `db`.                            |
| `MQTT_HOST` / `MQTT_PORT` | Broker MQTT (por nombre de servicio: `mqtt:1883`).              |
| `MQTT_USER` / `MQTT_PASSWORD` | Credenciales del usuario de Django en el broker.           |
| `MQTT_DEVICE_PASSWORD` | Contraseña compartida de `device-1..N`.                            |
| `MQTT_DEVICE_COUNT`    | Número de dispositivos/casilleros simulados (por defecto `8`).     |
| `MQTT_COMMAND_TIMEOUT` | Segundos antes de expirar un comando pendiente (por defecto `8`).  |
| `LOCKER_CODE_KEY`      | Clave Fernet para cifrar los PIN en reposo.                        |
| `EMAIL_BACKEND` / `EMAIL_*` | Configuración de correo para recuperar contraseña.            |
| `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` | Seguridad; `False` en local sobre HTTP, `True` con HTTPS. |

> **Nunca** subas `.env` a Git. Está excluido por `.gitignore`.

---

## Roles y páginas

| Ruta            | Acceso            | Descripción                                             |
|-----------------|-------------------|---------------------------------------------------------|
| `/`             | Público           | Landing pública (sin estados de casilleros).           |
| `/login/`       | Público           | Acceso (JSON para el frontend, HTML de respaldo).      |
| `/register/`    | Público           | Registro con correo obligatorio y único.               |
| `/password-reset/` | Público        | Recuperación de contraseña por correo.                 |
| `/sala/`        | Autenticado       | Sala con los 8 casilleros, reserva, PIN y polling 3 s. |
| `/gestion/`     | Staff             | Panel admin: Casilleros / Usuarios / Actividad.        |
| `/admin/`       | Staff             | Admin nativo de Django.                                |
| `/health/`      | Público           | Healthcheck (`{"ok": true, "db": true}`).              |

Tras iniciar sesión: staff → `/gestion/`, usuario → `/sala/`.

---

## API JSON

Todas las rutas requieren sesión (401 JSON si falta) y usan CSRF (`X-CSRFToken`). Las respuestas
llevan `{"ok": true|false, ...}`. Los errores incluyen un `code` estable.

### Usuario

| Método | Ruta                              | Descripción                                   |
|--------|-----------------------------------|-----------------------------------------------|
| GET    | `/api/lockers/`                   | Lista de casilleros con estado visible.       |
| POST   | `/api/lockers/<n>/reserve/`       | Reserva un casillero libre → devuelve PIN.    |
| POST   | `/api/lockers/<n>/release/`       | Libera el casillero propio.                   |
| POST   | `/api/sync/`                      | Reclama una asignación del admin con PIN.     |
| POST   | `/api/lockers/<n>/open/`          | Abre el casillero propio (comando MQTT).      |
| POST   | `/api/lockers/<n>/close/`         | Cierra el casillero propio.                   |
| GET    | `/api/commands/<uuid>/`           | Estado de un comando (`pending/acked/...`).   |
| GET    | `/api/me/`                        | Usuario actual y su casillero.                |
| GET    | `/api/activity/`                  | Actividad propia (`?limit=`).                 |

`open`/`close` aceptan `?wait=1` para esperar el ack (hasta `MQTT_COMMAND_TIMEOUT`).

### Administración (staff)

| Método      | Ruta                          | Descripción                                  |
|-------------|-------------------------------|----------------------------------------------|
| GET/POST    | `/api/admin/lockers/`         | Lista / crea casillero.                      |
| GET/PATCH/DELETE | `/api/admin/lockers/<n>/` | Detalle / asigna-regenera-libera / elimina. |
| GET/POST    | `/api/admin/users/`           | Lista / crea usuario.                        |
| DELETE      | `/api/admin/users/<id>/`      | Elimina usuario (libera su casillero).       |
| GET         | `/api/admin/activity/`        | Actividad global (`?action=`, `?locker=`, `?limit=`). |

La autorización se valida **siempre** en el servidor; el frontend solo refleja el resultado.

---

## MQTT

### Topics (QoS 1)

| Topic                       | Dirección          | Contenido                                            |
|-----------------------------|--------------------|------------------------------------------------------|
| `smartlock/<n>/cmd`         | Django → dispositivo | `{"action": "open|close", "request_id": "<uuid>"}` |
| `smartlock/<n>/ack`         | dispositivo → Django | `{"request_id": "...", "ok": true, "door": "open"}` |
| `smartlock/<n>/state`       | dispositivo → Django | `{"door": "open|closed", "online": true}` (retained) |
| `smartlock/<n>/status`      | dispositivo → Django | Heartbeat: `{"online": true, "door": "..."}`        |
| `smartlock/<n>/event`       | dispositivo → Django | Eventos físicos: `{"event": "opened", "by": "..."}` |

`<n>` es el número de casillero (1..8). El prefijo se configura con `MQTT_TOPIC_PREFIX`.

### Usuarios y ACL

El broker arranca con `allow_anonymous false` y `password_file` + `acl_file` generados por
`docker/mosquitto/init.sh`:

| Usuario       | Permisos                                   |
|---------------|--------------------------------------------|
| `django`      | `readwrite smartlock/#`                    |
| `device-1..N` | `readwrite smartlock/<n>/#` (solo el suyo) |

Un `device-2` no puede leer ni escribir los topics de `device-1`.

### Flujo de apertura

1. El usuario pulsa **Abrir** → `POST /api/lockers/<n>/open/`.
2. El backend valida dueño + `claimed` + `online`, crea `DeviceCommand` y publica en `cmd`.
3. El dispositivo responde `ack` (y `state`/`event`). El worker actualiza el comando y el casillero.
4. Si no hay ack en `MQTT_COMMAND_TIMEOUT` s, el comando pasa a `timeout`.

El worker también corre `expire_pending_commands()` cada 2 s para no dejar comandos colgados.

---

## Tests

La suite usa `pytest-django` con SQLite en memoria (`config.settings.test`).

```bash
make test
# o directamente:
docker compose exec -T web pytest
docker compose exec -T web pytest --cov=apps/lockers --cov-report=term-missing
```

Cubre: modelos y restricciones, cifrado Fernet, señales, auth JSON/HTML, bloqueo por axes,
recuperación de contraseña, API de usuario (401/403/404/409/405, reserva, sync con PIN, comandos
propios vs ajenos), API de administración, handlers MQTT (`ack/state/status/event`, expiración),
worker, y vistas `sala`/`gestion`.

Cobertura actual de `apps/lockers`: **≥ 99 %**.

---

## Seguridad

- CSRF activo en formularios y en la API (`X-CSRFToken`).
- Bloqueo de login por fuerza bruta (django-axes, 3 fallos / 10 s por usuario+IP).
- PIN cifrado con Fernet (`LOCKER_CODE_KEY`); comparación en tiempo constante.
- Bloqueo de PIN persistente: 5 intentos / 5 min por casillero.
- El navegador nunca accede al broker MQTT ni conoce códigos de terceros.
- `allow_anonymous false` + ACL por dispositivo en Mosquitto.
- Secretos solo por entorno (`.env`), nunca en el repositorio.
- En producción sobre HTTPS: `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`,
  `CSRF_COOKIE_SECURE=True`.

---

## Sketch ESP32 (opcional)

Bosquejo mínimo del firmware de un casillero (WiFi + MQTT + relé). Ajustar credenciales y pines.

```cpp
#include <WiFi.h>
#include <PubSubClient.h>

const char* WIFI_SSID = "TU_WIFI";
const char* WIFI_PASS = "TU_CLAVE";
const char* MQTT_HOST = "192.168.1.10";   // IP del host con Mosquitto
const int   MQTT_PORT = 1884;             // puerto publicado por docker
const char* MQTT_USER = "device-1";       // device-<n> según casillero
const char* MQTT_PASS = "change-me-device";
const int   LOCKER_N  = 1;
const int   RELAY_PIN = 26;

WiFiClient net;
PubSubClient mqtt(net);
String base = String("smartlock/") + LOCKER_N;

void publishState(const char* door) {
  String t = base + "/state";
  String p = String("{\"door\":\"") + door + "\",\"online\":true}";
  mqtt.publish(t.c_str(), p.c_str(), true);  // retained
}

void onMessage(char* topic, byte* payload, unsigned int len) {
  String msg;
  for (unsigned int i = 0; i < len; i++) msg += (char)payload[i];
  if (String(topic) != base + "/cmd") return;

  // msg = {"action":"open","request_id":"..."}  (parseo simplificado)
  bool open = msg.indexOf("\"open\"") >= 0;
  String rid = msg.substring(msg.indexOf("request_id\":\"") + 13);
  rid = rid.substring(0, rid.indexOf('"'));

  digitalWrite(RELAY_PIN, HIGH);
  delay(500);
  digitalWrite(RELAY_PIN, LOW);

  String ack = base + "/ack";
  String body = "{\"request_id\":\"" + rid + "\",\"ok\":true,\"door\":\"" +
                (open ? "open" : "closed") + "\"}";
  mqtt.publish(ack.c_str(), body.c_str());
  publishState(open ? "open" : "closed");
}

void connect() {
  while (!mqtt.connected()) {
    if (mqtt.connect("esp32-locker-1", MQTT_USER, MQTT_PASS)) {
      mqtt.subscribe((base + "/cmd").c_str());
      publishState("closed");
    } else {
      delay(2000);
    }
  }
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMessage);
}

void loop() {
  if (!mqtt.connected()) connect();
  mqtt.loop();
  static unsigned long last = 0;
  if (millis() - last > 20000) {           // heartbeat cada 20 s
    String t = base + "/status";
    mqtt.publish(t.c_str(), "{\"online\":true,\"door\":\"closed\"}", true);
    last = millis();
  }
}
```

> El simulador (`manage.py simulate_devices`) replica este comportamiento: responde a `cmd` con
> `ack`+`state`+`event`, auto-cierra a los 4 s y publica un heartbeat cada 20 s.

---

## Licencia / contexto académico

Proyecto del TFA de Procesos de Software, desarrollado bajo FDD + Kanban con rotación de roles.
