
# TFA — Sistema de Casilleros Inteligentes

Sistema de gestión de casilleros inteligentes desarrollado como Trabajo Final de Asignatura (TFA), orientado a la administración de usuarios, control de acceso, gestión de casilleros y comunicación con dispositivos mediante el protocolo MQTT.

El proyecto integra una aplicación web desarrollada con Django, una interfaz de usuario basada en HTML, CSS y JavaScript, y un sistema de mensajería MQTT para la comunicación con dispositivos físicos o simulados.

## Descripción del proyecto

El Sistema de Casilleros Inteligentes busca proporcionar una plataforma para la administración y utilización de casilleros mediante una arquitectura que integra software web, servicios de backend y comunicación IoT.

La solución contempla la autenticación de usuarios, la administración de casilleros, el procesamiento de solicitudes y el intercambio de mensajes con dispositivos conectados.

El repositorio contiene actualmente el módulo de autenticación y gestión de casilleros, junto con los componentes de integración MQTT, configuraciones Docker, pruebas automatizadas y documentación técnica.

## Objetivo general

Desarrollar un sistema de casilleros inteligentes que permita gestionar usuarios y casilleros mediante una aplicación web, incorporando mecanismos de autenticación, administración y comunicación con dispositivos a través del protocolo MQTT.

## Tecnologías utilizadas

| Tecnología | Aplicación |
|------------|------------|
| Python | Lenguaje de programación del backend |
| Django | Framework para la aplicación web |
| HTML5 | Estructura de las interfaces |
| CSS3 | Diseño y presentación visual |
| JavaScript | Interactividad del frontend |
| MQTT | Comunicación con dispositivos IoT |
| Eclipse Mosquitto | Broker de mensajería MQTT |
| Docker | Contenerización de componentes |
| Docker Compose | Configuración del entorno de ejecución |
| Pytest | Pruebas automatizadas |
| Git y GitHub | Control de versiones y colaboración |

## Funcionalidades del proyecto

### 1. Autenticación y gestión de usuarios

- Registro de usuarios.
- Inicio y cierre de sesión.
- Administración de cuentas.
- Formularios de autenticación.
- Recuperación y restablecimiento de contraseñas.
- Configuraciones de seguridad y protección de acceso.

### 2. Gestión de casilleros

- Administración de casilleros.
- Consulta de información y estados.
- Operaciones mediante interfaces web y API.
- Servicios para el procesamiento de solicitudes.
- Gestión de códigos y mecanismos de control de acceso.

### 3. Comunicación MQTT

- Integración con un broker MQTT.
- Publicación de mensajes.
- Procesamiento de mensajes recibidos.
- Comunicación con dispositivos asociados a casilleros.
- Herramientas para simulación de dispositivos.
- Ejecución de procesos de comunicación mediante comandos de Django.

### 4. Interfaz web

- Pantallas de inicio de sesión y registro.
- Página principal del sistema.
- Panel de administración.
- Interfaces para gestión de casilleros.
- Formularios de recuperación de contraseña.
- Componentes interactivos desarrollados con JavaScript.

### 5. Pruebas automatizadas

Se incluyen pruebas orientadas a verificar:

- Autenticación de usuarios.
- Modelos de datos.
- Vistas de la aplicación.
- API de administración.
- API de usuarios.
- Comunicación MQTT.

## Estructura del repositorio

```text
TFA_Casilleros_Inteligentes/
│
├── Modulo_Login/
│   │
│   ├── apps/
│   │   ├── accounts/          # Autenticación y usuarios
│   │   ├── core/              # Componentes centrales y API
│   │   ├── lockers/           # Gestión de casilleros
│   │   └── mqtt_bridge/       # Integración MQTT
│   │
│   ├── config/
│   │   ├── settings/          # Configuración de Django
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   │
│   ├── docker/
│   │   └── mosquitto/         # Configuración del broker MQTT
│   │
│   ├── static/
│   │   ├── css/               # Estilos
│   │   └── js/                # Scripts del frontend
│   │
│   ├── templates/
│   │   └── accounts/          # Interfaces HTML
│   │
│   ├── tests/                 # Pruebas automatizadas
│   │
│   ├── .env.example           # Variables de entorno de ejemplo
│   ├── .gitignore             # Exclusiones de Git
│   ├── Dockerfile             # Imagen de la aplicación
│   ├── docker-compose.yml     # Servicios Docker
│   ├── docker-compose.override.yml
│   ├── manage.py              # Administración de Django
│   ├── requirements.txt       # Dependencias de Python
│   ├── pytest.ini             # Configuración de pruebas
│   ├── Makefile               # Comandos auxiliares
│   └── README.md              # Documentación específica del módulo
│
└── README.md                  # Documentación general
```

## Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/Sebaslsst/TFA_Casilleros_Inteligentes.git
```

Acceder al módulo:

```bash
cd TFA_Casilleros_Inteligentes/Modulo_Login
```

### 2. Configurar las variables de entorno

Crear el archivo `.env` a partir de la plantilla:

```bash
cp .env.example .env
```

Editar `.env` y configurar los valores necesarios para el entorno local, incluyendo las claves de Django, las credenciales de PostgreSQL y los parámetros de MQTT.

> **Importante:** las claves incluidas en `.env.example` son marcadores de configuración y deben reemplazarse por valores válidos antes de ejecutar la aplicación.

### 3. Instalar dependencias para desarrollo local

Crear y activar un entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

### 4. Ejecutar con Docker Compose

El módulo dispone de archivos Docker Compose para configurar los componentes del entorno.

Una vez configurado `.env`, consultar los servicios:

```bash
docker compose config --services
```

Iniciar el entorno:

```bash
docker compose up -d --build
```

Verificar los contenedores:

```bash
docker compose ps
```

> Para conocer los servicios, puertos y configuraciones específicas, consultar la documentación de `Modulo_Login/README.md`.

### 5. Ejecutar las pruebas

Desde la carpeta `Modulo_Login`:

```bash
pytest
```

Para ejecutar pruebas específicas:

```bash
pytest tests/test_auth.py
pytest tests/test_mqtt.py
```

## Seguridad y configuración

El repositorio utiliza `.gitignore` para excluir información sensible y archivos generados durante el desarrollo.

Entre los elementos excluidos se encuentran:

- Archivos `.env` con credenciales.
- Entornos virtuales de Python.
- Cachés y archivos temporales.
- Bases de datos locales.
- Resultados de cobertura.
- Respaldos y archivos de desarrollo local.

El archivo `.env.example` contiene únicamente valores de referencia para facilitar la configuración del proyecto.

## Documentación

La documentación técnica, los requisitos de configuración y las instrucciones específicas del módulo se encuentran en:

[Documentación del módulo de Login y Casilleros](Modulo_Login/README.md)

También se incluye el documento de requisitos:

`Modulo_Login/SRS_TFA_Casilleros_Borrador.txt`

## Desarrollo y colaboración

Proyecto académico desarrollado como Trabajo Final de Asignatura.

El repositorio permite centralizar el código fuente, la documentación técnica y las pruebas del sistema, facilitando el trabajo colaborativo y el seguimiento de cambios mediante Git y GitHub.

## Estado del proyecto

**En desarrollo.**

El repositorio contiene una versión del módulo de autenticación y gestión de casilleros inteligentes, incluyendo su integración MQTT, interfaces web, configuraciones Docker y pruebas automatizadas.

Las funcionalidades continúan sujetas a integración, revisión y validación durante el desarrollo del proyecto.

---

**Repositorio:** [TFA_Casilleros_Inteligentes](https://github.com/Sebaslsst/TFA_Casilleros_Inteligentes)
