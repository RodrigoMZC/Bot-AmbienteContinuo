# Proyecto Mundo Discreto - Agente Inteligente

## 📋 Descripción
Simulador de mundo discreto con agente inteligente que utiliza algoritmo A* para navegación, percepción limitada y exploración autónoma.

## 🗂️ Estructura Modular del Proyecto

El proyecto ha sido separado en archivos modulares para mejor organización y mantenimiento:

### 📁 Archivos Principales

#### `discrete_main.py` 🚀
- **Función**: Punto de entrada principal del simulador
- **Contiene**: Clase `DiscreteSimulator` con bucle principal del juego
- **Características**: Manejo de eventos, renderizado y lógica de simulación

#### `discrete_config.py` ⚙️
- **Función**: Configuración global del sistema
- **Contiene**: 
  - `TerrainType` (enum de tipos de terreno)
  - `Config` (configuraciones del mundo, pantalla, agente)
  - Colores, costos y probabilidades de terreno

#### `discrete_world.py` 🌍
- **Función**: Generación y manejo del mundo discreto
- **Contiene**: Clase `DiscreteWorld`
- **Características**: 
  - Generación procedural de terrenos
  - Colocación de agente y objetivo
  - Verificación de espacios libres

#### `discrete_agent.py` 🤖
- **Función**: Agente inteligente con IA
- **Contiene**: Clase `IntelligentAgent`
- **Características**:
  - Percepción limitada (visión y sensores)
  - Exploración autónoma
  - Planificación de rutas con A*
  - Mapeo incremental del entorno

#### `discrete_pathfinding.py` 🔍
- **Función**: Algoritmos de búsqueda y pathfinding
- **Contiene**: 
  - Clase `Node` (nodos para A*)
  - Clase `AStarPathfinder` (implementación completa de A*)
- **Características**: Heurística Manhattan, exploración de nodos

#### `discrete_ui.py` 🎮
- **Función**: Interfaz gráfica de usuario
- **Contiene**: Clase `GameUI`
- **Características**:
  - Botones de control (Reset, Step, Auto)
  - Información del agente en tiempo real
  - Leyenda de terrenos

## 🎯 Funcionalidades

### 🤖 Agente Inteligente
- **Percepción**: Visión circular limitada y sensores adyacentes
- **Exploración**: Movimiento inteligente hacia áreas desconocidas
- **Planificación**: Algoritmo A* para navegación óptima
- **Mapeo**: Construcción incremental del mapa del entorno

### 🌍 Mundo Discreto
- **Terrenos**: 6 tipos diferentes (vacío, hierba, agua, montaña, obstáculo, objetivo)
- **Costos**: Diferentes costos de movimiento por terreno
- **Generación**: Procedural aleatoria con distribución configurable

### 🔍 Algoritmo A*
- **Heurística**: Distancia Manhattan optimizada
- **Exploración**: Visualización de nodos explorados
- **Optimización**: Consideración de costos de terreno

## 🎮 Controles

### Botones
- **Reset**: Regenerar mundo y reiniciar agente
- **Step**: Ejecutar un paso manual del agente
- **Auto**: Modo automático (toggle)

### Teclado
- **Espacio**: Ejecutar un paso manual
- **R**: Reset del mundo

## 🚀 Cómo Ejecutar

```bash
cd "/ruta/del/proyecto"
python3 discrete_main.py
```

## 📊 Información en Pantalla

- **Posición del agente**: Coordenadas actuales del agente
- **Posición del objetivo**: Coordenadas del objetivo (siempre visible para el usuario)
- **Movimientos**: Contador de pasos dados por el agente
- **Objetivo encontrado**: Estado de detección del objetivo por parte del agente
- **Estado actual**: Acción que está ejecutando el agente
- **Leyenda visual**: Colores y costos de cada terreno

## 🔧 Configuración

Todas las configuraciones se encuentran en `discrete_config.py`:

- **Tamaño del mundo**: `GRID_WIDTH`, `GRID_HEIGHT`
- **Rango de visión**: `VISION_RANGE`
- **Velocidad**: `FPS`
- **Probabilidades de terreno**: `TERRAIN_PROBS`
- **Costos de movimiento**: `TERRAIN_COSTS`

## 🎨 Visualización

### 🌍 Mapa Completo Visible
Todo el mapa es **visible para el usuario desde el primer momento**, diferenciando entre:

- **Áreas conocidas por el agente**: Colores brillantes normales
- **Áreas desconocidas por el agente**: Colores más tenues (50% del brillo)
- **Rango de visión del agente**: Círculo semi-transparente cyan que muestra qué puede percibir

### 🎯 Terrenos y Elementos (Colores Claros y Vibrantes)
- **Blanco casi puro**: Terreno vacío (costo 1.0)
- **Verde claro**: Hierba (costo 1.5)
- **Azul claro**: Agua (costo 3.0)
- **Beige claro**: Montaña (costo 5.0)
- **Gris medio**: Obstáculo (infranqueable)
- **Dorado brillante**: Objetivo (conocido por el agente)
- **Dorado tenue**: Objetivo (visible para el usuario, desconocido por el agente)
- **Rojo-naranja brillante**: Agente
- **Overlay verde claro**: Espectro de búsqueda (nodos explorados)
- **Línea dorada**: Camino encontrado por el agente
- **Puntos azul claro**: Búsqueda en tiempo real
- **Cyan semi-transparente**: Rango de visión del agente

### 🛤️ Visualización de Algoritmo de Búsqueda (Estilo Pathfinding)

**Espectro de Búsqueda (Verde)**:
- Muestra todas las celdas exploradas por el algoritmo A* del agente
- Overlay verde claro semi-transparente en las celdas visitadas durante la búsqueda
- Puntos verdes pequeños indican nodos explorados
- Se actualiza en tiempo real conforme el agente explora

**Camino Encontrado (Dorado)**:
- Línea dorada que conecta la posición del agente con el objetivo una vez encontrado
- Solo aparece cuando el agente ha descubierto el objetivo y planificado una ruta
- Círculo rojo-naranja marca la posición actual del agente
- Círculo dorado marca el objetivo
- Puntos dorados pequeños marcan los pasos intermedios del camino

**Búsqueda en Tiempo Real (Azul Claro)**:
- Puntos azul claro que muestran la exploración del algoritmo cuando está calculando
- Se actualiza dinámicamente durante el proceso de búsqueda

### 👁️ Visibilidad del Objetivo

El objetivo siempre es **visible para el usuario** desde el inicio del juego:

- **Objetivo desconocido**: Aparece en dorado tenue con borde gris cuando el agente aún no lo ha descubierto
- **Objetivo descubierto**: Cambia a dorado brillante con borde blanco cuando el agente lo encuentra

### 🧠 Ventajas de la Visualización Completa

Esto permite al usuario:
- **Ver toda la complejidad del mapa** desde el inicio con colores claros y vibrantes
- **Comparar estrategias** viendo el camino óptimo vs. el camino que toma el agente
- **Evaluar la eficiencia del algoritmo A*** en tiempo real
- **Observar cómo la percepción limitada** afecta las decisiones del agente
- **Analizar el comportamiento de la IA** en diferentes tipos de terreno
- **Entender mejor el proceso de exploración** viendo qué áreas están "oscuras" para el agente
- **Aprender sobre pathfinding** comparando rutas óptimas vs. rutas basadas en conocimiento parcial

## 📈 Estados del Agente

- **INICIADO**: Estado inicial
- **EXPLORANDO**: Buscando áreas desconocidas
- **CAMINO_PLANEADO**: A* encontró ruta al objetivo
- **SIGUIENDO_CAMINO**: Ejecutando la ruta planeada
- **OBJETIVO_ALCANZADO**: Meta completada
- **SIN_CAMINO_POSIBLE**: No hay ruta viable
- **SIN_MOVIMIENTO**: Agente bloqueado

## 🛠️ Arquitectura Modular

### Ventajas de la Separación:
1. **Mantenibilidad**: Cada módulo tiene una responsabilidad específica
2. **Reutilización**: Los componentes pueden usarse independientemente
3. **Testing**: Facilita las pruebas unitarias por módulo
4. **Escalabilidad**: Fácil agregar nuevas funcionalidades
5. **Legibilidad**: Código más organizado y comprensible

### Dependencias:
```
discrete_main.py
├── discrete_config.py
├── discrete_world.py
├── discrete_agent.py
└── discrete_ui.py

discrete_agent.py
├── discrete_config.py
├── discrete_pathfinding.py
└── discrete_world.py

discrete_pathfinding.py
└── discrete_config.py

discrete_ui.py
├── discrete_config.py
├── discrete_world.py
└── discrete_agent.py

discrete_world.py
└── discrete_config.py
```

## 🔄 Comparación con Versión Original

### Antes (entorno.py):
- ❌ Un solo archivo de 500+ líneas
- ❌ Todas las clases mezcladas
- ❌ Difícil de mantener y modificar
- ❌ Imports globales confusos

### Después (Estructura Modular):
- ✅ 6 archivos especializados
- ✅ Separación clara de responsabilidades
- ✅ Fácil mantenimiento y extensión
- ✅ Imports claros y organizados
- ✅ Mejor documentación por módulo

¡El proyecto ahora es más profesional, mantenible y escalable! 🚀