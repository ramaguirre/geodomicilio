# GeoDomicilio

Sistema de geocodificación de direcciones de negocios utilizando APIs de OpenStreetMap y Google Maps.

## Descripción

Este proyecto proporciona funciones para obtener las direcciones completas y coordenadas geográficas de negocios a partir de sus nombres y opcionalmente la ciudad y país. Incluye implementaciones tanto para OpenStreetMap (gratuito) como para Google Maps API.

## Características

- 🌍 Geocodificación con OpenStreetMap (Nominatim) - Gratuito
- 🗺️ Geocodificación con Google Maps API - Requiere API Key
- 📊 Procesamiento de DataFrames de pandas
- 🔄 Manejo de errores y reintentos
- 📝 Ejemplos prácticos con negocios de Santiago

## Instalación

1. Clonar el repositorio:
```bash
git clone https://github.com/tu-usuario/geodomicilio.git
cd geodomicilio
```

2. Instalar las dependencias:
```bash
pip install -r requirements.txt
```

3. (Opcional) Configurar Google Maps API:
   - Copiar el archivo `.env.example` a `.env`
   - Agregar tu API Key de Google Maps en el archivo `.env`

```bash
cp .env.example .env
```

Editar `.env`:
```
GOOGLE_MAPS_API_KEY=tu_api_key_aqui
```

## Uso

### OpenStreetMap (Gratuito)

```python
from geocodificador import geocodificar_con_osm
import pandas as pd

# Crear DataFrame de ejemplo
df = pd.DataFrame({
    'nombre_negocio': ['Starbucks', 'Falabella'],
    'ciudad': ['Santiago', 'Santiago'],
    'pais': ['Chile', 'Chile']
})

# Geocodificar
df_resultado = geocodificar_con_osm(df)
```

### Google Maps

```python
from geocodificador import geocodificar_con_google
import pandas as pd

# Crear DataFrame de ejemplo
df = pd.DataFrame({
    'nombre_negocio': ['Starbucks', 'Falabella'],
    'ciudad': ['Santiago', 'Santiago'],
    'pais': ['Chile', 'Chile']
})

# Geocodificar (requiere API Key)
df_resultado = geocodificar_con_google(df, api_key='TU_API_KEY')
```

## Estructura del Proyecto

```
geodomicilio/
│
├── geocodificador.py          # Módulo principal con funciones de geocodificación
├── ejemplo_santiago.ipynb     # Notebook con ejemplos prácticos
├── requirements.txt           # Dependencias del proyecto
├── .env.example              # Plantilla para variables de entorno
├── .gitignore                # Archivos a ignorar en Git
├── LICENSE                   # Licencia del proyecto
└── README.md                 # Este archivo
```

## Ejemplos

Consulta el notebook `ejemplo_santiago.ipynb` para ver ejemplos detallados con negocios de Santiago, Chile.

## API Keys

### Google Maps API

Para usar Google Maps API necesitas:
1. Crear una cuenta en [Google Cloud Console](https://console.cloud.google.com/)
2. Activar la API de Geocoding
3. Crear una API Key
4. Agregar la key al archivo `.env`

### OpenStreetMap

No requiere API Key, pero respeta los [límites de uso](https://operations.osmfoundation.org/policies/nominatim/):
- Máximo 1 solicitud por segundo
- Incluir un User-Agent apropiado

## Limitaciones

- **OpenStreetMap**: 1 solicitud/segundo, resultados pueden ser menos precisos
- **Google Maps**: Requiere API Key, tiene costos después del tier gratuito

## Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## Autor

Desarrollado con ❤️ para facilitar la geocodificación de negocios.

## Contacto

Para preguntas o sugerencias, por favor abre un issue en GitHub.
