# Pipeline batch de e-commerce

> **Proyecto en desarrollo.** Por ahora está listo el entorno de base de
> datos.

## Objetivo

Construir un pipeline de datos que simule una tienda en línea de electrónica en México que consista en generar archivos CSV diarios (de clientes, productos y ventas), limpiarlos y cargarlos a un data warehouse en PostgreSQL con modelo estrella, orquestado con Apache Airflow. El resultado final será una tabla agregada que responda preguntas de negocio como "ventas por región y mes".

**Stack:**
- Python
- Faker
- Apache Airflow 
- PostgreSQL 16
- Docker

## Estado del proyecto

- [x] PostgreSQL 16 en Docker Compose, con healthcheck y datos persistentes
- [ ] Generador de datos con Faker
- [ ] Esquema estrella (`fact_sales`, `dim_customer`, `dim_product`, `dim_date`)
- [ ] Validación y limpieza de los CSV
- [ ] Carga idempotente y transaccional
- [ ] Tabla agregada de ventas por región y mes
- [ ] Orquestación con Airflow

## Requisitos

- Docker Desktop con Docker Compose v2
- Git

## Cómo levantarlo

1. Clona el repositorio y entra a la carpeta:

   ```bash
   git clone https://github.com/sammmcm/Pipeline-de-E-Commerce.git
   cd Pipeline-de-E-Commerce
   ```

2. Crea tu archivo de configuración a partir de la plantilla .env.example y edítalo
   poniendo tus propios valores (usuario, contraseña y nombre de la base):

   ```bash
   cp .env.example .env
   ```

3. Levanta la base de datos:

   ```bash
   docker compose up -d
   ```

4. Verifica que esté lista (en la columna `STATUS` debe aparecer `healthy`):

   ```bash
   docker compose ps
   ```

5. (Opcional) Conéctate a la base:

   ```bash
   docker compose exec postgres psql -U <POSTGRES_USER> -d <POSTGRES_DB>
   ```

Desde tu máquina, la base queda disponible en `localhost:5433`.

## Detener y reiniciar

```bash
docker compose down       # detiene los contenedores y conserva los datos
docker compose down -v    # detiene y BORRA los volúmenes/datos
```

## Solución de problemas

- **`ports are not available`:** el puerto 5433 de tu máquina está ocupado, se soluciona cambiando el número después de `127.0.0.1:` en `docker-compose.yml`.
- **Cambié las credenciales y no surten efecto:** Postgres solo lee esas variables cuando el volumen está vacío, borra el volumen con `docker compose down -v` para reiniciar desde cero.