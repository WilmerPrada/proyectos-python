# ◐ CuentaClara — Contabilidad de gastos

**Wilmer Prada · Python Developer · Backend & Full Stack · Madrid, España**

Aplicación completa y original de contabilidad personal construida con **Python, Flask, SQLite y Jinja2**. Registra ingresos y gastos con precisión de céntimos, controla presupuestos mensuales por categoría y resume la salud financiera del mes en un panel en vivo.

## ✨ Funcionalidades

- Panel mensual con ingresos, gastos, balance y tasa de ahorro calculados en el servidor
- Alta, edición y eliminación de movimientos con validación completa en el servidor
- Importes guardados como céntimos enteros (`Decimal`), sin errores de coma flotante
- Buscador y filtros por tipo, categoría y mes
- Presupuestos mensuales por categoría con barras de progreso y aviso al superar el límite
- Desglose de gastos por categoría con porcentaje sobre el total
- Exportación de movimientos a CSV y resumen JSON en `/api/resumen`
- Datos de ejemplo ficticios, diseño responsive y página 404 personalizada
- Base de datos SQLite con 3 tablas relacionadas: `categories`, `transactions`, `budgets`
- Tests automatizados con `pytest`

## ▶️ Ejecutar

```bash
cd 2026-12-31-cuentaclara-expense-accounting
pip install -r requirements.txt
python app.py
# Abre http://127.0.0.1:5000
```

## 🧪 Verificar

```bash
python -m pytest -q
```

Todos los nombres y datos son ficticios y originales.

© 2026 Wilmer Prada. Todos los derechos reservados.
