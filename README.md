# 🎫 Ticket Management API – FastAPI

API REST desarrollada con **FastAPI** para la gestión de tickets para la atención al cliente, con autenticación JWT y control de roles entre **customers** y **agents**.

---

## Características principales

* Autenticación basada en **JWT**
* Control de acceso por **roles** (`customer`, `agent`)
* Gestión completa de tickets:

  * creación
  * asignación
  * resolución
  * calificación
  * cierre
* Filtros y listados según permisos
* Persistencia en base de datos relacional con SQLAlchemy
* Migraciones con Alembic
* Validación estricta con Pydantic

---

## Roles y reglas de negocio

### Customer

* Puede crear tickets
* Solo puede ver **sus propios tickets**
* No puede acceder a tickets ajenos (ni por ID)
* Solo el creador del ticket puede:

  * marcarlo como resuelto
  * calificarlo
* No puede asignar agentes
* No puede cerrar tickets

### Agent

* Puede ver **todos los tickets**
* Puede filtrar tickets por `customer_id`
* Puede asignar tickets a otros agentes
* Solo el agente que resolvió el ticket puede cerrarlo
* No puede crear usuarios

---

## Endpoints principales

### Autenticación

* `POST /api/auth/register`
* `POST /api/auth/login`

### Tickets (requieren autenticación)

* `POST /api/tickets/` — Crear ticket (solo customer)
* `GET /api/tickets/` — Listar tickets (scope según rol)
* `GET /api/tickets/{ticket_id}` — Obtener ticket
* `PUT /api/tickets/{ticket_id}/assign` — Asignar agente
* `PUT /api/tickets/{ticket_id}/resolve` — Resolver ticket
* `POST /api/tickets/{ticket_id}/rating` — Calificar ticket
* `PUT /api/tickets/{ticket_id}/close` — Cerrar ticket

### Categorías

* `GET /api/categories/`
* `POST /api/categories/` (requiere autorización)
* `GET /api/categories/{category_id}`

### Agents

* `GET /api/agents/`
* `POST /api/agents/`
* `GET /api/agents/{agent_id}`

### Customers

* `GET /api/customers/`
* `POST /api/customers/`
* `GET /api/customers/{customer_id}`

---

## Sobre el Requirements

#### Uso de bcrypt (Windows)

En entornos Windows, `passlib` presenta problemas de compatibilidad con versiones recientes de `bcrypt`.
Por este motivo, el proyecto fija las siguientes versiones para garantizar estabilidad:

* `passlib[bcrypt]==1.7.4`
* `bcrypt==4.1.2`

En sistemas Linux y macOS, estas restricciones no suelen ser necesarias.
Si lo deseas, puedes usar un entorno virtual e instalar versiones más recientes bajo tu propio criterio.

---

## Environment variables

Este proyecto utiliza variables de entorno para la conexión a una base de datos local.
Se requiere crear un archivo **.env** basado en el contenido del archivo **.env.example**

---

## Instalación básica

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Configura tus variables de entorno (base de datos, JWT secret, etc.) y luego:

```bash
uvicorn app.main:app --reload
```

---

## Documentación automática

FastAPI expone documentación interactiva en:

* Swagger UI: `http://localhost:8000/docs`
* Redoc: `http://localhost:8000/redoc`

---

## Notas finales

Este proyecto no está orientado a despliegue inmediato en la nube, sino como base para un sistema de soporte de atención al cliente. Un proyecto de aprendizaje avanzado en FastAPI con backends multiusuario

---