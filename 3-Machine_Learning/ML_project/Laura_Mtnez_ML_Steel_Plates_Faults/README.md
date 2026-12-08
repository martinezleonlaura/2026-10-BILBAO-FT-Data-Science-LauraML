# Optimización del Control de Calidad en Siderurgia mediante Machine Learning

**Proyecto de Machine Learning realizado durante el Bootcamp de Data Science & IA (The Bridge, Bilbao 2026)**
**Autora:** Laura Martínez León

---

## 1. Caso de Negocio e Impacto Financiero

Este proyecto da continuidad directa al Análisis Exploratorio de Datos (*EDA*) realizado sobre una línea de laminación en caliente de placas gruesas de acero estructural de alta resistencia (dimensiones estándar de 1,75 m × 12 m, espesores ≥ 4,0 mm, aleaciones A300 y A400). Su objetivo es desplegar un **modelo predictivo de clasificación multiclase** capaz de eliminar el "punto ciego" del sistema actual de visión artificial y activar una estrategia proactiva **Six Sigma (Defecto Cero)**.

La viabilidad financiera se sustenta en la **Regla de Calidad 10X**, donde el coste de subsanar un defecto se multiplica por diez en cada etapa del flujo productivo:

* **Etapa 1 (Fábrica — Detección Temprana):** Coste base de **70 €/tonelada** (reciclaje inmediato del material bruto).
* **Etapa 2 (Acabado):** Sube a **700 €/tonelada** (pérdida de energía, horas de máquina y conversión a chatarra/*scrap*).
* **Etapa 3 (Cliente Final):** Escala a **7.000 €/tonelada** (penalizaciones contractuales, logística inversa y daño reputacional).

> **Impacto Económico:** Interceptar una placa defectuosa en Etapa 1 genera un **ahorro directo de 630 €/tonelada** frente a su detección tardía en Acabado (Etapa 2) y de **6.930 €/tonelada** frente a un escape al Cliente Final (Etapa 3).

---

## 2. Dataset y Estrategia de Modelado

Se utiliza el dataset industrial **"Steel Plates Faults"** (*Semeion Research Center* / *Centro Sviluppo Materiali*), compuesto por **1.941 registros y 34 variables** capturadas mediante sensores ópticos (0 nulos y 0 duplicados):

* **Ingeniería de Características (*Feature Engineering*):** A partir de los hallazgos físicos del EDA, se transformaron las 27 variables independientes originales en **36 features predictoras limpias** incorporando **11 nuevas variables**:
  * **Posición Espacial:** `X_Centro`, `Y_Centro`, `En_Cabeza_Plancha` (≤ 300.000) y `Dist_Linea_120` (desgaste fijo en rodillo).
  * **Geometría:** `Ancho_Defecto`, `Alto_Defecto` y `Ratio_Aspecto`.
  * **Óptica:** `Densidad_Luminosidad` y `Rango_Luminosidad` (mitigando colinealidad).
  * **Material:** `Es_Acero_A400` y `Rango_Espesor` (`0: Fino, 1: Medio, 2: Grueso`).
* **Estrategia ante el "Punto Ciego" (`Other_Faults`):**
  * **Entrenamiento y Evaluación (`1.268 registros`):** Se utilizaron los **6 defectos reales diagnosticados** (*Abolladura, Surco, Raya, Pliegue, Mancha y Suciedad*), divididos de forma estratificada en **Train (80% — 1.014 registros)** y **Test (20% — 254 registros)**.
  * **Inferencia en Producción (`673 registros`):** Los casos etiquetados genéricamente como *"Otro"* (34,7% del total) se aislaron para aplicar sobre ellos el modelo ganador y recuperar su diagnóstico real.

---

## 3. Comparativa de Modelos y Resultados

Debido al desbalanceo natural entre patologías (402 *Abolladuras* frente a 55 casos de *Suciedad*), se seleccionó **F1-Macro** como métrica principal bajo validación cruzada estratificada (`StratifiedKFold`, k=5), empleando `Pipeline` + `StandardScaler` para modelos basados en distancias/fronteras lineales y balanceo de pesos para proteger las clases minoritarias.

### Evolución de Modelos (Validación Cruzada 5-Fold)

| Modelo                               |  F1-Macro (CV)  |     Std (CV)     | F1-Weighted (CV) |  Accuracy (CV)  |
| :----------------------------------- | :--------------: | :--------------: | :--------------: | :--------------: |
| **XGBoost Tuned (Ganador)**    | **0.9071** | **0.0275** | **0.9226** | **92,31%** |
| Gradient Boosting Tuned              |      0.9021      |        —        |        —        |        —        |
| Gradient Boosting                    |      0.8942      |      0.0277      |      0.9069      |      90,73%      |
| XGBoost                              |      0.8927      |      0.0222      |      0.9088      |      90,93%      |
| Random Forest                        |      0.8814      |      0.0176      |      0.8934      |      89,25%      |
| SVM (Kernel RBF)                     |      0.8742      |      0.0162      |      0.8815      |      88,07%      |
| KNN (Distancias)                     |      0.8619      |      0.0216      |      0.8708      |      87,38%      |
| Baseline Logistic Regression         |      0.8614      |      0.0221      |      0.8836      |      88,46%      |
| Decision Tree                        |      0.8240      |      0.0280      |      0.8477      |      84,81%      |
| Dummy Classifier (*most_frequent*) |      0.0801      |      0.0004      |      0.1522      |      31,66%      |

### Evaluación Final en Test (Datos Inéditos — 254 registros)

* **F1-Macro Test:** **`0.9106`** *(sin sobreajuste frente al 0.9071 de CV)*
* **F1-Weighted Test:** **`0.9208`**
* **Accuracy Test:** **`92,13%`**

| Clase de Defecto     | Precision | Recall |    F1-Score    | Soporte |
| :------------------- | :-------: | :----: | :------------: | :-----: |
| **Surco**      |   1.00   |  0.99  | **0.99** |   78   |
| **Raya**       |   1.00   |  0.95  | **0.97** |   38   |
| **Mancha**     |   0.93   |  1.00  | **0.97** |   14   |
| **Abolladura** |   0.87   |  0.90  | **0.88** |   81   |
| **Suciedad**   |   0.79   |  1.00  | **0.88** |   11   |
| **Pliegue**    |   0.82   |  0.72  | **0.77** |   32   |

### Variables con Mayor Impacto (*Feature Importance*)

1. `LogOfAreas` y `Pixels_Areas` (Magnitud superficial del defecto)
2. **`Es_Acero_A400` (#3 — Nueva feature):** Confirma la influencia crítica de la dureza de la aleación.
3. `Log_X_Index` y `Outside_X_Index` (Extensión transversal)
4. **`Ratio_Aspecto` (#9) y `X_Centro` (#10 — Nuevas features):** Capturan la geometría alargada y la línea de desgaste en rodillo.

---

## 4. Impacto en Producción: Rescate del "Punto Ciego"

Al desplegar **XGBoost Tuned** sobre los **673 defectos** no clasificados por el software original (`otros_sin_clasificar.csv`) fijando un **umbral de confianza ≥ 60%**:

* **78,9% de casos rescatados con alta fiabilidad:** El modelo diagnostica **531 de 673 defectos** con una **confianza media del 87,63%** (mediana del **91,27%**), reduciendo la incertidumbre operativa global de la planta del **34,7%** al **7,3%** (`142` casos dudosos derivados a inspección visual humana).
* **Diagnóstico oculto recuperado:** El **86,44%** de los fallos rescatados corresponden a **Abolladuras (358 — 67,42%)** y **Pliegues (101 — 19,02%)**, demostrando que las cámaras perdían precisión ante deformaciones físicas por impacto en espesores medios y gruesos, mientras detectaban con facilidad grietas lineales (**Surco**: 5,84%, **Raya**: 3,58%).
* **Impacto Económico Estimado:** Calculando el peso físico exacto de cada placa estándar (1,75 m × 12 m, densidad del acero = 7,85 t/m³), los 531 registros equivalen a **8.975,6 toneladas** (media de **16,90 t/placa**). Bajo la **Regla 10X** (ahorro de **630 €/t** al interceptar en Etapa 1 antes de pasar a Acabado), se establece una **cota máxima de ahorro de 5.654.620 €** *(asumiendo el escenario pesimista de 1 defecto por placa y todas fuera de tolerancias)*.

---

## 5. Estructura del Repositorio

```text
└── src/
    ├── data/
    │   ├── steel-faults.csv                     # Dataset original
    │   ├── train.csv                            # Conjunto de entrenamiento (80%)
    │   ├── test.csv                             # Conjunto de prueba inédito (20%)
    │   └── otros_sin_clasificar.csv             # Registros 'Otro' para inferencia en producción
    ├── utils/
    │   ├── __init__.py
    │   └── funciones.py                         # Pipeline de limpieza, feature engineering y carga
    ├── notebooks/
    │   ├── 01_preprocesado.ipynb                # Generación y validación de particiones
    │   └── 02_modelado.ipynb                    # Baseline, comparativa, tuning, test e inferencia
    ├── model/
    │   └── production/
    │       └── modelo_defectos_acero_xgb.joblib # Modelo final XGBoost Tuned serializado
    ├── memoria.ipynb                            # Memoria ejecutiva del proyecto de Machine Learning
    └──README.md                                    # Documentación principal del repositorio
```

---

## 6. Requisitos e Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/Laura_Mtnez_ML_Steel_Plates_Faults.git
cd Laura_Mtnez_ML_Steel_Plates_Faults

# 2. Instalar dependencias
pip install pandas numpy scikit-learn xgboost matplotlib seaborn joblib
```
